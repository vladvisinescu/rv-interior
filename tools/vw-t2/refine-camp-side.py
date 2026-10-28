"""V12: restrained camp-side tool, filler cap, cargo buckles and awning pull loop.

Background Blender INPUT.blend --python THIS -- FRESH_OUTPUT
Original adaptation geometry, offline art only. Existing meshes and rig retained.
"""
from pathlib import Path
import hashlib
import json
import math
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert not out.exists();out.mkdir(parents=True)
scene=bpy.context.scene;scene.frame_set(1);bpy.context.view_layer.update()
input_file=bpy.data.filepath
collection=bpy.data.collections.new('10 | camp-side tools and cargo detail')
scene.collection.children.link(collection)
steel=bpy.data.materials['Blackened rack steel'];zinc=bpy.data.materials['Worn zinc bolt heads']
rubber=bpy.data.materials['Poly Haven CC0 | rubber_tiles']
webbing=bpy.data.materials['Weathered brown webbing']
def signature(o):
    return hashlib.sha256(repr(([tuple(v.co) for v in o.data.vertices],
        [tuple(p.vertices) for p in o.data.polygons],
        [[tuple(v.uv) for v in uv.data] for uv in o.data.uv_layers],
        [tuple(n.vector) for n in o.data.corner_normals],
        [tuple(row) for row in o.matrix_world])).encode()).hexdigest()
protected={o.name:signature(o) for o in scene.objects if o.type=='MESH'}
def simple(name,color,metal,rough):
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    node=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    node.inputs['Base Color'].default_value=(*color,1)
    node.inputs['Metallic'].default_value=metal;node.inputs['Roughness'].default_value=rough
    mat.diffuse_color=(*color,1);return mat
wood=simple('Camp | weathered ash tool shaft',(.18,.105,.045),0,.82)
nodes,links=wood.node_tree.nodes,wood.node_tree.links
node=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
coord=nodes.new('ShaderNodeTexCoord');scale=nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY'
scale.inputs[1].default_value=(38,38,2)
noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=4
ramp=nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.045,.025,.01,1)
ramp.color_ramp.elements[1].color=(.25,.17,.085,1)
links.new(coord.outputs['Generated'],scale.inputs[0]);links.new(scale.outputs[0],noise.inputs['Vector'])
links.new(noise.outputs['Fac'],ramp.inputs[0]);links.new(ramp.outputs['Color'],node.inputs['Base Color'])
blade_mat=simple('Camp | used dark shovel steel',(.075,.086,.073),.7,.66)
cap_mat=simple('Camp | muted blue water cap',(.02,.10,.135),.25,.63)
def own(o,name,material):
    for c in list(o.users_collection):c.objects.unlink(o)
    collection.objects.link(o);o.name=name;o.data.materials.clear();o.data.materials.append(material)
    return o
def box(name,p,dims,mat,bevel=.002):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p)
    o=bpy.context.object;o.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    own(o,name,mat)
    if bevel:
        b=o.modifiers.new('Small fabricated edge radius','BEVEL');b.width=bevel;b.segments=2
        o.modifiers.new('Broad face normals','WEIGHTED_NORMAL')
    return o
def cylinder(name,a,b,radius,mat,sides=16):
    a,b=Vector(a),Vector(b);delta=b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides,radius=radius,depth=delta.length,location=(a+b)/2)
    o=own(bpy.context.object,name,mat);o.rotation_euler=delta.to_track_quat('Z','Y').to_euler()
    for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
    return o
def beam(name,a,b,width,mat):
    a,b=Vector(a),Vector(b);delta=b-a
    o=box(name,(a+b)/2,(width,width,delta.length),mat,min(width*.15,.002))
    o.rotation_euler=delta.to_track_quat('Z','Y').to_euler();return o
def mesh_object(name,verts,faces,mat):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);collection.objects.link(o);mesh.materials.append(mat)
    return o
def tube(name,path,radius,mat,sides=12):
    path=[Vector(p) for p in path];verts=[];faces=[]
    for i,p in enumerate(path):
        tangent=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
        ref=Vector((1,0,0)) if abs(tangent.x)<.9 else Vector((0,0,1))
        u=(ref-tangent*ref.dot(tangent)).normalized();v=tangent.cross(u)
        for j in range(sides):
            a=math.tau*j/sides;verts.append(p+radius*(math.cos(a)*u+math.sin(a)*v))
    for i in range(len(path)-1):
        for j in range(sides):
            faces.append((i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j))
    faces += [tuple(reversed(range(sides))),tuple((len(path)-1)*sides+j for j in range(sides))]
    o=mesh_object(name,verts,faces,mat)
    for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
    return o

