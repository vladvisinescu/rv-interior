import bpy, math
from mathutils import Vector, Matrix
S=bpy.context.scene
S.unit_settings.system='METRIC'
OUT='/Users/visinescu/Documents/Codex/2026-10-25/clark-cortez-study/outputs/nightcap-hd-v001/'
W=2.3368
L=5.3134
F=-L/2
R=L/2
AXLES=(-1.5867,1.4613)
def collection(name):
    key='Nightcap | '+name
    c=bpy.data.collections.get(key)
    if c is None:
        c=bpy.data.collections.new(key); S.collection.children.link(c)
    return c
def objmesh(name,verts,faces,mat=None,group='Body'):
    mesh=bpy.data.meshes.new(name+' mesh'); mesh.from_pydata(verts,[],faces); mesh.update()
    obj=bpy.data.objects.new(name,mesh); collection(group).objects.link(obj)
    obj['authorship']='Original Cortado geometry'
    if mat: mesh.materials.append(mat)
    return obj
def bevel(obj,width=0.006,segments=3):
    m=obj.modifiers.new('Edge highlights','BEVEL'); m.width=width; m.segments=segments
    return m
def apply(obj,modifier):
    bpy.context.view_layer.update()
    with bpy.context.temp_override(object=obj,active_object=obj,selected_objects=[obj],selected_editable_objects=[obj]):
        bpy.ops.object.modifier_apply(modifier=modifier.name)
def box(name,loc,size,mat=None,edge=0,group='Body'):
    x,y,z=[v/2 for v in size]
    vs=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    fs=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    o=objmesh(name,vs,fs,mat,group); o.location=loc
    if edge: bevel(o,min(edge,min(size)*0.48),4)
    return o
def cut(obj,cutter):
    for m in list(cutter.modifiers): apply(cutter,m)
    m=obj.modifiers.new('Machined opening','BOOLEAN'); m.operation='DIFFERENCE'; m.solver='EXACT'; m.object=cutter
    apply(obj,m)
    mesh=cutter.data; bpy.data.objects.remove(cutter,do_unlink=True)
    if mesh.users==0: bpy.data.meshes.remove(mesh)
def cyl(name,loc,radius,depth,mat=None,axis='Z',group='Details',n=64):
    vs=[(radius*math.cos(2*math.pi*i/n),radius*math.sin(2*math.pi*i/n),z) for z in (-depth/2,depth/2) for i in range(n)]
    fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    fs.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    o=objmesh(name,vs,fs,mat,group); o.location=loc
    if axis=='X': o.rotation_euler[1]=math.pi/2
    if axis=='Y': o.rotation_euler[0]=math.pi/2
    for p in o.data.polygons[2:]: p.use_smooth=True
    return o
def tube(name,points,radius,mat,group='Details',closed=False):
    data=bpy.data.curves.new(name,'CURVE'); data.dimensions='3D'; data.bevel_depth=radius; data.bevel_resolution=3
    spline=data.splines.new('POLY'); spline.points.add(len(points)-1)
    for p,co in zip(spline.points,points): p.co=(*co,1)
    spline.use_cyclic_u=closed
    o=bpy.data.objects.new(name,data); collection(group).objects.link(o); data.materials.append(mat)
    return o
def segment(name,a,b,radius,mat,group='Details',n=24):
    a,b=Vector(a),Vector(b); o=cyl(name,(a+b)/2,radius,(b-a).length,mat,'Z',group,n)
    o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
    return o
def rr(width,height,radius,steps=12):
    radius=min(radius,width/2,height/2)
    pts=[]
    for cx,cy,start in [(width/2-radius,height/2-radius,0),(-width/2+radius,height/2-radius,90),(-width/2+radius,-height/2+radius,180),(width/2-radius,-height/2+radius,270)]:
        for i in range(steps+1):
            a=math.radians(start+i*90/steps)
            pts.append((cx+radius*math.cos(a),cy+radius*math.sin(a)))
    return pts
def ring(name,center,width,height,radius,thick,mat,axis='X',group='Glass',rotation=0):
    pts=rr(width,height,radius); x,y,z=center
    if axis=='X': vs=[(x,y+u,z+v) for u,v in pts]
    else: vs=[(x+u,y-math.sin(rotation)*v,z+math.cos(rotation)*v) for u,v in pts]
    return tube(name,vs,thick,mat,group,True)
