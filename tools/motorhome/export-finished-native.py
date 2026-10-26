"""Export closed finished review geometry to a fresh native staging directory.

Blender --background FINISHED.blend --python-exit-code 1 --python
tools/motorhome/export-finished-native.py -- NEW_DIRECTORY --accepted-finished-review
Does not alter the review, existing exports, game profile or enabled-mod lists.
"""
import hashlib
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from model_geometry import model_matrix,model_points
from camper_materials import LIGHT_ZONES,light_role_for_object,lit_lens_texel
from finished_native import SIZE,TILE_W,TILE_H,COLUMNS,MAX_MATERIALS,GLASS_MASK,MIRROR_MASK,surface_role,texel,face_uvs,wheel_role
sys.path.insert(0,str(HERE.parent/'cortado'))
from fbx_normals import normalize_native_normals

assert '--accepted-finished-review' in sys.argv, 'Explicitly accept finished models for export'
OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert not OUT.exists(), 'Use a fresh export directory'
review=Path(bpy.data.filepath);digest=hashlib.sha256(review.read_bytes()).hexdigest()
certs={name:json.loads((review.parent/name).read_text()) for name in ('model-wheel-clearance.json','finished-model-checks.json')}
assert certs['model-wheel-clearance.json']['blend_sha256']==digest
assert certs['finished-model-checks.json']['blend_sha256']==digest
assert len(certs['finished-model-checks.json']['variants'])==4
MODELS=OUT/'models';TEXTURES=OUT/'textures'
MODELS.mkdir(parents=True);TEXTURES.mkdir()
export_scene=bpy.data.scenes.new('Finished native export staging')


def srgb(value):return value*12.92 if value<=.0031308 else 1.055*value**(1/2.4)-.055
def save_image(name,pixels,data=False):
    image=bpy.data.images.new(name,width=SIZE,height=SIZE,alpha=True,is_data=data)
    image.pixels.foreach_set(pixels);image.filepath_raw=str(TEXTURES/(name+'.png'))
    image.file_format='PNG';image.save()
    return hashlib.sha256((TEXTURES/(name+'.png')).read_bytes()).hexdigest()