# Copy evaluated plating before any scene edits; contacts include its thickness.
bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();trees=[]
for plate in scene.objects:
    if not plate.get('side_only'):continue
    e=plate.evaluated_get(dep);m=e.to_mesh()
    trees.append((plate.name,BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],
                                               [tuple(p.vertices) for p in m.polygons])))
    e.to_mesh_clear()
def wall(y,z):
    hits=[]
    for name,tree in trees:
        p,n,face,d=tree.ray_cast(Vector((-3,y,z)),Vector((1,0,0)))
        if p is not None and p.x<-.7:
            if n.x>0:n=-n
            hits.append((p,n,name))
    assert hits,(y,z)
    return min(hits,key=lambda row:row[0].x)

# A compact original shovel, upright on the fixed rear quarter behind the arch.
x=-.94;y=1.79
outline=[(-.10,.65),(-.115,.58),(-.10,.49),(-.04,.44),(.04,.44),(.10,.49),(.115,.58),(.10,.65)]
verts=[(x-.023,y,.55)]+[(x,y+dy,z) for dy,z in outline]
faces=[(0,i+1,(i+1)%8+1) for i in range(8)]
blade=mesh_object('Camp shovel | cupped steel blade',verts,faces,blade_mat)
for p in blade.data.polygons:p.use_smooth=True
solid=blade.modifiers.new('Blade steel thickness','SOLIDIFY');solid.thickness=.003
tube('Camp shovel | worn cutting lip',[(x-.001,y+dy,z) for dy,z in outline[1:7]],.0025,zinc,8)
cylinder('Camp shovel | timber shaft',(x,y,.63),(x,y,1.115),.014,wood,20)
cylinder('Camp shovel | steel blade socket',(x,y,.615),(x,y,.725),.019,blade_mat)
grip=[(x,y-.042,1.11),(x,y-.048,1.17),(x,y-.043,1.205),
      (x,y+.043,1.205),(x,y+.048,1.17),(x,y+.042,1.11),(x,y-.042,1.11)]
tube('Camp shovel | rubber D grip',grip,.010,rubber)
mounts=[]
for z in [.78,.995]:
    p,n,owner=wall(y,z)
    pad=box('Camp shovel | rubber body pad',p+n*.004,(.012,.064,.065),rubber)
    pad.rotation_euler=n.to_track_quat('X','Z').to_euler()
    saddle=beam('Camp shovel | steel stand-off',p+n*.008,(x+.014,y,z),.018,steel)
    cylinder('Camp shovel | lined retaining clamp',(x,y,z-.023),(x,y,z+.023),.022,rubber)
    box('Camp shovel | clamp latch',(x-.022,y,z),(.009,.045,.016),zinc)
    for dy in [-.022,.022]:
        a=p+n*.011+Vector((0,dy,0))
        cylinder('Camp shovel | mounting screw',a,a+n*.004,.004,zinc,8)
    mounts.append(dict(pad=pad.name,stand_off=saddle.name,point=list(p),normal=list(n),plate=owner))

# Closed filler fitting: a visual water-service cue on the camp side.
p,n,owner=wall(.85,1.075)
cylinder('Water filler | steel mounting flange',p-n*.001,p+n*.010,.061,steel,32)
cylinder('Water filler | rubber seal',p+n*.009,p+n*.014,.052,rubber,32)
cylinder('Water filler | blue closed cap',p+n*.013,p+n*.024,.046,cap_mat,32)
hinge=p+n*.024+Vector((0,0,.047))
cylinder('Water filler | top hinge',hinge-Vector((0,.020,0)),hinge+Vector((0,.020,0)),.006,zinc)
cylinder('Water filler | keyed cap lock',p+n*.024,p+n*.027,.008,zinc,16)
slot=box('Water filler | key slot',p+n*.028,(.002,.009,.002),rubber,.0004)
for dy,dz in [(-.047,-.028),(.047,-.028),(0,.054)]:
    a=p+n*.010+Vector((0,dy,dz))
    cylinder('Water filler | flange screw',a,a+n*.004,.0035,zinc,8)
water=dict(point=list(p),normal=list(n),plate=owner,closed=True,decorative=True)