def mat(name,color,metal=0,rough=0.5,glass=False):
    key='Nightcap | '+name
    old=bpy.data.materials.get(key)
    if old: return old
    m=bpy.data.materials.new(key); m.diffuse_color=(*color,1); m.use_nodes=True
    n=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    n.inputs['Base Color'].default_value=(*color,1); n.inputs['Metallic'].default_value=metal; n.inputs['Roughness'].default_value=rough
    if glass:
        n.inputs['Transmission Weight'].default_value=1
        n.inputs['IOR'].default_value=1.45
    else:
        noise=m.node_tree.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=850
        bump=m.node_tree.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=0.12; bump.inputs['Distance'].default_value=0.0006
        m.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height']); m.node_tree.links.new(bump.outputs['Normal'],n.inputs['Normal'])
    return m
M={
'plum':mat('Faded plum paint',(0.125,0.075,0.112),0.18,0.40),
'upper':mat('Charcoal plum window band',(0.055,0.042,0.057),0.15,0.43),
'roof':mat('Lavender roof',(0.34,0.27,0.35),0.12,0.44),
'cream':mat('Aged ivory stripe',(0.75,0.68,0.56),0.08,0.42),
'lavender':mat('Lavender side ribbon',(0.44,0.32,0.41),0.12,0.43),
'metal':mat('Satin dark steel',(0.13,0.135,0.145),0.80,0.34),
'edge':mat('Bright worn metal',(0.45,0.48,0.51),0.85,0.24),
'armor':mat('Dark plum armor',(0.075,0.060,0.074),0.65,0.43),
'rubber':mat('Rubber',(0.014,0.017,0.019),0,0.82),
'glass':mat('Clear neutral glazing',(0.72,0.82,0.80),0,0.12,True),
'lens':mat('Fluted headlight glass',(0.83,0.84,0.75),0,0.17,True),
'amber':mat('Amber lens',(0.62,0.18,0.015),0.1,0.24),
'red':mat('Red tail lens',(0.40,0.012,0.012),0.1,0.25),
'seat':mat('Cab upholstery',(0.14,0.10,0.095),0,0.80),
'canvas':mat('Sand canvas',(0.38,0.27,0.15),0,0.92),
'solar':mat('Blue photovoltaic cells',(0.012,0.035,0.075),0.40,0.22),
'case':mat('Olive storage cases',(0.12,0.14,0.075),0.10,0.65)
}
def bolt(name,loc,axis='X',size=0.009,group='Fasteners'):
    return cyl(name,loc,size,size*0.55,M['edge'],axis,group,6)
