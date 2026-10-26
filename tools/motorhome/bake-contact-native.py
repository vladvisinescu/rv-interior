"""Bake contact visibility into existing mask alpha; preserve every primary array.

Background factory Blender --python THIS -- SOURCE_STAGE FRESH_STAGE [MODEL]
Source is a checked shell/cab stage. No source blend, live scene or game changes.
The first pilot may select one model; only complete sets can reach installation.
"""
import array
import hashlib
import json
import math
from pathlib import Path
import shutil
import struct
import sys
import zlib

import bpy
import bmesh

assert bpy.app.background, 'Contact baking must preserve the live review'
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE),str(ROOT/'tests')]
from contact_fbx import add_contact_uv
from fbx_mesh import nodes,walk
from png_rgba import rgba8_png

args=sys.argv[sys.argv.index('--')+1:]
SOURCE,OUT=map(lambda s:Path(s).resolve(),args[:2])
assert SOURCE!=OUT and not OUT.exists()
OUT.mkdir(parents=True);(OUT/'models').mkdir();(OUT/'textures').mkdir()
manifest=json.loads((SOURCE/'manifest.json').read_text())
if len(args)>2:manifest['assets']=[r for r in manifest['assets'] if r['name']==args[2]]
assert manifest['assets']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def png(path,width,height,rows):
    def chunk(kind,data):return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data)&0xffffffff)
    payload=zlib.compress(b''.join(b'\0'+row for row in rows),9)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',width,height,8,6,0,0,0))+chunk(b'IDAT',payload)+chunk(b'IEND',b''))


