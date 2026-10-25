"""Export approved compact review geometry to native FBX and original PNG atlases.

Blender --background REVIEW.blend --python export-native.py -- PROJECT_ROOT
No modification of the review file; no Workshop geometry or textures are used.
"""
import hashlib
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

# Blender does not consistently add the --python script directory to sys.path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from camper_materials import (LIGHT_ZONES, atlas_texel, face_tile_uvs,
                              light_role_for_object, lit_lens_texel)

ROOT = Path(sys.argv[sys.argv.index('--')+1]).resolve()
wheel_clearance = None
if any(s.get('wheel_review') for s in bpy.data.scenes):
    assert '--accepted-wheel-review' in sys.argv, 'Explicitly accept the wheel review before export'
    review_path = Path(bpy.data.filepath)
    wheel_clearance = json.loads((review_path.parent/'wheel-clearance.json').read_text())
    assert wheel_clearance['blend_sha256'] == hashlib.sha256(review_path.read_bytes()).hexdigest(), (
        'Run the actual-mesh clearance regression on this exact review before export')
MODELS = ROOT/'common/media/models_X/vehicles'
TEXTURES = ROOT/'common/media/textures/Vehicles'
MODELS.mkdir(parents=True, exist_ok=True)
TEXTURES.mkdir(parents=True, exist_ok=True)
MANIFEST = ROOT/'tools/motorhome/native-assets.json'
records = []
wheel_prefixes = ('Tire','Rim','Hub cap','Tread block')
# Thin bevels in the approved model can collapse to duplicate/collinear corner
# faces. All inspected removals have area exactly zero. The 1e-12 m² tolerance
# is one square micrometre; retain every larger face, including tiny bevels.
# Approved bodies contain 78/80 such faces. Bound any future cleanup to 96 and
# 4% of evaluated faces so changed authoring defects fail instead of disappearing.
ZERO_AREA_THRESHOLD_M2 = 1e-12
MAX_ZERO_AREA_FACES = 96
MAX_ZERO_AREA_FRACTION = .04


def is_wheel(obj):
    return obj.name.startswith(wheel_prefixes)


def srgb(value):
    return value*12.92 if value <= .0031308 else 1.055*value**(1/2.4)-.055


def save_atlas(name, pixels, is_data=False):
    image=bpy.data.images.new(name,width=512,height=512,alpha=True,is_data=is_data)
    image.pixels.foreach_set(pixels)
    image.filepath_raw=str(TEXTURES/(name+'.png'))
    image.file_format='PNG'
    image.save()


