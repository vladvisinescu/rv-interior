"""Background Blender export of the approved Nightcap, without changing its master.

Usage: Blender --background MASTER.blend --python-exit-code 1 --python
tools/cortado/export-nightcap.py -- FRESH_DIRECTORY
Exports only original vehicle geometry. No game/profile writes.
"""
from pathlib import Path
import hashlib
import json
import math
import shutil
import sys

import bpy
import bmesh
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/motorhome'))
from camper_materials import atlas_texel, LIGHT_ZONES, lit_lens_texel
from finished_native import GLASS_MASK, MIRROR_MASK
sys.path.insert(0,str(ROOT/'tools/cortado'))
from finish_materials import MATERIAL_ZONES, finish_profile
from fbx_normals import normalize_native_normals
from surface_bake import bake_contact_surface
sys.path.insert(0,str(ROOT/'tools/cortado/doors'))
from driver_export import export_driver
from cab_contents import CAB_CONTENT_OWNERS

args=sys.argv[sys.argv.index('--')+1:]
OUT=Path(args[0]).resolve()
VARIANT=args[1] if len(args)>1 else None
assert VARIANT in (None,'Sunbrew','CriticalBrew')
assert not OUT.exists(), 'Use a fresh staging directory'
SOURCE=Path(bpy.data.filepath)
source_hash=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
if VARIANT:
    reviewed=json.loads((SOURCE.parent/'model-review.json').read_text())
    assert SOURCE.name=='Cortado_'+VARIANT+'_HD.blend' and source_hash==reviewed['model_sha256']
    root=bpy.data.objects[reviewed['root']]
else:
    assert SOURCE.name=='Cortado_Nightcap_HD.blend'
    assert source_hash=='f5e08c50a2ac8ae2290b8bd2fe81714a5eb38ddc870fc79901d221863a5e7672', 'Review a changed master before exporting'
    root=bpy.data.objects['65 Cortado Nightcap']
objects=[o for o in root.children_recursive if o.type in ('MESH','CURVE','FONT')]
assert len(objects)==(reviewed['renderable_objects'] if VARIANT else 1086)
PREFIX='Cortado_'+(VARIANT or 'Nightcap')
OUT.mkdir(parents=True);(OUT/'models').mkdir();(OUT/'textures').mkdir()

def road_wheel(o):
    return next((p for p in ('Front driver','Front passenger','Rear driver','Rear passenger') if o.name.startswith(p+' ')),None)

def role(o,mat):
    name=o.name;material=mat.name
    center=o.matrix_world.translation
    # Authored primitive locations are unreliable for world-space mesh objects;
    # the lamp primitives retain their locations and the names isolate lenses.
    side='Left' if center.x>0 else 'Right'
    if name.startswith(('Headlight glass lens','Lens optical flute')):return 'head'+side,None
    if name.startswith('Rear lamp lens') and 'Red tail lens' in material:return 'brake'+side,None
    if name.startswith('Upper side clearance lamp'):
        return ('head' if center.y<0 else 'tail')+side,None
    if 'Clear neutral glazing' in material:
        return None,('privacy_glass' if ('living window glass' in name or 'Rear door divided glass' in name) else 'glass')
    if 'Opaque smoked privacy glass' in material:return None,'privacy_glass'
    if 'mirror surface' in name:return None,'mirror'
    return None,None

def mat_for(o,index):
    return o.data.materials[index] or next(m for m in o.data.materials if m)

def alias_for(o,mat):
    lamp,surface=role(o,mat)
    return mat.name+(' ['+lamp+']' if lamp else (' ['+surface+']' if surface else ''))

specs={}
for o in objects:
    for mat in o.data.materials:
        if mat:specs[alias_for(o,mat)]=(mat,*role(o,mat))
aliases=sorted(specs);assert len(aliases)<=64
if VARIANT:
    # Shared road-wheel FBXs retain Nightcap's UVs. Reserve every baseline
    # material slot before appending the edition's paint/decal materials.
    baseline=json.loads((ROOT/'tools/cortado/native-assets.json').read_text())
    slots={t['alias']:t['tile'] for t in baseline['materials']}
    for alias in aliases:
        if alias not in slots:slots[alias]=max(slots.values())+1
    assert max(slots.values())<64
