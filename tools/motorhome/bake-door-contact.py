"""Bake each rigid ownership group against itself, retaining both native UVs.

Background factory Blender --python THIS -- FIT_FULL_STAGE FRESH_STAGE
No source, FBX geometry, UV, RGB role mask or installed payload is changed.
"""
from pathlib import Path
import array,hashlib,json,shutil,struct,sys,zlib
import bpy
from mathutils import Vector

assert bpy.app.background
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from door_geometry import faces
from door_fit_contract import check_stage
from contact_contract import rgba8_png,rgb_signature

args=sys.argv[sys.argv.index('--')+1:];SOURCE,OUT=[Path(p).resolve() for p in args[:2]]
assert not OUT.exists();check_stage(SOURCE)
OUT.mkdir(parents=True);(OUT/'models').mkdir();(OUT/'textures').mkdir()
m=json.loads((SOURCE/'manifest.json').read_text());reports=[]
if len(args)>2:m['assets']=[r for r in m['assets'] if r['name']==args[2]]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def png(path,rows):
    def chunk(kind,value):return struct.pack('>I',len(value))+kind+value+struct.pack('>I',zlib.crc32(kind+value)&0xffffffff)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1024,1024,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+r for r in rows),9))+chunk(b'IEND',b''))


for record in m['assets']:
    name=record['name'];model=SOURCE/'models'/(name+'.fbx');assert sha(model)==record['fbx_sha256']
    polys,_=faces(model.read_bytes());owners=json.loads((SOURCE/record['ownership_file']).read_text())
    groups=[None]*len(polys)
    for owner in owners['owners']:
        for fi in range(*owner['faces']):groups[fi]=owner['door_group']
    tiles={t['tile']:t for t in record['materials']}
    opaque=[]
    for fi,face in enumerate(polys):
        u,v=face[0]['uv'][0];opaque.append(tiles[int(u*8)+int(v*16)*8]['surface']!='glass')
    scene=bpy.data.scenes.new(name+' self contact');bpy.context.window.scene=scene
    image=bpy.data.images.new(name+' per-part visibility',width=1024,height=512,alpha=True,is_data=True)
    image.pixels.foreach_set(array.array('f',[1])*(1024*512*4))
    mat=bpy.data.materials.new(name+' self visibility');mat.use_nodes=True
    nd=mat.node_tree.nodes;nd.clear();ao=nd.new('ShaderNodeAmbientOcclusion')
    assert hasattr(ao,'only_local'),'Need explicit self-occlusion support'
    ao.only_local=True;ao.inputs['Distance'].default_value=.18;ao.samples=32
    emission=nd.new('ShaderNodeEmission');output=nd.new('ShaderNodeOutputMaterial');target=nd.new('ShaderNodeTexImage')
    target.image=image;nd.active=target
    mat.node_tree.links.new(ao.outputs['Color'],emission.inputs['Color']);mat.node_tree.links.new(emission.outputs[0],output.inputs['Surface'])
    objects=[];counts={}
    for group in ('fixed','left_cab','right_cab','rear'):
        selected=[f for i,f in enumerate(polys) if groups[i]==group and opaque[i]]
        verts=[];indices=[];normal=[];uvs=[]
        for face in selected:
            indices.append(list(range(len(verts),len(verts)+len(face))))
            for c in face:
                x,y,z=c['p'];verts.append((x/10,-z/10,y/10));x,y,z=c['n'];normal.append((x,-z,y))
                u,v=c['uv'][1];uvs.append((u,v*2 if u>=0 else v))
        mesh=bpy.data.meshes.new(group);mesh.from_pydata(verts,[],indices);mesh.update()
        uv=mesh.uv_layers.new(name='ContactSurface');uv.active_render=True
        for a,b in zip(uv.data,uvs):a.uv=b
        for f in mesh.polygons:f.use_smooth=True
        mesh.normals_split_custom_set(normal);mesh.materials.append(mat)
        obj=bpy.data.objects.new(group,mesh);scene.collection.objects.link(obj);objects.append(obj)
        counts[group]=dict(opaque_faces=len(selected),receiver_faces=sum(f[0]['uv'][1][0]>=0 for f in selected))
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=32;scene.cycles.seed=0
    scene.render.threads_mode='FIXED';scene.render.threads=4
    def bake(obj):
        bpy.context.view_layer.objects.active=obj
        with bpy.context.temp_override(scene=scene,view_layer=scene.view_layers[0],selected_objects=[obj],selected_editable_objects=[obj],active_object=obj,object=obj):
            bpy.ops.object.bake(type='EMIT',margin=2,use_clear=False)
    def values():
        result=array.array('f',[0])*(1024*512*4);image.pixels.foreach_get(result)
        return bytes(max(0,min(255,round(result[i]*255))) for i in range(0,len(result),4))
    print('NOMAD_SELF_CONTACT_BEGIN',name,flush=True)
    bake(objects[0]);control=None
    if not reports:
        closed=values()
        for obj in objects[1:]:obj.location=(40,40,40)
        bpy.context.view_layer.update();bake(objects[0]);far=values()
        delta=[abs(a-b) for a,b in zip(closed,far)]
        print('NOMAD_SELF_CONTACT_COMPARE',name,dict(changed=sum(v>0 for v in delta),max_delta=max(delta),above_two=sum(v>2 for v in delta)),flush=True)
        assert max(delta)<=1,'Other rigid leaves influence the fixed self-contact bake beyond 8-bit bake precision'
        ao.only_local=False
        for obj in objects[1:]:obj.location=(0,0,0)
        bpy.context.view_layer.update();bake(objects[0]);coupled_closed=values()
        for obj in objects[1:]:obj.location=(40,40,40)
        bpy.context.view_layer.update();bake(objects[0]);coupled_far=values()
        different=sum(abs(a-b)>2 for a,b in zip(coupled_closed,coupled_far))
        assert different>30,'Negative control did not expose cross-part baked shadows'
        control=dict(self_closed_vs_detached_changed_pixels=sum(v>0 for v in delta),self_max_delta=max(delta),
                     coupled_negative_changed_pixels=different,comparison_tolerance_8bit=1)
        ao.only_local=True
        for obj in objects[1:]:obj.location=(0,0,0)
        bpy.context.view_layer.update();bake(objects[0])
    for obj in objects[1:]:bake(obj)
    visibility=values();assert min(visibility)<180 and max(visibility)==255
    alpha=[visibility[y*1024:(y+1)*1024] for y in range(512)];alpha+=list(reversed(alpha))
    original=SOURCE/'textures'/(name+'_Mask.png');w,h,rows=rgba8_png(original.read_bytes());assert (w,h)==(1024,1024)
    packed=[]
    for row,a in zip(rows,alpha):
        row=bytearray(row);row[3::4]=a;packed.append(bytes(row))
    assert rgb_signature(packed)==rgb_signature(rows)
    png(OUT/'textures'/original.name,packed)
    for suffix in ('','_Lights'):shutil.copy2(SOURCE/'textures'/(name+suffix+'.png'),OUT/'textures'/(name+suffix+'.png'))
    shutil.copy2(model,OUT/'models'/model.name);shutil.copy2(SOURCE/record['ownership_file'],OUT/record['ownership_file'])
    record['texture_sha256']['mask']=sha(OUT/'textures'/original.name)
    record['articulated_contact']=dict(revision='self-parts-v1',only_local=True,groups=counts,mask_sha256=record['texture_sha256']['mask'],
        source_mask_sha256=sha(original),added_texture_memory_bytes=0,distance_m=.18,samples=32,margin_px=2)
    reports.append(dict(name=name,model_sha256=sha(model),mask_sha256=record['texture_sha256']['mask'],groups=counts,independence_control=control))
    for obj in objects:bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.scenes.remove(scene)
    print('NOMAD_SELF_CONTACT_PASS',name,control,flush=True)
m['articulated_contact_revision']='self-parts-v1';m['surface_scope']='per-original-rigid-group self contact; no cross-part baked occlusion'
(OUT/'manifest.json').write_text(json.dumps(m,indent=2)+'\n');(OUT/'articulation-checks.json').write_text(json.dumps(reports,indent=2)+'\n')
shutil.copy2(SOURCE/'fit-checks.json',OUT/'parent-fit-checks.json')