records=[]
for scene_name,suffix in [('01 Ivory Base','IvoryBase'),('02 Forest Base','ForestBase'),
                          ('03 Ivory Armored','IvoryArmored'),('04 Forest Armored','ForestArmored')]:
    scene=bpy.data.scenes[scene_name];bpy.context.window.scene=scene;scene.frame_set(1)
    assert scene.get('cab_finish_review')
    large=bool(scene.get('large_review'));factor=1.18 if large else 1
    name='NW_Finished'+('Motorhome' if large else 'Compact')+suffix
    objects=[o for o in bpy.data.collections[scene_name].objects if o.type=='MESH'
             and (o.get('wheel_axle_y') is None or wheel_role(o['wheel_axle_y'],large)=='cosmetic')]
    centers={o.name:tuple(sum(p[i] for p in model_points(o))/len(o.data.vertices) for i in range(3)) for o in objects}
    roles={o.name:light_role_for_object(o.name,centers[o.name]) for o in objects}
    specs={}
    for obj in objects:
        for mat in obj.data.materials:
            surface=surface_role(mat.name,obj.name)
            alias=mat.name+(' ['+roles[obj.name]+']' if roles[obj.name] else (' ['+surface+']' if surface else ''))
            specs[alias]=(mat,roles[obj.name],surface)
    aliases=sorted(specs);assert len(aliases)<=MAX_MATERIALS,(name,len(aliases))
    slots={alias:i for i,alias in enumerate(aliases)}
    color=[0.]*(SIZE*SIZE*4);mask=[0.]*(SIZE*SIZE*4);lights=[0.]*(SIZE*SIZE*4)
    tiles=[]
    for alias in aliases:
        mat,lamp,surface=specs[alias];tile=slots[alias]
        bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        rgb=[srgb(v) for v in bs.inputs['Base Color'].default_value[:3]]
        aged=any(n.type=='TEX_NOISE' for n in mat.node_tree.nodes)
        x0,y0=tile%COLUMNS*TILE_W,tile//COLUMNS*TILE_H
        data_rgb=LIGHT_ZONES[lamp][1] if lamp else (GLASS_MASK if surface=='glass' else (MIRROR_MASK if surface=='mirror' else (0,0,0)))
        for yy in range(TILE_H):
            for xx in range(TILE_W):
                u,v=(xx+.5)/TILE_W,(yy+.5)/TILE_H
                rgba=texel(mat.name,rgb,aged,u,v,surface)
                indices=(((y0+yy)*SIZE+x0+xx)*4,((SIZE-1-y0-yy)*SIZE+x0+xx)*4)
                lit=lit_lens_texel(mat.name,lamp,u,v) if lamp else [0,0,0,0]
                for i in indices:
                    color[i:i+4]=rgba;mask[i:i+4]=list(data_rgb)+[1];lights[i:i+4]=lit
        tiles.append({'alias':alias,'tile':tile,'lamp':lamp,'surface':surface,'mask_rgb':data_rgb})
    hashes={key:save_image(name+suffix,data,is_data) for key,suffix,data,is_data in
            [('texture','',color,False),('mask','_Mask',mask,True),('lights','_Lights',lights,False)]}
    # Opaque triangles precede glazing so the cab is drawn before its windows.
    objects.sort(key=lambda o:(any(surface_role(m.name,o.name)=='glass' for m in o.data.materials),o.name))
    vertices,faces,uvs,glass_flags,corner_normals=[],[],[],[],[]
    owners=[]
    skipped={};evaluated_count=0;lamp_roles=set();glass_faces=0;opaque_faces=0
    lod=[]
    if scene.get('motorhome_refinement'):
        assert '--refinement-native-lod' in sys.argv, 'Explicitly select the measured native refinement profile'
        # Keep the detailed master intact. At gameplay scale use two segments
        # on tiny manufactured returns and three on existing cab contours.
        for source in objects:
            if not source.get('refinement_profile'):continue
            for modifier in source.modifiers:
                if modifier.type!='BEVEL':continue
                before=modifier.segments
                modifier.segments=2 if modifier.name=='Refinement manufactured return' else 3
                lod.append(dict(owner=source.name,modifier=modifier.name,before=before,segments=modifier.segments))
        assert len(lod)==32
        bpy.context.view_layer.update()
    depsgraph=bpy.context.evaluated_depsgraph_get()
    for source in objects:
        matrix=model_matrix(source);normal_matrix=matrix.to_3x3().inverted().transposed()
        evaluated=source.evaluated_get(depsgraph);data=evaluated.to_mesh();start=len(vertices)
        first_face=len(faces);first_corner=len(corner_normals)
        points=[matrix@v.co for v in data.vertices]
        vertices.extend(tuple((p-Vector((0,0,.4)))*10) for p in points)
        for poly in data.polygons:
            evaluated_count+=1
            if poly.area<=1e-12:
                skipped[source.name]=skipped.get(source.name,0)+1;continue
            mat=source.data.materials[min(poly.material_index,len(source.data.materials)-1)]
            surface=surface_role(mat.name,source.name);lamp=roles[source.name]
            alias=mat.name+(' ['+lamp+']' if lamp else (' ['+surface+']' if surface else ''))
            if lamp:lamp_roles.add(lamp)
            coords=[points[i] for i in poly.vertices]
            faces.append(tuple(start+i for i in poly.vertices))
            uvs.append(face_uvs(coords,(normal_matrix@poly.normal).normalized(),slots[alias]))
            corner_normals.extend(tuple((normal_matrix@data.corner_normals[i].vector).normalized())
                                  for i in poly.loop_indices)
            glass_flags.append(surface=='glass')
            if surface=='glass':glass_faces+=1
            else:opaque_faces+=1
        owner=source
        while owner is not None and not owner.get('door_group'):owner=owner.parent
        owners.append(dict(name=source.name,door_group=owner.get('door_group') if owner else 'fixed',
            vertices=[start,len(vertices)],faces=[first_face,len(faces)],
            corners=[first_corner,len(corner_normals)],
            triangles=sum(len(f)-2 for f in faces[first_face:])))
        evaluated.to_mesh_clear()
    removed=sum(skipped.values())
    assert removed<=256 and removed/max(evaluated_count,1)<=.03,(name,'Unexpected degeneracy',skipped)
    assert lamp_roles==set(LIGHT_ZONES),(name,'Missing light role',lamp_roles)
    assert glass_faces>0 and opaque_faces>0
    assert glass_flags==sorted(glass_flags),'Opaque/glass draw order changed'
    assert 0<len(vertices)<60000 and 0<len(faces)<50000,(name,len(vertices),len(faces))
    data=bpy.data.meshes.new(name);data.from_pydata(vertices,[],faces);data.update()
    assert len(corner_normals)==len(data.loops)
    # Preserve evaluated bevel/weighted corner normals instead of rebuilding a
    # flat merged body. Native re-encoding below retains these exact vectors.
    for poly in data.polygons:poly.use_smooth=True
    data.normals_split_custom_set(corner_normals)
    uv=data.uv_layers.new(name='UVMap');minimum=float('inf')
    for poly,coords in zip(data.polygons,uvs):
        assert len(set(coords))>=2,(name,'Collapsed face UV')
        for li,coord in zip(poly.loop_indices,coords):uv.data[li].uv=coord
        for u,v in coords:
            local_x=u*SIZE%TILE_W;local_y=v*SIZE%TILE_H
            minimum=min(minimum,local_x,TILE_W-local_x,local_y,TILE_H-local_y)
    assert minimum>=2.5-1e-4
    obj=bpy.data.objects.new(name,data);export_scene.collection.objects.link(obj)
    with bpy.context.temp_override(scene=export_scene,view_layer=export_scene.view_layers[0],
        selected_objects=[obj],selected_editable_objects=[obj],active_object=obj,object=obj):
        bpy.ops.export_scene.fbx(filepath=str(MODELS/(name+'.fbx')),use_selection=True,object_types={'MESH'},
            global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',bake_space_transform=True,
            axis_forward='-Z',axis_up='Y',add_leaf_bones=False)
    # Blender's compressed custom-normal storage quantizes curved corners.
    # Restore the evaluated source vectors in the FBX's baked Y-up axes.
    exact_native_normals=[value for x,y,z in corner_normals for value in (x,z,-y)]
    normalize_native_normals(MODELS/(name+'.fbx'),exact_native_normals)
    ownership_path=OUT/(name+'-owners.json')
    ownership_path.write_text(json.dumps(dict(source_sha256=digest,name=name,
        vertices=len(vertices),faces=len(faces),corners=len(corner_normals),owners=owners),indent=2)+'\n')
    records.append(dict(name=name,large=large,factor=factor,vertices=len(vertices),faces=len(faces),
        materials=tiles,glass_faces=glass_faces,opaque_faces=opaque_faces,minimum_uv_inset_px=minimum,
        evaluated_faces=evaluated_count,skipped_zero_area_faces=removed,skipped_by_object=skipped,
        min_m=[min(p[i] for p in vertices)/10 for i in range(3)],max_m=[max(p[i] for p in vertices)/10 for i in range(3)],
        cosmetic_rear_wheels=2 if large else 0,physics_wheels=4,texture_sha256=hashes,
        triangles=sum(len(f)-2 for f in faces),native_lod=lod,ownership_file=ownership_path.name,
        ownership_sha256=hashlib.sha256(ownership_path.read_bytes()).hexdigest(),
        fbx_sha256=hashlib.sha256((MODELS/(name+'.fbx')).read_bytes()).hexdigest()))
    print('FINISHED_NATIVE_EXPORTED',name,len(vertices),len(faces),len(aliases),removed,flush=True)
(OUT/'manifest.json').write_text(json.dumps(dict(source_blend=str(review),source_sha256=digest,
    atlas_size=SIZE,tile_size=[TILE_W,TILE_H],native_doors='closed visual only',assets=records),indent=2)+'\n')
print('Finished staged native export; no game files changed')