def export(name, objects, center, scene):
    # Only lamp lens objects get role aliases. The paint and all other authored
    # materials keep their original colors and procedural texture seeds.
    object_centers={o.name:tuple(sum(v.co[a] for v in o.data.vertices)/len(o.data.vertices)
                               for a in range(3)) for o in objects}
    object_roles={o.name:light_role_for_object(o.name,object_centers[o.name])
                  for o in objects}
    material_specs={}
    for source in objects:
        role=object_roles[source.name]
        for material in source.data.materials:
            if material:
                alias=material.name+' ['+role+']' if role else material.name
                material_specs[alias]=(material.name,role)
    mats = sorted(material_specs)
    assert len(mats) <= 32
    slots = {m:i for i,m in enumerate(mats)}
    width = 512
    pixels = [0.0]*(width*width*4)
    mask_pixels = [0.0]*(width*width*4)
    lights_pixels = [0.0]*(width*width*4)
    for mi, alias in enumerate(mats):
        material_name,role=material_specs[alias]
        mat = bpy.data.materials[material_name]
        shader = next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        color = [srgb(v) for v in shader.inputs['Base Color'].default_value[:3]]
        aged = any(n.type=='TEX_NOISE' for n in mat.node_tree.nodes)
        x0, y0 = mi%8*64, mi//8*64
        for y in range(y0,y0+64):
            for x in range(x0,x0+64):
                i=(y*width+x)*4
                # Local coordinates make every tile independently reproducible.
                u,v=(x-x0+.5)/64,(y-y0+.5)/64
                value=atlas_texel(material_name,color,aged,u,v)
                pixels[i:i+4]=value
                # Symmetric rows tolerate the native loader's UV/image V convention.
                mirror=((width-1-y)*width+x)*4
                pixels[mirror:mirror+4]=value
                if role:
                    mask=list(LIGHT_ZONES[role][1])+[1.0]
                    lit=lit_lens_texel(material_name,role,u,v)
                    for index in (i,mirror):
                        mask_pixels[index:index+4]=mask
                        lights_pixels[index:index+4]=lit
    save_atlas(name,pixels)
    lighting=None
    if any(object_roles.values()):
        save_atlas(name+'_Mask',mask_pixels,is_data=True)
        save_atlas(name+'_Lights',lights_pixels)
        roles=[]
        for source in objects:
            role=object_roles[source.name]
            if not role:
                continue
            for mat in source.data.materials:
                alias=mat.name+' ['+role+']'
                zone,rgb=LIGHT_ZONES[role]
                roles.append({'object':source.name,'center_m':object_centers[source.name],
                    'role':role,'base_material':mat.name,'tile':slots[alias],
                    'zone':zone,'mask_rgb':rgb})
        assert {entry['role'] for entry in roles}==set(LIGHT_ZONES), 'Missing native lamp role'
        lighting={'mask_texture':name+'_Mask.png','lights_texture':name+'_Lights.png',
            'mask_sha256':hashlib.sha256((TEXTURES/(name+'_Mask.png')).read_bytes()).hexdigest(),
            'lights_sha256':hashlib.sha256((TEXTURES/(name+'_Lights.png')).read_bytes()).hexdigest(),
            'handedness':'+Blender X = native Right; pending native one-bulb check',
            'roles':roles}
    # Flatten evaluated geometry; source objects remain untouched.
    depsgraph=bpy.context.evaluated_depsgraph_get()
    vertices,faces,uvs,face_tiles,face_sources=[],[],[],[],[]
    evaluated_faces=0
    skipped_zero_area={}
    for obj in objects:
        evaluated=obj.evaluated_get(depsgraph)
        data=evaluated.to_mesh()
        start=len(vertices)
        vertices.extend(tuple((v.co-center)*10) for v in data.vertices)
        for poly in data.polygons:
            evaluated_faces+=1
            if poly.area <= ZERO_AREA_THRESHOLD_M2:
                skipped_zero_area[obj.name]=skipped_zero_area.get(obj.name,0)+1
                continue
            faces.append(tuple(start+i for i in poly.vertices))
            face_sources.append((obj.name,poly.index,poly.area))
            mat=obj.data.materials[min(poly.material_index,len(obj.data.materials)-1)]
            role=object_roles[obj.name]
            alias=mat.name+' ['+role+']' if role else mat.name
            tile=slots[alias]
            face_tiles.append(tile)
            coords=[data.vertices[i].co for i in poly.vertices]
            uvs.append(face_tile_uvs(coords,poly.normal,tile,
                'glass' in mat.name.lower() or 'glazing' in mat.name.lower()))
        evaluated.to_mesh_clear()
    skipped_count=sum(skipped_zero_area.values())
    assert skipped_count <= MAX_ZERO_AREA_FACES, ('Unexpected zero-area face count',
        name,skipped_count,skipped_zero_area)
    assert skipped_count/max(evaluated_faces,1) <= MAX_ZERO_AREA_FRACTION, (
        'Unexpected zero-area face fraction',name,skipped_count,evaluated_faces)
    geometry_metrics={'evaluated_faces':evaluated_faces,
        'skipped_zero_area_faces':skipped_count,
        'zero_area_threshold_m2':ZERO_AREA_THRESHOLD_M2,
        'skipped_by_object':skipped_zero_area}
    print(name,'faces',len(faces),'skipped zero-area',skipped_count)
    data=bpy.data.meshes.new(name)
    data.from_pydata(vertices,[],faces);data.update()
    uv=data.uv_layers.new(name='UVMap')
    uv_metrics={'mapped_faces':0,'constant_faces':0,'min_inset_px':float('inf'),
                'by_material':{}}
    for poly,coords,tile,source in zip(data.polygons,uvs,face_tiles,face_sources):
        assert len(poly.loop_indices)==len(coords)
        for li,coord in zip(poly.loop_indices,coords):
            uv.data[li].uv=coord
        # Measure Blender's assigned float UVs, not just the helper's proposed
        # coordinates, before this exact mesh is handed to the FBX exporter.
        actual=[tuple(uv.data[li].uv) for li in poly.loop_indices]
        constant=len(set(actual)) < 2
        x0,y0=tile%8*64,tile//8*64
        inset=min(min(u*512-x0,x0+64-u*512,
                      v*512-y0,y0+64-v*512) for u,v in actual)
        material=uv_metrics['by_material'].setdefault(mats[tile],
            {'mapped_faces':0,'constant_faces':0,'min_inset_px':float('inf')})
        for metrics in (uv_metrics,material):
            metrics['mapped_faces']+=1
            metrics['constant_faces']+=int(constant)
            metrics['min_inset_px']=min(metrics['min_inset_px'],inset)
        assert not constant, ('Nonzero-area face has constant UVs',name,
            'source object/face/area_m2',source,'tile',tile,'UVs',actual)
        assert inset >= 2.5-1e-4, ('Face UVs escape the 2.5px material-tile inset',
            name,'source object/face/area_m2',source,'inset_px',inset)
    assert uv_metrics['mapped_faces']==len(faces) > 0
    obj=bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    with bpy.context.temp_override(scene=scene,view_layer=scene.view_layers[0],
        selected_objects=[obj],selected_editable_objects=[obj],active_object=obj,object=obj):
        bpy.ops.export_scene.fbx(filepath=str(MODELS/(name+'.fbx')),use_selection=True,
            object_types={'MESH'},global_scale=.01,apply_unit_scale=False,
            apply_scale_options='FBX_SCALE_NONE',bake_space_transform=True,
            axis_forward='-Z',axis_up='Y',add_leaf_bones=False)
    doors=[]
    windshield_normals=[]
    for source in objects:
        if source.name.startswith('Single continuous wraparound windshield'):
            for poly in source.data.polygons:
                outward=Vector((poly.center.x,poly.center.y,0)).normalized()
                alignment=poly.normal.dot(outward)
                assert alignment > .25, 'Windshield faces inward and will be culled in game'
                windshield_normals.append(alignment)
        if source.name.startswith('Cab door seam') and 'trim' not in source.name:
            lo=min(v.co.y for v in source.data.vertices)
            hi=max(v.co.y for v in source.data.vertices)
            assert all(hi < axle-.47 or lo > axle+.47 for axle in (-1.70,1.66)), 'Door intersects wheel arch'
            doors.append({'min_y':lo,'max_y':hi})
    record={'name':name,'vertices':len(vertices),'faces':len(faces),'doors':doors,
        'uv_metrics':uv_metrics,
        'geometry_metrics':geometry_metrics,
        'windshield_outward_normals':windshield_normals,
        'min_m':[min(v[i] for v in vertices)/10 for i in range(3)],
        'max_m':[max(v[i] for v in vertices)/10 for i in range(3)],
        'fbx_sha256':hashlib.sha256((MODELS/(name+'.fbx')).read_bytes()).hexdigest(),
        'texture_sha256':hashlib.sha256((TEXTURES/(name+'.png')).read_bytes()).hexdigest(),
        'materials':mats}
    if lighting:
        record['lighting']=lighting
    records.append(record)