def loft(name,levels,mat,group='Body'):
    rings=[]
    for z,width,front,rear,rad in levels:
        rings.append([(x,y+(front+rear)/2,z) for x,y in rr(width,rear-front,rad)])
    n=len(rings[0]); vs=[v for r in rings for v in r]; fs=[tuple(reversed(range(n)))]
    for k in range(len(rings)-1):
        fs.extend((k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for i in range(n))
    fs.append(tuple(range((len(rings)-1)*n,len(rings)*n)))
    return objmesh(name,vs,fs,mat,group)
def window(name,center,width,height,axis='X',rot=0):
    ring(name+' rubber seal',center,width,height,0.055,0.016,M['rubber'],axis,rotation=rot)
    ring(name+' metal trim',center,width+0.037,height+0.037,0.065,0.006,M['edge'],axis,rotation=rot)
    dims=(0.009,width-0.018,height-0.018) if axis=='X' else (width-0.018,0.009,height-0.018)
    pane=box(name+' glass',center,dims,M['glass'],0.003,'Glass')
    if axis=='Y': pane.rotation_euler[0]=rot
    return pane
def checkpoint(stage):
    S['stage']=stage
    bpy.ops.wm.save_as_mainfile(filepath=OUT+'Cortado_Nightcap_HD.blend')
    print({'stage':stage,'objects':len(S.objects)})

assert len(S.objects)==0,'Stage 1 expects the dedicated empty Cortado scene.'
shell=loft('Cortado welded body shell',[(0.34,W,F,R,0.14),(1.10,W,F,R,0.14),(1.16,W,F,R,0.14),(2.04,W-0.02,F+0.12,R,0.14)],M['plum'])
shell.data.materials.append(M['cream']); shell.data.materials.append(M['upper'])
n=len(rr(W,L,0.14))
for poly in shell.data.polygons:
    z=sum(shell.data.vertices[i].co.z for i in poly.vertices)/len(poly.vertices)
    poly.material_index=1 if 1.10<z<1.16 else (2 if z>=1.16 else 0)
inner=loft('Interior cavity cutter',[(0.41,W-0.07,F+0.04,R-0.04,0.11),(1.16,W-0.07,F+0.04,R-0.04,0.11),(2.005,W-0.09,F+0.155,R-0.04,0.11)],None)
cut(shell,inner)
for y in AXLES:
    cut(shell,cyl('Wheel aperture cutter',(0,y,0.365),0.438,W+0.6,None,'X'))
# Door openings; doors will be separate metal panels with their own glazing.
for side in (-1,1):
    cut(shell,box('Cab door opening',(side*W/2,F+0.87,1.185),(0.40,1.13,1.70),None,0.04))
    cut(shell,box('Living window opening',(side*W/2,-0.02,1.62),(0.40,2.12,0.70),None,0.055))
    window(('Driver' if side==1 else 'Passenger')+' living window',(side*(W/2+0.004),-0.02,1.62),2.12,0.70)
    box('Living sliding divider',(side*(W/2+0.013),-0.02,1.62),(0.025,0.020,0.65),M['edge'],0.005,'Glass')
    # Small side corner light ahead of each cab door.
    cut(shell,box('Corner light opening',(side*W/2,F+0.17,1.62),(0.40,0.16,0.76),None,0.035))
    window('Separate side corner light '+str(side),(side*(W/2-0.006),F+0.17,1.62),0.16,0.76)
rake=-math.atan(0.12/0.88)
for side in (-1,1):
    cutter=box('Front glass cutter',(side*0.506,F+0.060,1.62),(0.97,0.40,0.80),None,0.05); cutter.rotation_euler[0]=rake; cut(shell,cutter)
    window('Split windshield '+str(side),(side*0.506,F+0.052,1.62),0.97,0.80,'Y',rake)
cut(shell,box('Rear entry opening',(-0.23,R,1.20),(0.82,0.40,1.72),None,0.035))
bevel(shell,0.004,3)
roof=loft('Crowned roof and rounded shoulders',[(2.025,W+0.022,F-0.03,R+0.025,0.17),(2.09,W+0.014,F-0.075,R+0.015,0.18),(2.17,W-0.16,F+0.005,R-0.05,0.22),(2.205,W-0.38,F+0.11,R-0.11,0.23),(2.22,W-0.65,F+0.21,R-0.21,0.24)],M['roof'])
bevel(roof,0.015,5)
# Rain gutters and brow edge are real separate metal/rubber profiles.
for side in (-1,1):
    tube('Roof gutter '+str(side),[(side*(W/2+0.013),F+0.05,2.055),(side*(W/2+0.013),R-0.04,2.055)],0.009,M['edge'])
box('Projecting front brow',(0,F-0.047,2.058),(W-0.08,0.24,0.055),M['roof'],0.025)
box('Floor and cab sill',(0,0,0.385),(W-0.11,L-0.15,0.065),M['metal'],0.02,'Cab')
# Cameras and softbox lighting are ready for live inspection.
for name,loc,target in [('Front review',(7,-9,4.6),(0,0,1.2)),('Rear review',(-7,9,4.3),(0,0,1.2)),('Driver elevation',(10,0,1.3),(0,0,1.3))]:
    data=bpy.data.cameras.new(name); data.type='ORTHO'; data.ortho_scale=7.2
    o=bpy.data.objects.new(name,data); collection('Studio').objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
S.camera=bpy.data.objects['Front review']
world=bpy.data.worlds.new('Nightcap Studio'); world.use_nodes=True
bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs['Color'].default_value=(0.55,0.60,0.7,1); bg.inputs['Strength'].default_value=0.35; S.world=world
for name,loc,energy,size in [('Key',(3,-5,7),1700,5),('Fill',(-4,-2,5),1100,4),('Rim',(1,5,6),2000,4)]:
    d=bpy.data.lights.new(name,'AREA'); d.energy=energy; d.shape='DISK'; d.size=size
    o=bpy.data.objects.new(name,d); collection('Studio').objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
floor=box('Studio ground',(0,0,-0.055),(200,200,0.1),mat('Studio ground',(0.36,0.36,0.36),0,0.85),0,'Studio')
floor.hide_set(True)
try: S.render.engine='CYCLES'
except TypeError: pass
S.cycles.samples=64
S.cycles.use_denoising=True
S.render.resolution_x=1600; S.render.resolution_y=1200; S.render.resolution_percentage=100
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.shading.color_type='MATERIAL'
        area.spaces.active.overlay.show_overlays=False
checkpoint('01 body, apertures and studio')

