"""Build a separate eight-Nomad Blender gallery from pinned editable masters.

Blender --background --factory-startup --python THIS -- FRESH_DIRECTORY
Presentation only: roots move, source geometry/materials/door poses stay intact.
Never exports, installs a payload, or overwrites either editable master.
"""
from pathlib import Path
import hashlib,json,math,sys
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

assert bpy.app.background,'Use a separate background process; preserve live work'
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve();assert not OUT.exists()
OUT.mkdir(parents=True)
sources=[('Compact','compact-v1/Nomad_compact_DoorFit_v1.blend','7f82e64dd79d924d1cdc659e592ebbebf1d731eea75c4ba4f064c251f1caffca'),
         ('Larger','large-v1/Nomad_large_DoorFit_v1.blend','741e257ed087353b593299147d83889c2ec35808b120be89da489bd7784ab347')]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
scene=bpy.context.scene;scene.name='Nomad | All Eight Variants'
scene.frame_set(1)
scene.render.resolution_x=1920;scene.render.resolution_y=1200;scene.render.resolution_percentage=100
try:scene.render.engine='BLENDER_WORKBENCH'
except TypeError as error:raise RuntimeError('Workbench review renderer unavailable') from error

def enum(owner,prop,value):
    assert value in {i.identifier for i in owner.bl_rna.properties[prop].enum_items},(prop,value)
    setattr(owner,prop,value)

def material(name,color):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    node=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    node.inputs['Base Color'].default_value=(*color,1);node.inputs['Roughness'].default_value=.8
    return m

studio=bpy.data.collections.new('00 Gallery studio and labels');scene.collection.children.link(studio)
ground=material('Gallery | slate ground',(.16,.19,.21));letters=material('Gallery | lettering',(.82,.85,.83))

def box(name,center,size,mat):
    x,y,z=center;a,b,c=(v/2 for v in size)
    verts=[(x+sx*a,y+sy*b,z+sz*c) for sx,sy,sz in [(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]]
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],[(0,2,6,4),(1,5,7,3),(0,4,5,1),(2,3,7,6),(0,1,3,2),(4,6,7,5)])
    ob=bpy.data.objects.new(name,mesh);studio.objects.link(ob);mesh.materials.append(mat);return ob

def label(name,body,x,y,size):
    data=bpy.data.curves.new(name,'FONT');data.body=body;data.size=size;enum(data,'align_x','CENTER')
    data.space_line=1.15;data.materials.append(letters)
    ob=bpy.data.objects.new(name,data);studio.objects.link(ob);ob.location=(x,y,.012);ob.rotation_euler.z=math.pi
    return ob

def corners(collection):
    return [o.matrix_world@Vector(p) for o in collection.all_objects if o.type=='MESH' for p in o.bound_box]