export_scene=bpy.data.scenes.new('Native Export Only')
# The first exterior prototype has no authored rust/damage atlas yet.
neutral=bpy.data.images.new('NW_CamperNeutral',width=4,height=4,alpha=True)
neutral.pixels.foreach_set([0.0]*64)
neutral.filepath_raw=str(TEXTURES/'NW_CamperNeutral.png')
neutral.file_format='PNG'
neutral.save()
for scene_name, name in [('01 Ivory Base','NW_CamperIvoryBase'),
                         ('02 Forest Base','NW_CamperForestBase'),
                         ('03 Ivory Armored','NW_CamperIvoryArmored'),
                         ('04 Forest Armored','NW_CamperForestArmored')]:
    scene=bpy.data.scenes[scene_name]
    bpy.context.window.scene=scene
    col=bpy.data.collections[scene_name]
    objs=[o for o in col.objects if o.type=='MESH']
    export(name,[o for o in objs if not is_wheel(o)],Vector((0,0,.4)),export_scene)
    if scene_name=='01 Ivory Base':
        for side,suffix in [(1,'Left'),(-1,'Right')]:
            group=[]
            for o in objs:
                if not is_wheel(o):continue
                bounds=[v.co for v in o.data.vertices]
                x=sum(v.x for v in bounds)/len(bounds)
                y=sum(v.y for v in bounds)/len(bounds)
                if x*side>0 and y>1:
                    group.append(o)
            axle_x = scene.get('wheel_center_x_m', 1.06)
            export('NW_CamperWheel'+suffix,group,Vector((side*axle_x,1.66,.4)),export_scene)
manifest = {'source':'Original procedural Blender model',
    'coordinate_convention':'Z-up metres; wheel centre height removed; mesh x10, script scale .1',
    'assets':records}
if wheel_clearance:
    manifest['wheel_clearance'] = wheel_clearance
MANIFEST.write_text(json.dumps(manifest,indent=2)+'\n')
print('Exported',len(records),'original meshes and atlases. No review scene saved.')