for record in manifest['assets']:
    name=record['name'];source=SOURCE/'models'/(name+'.fbx')
    assert sha(source)==record['fbx_sha256']
    g=next(n for n in walk(nodes(source.read_bytes())) if n[0]=='Geometry')
    fields={n:p[0] for n,p,c in g[2] if n in ('Vertices','PolygonVertexIndex')}
    primary=next(c for n,p,c in g[2] if n=='LayerElementUV')
    primary={n:p[0] for n,p,c in primary}
    normal=next(c for n,p,c in g[2] if n=='LayerElementNormal')
    normal={n:p[0] for n,p,c in normal}
    assert normal['MappingInformationType']==b'ByPolygonVertex' and normal['ReferenceInformationType']==b'Direct'
    positions=list(zip(fields['Vertices'][::3],fields['Vertices'][1::3],fields['Vertices'][2::3]))
    faces=[];corner_indices=[];face=[];corners=[]
    for ci,raw in enumerate(fields['PolygonVertexIndex']):
        face.append(raw if raw>=0 else -raw-1);corners.append(ci)
        if raw<0:faces.append(face);corner_indices.append(corners);face=[];corners=[]
    assert not face
    owner_path=SOURCE/record['ownership_file'];assert sha(owner_path)==record['ownership_sha256']
    owners=json.loads(owner_path.read_text());receiving=[False]*len(faces)
    material={r['tile']:r for r in record['materials']}
    by_face=[]
    for cis in corner_indices:
        ui=primary['UVIndex'][cis[0]]
        u,v=primary['UV'][ui*2:ui*2+2]
        by_face.append(material[int(u*8)+int(v*16)*8])
    for owner in owners['owners']:
        points=positions[slice(*owner['vertices'])]
        spans=sorted((max(p[i] for p in points)-min(p[i] for p in points))/10 for i in range(3))
        broad=spans[-1]>=.30 and spans[-1]*spans[-2]>.025
        for fi in range(*owner['faces']):
            tile=by_face[fi]
            excluded=tile['surface'] in ('glass','mirror') or bool(tile['lamp']) or any(s in tile['alias'].lower() for s in ('photovoltaic','solar cell grid'))
            receiving[fi]=broad and not excluded
    assert 500<sum(receiving)<len(faces)-500
    # Transparent glazing does not become an opaque bake blocker. Opaque small
    # fittings remain occluders, even when they do not need unique receiver UVs.
    retained=[i for i,tile in enumerate(by_face) if tile['surface']!='glass']
    scene=bpy.data.scenes.new(name+' contact bake');bpy.context.window.scene=scene
    data=bpy.data.meshes.new(name+' disposable contact mesh')
    data.from_pydata([(x/10,-z/10,y/10) for x,y,z in positions],[],[faces[i] for i in retained]);data.update()
    obj=bpy.data.objects.new(name+' disposable contact mesh',data);scene.collection.objects.link(obj)
    uv=data.uv_layers.new(name='ContactSurface');uv.active_render=True
    for loop in uv.data:loop.uv=(-1,-1)
    vectors=[]
    for fi in retained:
        for ci in corner_indices[fi]:
            x,y,z=normal['Normals'][ci*3:ci*3+3];vectors.append((x,-z,y))
    for face in data.polygons:face.use_smooth=True
    data.normals_split_custom_set(vectors)
    image=bpy.data.images.new(name+' visibility',width=1024,height=512,alpha=True,is_data=True)
    image.generated_color=(1,1,1,1)
    mat=bpy.data.materials.new(name+' contact bake material');mat.use_nodes=True
    nd=mat.node_tree.nodes;nd.clear()
    ao=nd.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.18;ao.samples=32
    emission=nd.new('ShaderNodeEmission');output=nd.new('ShaderNodeOutputMaterial');target=nd.new('ShaderNodeTexImage')
    target.image=image;nd.active=target
    mat.node_tree.links.new(ao.outputs['Color'],emission.inputs['Color']);mat.node_tree.links.new(emission.outputs[0],output.inputs['Surface'])
    data.materials.append(mat)
    bpy.context.view_layer.objects.active=obj;obj.select_set(True)
    with bpy.context.temp_override(scene=scene,view_layer=scene.view_layers[0],selected_objects=[obj],selected_editable_objects=[obj],active_object=obj,object=obj):
        bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='DESELECT')
        bm=bmesh.from_edit_mesh(data);bm.faces.ensure_lookup_table()
        for face,original_index in zip(bm.faces,retained):face.select_set(receiving[original_index])
        bmesh.update_edit_mesh(data)
        bpy.ops.uv.smart_project(angle_limit=math.radians(85),island_margin=.006,area_weight=.1,correct_aspect=True,scale_to_bounds=True)
        bpy.ops.object.mode_set(mode='OBJECT')
        scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=32
        scene.render.threads_mode='FIXED';scene.render.threads=4
        print('NOMAD_CONTACT_BAKE_BEGIN',name,sum(receiving),'receivers',len(retained),'opaque faces',flush=True)
        bpy.ops.object.bake(type='EMIT',margin=6,use_clear=False)
    # Recover charts by exact face/vertex identity, preserving original order.
    uv=data.uv_layers['ContactSurface']
    charts={tuple(sorted(p.vertices)):{data.loops[i].vertex_index:tuple(uv.data[i].uv) for i in p.loop_indices} for p in data.polygons}
    assert len(charts)==len(retained)
    contact=[]
    for fi,face in enumerate(faces):
        chart=charts.get(tuple(sorted(face)))
        for vi in face:
            u,v=chart[vi] if receiving[fi] else (-1,-1)
            contact.append((u,v*.5 if u>=0 else v))
    assert len(contact)==len(fields['PolygonVertexIndex'])
    output_fbx=OUT/'models'/source.name;output_fbx.write_bytes(add_contact_uv(source.read_bytes(),contact))
    floats=array.array('f',[0])*(1024*512*4);image.pixels.foreach_get(floats)
    visibility=[bytes(max(0,min(255,round(floats[(y*1024+x)*4]*255))) for x in range(1024)) for y in range(512)]
    values=b''.join(visibility);assert min(values)<180 and max(values)==255, 'Bake lacks contact contrast'
    mask_source=SOURCE/'textures'/(name+'_Mask.png');assert sha(mask_source)==record['texture_sha256']['mask']
    width,height,rows=rgba8_png(mask_source.read_bytes());assert (width,height)==(1024,1024)
    alpha_rows=visibility+list(reversed(visibility));packed=[]
    for row,alpha in zip(rows,alpha_rows):
        row=bytearray(row);row[3::4]=alpha;packed.append(bytes(row))
    mask_output=OUT/'textures'/mask_source.name;png(mask_output,1024,1024,packed)
    preview=[bytes(v for x in row for v in (x,x,x,255)) for row in visibility]
    png(OUT/(name+'-contact-preview.png'),1024,512,preview)
    for suffix in ('','_Lights'):
        p=SOURCE/'textures'/(name+suffix+'.png');shutil.copy2(p,OUT/'textures'/p.name)
    shutil.copy2(owner_path,OUT/owner_path.name)
    record['surface']=dict(revision='mask-alpha-contact-v1',source_fbx_sha256=record['fbx_sha256'],source_mask_sha256=record['texture_sha256']['mask'],
        channel='TextureMask alpha via secondary UV',atlas_size=[1024,1024],chart_resolution=[1024,512],added_texture_memory_bytes=0,
        distance_m=.18,samples=32,receiving_faces=sum(receiving),excluded_faces=len(faces)-sum(receiving),opaque_occluder_faces=len(retained),
        uv2_unbaked=[-1,-1],mirrored_v=True,visibility_min=min(values),visibility_max=max(values),ambient_only=True)
    record['fbx_sha256']=sha(output_fbx);record['texture_sha256']['mask']=sha(mask_output)
    print('NOMAD_CONTACT_BAKE_PASS',name,json.dumps(record['surface']),flush=True)
    bpy.data.objects.remove(obj,do_unlink=True);bpy.data.scenes.remove(scene)
manifest['surface_scope']='contact alpha only; primary arrays and RGB mask retained; source/export/native/runtime checks pending'
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
