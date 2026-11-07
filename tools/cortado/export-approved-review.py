"""Background staged export of the approved 2026-10-26 audit revision.

Usage: Blender --background MASTER.blend --python-exit-code 1 --python
tools/cortado/export-approved-review.py -- FRESH_DIRECTORY EDITION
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
from review_parts import export_review_parts
from review_edition_art import apply_edition
from cab_contents import CAB_CONTENT_OWNERS

args=sys.argv[sys.argv.index('--')+1:]
OUT=Path(args[0]).resolve();EDITION=args[1]
family_armour='--family-armour' in args[2:]
armour='--pewter-armour' in args[2:] or family_armour
armour_pin=(json.loads((ROOT/'tools/cortado/armour-family-sources.json').read_text())['editions'][EDITION] if family_armour else
            json.loads((ROOT/'tools/cortado/pewter-armour-delivery-source.json').read_text()) if armour else None)
from six_variants import EDITIONS as SIX_EDITIONS, REVISION as SIX_REVISION, MASTER_SHA
source_pins=json.loads((ROOT/'tools/cortado/six-source-manifest.json').read_text())
assert EDITION in SIX_EDITIONS and not OUT.exists()
assert bpy.app.background
SOURCE=Path(bpy.data.filepath)
source_hash=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
if armour:assert EDITION==armour_pin['edition'] and source_hash==armour_pin['source_sha256']
DETAIL_SHA='327531f3b7ab1187ee8f19820eb0b8a45deddf1c86ace559f8ade5e11c0d2973'
DETAIL_V2_SHA='446f40c922af69c175e533aa027c6eaceb644ca64616a4419f62545a73f59d74'
SOURCE_REVISIONS={
    DETAIL_V2_SHA:'fitted-ladder-roof-v2-20261026',
    DETAIL_SHA:'fitted-ladder-roof-20261026',
    '5eb88ee3d0e5480172595b5123e5fbe68fe4741e98a01d7c9e4f3a275c4cb460':'approved-audit-20261026',
    '9bffede191f7347453862ba6315e1a19e6f33751e57e3fe3ac339e40483a0d37':'concealed-cab-20261026',
    'a187a54fda2d942b3b2c69751663b25476c5d86ce19ffb7e8433f2f3b428c812':'clean-seam-cab-20261026',
}
prepared=source_hash==source_pins['editions'][EDITION]['source_sha256']
if prepared:SOURCE_REVISIONS[source_hash]=SIX_REVISION
if armour:SOURCE_REVISIONS[source_hash]=SIX_REVISION
assert source_hash in SOURCE_REVISIONS
scene=bpy.data.scenes[armour_pin['source_scene'] if armour else 'Nightcap - compact rack vehicle preview'];bpy.context.window.scene=scene;scene.frame_set(1)
root=scene.objects['Nightcap preview | 65 Cortado Nightcap']
pivots={side:list(scene.objects['Door concept | '+side+' pivot'].matrix_world.translation) for side in ('Driver','Passenger','Rear')}
component_by_object={o:side for side in pivots for o in scene.objects['Door concept | '+side+' pivot'].children_recursive}
def semantic(o):
    n=o.name
    for prefix in ('Nightcap preview | ','Vehicle roof | '):
        if n.startswith(prefix):return n[len(prefix):]
    return n
def canonical(name):
    if name=='Nightcap preview | deepest plum roof':return 'Nightcap | Lavender roof'
    if 'Nightcap | ' in name:return name[name.index('Nightcap | '):]
    return name
if prepared or family_armour:
    assert scene['cortado_edition']==EDITION and scene['cortado_master_sha256']==MASTER_SHA
elif EDITION!='Nightcap':apply_edition(scene,root,EDITION)
if source_hash in (DETAIL_SHA,DETAIL_V2_SHA):
    from roof_equipment import apply_housings
    apply_housings(scene,EDITION,lighten_roof=source_hash==DETAIL_V2_SHA)
objects=[o for o in root.children_recursive if o.type in ('MESH','CURVE','FONT') and semantic(o) not in CAB_CONTENT_OWNERS]
if armour:objects=[o for o in objects if not o.hide_get() and not o.hide_render]
PREFIX='Cortado_'+EDITION
OUT.mkdir(parents=True);(OUT/'models').mkdir();(OUT/'textures').mkdir()
FULL_OBJECT=None;COMPONENTS=[]

def road_wheel(o):
    return next((p for p in ('Front driver','Front passenger','Rear driver','Rear passenger') if semantic(o).startswith(p+' ')),None)

def role(o,mat):
    name=semantic(o);material=canonical(mat.name)
    center=o.matrix_world.translation
    # Authored primitive locations are unreliable for world-space mesh objects;
    # the lamp primitives retain their locations and the names isolate lenses.
    side='Left' if center.x>0 else 'Right'
    if armour and name.startswith('Roof lamps v4 | Lamp lens '):
        index=int(name.rsplit(' ',1)[1])
        return next(bank for bank,indices in armour_pin['lamp_banks'].items() if index in indices),None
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
    return canonical(mat.name)+(' ['+lamp+']' if lamp else (' ['+surface+']' if surface else ''))

specs={}
for o in objects:
    for mat in o.data.materials:
        if mat:
            selected=mat if mat.name=='Nightcap preview | deepest plum roof' else bpy.data.materials.get(canonical(mat.name),mat)
            specs[alias_for(o,mat)]=(selected,*role(o,mat))
aliases=sorted(specs);assert len(aliases)<=64
baseline_path=ROOT/'tools/cortado/approved-review-20261026/legacy-native-assets.json'
assert hashlib.sha256(baseline_path.read_bytes()).hexdigest()=='1c05cf79897f9c8d0e095ff454928be3cc4f8fe15d5419844dba05b3a550569e'
baseline=json.loads(baseline_path.read_text())
slots={t['alias']:t['tile'] for t in baseline['materials']}
if armour:
    # Keep every current shared-wheel/material slot. Only unused upholstery /
    # old side-ribbon slots and the unused atlas tail can receive new aliases.
    predecessor=ROOT/'tools/cortado/approved-review-20261026/six-reference.json'
    assert hashlib.sha256(predecessor.read_bytes()).hexdigest()=='4f463c4d2e9a69c46697baa81fa55d1a0c82243954f496521422504850adb91c'
    slots={t['alias']:t['tile'] for t in json.loads(predecessor.read_text())['editions'][EDITION]['materials']}
    free=iter(sorted(set(range(64))-set(slots.values())))
for alias in aliases:
    if alias not in slots:slots[alias]=next(free) if armour else max(slots.values())+1
assert max(slots.values())<64,('Atlas capacity',len(aliases),max(slots.values()))
native_image=bpy.data.images['PZ Generator native texture - packed study copy']
native_pixels=list(native_image.pixels[:]);native_width,native_height=native_image.size[:]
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
    kind,roughness=finish_profile(alias,surface)
    if armour and alias.startswith(('Armour v1 | ','Roof lamps v3 | ')) and not lamp:
        kind='rubber' if 'Seals and cable' in alias else 'metal'
        roughness=float(bs.inputs['Roughness'].default_value)
    if any(w in alias.lower() for w in ('webbing','woven','canvas')):kind,roughness='cloth',.96
    elif any(w in alias.lower() for w in ('gasket','soft black seals','black cable','lever grip')):kind,roughness='rubber',.94
    elif any(w in alias.lower() for w in ('brushed','cast aluminum','galvanized','hinge pin','mounting hardware','graphite hardware')):kind,roughness='metal',.64
    if not lamp and surface not in ('glass','privacy_glass','mirror'):
        zone=MATERIAL_ZONES.get(kind,(0,0,0))
    for y in range(TH):
        for x in range(TW):
            u,v=(x+.5)/TW,(y+.5)/TH
            color=atlas_texel(mat.name,rgb,True,u,v)
            if 'PZ generator native texture' in alias:
                gu=max(0,min(1,(x-2.5)/(TW-5)));gv=max(0,min(1,(y-2.5)/(TH-5)))
                gi=(min(native_height-1,int(gv*native_height))*native_width+min(native_width-1,int(gu*native_width)))*4
                color=[srgb(max(0,v)) for v in native_pixels[gi:gi+3]]+[1]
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
                'Projecting front brow':4}.get(semantic(o),1)
            # Keep small fittings and their placement, but omit subpixel edge
            # chamfers. Native models have a strict 16-bit vertex budget.
            if 'tire tread' in o.name or max(o.dimensions)<.12:mod.show_viewport=False;mod.show_render=False
    if o.type=='CURVE':o.data.bevel_resolution=0;o.data.resolution_u=2
    if o.type=='FONT':o.data.resolution_u=1;o.data.bevel_resolution=0
    if semantic(o).startswith(('Lens optical flute','Wound steel recovery cable')) or 'silver bus' in semantic(o) or (family_armour and EDITION=='CriticalBrew' and semantic(o).startswith('Roof lamps v4 | Reflector bowl ')):
        omitted.append(o.name)
deps=bpy.context.evaluated_depsgraph_get()
stage=bpy.data.scenes.new('Cortado game export')
assets=[]

def export(name,selected,origin):
    global FULL_OBJECT,COMPONENTS
    vertices=[];faces=[];uvs=[];smooth=[];receivers=[];face_owners=[];discarded=0;stats=[]
    for o in sorted(selected,key=lambda o:(any(m and role(o,m)[1]=='glass' for m in o.data.materials),o.name)):
        if o.name in omitted:continue
        e=o.evaluated_get(deps);mesh=e.to_mesh()
        bm=bmesh.new();bm.from_mesh(mesh)
        before=len(bm.faces)
        if 'staggered tire tread' in semantic(o):
            # Keep every third authored tread block on both accessory spares.
            # Carcasses, rims and all carrier/support geometry remain intact.
            remaining=set(bm.verts);islands=[]
            while remaining:
                seed=min(remaining,key=lambda v:v.index);remaining.remove(seed)
                island={seed};todo=[seed]
                while todo:
                    vertex=todo.pop()
                    for edge in vertex.link_edges:
                        other=edge.other_vert(vertex)
                        if other in remaining:remaining.remove(other);island.add(other);todo.append(other)
                islands.append(island)
            assert len(islands)==216,('Unexpected spare tread topology',semantic(o),len(islands))
            bmesh.ops.delete(bm,geom=[v for i,island in enumerate(islands) if i%3 for v in island],context='VERTS')
        if semantic(o)=='Floor and cab sill':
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
        crowned_roof=semantic(o)=='Crowned roof and rounded shoulders'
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
            tile=slots[alias_for(o,mat)]
            if 'PZ generator native texture' in mat.name:
                assert mesh.uv_layers
                rawuv=[mesh.uv_layers[0].data[li].uv for li in poly.loop_indices]
                uvs.append([((tile%8*TW+2.5+uv.x*(TW-5))/SIZE,(tile//8*TH+2.5+uv.y*(TH-5))/SIZE) for uv in rawuv])
            else:uvs.append(coherent_uvs(coords,axes,tile))
            smooth.append(poly.use_smooth)
            receivers.append(receive)
            face_owners.append(semantic(o))
            COMPONENTS.append(component_by_object.get(o,'Fixed'))
        stats.append(dict(object=semantic(o),before_faces=before,after_faces=len(mesh.polygons),
            **(dict(crown_height_m=crown_height,dissolve_degrees=.5) if crowned_roof else {})))
        e.to_mesh_clear()
    data=bpy.data.meshes.new(name);data.from_pydata(vertices,[],faces);data.update()
    uv=data.uv_layers.new(name='UVMap')
    for poly,coords,sm in zip(data.polygons,uvs,smooth):
        poly.use_smooth=True
        for li,co in zip(poly.loop_indices,coords):uv.data[li].uv=co
    data.update()
    normals=[n.vector.copy() for n in data.corner_normals];repaired_normals=0
    for poly in data.polygons:
        for li in poly.loop_indices:
            if normals[li].length<.5:
                assert poly.normal.length>.99, 'No valid face normal for export corner'
                normals[li]=poly.normal.copy();repaired_normals+=1
    if repaired_normals:data.normals_split_custom_set(normals)
    obj=bpy.data.objects.new(name,data);stage.collection.objects.link(obj)
    surface_bake=None
    if name==PREFIX:
        surface_bake=bake_contact_surface(stage,obj,receivers,OUT/'textures'/(PREFIX+'_Surface.png'))
    # Track both UV channels in the native split-vertex ceiling.
    data.calc_loop_triangles()
    split={(l.vertex_index,tuple(tuple(round(x,6) for x in layer.data[l.index].uv) for layer in data.uv_layers),tuple(round(x,5) for x in data.corner_normals[l.index].vector)) for l in data.loops}
    print('CORTADO_GEOMETRY',name,len(vertices),len(faces),len(split),sorted(stats,key=lambda r:r['after_faces'],reverse=True)[:8],flush=True)
    assert len(split)<150000,(name,'reference bake size',len(split))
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
        max_m=[max(p[i] for p in vertices)/10 for i in range(3)],discarded_degenerate=discarded,
        repaired_zero_corner_normals=repaired_normals,objects=stats,
        **(dict(surface_bake=surface_bake) if surface_bake else {})))
    print('CORTADO_EXPORTED',name,len(vertices),len(faces),'split',len(split),flush=True)
    FULL_OBJECT=obj
    return face_owners


body_face_owners=export(PREFIX,[o for o in objects if not road_wheel(o)],(0,0,.365))
reference=OUT/'reference';reference.mkdir()
shutil.copy2(OUT/'models'/(PREFIX+'.fbx'),reference/(PREFIX+'_CompleteBody.fbx'))
(reference/'face-owners.json').write_text(json.dumps(body_face_owners))
parts=export_review_parts(FULL_OBJECT,COMPONENTS,OUT/'models',EDITION,pivots)
for side in ('Driver','Passenger'):
    path=(ROOT/'packages/Cortado')/'common/media/models_X/vehicles'/('Cortado_Wheel'+side+'.fbx')
    shutil.copy2(path,OUT/'models'/path.name)
files=[dict(path=str(p.relative_to(OUT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for folder in ('models','textures') for p in sorted((OUT/folder).iterdir()) if p.is_file()]
manifest=dict(revision=SOURCE_REVISIONS[source_hash],edition=EDITION,vehicle='Base.Cortado65'+EDITION,
    source_sha256=source_hash,source_name=SOURCE.name,geometry_source_shared_across_editions=True,
    **(dict(source_master_sha256=MASTER_SHA,trim='stock' if EDITION.endswith('Stock') else 'equipped') if prepared or armour else {}),
    materials=tiles,assets=parts,files=files,physics_wheels=4,shared_road_wheels='unchanged verified shipped FBXs',
    native_compatible_models=[PREFIX,PREFIX+'_DriverDoor','Cortado_WheelDriver','Cortado_WheelPassenger'],
    optional_unbound_models=[PREFIX+'_FixedShell',PREFIX+'_PassengerDoor',PREFIX+'_RearDoor'],
    installed=False,game_runtime_verified=False,native_door_behavior='Existing driver contract retained; passenger/rear separate rigs are staged only, not bound or game-tested',
    cab_contents='31 decorative cab owners omitted; structural cab and door cards retained',
    glazing='Preserve existing opaque smoked exterior windows',surface_bake=assets[0]['surface_bake'],
    reference_geometry=assets[0],omitted_micro_details=omitted)
manifest['native_lod']={'spare_tread_blocks':'72 of 216 evenly spaced blocks on each accessory spare',
    'tiny_fitting_bevels':'omitted below 120 mm maximum part dimension','font_curve_resolution':1,
    'approved_blender_source_modified':False}
if armour:
    manifest['appearance_revision']=armour_pin['appearance_revision']
    manifest['roof_lamp_banks']=armour_pin['lamp_banks']
    manifest['source_visibility_filtered']=True
    if family_armour and EDITION=='CriticalBrew':
        manifest['native_lod']['opaque_roof_lamp_internals']='Five reflector bowls omitted behind fully opaque native lens faces; visible lamp/plate geometry and Blender source unchanged'
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('APPROVED_REVIEW_EXPORTED',EDITION,OUT,flush=True)