else:slots={a:i for i,a in enumerate(aliases)}
SIZE=1024;TW=128;TH=64
pixels={k:[0.]*(SIZE*SIZE*4) for k in ('color','mask','lights')}
tiles=[]
def srgb(v):return v*12.92 if v<=.0031308 else 1.055*v**(1/2.4)-.055

def coherent_uvs(coords,axes,tile):
    # A single projection origin per material/axis preserves shared vertices.
    # Bounds include the winch, roof dish and rear spare, with a padded tile.
    return [((tile%8*TW+TW/2+p[axes[0]]*14)/SIZE,
             (tile//8*TH+TH/2+(p[axes[1]]-(1.2 if axes[1]==2 else 0))*8)/SIZE) for p in coords]
for alias in aliases:
    mat,lamp,surface=specs[alias];tile=slots[alias]
    bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    rgb=[srgb(v) for v in bs.inputs['Base Color'].default_value[:3]]
    # Every exterior window uses opaque smoked tint. Optical masks stay
    # distinct from mirror and lamp zones; native vehicle fading stays in GLSL.
    if surface in ('glass','privacy_glass'):rgb=[.055,.075,.085]
    # Readable fittings at game zoom without white pinprick highlights.
    if 'Bright worn metal' in mat.name:rgb=[v*.76 for v in rgb]
    if 'Aged ivory stripe' in mat.name:rgb=[v*.92 for v in rgb]
    zone=LIGHT_ZONES[lamp][1] if lamp else (GLASS_MASK if surface in ('glass','privacy_glass') else MIRROR_MASK if surface=='mirror' else (0,0,0))
    kind,roughness=finish_profile(mat.name,surface)
    if not lamp and surface not in ('glass','privacy_glass','mirror'):
        zone=MATERIAL_ZONES.get(kind,(0,0,0))
    for y in range(TH):
        for x in range(TW):
            u,v=(x+.5)/TW,(y+.5)/TH
            color=atlas_texel(mat.name,rgb,True,u,v)
            if surface in ('glass','privacy_glass'):color[3]=1.0
            lit=lit_lens_texel(mat.name,lamp,u,v) if lamp else [0,0,0,0]
            for yy in (tile//8*TH+y,SIZE-1-tile//8*TH-y):
                i=(yy*SIZE+tile%8*TW+x)*4
                pixels['color'][i:i+4]=color
                pixels['mask'][i:i+4]=[*zone,roughness]
                pixels['lights'][i:i+4]=lit
    tiles.append(dict(alias=alias,tile=tile,lamp=lamp,surface=surface,mask_rgb=zone,
        material_kind=kind,roughness=roughness))
for kind,suffix in (('color',''),('mask','_Mask'),('lights','_Lights')):
    image=bpy.data.images.new('Cortado atlas '+kind,width=SIZE,height=SIZE,alpha=True,is_data=kind=='mask')
    image.pixels.foreach_set(pixels[kind]);image.filepath_raw=str(OUT/'textures'/(PREFIX+suffix+'.png'))
    image.file_format='PNG';image.save()

# Reduce temporary evaluated copies. Keep the master untouched. Fine optics and
# sub-millimetre cable filaments are below a native vehicle pixel at normal zoom.
omitted=[]
for o in objects:
    for mod in o.modifiers:
        if mod.type=='BEVEL':
            # Keep the approved roof's rounded shoulder/lip silhouette. The
            # general one-segment reduction turns these into visible chamfers.
            mod.segments={'Crowned roof and rounded shoulders':3,
                'Projecting front brow':4}.get(o.name,1)
            if 'tire tread' in o.name or max(o.dimensions)<.05:mod.show_viewport=False;mod.show_render=False
    if o.type=='CURVE':o.data.bevel_resolution=0;o.data.resolution_u=2
    if o.type=='FONT':o.data.resolution_u=3;o.data.bevel_resolution=0
    if o.name.startswith(('Lens optical flute','Wound steel recovery cable')) or 'silver bus' in o.name:
        omitted.append(o.name)
deps=bpy.context.evaluated_depsgraph_get()
stage=bpy.data.scenes.new('Cortado game export')
assets=[]

def export(name,selected,origin):
    vertices=[];faces=[];uvs=[];smooth=[];receivers=[];face_owners=[];discarded=0;stats=[]
    for o in sorted(selected,key=lambda o:(any(m and role(o,m)[1]=='glass' for m in o.data.materials),o.name)):
        if o.name in omitted:continue
        e=o.evaluated_get(deps);mesh=e.to_mesh()
        bm=bmesh.new();bm.from_mesh(mesh)
        before=len(bm.faces)
        if o.name=='Floor and cab sill':
            # Keep the front cabin; omit the modeled living-area floor behind
            # the opaque rear glazing. The walkable interior is a separate map.
            result=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                plane_co=(0,-1.25,0),plane_no=(0,1,0),clear_outer=True,clear_inner=False)
            boundary=[e for e in result['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_boundary]
            if boundary:bmesh.ops.holes_fill(bm,edges=boundary,sides=0)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001)
        # The shallow roof crown changes by less than eight degrees between
        # rings. The general reduction erased its highest ring (15 mm) and
        # enlarged the flat top. Preserve that authored curve in every edition.
        crowned_roof=o.name=='Crowned roof and rounded shoulders'
        crown_height=max(v.co.z for v in bm.verts) if crowned_roof else None
        bmesh.ops.dissolve_limit(bm,angle_limit=math.radians(.5 if crowned_roof else 8),use_dissolve_boundaries=False,
            verts=list(bm.verts),edges=list(bm.edges),delimit={'MATERIAL'})
        if crowned_roof:
            assert abs(max(v.co.z for v in bm.verts)-crown_height)<.0001, 'Roof crown lost during reduction'
        bm.to_mesh(mesh);bm.free();mesh.update()
        start=len(vertices)
        # Source front is -Y. Rotate 180 degrees into the tested +Y native FBX
        # convention; script wheel X is negated by B42's model placement.
        points=[]
        for v in mesh.vertices:
            p=o.matrix_world@v.co
            points.append(Vector((-p.x-origin[0],-p.y-origin[1],p.z-origin[2])))
        vertices.extend(tuple(p*10) for p in points)
        spans=[max(p[i] for p in points)-min(p[i] for p in points) for i in range(3)]
        receive=o.type=='MESH' and max(spans)>.35 and sorted(spans)[-1]*sorted(spans)[-2]>.008
        dominant=min(range(3),key=lambda i:spans[i])
        axes=(1,2) if dominant==0 else ((0,2) if dominant==1 else (0,1))
        for poly in mesh.polygons:
            if poly.area<1e-12:discarded+=1;continue
            mat=mat_for(o,min(poly.material_index,len(o.data.materials)-1))
            coords=[points[i] for i in poly.vertices]
            faces.append(tuple(start+i for i in poly.vertices))
            uvs.append(coherent_uvs(coords,axes,slots[alias_for(o,mat)]))
            smooth.append(poly.use_smooth)
            receivers.append(receive)
            face_owners.append(o.name)
        stats.append(dict(object=o.name,before_faces=before,after_faces=len(mesh.polygons),
            **(dict(crown_height_m=crown_height,dissolve_degrees=.5) if crowned_roof else {})))
        e.to_mesh_clear()
    data=bpy.data.meshes.new(name);data.from_pydata(vertices,[],faces);data.update()
    uv=data.uv_layers.new(name='UVMap')
    for poly,coords,sm in zip(data.polygons,uvs,smooth):
        poly.use_smooth=True
        for li,co in zip(poly.loop_indices,coords):uv.data[li].uv=co
    obj=bpy.data.objects.new(name,data);stage.collection.objects.link(obj)
    surface_bake=None
    if name==PREFIX:
        surface_bake=bake_contact_surface(stage,obj,receivers,OUT/'textures'/(PREFIX+'_Surface.png'))
    # Track both UV channels in the native split-vertex ceiling.
    data.calc_loop_triangles()
    split={(l.vertex_index,tuple(tuple(round(x,6) for x in layer.data[l.index].uv) for layer in data.uv_layers),tuple(round(x,5) for x in data.corner_normals[l.index].vector)) for l in data.loops}
    print('CORTADO_GEOMETRY',name,len(vertices),len(faces),len(split),sorted(stats,key=lambda r:r['after_faces'],reverse=True)[:8],flush=True)
    assert len(split)<65000,(name,'native vertex limit',len(split))
    with bpy.context.temp_override(scene=stage,view_layer=stage.view_layers[0],selected_objects=[obj],selected_editable_objects=[obj],active_object=obj,object=obj):
        bpy.ops.export_scene.fbx(filepath=str(OUT/'models'/(name+'.fbx')),use_selection=True,object_types={'MESH'},
            global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',bake_space_transform=True,
            axis_forward='-Z',axis_up='Y',add_leaf_bones=False)
    # PZ's bundled Assimp discards Blender's indexed per-vertex normal layer.
    # Expand the same authored vectors to its supported polygon-corner format.
    normalize_native_normals(OUT/'models'/(name+'.fbx'))
    if name==PREFIX:
        # Release exact native mesh/node names for the derived fixed body.
        obj.name=name+' full bake source';data.name=name+' full bake source'
    assets.append(dict(name=name,vertices=len(vertices),faces=len(faces),triangles=len(data.loop_triangles),
        split_vertices=len(split),min_m=[min(p[i] for p in vertices)/10 for i in range(3)],
        max_m=[max(p[i] for p in vertices)/10 for i in range(3)],discarded_degenerate=discarded,objects=stats,
        **(dict(surface_bake=surface_bake) if surface_bake else {})))
    print('CORTADO_EXPORTED',name,len(vertices),len(faces),'split',len(split),flush=True)
    return face_owners

body_face_owners=export(PREFIX,[o for o in objects if not road_wheel(o)],(0,0,.365))
if not VARIANT:
    export('Cortado_WheelDriver',[o for o in objects if road_wheel(o)=='Front driver'],(-.956,1.5867,.365))
    export('Cortado_WheelPassenger',[o for o in objects if road_wheel(o)=='Front passenger'],(.956,1.5867,.365))
# Contact AO and both original UV channels are complete before articulation.
# Keep this development reference outside the installable file list; future
# rebuilds always split the fresh full body, never the already installed shell.
reference=OUT/'reference';reference.mkdir()
full_body=reference/(PREFIX+'_FullBody.fbx')
shutil.copy2(OUT/'models'/(PREFIX+'.fbx'),full_body)
(reference/'face-owners.json').write_text(json.dumps(body_face_owners)+'\n')
full_body_record=assets[0]
driver_manifest=export_driver(full_body,body_face_owners,OUT/'driver-assembly',
    edition=VARIANT or 'Nightcap',source_master_sha256=source_hash)
for name in (PREFIX,PREFIX+'_DriverDoor'):
    shutil.copy2(OUT/'driver-assembly/models'/(name+'.fbx'),OUT/'models'/(name+'.fbx'))
# Final geometry records describe the two shipped meshes, while retaining the
# original full-bake object reduction and contact-chart evidence separately.
assets[0]=dict(driver_manifest['geometry']['fixed'],
    surface_bake=full_body_record['surface_bake'],
    objects=[o for o in full_body_record['objects'] if o['object'] not in CAB_CONTENT_OWNERS],
    derived_driver_assembly=True)
assets.append(dict(driver_manifest['geometry']['moving'],
    derived_driver_assembly=True,rig='VehicleSkeleton',hinge_bone='CortadoDriverHinge',
    clip='CortadoDriverClosing',seconds=1,open_degrees=-70))
files=[dict(path=str(p.relative_to(OUT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    for folder in ('models','textures') for p in sorted((OUT/folder).iterdir()) if p.is_file()]
(OUT/'manifest.json').write_text(json.dumps(dict(source_sha256=source_hash,source_name=SOURCE.name,
    vehicle='Base.Cortado65'+(VARIANT or 'Nightcap'),atlas_size=SIZE,materials=tiles,assets=assets,files=files,
    omitted_micro_details=omitted,physics_wheels=4,native_doors='native driver cab door; passenger and rear remain closed visual',
    driver_door=driver_manifest,driver_assembly_directory='driver-assembly',
    source_full_body=dict(reference_path=str(full_body.relative_to(OUT)),fbx_sha256=driver_manifest['source_sha256'],source_master_sha256=source_hash,geometry=full_body_record),source_front='-Y',native_front='+Y',
    privacy_glazing='all exterior windows use opaque smoked tint',living_area_mesh='omitted; modeled cab contents omitted',
    **(dict(shader='CortadoSatinBody',material_mask_alpha='perceptual roughness',
        shared_wheel_meshes=['Cortado_WheelDriver','Cortado_WheelPassenger']) if VARIANT else {})),indent=2)+'\n')
