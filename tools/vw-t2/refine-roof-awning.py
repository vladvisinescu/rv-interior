"""Narrow the T2 rack, group its cargo aft and build an editable awning rig.

Background Blender LIVE_CHECKPOINT.blend --python THIS -- FRESH_OUTPUT
Blender preview only: constraints/drivers/cloth deformation are not PZ exports.
"""
from pathlib import Path
import hashlib
import json
import math
import sys

import bpy
from mathutils import Vector

out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert not out.exists();out.mkdir(parents=True)
scene=bpy.context.scene
source=next(o for o in scene.objects if o.get('source_creator')=='TheoClarke')
input_file=bpy.data.filepath
def signature(o):
    return hashlib.sha256(repr((list(tuple(v.co) for v in o.data.vertices),
        list(tuple(p.vertices) for p in o.data.polygons),
        list(tuple(tuple(v.uv) for v in uv.data) for uv in o.data.uv_layers),
        list(tuple(v.vector) for v in o.data.corner_normals),list(tuple(r) for r in o.matrix_world))).encode()).hexdigest()

cargo_specs=[('generator','CC0 | portable_generator | editable mount','Generator |',(.12,-.01,0)),
             ('jerrycan','CC0 | metal_jerrycan_green | editable mount','Jerrycan |',(.02,1.07,0)),
             ('lpg','CC0 | small_lpg_tank | editable mount','LPG |',(-.74,.69,0)),
             ('case',None,'Case |',(.10,1.25,0)),
             ('antenna',None,'Compact antenna |',(.02,2.85,0))]
touched=set()
for label,root_name,prefix,delta in cargo_specs:
    for o in scene.objects:
        if o.name.startswith(prefix) or (label=='case' and o.name.startswith('Custom cooler case')):
            touched.add(o.name)
    if root_name:
        root=bpy.data.objects[root_name];touched.add(root.name)
        touched.update(o.name for o in root.children_recursive)
awning=next(c for c in scene.collection.children if c.name.startswith('04 |'))
touched.update(o.name for o in awning.objects)
touched.update(o.name for o in scene.objects if o.name.startswith('Rack |') and not o.name.startswith('Rack | rubber foot pad'))
protected={o.name:signature(o) for o in scene.objects if o.type=='MESH' and o.name not in touched}

rack=next(c for c in scene.collection.children if c.name.startswith('03 |'))
steel=bpy.data.materials['Blackened rack steel'];zinc=bpy.data.materials['Worn zinc bolt heads']
fabric=bpy.data.materials['Poly Haven CC0 | denim_fabric_06'].copy();fabric.name='Awning | woven fabric in world scale'
nodes,links=fabric.node_tree.nodes,fabric.node_tree.links
geometry=nodes.new('ShaderNodeNewGeometry')
mapping=next(n for n in nodes if n.type=='VECT_MATH')
links.new(geometry.outputs['Position'],mapping.inputs[0])
active=rack
def own(o,name,material=None):
    o.name=name
    for c in list(o.users_collection):c.objects.unlink(o)
    active.objects.link(o)
    if material:o.data.materials.clear();o.data.materials.append(material)
    return o
def box(name,center,dims,mat):
    bpy.ops.mesh.primitive_cube_add(size=1,location=center)
    o=bpy.context.object;o.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    own(o,name,mat)
    b=o.modifiers.new('Soft steel edges','BEVEL');b.width=.003;b.segments=2
    o.modifiers.new('Broad face normals','WEIGHTED_NORMAL')
    return o
def beam(name,a,b,width,mat):
    a,b=Vector(a),Vector(b);d=b-a
    o=box(name,(a+b)/2,(width,width,d.length),mat);o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    return o
def cylinder(name,a,b,radius,mat,segments=24):
    a,b=Vector(a),Vector(b);d=b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=segments,radius=radius,depth=d.length,location=(a+b)/2)
    o=own(bpy.context.object,name,mat);o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
    return o
def roof_contact(x,y):
    inv=source.matrix_world.inverted()
    ok,p,n,f=source.ray_cast(inv@Vector((x,y,3)),(inv.to_3x3()@Vector((0,0,-1))).normalized())
    assert ok
    return source.matrix_world@p

# Rebuild rack members at the same gauge; narrow placement, not steel thickness.
for o in list(scene.objects):
    if o.name.startswith('Rack |') and not o.name.startswith('Rack | rubber foot pad'):
        bpy.data.objects.remove(o,do_unlink=True)