def signature(collection):
    # Moving a root must not alter a mesh, material slot, modifier or child pose.
    h=hashlib.sha256()
    for o in sorted(collection.all_objects,key=lambda o:o.name):
        if o.type!='MESH':continue
        import array
        coords=array.array('f',[0])*(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',coords)
        h.update(coords.tobytes());h.update(str([(p.vertices[:],p.material_index) for p in o.data.polygons]).encode())
        h.update(str([(m.name if m else None) for m in o.data.materials]).encode())
        h.update(str([(m.name,m.type,m.show_viewport,m.show_render) for m in o.modifiers]).encode())
        h.update(str(tuple(v for row in o.matrix_basis for v in row)).encode())
    return h.hexdigest()

variants=('01 Ivory Base','02 Forest Base','03 Ivory Armored','04 Forest Armored')
records=[];all_corners=[]
for row,(family,relative,digest) in enumerate(sources):
    path=ROOT/'.local/motorhome-door-fit-20261027'/relative;assert sha(path)==digest
    with bpy.data.libraries.load(str(path),link=False) as (src,dst):
        assert set(variants)<=set(src.collections);dst.collections=list(variants)
    for column,col in enumerate(dst.collections):
        variant=variants[column];col.name=f'{row*4+column+1:02d} {family} | {variant[3:]}'
        scene.collection.children.link(col)
        roots=[o for o in col.all_objects if o.parent is None];assert len(roots)==1 and roots[0].type=='EMPTY'
        root=roots[0];root.name=col.name+' | MOVE ENTIRE VEHICLE'
        bpy.context.view_layer.update();before=signature(col);points=corners(col)
        minimum=min(p.z for p in points);x=7.5-column*5;y=5 if row==0 else -5
        root.location=(x,y,root.location.z-minimum)
        col.hide_viewport=False;col.hide_render=False
        for o in col.all_objects:o.hide_set(False)
        bpy.context.view_layer.update();assert signature(col)==before
        points=corners(col);lo=[min(p[i] for p in points) for i in range(3)];hi=[max(p[i] for p in points) for i in range(3)]
        assert abs(lo[2])<1e-5 and hi[0]-lo[0]<4.6 and hi[1]-lo[1]<9
        all_corners.extend(points)
        front=hi[1]+.55
        label(col.name+' | label',family.upper()+'\n'+variant[3:],x,front,.26)
        records.append(dict(family=family,variant=variant[3:],collection=col.name,root=root.name,objects=len(col.all_objects),
            source=str(path),source_sha256=digest,preserved_geometry_materials_child_poses=before,bounds=[lo,hi]))
    assert sha(path)==digest,'Source master changed during read-only staging'

for i,a in enumerate(records):
    for b in records[i+1:]:
        assert any(a['bounds'][1][axis]<b['bounds'][0][axis] or b['bounds'][1][axis]<a['bounds'][0][axis] for axis in (0,1)),'Vehicles overlap'
box('Gallery floor',(0,0,-.065),(60,60,.12),ground)
label('Gallery title','N O M A D   /   E I G H T   V A R I A N T S',0,11,.4)
all_corners += [Vector((x,y,0)) for x in (-10,10) for y in (-10,12)]
data=bpy.data.cameras.new('All eight | overview');enum(data,'type','ORTHO');data.clip_end=300
camera=bpy.data.objects.new(data.name,data);studio.objects.link(camera)
target=Vector((0,.6,1));camera.location=target+Vector((16,29,28));camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
scene.camera=camera;data.ortho_scale=34
data.passepartout_alpha=1
for _ in range(8):
    bpy.context.view_layer.update();projected=[world_to_camera_view(scene,camera,p) for p in all_corners]
    if all(.045<p.x<.955 and .045<p.y<.955 for p in projected):break
    data.ortho_scale*=1.08
else:raise AssertionError('Overview does not frame all eight variants')
world=bpy.data.worlds.new('Nomad gallery world');world.color=(.1,.12,.14);scene.world=world
shading=scene.display.shading;enum(shading,'light','STUDIO');enum(shading,'color_type','MATERIAL')
enum(shading,'background_type','WORLD');shading.show_shadows=True;shading.show_cavity=True;enum(shading,'cavity_type','BOTH')
shading.curvature_ridge_factor=1.2;shading.curvature_valley_factor=1.0
scene['review_scope']='Eight latest editable Nomads; presentation transforms only; native acceptance remains separately documented.'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active;enum(space.shading,'type','SOLID');space.clip_end=500
            enum(space.shading,'color_type','MATERIAL');enum(space.shading,'light','STUDIO')
            space.shading.show_shadows=True;space.shading.show_cavity=True;enum(space.shading,'cavity_type','BOTH')
            space.overlay.show_overlays=False;enum(space.region_3d,'view_perspective','CAMERA')
            space.region_3d.view_camera_zoom=22
scene.render.filepath=str(OUT/'all-eight-overview.png')
enum(scene.render.image_settings,'file_format','PNG')
file=OUT/'Nomad_All_Eight_Variants.blend';bpy.ops.wm.save_as_mainfile(filepath=str(file))
(OUT/'gallery-manifest.json').write_text(json.dumps(dict(file=str(file),file_sha256=sha(file),scene=scene.name,
    variants=records,source_masters_unchanged=True,all_eight_disjoint=True,all_framed=True),indent=2)+'\n')
bpy.ops.render.render(write_still=True)
print('PASS saved one review scene with all eight original editable Nomads; masters unchanged')