# Add mechanical ratchets to existing case backplates and one can retaining belt.
buckle_rows=[]
for source_name,u,n,v,offset in [
    ('Case | metal clasp.001',Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)),.012),
    ('Case | metal clasp.003',Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)),.012),
    ('Jerrycan | retaining belt.002',Vector((0,1,0)),Vector((-1,0,0)),Vector((0,0,1)),.017)]:
    source=bpy.data.objects[source_name]
    corners=[source.matrix_world@Vector(p) for p in source.bound_box]
    center=sum(corners,Vector())/8+n*offset
    orientation=Matrix((u,n,v)).transposed().to_quaternion()
    backing=box('Cargo ratchet | backed mounting plate',center,(.060,.008,.048),steel)
    backing.rotation_mode='QUATERNION';backing.rotation_quaternion=orientation
    for sign in [-1,1]:
        cheek=box('Cargo ratchet | raised side cheek',center+u*(sign*.025)+n*.012,(.007,.027,.037),zinc)
        cheek.rotation_mode='QUATERNION';cheek.rotation_quaternion=orientation
    cylinder('Cargo ratchet | strap drum',center-u*.028+n*.019,center+u*.028+n*.019,.007,zinc)
    handle=[center-u*.020+n*.023-v*.008,center-u*.020+n*.035+v*.024,
            center+u*.020+n*.035+v*.024,center+u*.020+n*.023-v*.008]
    tube('Cargo ratchet | folded lever',handle,.0045,steel,8)
    # A short loose end folds back under the drum and hangs close to the strap.
    path=[center+n*.026-v*.008,center+n*.031-v*.035,
          center+n*.018-v*.076,center+n*.014-v*.112]
    verts=[]
    for point in path:verts += [point-u*.014,point+u*.014]
    tail=mesh_object('Cargo ratchet | short folded webbing tail',verts,
                     [(i*2,i*2+1,i*2+3,i*2+2) for i in range(3)],webbing)
    sol=tail.modifiers.new('Webbing thickness','SOLIDIFY');sol.thickness=.002
    buckle_rows.append(dict(source=source_name,backing=backing.name,center=list(center),normal=list(n)))

# Parent the pull loop and end caps to the existing moving rail, preserving its rig.
outer=bpy.data.objects['Awning | moving outer rail']
for sign in [-1,1]:
    end=cylinder('Awning detail | moving rail rubber cap',(0,sign*1.35-.009,0),
                 (0,sign*1.35+.009,0),.030,rubber,24)
    end.parent=outer
path=[(-.018,0,-.008),(-.040,0,-.023),(-.047,0,-.069),(-.030,0,-.087),
      (-.012,0,-.066),(-.007,0,-.020),(-.018,0,-.008)]
verts=[]
for point in path:
    p=Vector(point);verts += [p+Vector((0,-.013,0)),p+Vector((0,.013,0))]
pull=mesh_object('Awning detail | webbing pull loop',verts,
                 [(i*2,i*2+1,i*2+3,i*2+2) for i in range(len(path)-1)],webbing)
sol=pull.modifiers.new('Pull-loop webbing thickness','SOLIDIFY');sol.thickness=.0025
pull.parent=outer
clip=box('Awning detail | pull-loop rail clip',(-.018,0,-.010),(.019,.034,.017),steel,.001)
clip.parent=outer
scene.frame_set(1);bpy.context.view_layer.update()
for name,digest in protected.items():assert signature(bpy.data.objects[name])==digest,name
scene.name='T2 | Camp-side equipment and cargo finish | review v12'
scene['latest_direction']='Original camp shovel and closed water filler; cargo ratchets and awning pull loop follow existing fitted hardware.'
studio=next(c for c in scene.collection.children if c.name.startswith('90 |'))
def camera(name,eye,target,scale):
    data=bpy.data.cameras.new(name);data.type='ORTHO';data.ortho_scale=scale
    o=bpy.data.objects.new(name,data);studio.objects.link(o);o.location=eye
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
camp_cam=camera('Camp side | rear overall',(-6,7,4.4),(-.50,.10,1.4),6.0)
detail_cam=camera('Camp side | shovel and water detail',(-5,2.35,1.85),(-.9,1.25,.86),1.65)
scene.camera=camp_cam
report=dict(scope='Blender-only original decorative equipment; no functional shovel/water/cargo interaction',
            input=input_file,protected_prior_meshes=len(protected),shovel_mounts=mounts,
            water_filler=water,cargo_ratchets=buckle_rows,
            awning_details=[o.name for o in collection.objects if o.name.startswith('Awning detail |')],
            moving_parent=outer.name,original_rig_unchanged=True,game_testing=False)
(out/'camp-manifest.json').write_text(json.dumps(report,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'T2_Survival_Review.blend'))
for frame,cam,filename in [(1,camp_cam,'camp-stowed.png'),(50,camp_cam,'camp-extended.png'),
                           (1,detail_cam,'camp-detail.png')]:
    scene.frame_set(frame);scene.camera=cam;scene.render.filepath=str(out/filename)
    bpy.ops.render.render(write_still=True)
print('T2_CAMP_SIDE',json.dumps(dict(protected=len(protected),shovel_mounts=len(mounts),ratchets=len(buckle_rows))))