for side in [-1,1]:
    for y in [-1.25,.10,1.40]:
        p=roof_contact(side*.73,y)
        beam('Rack | contacting gutter foot',p+Vector((0,0,.012)),(side*.61,y,2.02),.034,steel)
    beam('Rack | long lower rail',(side*.62,-1.43,2.03),(side*.62,1.65,2.03),.038,steel)
    beam('Rack | raised perimeter',(side*.62,-1.43,2.16),(side*.62,1.65,2.16),.027,steel)
    for y in [-1.43,-.50,.50,1.65]:beam('Rack | short upright',(side*.62,y,2.03),(side*.62,y,2.16),.024,steel)
for y in [-1.43,-1.05,-.65,-.25,.15,.55,.95,1.30,1.65]:beam('Rack | crossbar',(-.62,y,2.03),(.62,y,2.03),.035,steel)
for y in [-1.43,1.65]:beam('Rack | end rail',(-.62,y,2.16),(.62,y,2.16),.027,steel)

groups=[]
for label,root_name,prefix,delta in cargo_specs:
    members=[o for o in scene.objects if o.name.startswith(prefix) or
             (label=='case' and o.name.startswith('Custom cooler case'))]
    if root_name:members.append(bpy.data.objects[root_name])
    root=bpy.data.objects.new('Roof cargo | '+label+' group',None);rack.objects.link(root)
    for o in members:
        matrix=o.matrix_world.copy();o.parent=root;o.matrix_world=matrix
    root.location=delta;root['cargo_role']=label;groups.append(root)
bpy.context.view_layer.update()

# Replace the stowed-only roll with a self-contained procedural mechanism.
for o in list(awning.objects):bpy.data.objects.remove(o,do_unlink=True)
awning.name='04 | retractable awning | animate control'
active=awning
control=bpy.data.objects.new('AWNING | CONTROL | Extension 0 to 1',None);awning.objects.link(control)
control['extension']=0.0
control.id_properties_ui('extension').update(min=0.0,max=1.0,description='0 stowed; 1 extended. Preview frames 1 / 50 / 135.')
for frame,value in [(1,0.0),(50,1.0),(85,1.0),(135,0.0)]:
    control['extension']=value;control.keyframe_insert(data_path='["extension"]',frame=frame)
def driver(owner,path,index,expression):
    f=owner.driver_add(path,index) if index is not None else owner.driver_add(path)
    d=f.driver;d.type='SCRIPTED';v=d.variables.new();v.name='e';v.type='SINGLE_PROP'
    v.targets[0].id=control;v.targets[0].data_path='["extension"]';d.expression=expression
    return f
def empty(name,position):
    o=bpy.data.objects.new(name,None);awning.objects.link(o);o.location=position;return o
x0=-.94;z0=2.075;y0=-1.25;y1=1.45
cylinder('Awning | fixed cassette',(-.90,y0,2.03),(-.90,y1,2.03),.074,steel,32)
for y in [y0-.008,y1+.008]:
    cylinder('Awning | cassette end cap',(-.90,y-.010,2.03),(-.90,y+.010,2.03),.079,zinc)
for y in [-1.15,.1,1.35]:
    p=roof_contact(-.73,y)
    beam('Awning | source-contacting housing mount',p+Vector((0,0,.012)),(-.89,y,2.03),.028,steel)
outer=empty('Awning | moving outer rail',(-.985,.10,z0))
driver(outer,'location',0,'-.94-(.045+1.655*e)')
driver(outer,'location',2,'2.075-.11*e')
rail=cylinder('Awning | outer roll bar',(0,-1.35,0),(0,1.35,0),.026,steel,24)
rail.parent=outer

# Cloth is visible as a small tucked strip when stowed, and a gently sagged
# sheet when extended. This shape-key preview must be adapted/baked for PZ.
verts=[];opened=[];faces=[];nu=16;nv=28
for i in range(nu+1):
    u=i/nu
    for j in range(nv+1):
        v=j/nv;y=y0+(y1-y0)*v
        verts.append((x0-.045*u,y,z0))
        opened.append((x0-1.70*u,y,z0-.11*u-.018*math.sin(math.pi*u)*math.sin(math.pi*v)))
for i in range(nu):
    for j in range(nv):
        a=i*(nv+1)+j;b=(i+1)*(nv+1)+j;faces.append((a,a+1,b+1,b))
mesh=bpy.data.meshes.new('Awning cloth');mesh.from_pydata(verts,[],faces);mesh.update()
cloth=bpy.data.objects.new('Awning | unrolling woven canopy',mesh);awning.objects.link(cloth);mesh.materials.append(fabric)
cloth.shape_key_add(name='Basis');key=cloth.shape_key_add(name='Extended')
for p,co in zip(key.data,opened):p.co=co
driver(key,'value',None,'e')
sol=cloth.modifiers.new('Fabric edge thickness','SOLIDIFY');sol.thickness=.0015
for p in mesh.polygons:p.use_smooth=True
valmesh=bpy.data.meshes.new('Awning valance');valmesh.from_pydata([(0,-1.35,0),(0,1.35,0),(0,1.35,-.07),(0,-1.35,-.07)],[],[(0,1,2,3)])
val=bpy.data.objects.new('Awning | hanging outer hem',valmesh);awning.objects.link(val);valmesh.materials.append(fabric);val.parent=outer

arm_rows=[]
for label,y,sign in [('front',-.90,1),('rear',1.10,-1)]:
    fixed=empty('Awning | '+label+' fixed pivot',(x0,y,z0-.045))
    elbow=empty('Awning | '+label+' elbow',(x0-.0225,y+sign*.869,z0-.045))
    tip=empty('Awning | '+label+' outer pivot',(x0-.045,y,z0-.045))
    driver(elbow,'location',0,'-.94-(.045+1.655*e)/2')
    driver(elbow,'location',1,f'{y}+({sign})*sqrt(max(.000001,.87*.87-((.045+1.655*e)/2)**2-(.11*e/2)**2))')
    driver(elbow,'location',2,'2.075-.045-.11*e/2')
    driver(tip,'location',0,'-.94-(.045+1.655*e)')
    driver(tip,'location',2,'2.075-.045-.11*e')
    for number,(a,b) in enumerate([(fixed,elbow),(elbow,tip)]):
        arm=box(f'Awning | {label} arm {number+1}',(0,0,.5),(.028,.035,1),steel)
        # Put its local origin at the pivot rather than at the beam centre.
        for v in arm.data.vertices:v.co.z+=.5
        arm.location=(0,0,0)
        copy=arm.constraints.new('COPY_LOCATION');copy.target=a
        track=arm.constraints.new('DAMPED_TRACK');track.target=b;track.track_axis='TRACK_Z'
        f=arm.driver_add('scale',2);d=f.driver;v=d.variables.new();v.name='length';v.type='LOC_DIFF'
        v.targets[0].id=a;v.targets[1].id=b;d.expression='length'
        arm['arm_length_m']=.87
        arm_rows.append(dict(name=arm.name,start=a.name,end=b.name,length=.87))
    for pivot in [fixed,elbow,tip]:
        cap=cylinder('Awning | '+label+' hinge cap',(0,0,-.012),(0,0,.012),.025,zinc)
        copy=cap.constraints.new('COPY_LOCATION');copy.target=pivot

scene.frame_start=1;scene.frame_end=135;scene.frame_set(1)
bpy.context.view_layer.update()
for name,digest in protected.items():assert signature(bpy.data.objects[name])==digest,name
data=bpy.data.cameras.new('Awning | deployed review');data.type='ORTHO';data.ortho_scale=7.0
cam=bpy.data.objects.new('Awning | deployed review',data)
next(c for c in scene.collection.children if c.name.startswith('90 |')).objects.link(cam)
cam.location=(-6,-7,4.8);cam.rotation_euler=(Vector((-.70,0,1.45))-cam.location).to_track_quat('-Z','Y').to_euler()
scene.name='T2 | Rear cargo and retractable awning | review v6'
scene['awning_help']='Select AWNING | CONTROL | Extension 0 to 1. Frames 1 stowed, 50 open, 135 stowed. Blender prototype only.'
scene.camera=bpy.data.objects['Front | survival overall']
report=dict(scope='Blender-only mechanism, not exported/native tested',source_checkpoint=input_file,
            protected_meshes_exact=len(protected),rack_half_width_before=.77,rack_half_width_after=.62,
            cargo_groups=[g.name for g in groups],awning_control=control.name,arm_members=arm_rows,
            frames=dict(stowed=1,extended=50,stowed_again=135),deployment_distance_m=1.70,
            cloth='Original shape-key cloth preview; native export adaptation pending',native_game_testing=False)
(out/'roof-awning-manifest.json').write_text(json.dumps(report,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'T2_Survival_Review.blend'))
for frame,camera,filename in [(1,'Front | survival overall','stowed.png'),(50,'Awning | deployed review','extended.png')]:
    scene.frame_set(frame);scene.camera=bpy.data.objects[camera];scene.render.filepath=str(out/filename)
    bpy.ops.render.render(write_still=True)
print('T2_ROOF_AWNING',json.dumps(report))
