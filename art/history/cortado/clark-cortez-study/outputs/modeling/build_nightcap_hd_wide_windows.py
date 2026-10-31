#!/usr/bin/env python3
"""Rebuild the original detailed Cortado Nightcap in a NEW background Blender.

Requires --output pointing at a fresh directory inside the separate study.
Never run this builder in the live Blender session; use the saved .blend there.
"""
import bpy,sys,argparse
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output',type=Path,required=True)
ns=parser.parse_args(args)
project=Path(__file__).resolve().parents[2]
destination=ns.output.expanduser().resolve()
destination.relative_to(project)
if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError('Use a clean separate Blender background process, with no file loaded.')
if destination.exists():
    raise FileExistsError('Choose a fresh output directory; existing work is protected.')
destination.mkdir(parents=True,exist_ok=False)
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj,do_unlink=True)
bpy.context.scene.name='65 Cortado Nightcap - HD work'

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


OUT=str(destination)+'/'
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



def lathe_x(name,x,y,z,profile,mat,group='Wheels',n=96):
    vs=[(x+dx,y+r*math.sin(2*math.pi*i/n),z+r*math.cos(2*math.pi*i/n)) for dx,r in profile for i in range(n)]
    fs=[]
    for k in range(len(profile)):
        q=(k+1)%len(profile)
        fs.extend((k*n+i,k*n+(i+1)%n,q*n+(i+1)%n,q*n+i) for i in range(n))
    o=objmesh(name,vs,fs,mat,group)
    for p in o.data.polygons: p.use_smooth=True
    return o
def wheel(x,y,side,label):
    z=0.365
    profile=[(-0.115,0.232),(-0.129,0.270),(-0.128,0.310),(-0.112,0.347),(-0.080,0.363),(0,0.368),(0.080,0.363),(0.112,0.347),(0.128,0.310),(0.129,0.270),(0.115,0.232)]
    lathe_x(label+' tire carcass',x,y,z,profile,M['rubber'])
    face=x+side*0.132
    rim=cyl(label+' pierced steel rim',(face,y,z),0.228,0.035,M['cream'],'X','Wheels',96)
    for i in range(8):
        a=2*math.pi*i/8
        cut(rim,cyl('Rim ventilation punch',(face,y+0.161*math.sin(a),z+0.161*math.cos(a)),0.029,0.15,None,'X',n=32))
    bevel(rim,0.003,3)
    for rradius in (0.226,0.245,0.300,0.328):
        tube(label+' rolled bead/sidewall ring',[(face+side*0.012,y+rradius*math.sin(2*math.pi*i/96),z+rradius*math.cos(2*math.pi*i/96)) for i in range(96)],0.0035,M['cream'] if rradius<0.24 else M['rubber'],'Wheels',True)
    cyl(label+' hub',(face+side*0.021,y,z),0.085,0.065,M['metal'],'X','Wheels')
    for i in range(8):
        a=2*math.pi*i/8
        bolt(label+' lug nut',(face+side*0.03,y+0.104*math.sin(a),z+0.104*math.cos(a)),'X',0.011,'Wheels')
    # Single mesh per tire for staggered tread blocks, not hundreds of loose cubes.
    vs=[]; fs=[]
    corners=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
    faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    for row in (-1,0,1):
        for i in range(72):
            a=2*math.pi*(i+(0.36 if row%2 else 0))/72
            rot=Matrix.Rotation(-a,4,'X')
            center=Vector((x+row*0.052,y+0.367*math.sin(a),z+0.367*math.cos(a)))
            base=len(vs)
            for cx,cy,cz in corners:
                co=center+rot@Vector((cx*0.022,cy*0.010,cz*0.006))
                vs.append(tuple(co))
            fs.extend(tuple(base+j for j in faceids) for faceids in faces)
    tread=objmesh(label+' staggered tire tread',vs,fs,M['rubber'],'Wheels'); bevel(tread,0.0015,2)
for axle,y in enumerate(AXLES):
    for side in (-1,1):
        wheel(side*0.956,y,side,('Front' if axle==0 else 'Rear')+(' driver' if side==1 else ' passenger'))
    cyl('Axle and brake assembly',(0,y,0.365),0.045,1.90,M['metal'],'X','Underbody')
for x in (-0.73,0.73):
    box('Chassis longitudinal member',(x,0,0.30),(0.08,4.45,0.11),M['metal'],0.008,'Underbody')
# Separate cab doors with actual window holes and wheel relief.
for side in (-1,1):
    tag='Driver' if side==1 else 'Passenger'
    yc=F+0.87
    panel=box(tag+' separate cab door',(side*(W/2+0.004),yc,1.185),(0.033,1.112,1.678),M['plum'],0.025,'Doors')
    for m in list(panel.modifiers): apply(panel,m)
    cut(panel,cyl('Door arch relief',(0,AXLES[0],0.365),0.448,W+0.7,None,'X'))
    cut(panel,box('Cab window cutter',(side*W/2,yc,1.64),(0.3,0.88,0.67),None,0.055))
    upper=box(tag+' upper paint section',(side*(W/2+0.023),yc,1.598),(0.008,1.095,0.862),M['upper'],0.004,'Doors')
    cut(upper,box('Upper cab window cutter',(side*W/2,yc,1.64),(0.3,0.88,0.67),None,0.055))
    box(tag+' door waist stripe',(side*(W/2+0.026),yc,1.13),(0.009,1.094,0.058),M['cream'],0.004,'Doors')
    window(tag+' cab door',(side*(W/2+0.033),yc,1.64),0.88,0.67)
    box(tag+' vent window divider',(side*(W/2+0.044),yc-0.25,1.64),(0.022,0.018,0.63),M['edge'],0.005,'Glass')
    for z in (0.57,1.17,1.89):
        cyl(tag+' hinge barrel',(side*(W/2+0.048),F+0.308,z),0.017,0.11,M['metal'],'Z','Doors',32)
        for dy in (-0.035,0.035):
            box(tag+' hinge leaf',(side*(W/2+0.033),F+0.308+dy,z),(0.018,0.062,0.068),M['metal'],0.005,'Doors')
            bolt(tag+' hinge bolt',(side*(W/2+0.046),F+0.308+dy,z),'X',0.007,'Doors')
    box(tag+' handle backing',(side*(W/2+0.041),F+1.31,1.105),(0.022,0.15,0.048),M['metal'],0.01,'Doors')
    tube(tag+' pull handle',[(side*(W/2+0.065),F+1.26,1.105),(side*(W/2+0.083),F+1.28,1.105),(side*(W/2+0.083),F+1.36,1.105)],0.009,M['edge'],'Doors')
    cyl(tag+' door lock',(side*(W/2+0.058),F+1.37,1.07),0.012,0.008,M['edge'],'X','Doors',24)
    # Sill plate with separate ribs.
    box(tag+' metal sill',(side*(W/2-0.018),F+0.60,0.37),(0.10,0.55,0.025),M['edge'],0.008,'Doors')
    for yy in (F+0.40,F+0.47,F+0.54,F+0.61,F+0.68,F+0.75):
        box(tag+' sill groove',(side*(W/2-0.006),yy,0.385),(0.07,0.006,0.004),M['rubber'],0.001,'Doors')
    # Correctly separate reflective mirror pane.
    tube(tag+' mirror arm',[(side*(W/2+0.03),F+0.47,1.42),(side*1.33,F+0.48,1.45),(side*1.34,F+0.47,1.80)],0.012,M['edge'])
    box(tag+' mirror casing',(side*1.34,F+0.48,1.71),(0.075,0.14,0.25),M['metal'],0.025)
    box(tag+' mirror surface',(side*1.34,F+0.557,1.71),(0.060,0.008,0.23),M['edge'],0.003)
# Glimpse of a finished cab through true glass.
box('Dashboard',(0,F+0.36,1.14),(2.09,0.36,0.14),M['upper'],0.04,'Cab')
for x in (-0.56,0.56):
    box('Cab seat pedestal',(x,F+0.94,0.54),(0.34,0.36,0.25),M['metal'],0.03,'Cab')
    box('Cab seat cushion',(x,F+0.90,0.72),(0.49,0.49,0.16),M['seat'],0.065,'Cab')
    o=box('Cab seat backrest',(x,F+1.10,1.03),(0.49,0.14,0.57),M['seat'],0.06,'Cab'); o.rotation_euler[0]=-0.11
    for dx in (-0.16,-0.08,0,0.08,0.16):
        tube('Upholstery piping',[(x+dx,F+1.018,0.85),(x+dx,F+1.055,1.22)],0.0025,M['rubber'],'Cab')
for x,r in [(0.51,0.056),(0.37,0.035),(0.65,0.035)]:
    cyl('Instrument chrome bezel',(x,F+0.554,1.17),r,0.013,M['edge'],'Y','Cab',48)
    cyl('Instrument dark face',(x,F+0.563,1.17),r*0.87,0.005,M['rubber'],'Y','Cab',48)
    tube('Instrument needle',[(x,F+0.568,1.17),(x+r*0.43,F+0.568,1.17+r*0.47)],0.002,M['cream'],'Cab')
steer=(0.56,F+0.78,1.03)
tube('Steering wheel rim',[(steer[0]+0.185*math.cos(2*math.pi*i/80),steer[1]+0.065*math.sin(2*math.pi*i/80),steer[2]+0.17*math.sin(2*math.pi*i/80)) for i in range(80)],0.014,M['rubber'],'Cab',True)
for angle in (30,150,270):
    a=math.radians(angle)
    tube('Steering wheel spoke',[steer,(steer[0]+0.17*math.cos(a),steer[1]+0.058*math.sin(a),steer[2]+0.154*math.sin(a))],0.012,M['metal'],'Cab')
segment('Steering column',steer,(0.56,F+0.58,0.64),0.025,M['metal'],'Cab')
checkpoint('02 detailed wheels, separate cab doors and cab')



shell=bpy.data.objects['Cortado welded body shell']
# Lamps and radiator opening.
cut(shell,box('Radiator opening',(0,F,0.68),(1.00,0.3,0.39),None,0.04))
box('Radiator recess',(0,F+0.015,0.68),(0.96,0.025,0.36),M['rubber'],0.02,'Front details')
ring('Radiator bright surround',(0,F-0.022,0.68),1.0,0.39,0.05,0.009,M['edge'],'Y','Front details')
for i in range(-19,20):
    tube('Radiator vertical mesh',[(i*0.024,F-0.026,0.505),(i*0.024,F-0.026,0.855)],0.0018,M['metal'],'Front details')
for i in range(15):
    tube('Radiator horizontal mesh',[(-0.46,F-0.027,0.512+i*0.024),(0.46,F-0.027,0.512+i*0.024)],0.0018,M['metal'],'Front details')
box('Raised marque panel',(0,F-0.016,0.965),(1.0,0.055,0.13),M['plum'],0.022,'Front details')
font=bpy.data.curves.new('Cortado marque lettering','FONT'); font.body='C O R T A D O'; font.align_x='CENTER'; font.size=0.049; font.extrude=0.001
o=bpy.data.objects.new('CORTADO front marque',font); collection('Front details').objects.link(o); o.location=(0,F-0.048,0.950); o.rotation_euler[0]=math.pi/2; font.materials.append(M['edge'])
for side in (-1,1):
    cx=side*0.86
    ring('Twin headlamp bright housing',(cx,F-0.038,0.88),0.43,0.225,0.105,0.015,M['edge'],'Y','Front details')
    for dx in (-0.103,0.103):
        x=cx+dx
        cyl('Headlight reflector',(x,F-0.033,0.88),0.087,0.048,M['edge'],'Y','Front details',96)
        cyl('Headlight glass lens',(x,F-0.063,0.88),0.080,0.013,M['lens'],'Y','Front details',96)
        for j in range(-6,7):
            zz=j*0.011
            span=math.sqrt(max(0,0.076**2-zz**2))
            tube('Lens optical flute',[(x-span,F-0.073,0.88+zz),(x+span,F-0.073,0.88+zz)],0.0011,M['lens'],'Front details')
    ring('Headlamp protective hoop',(cx,F-0.11,0.88),0.47,0.27,0.09,0.008,M['metal'],'Y','Window protection')
    for dz in (-0.050,0.050):
        tube('Headlamp guard crossbar',[(cx-0.205,F-0.115,0.88+dz),(cx+0.205,F-0.115,0.88+dz)],0.006,M['metal'],'Window protection')
    cyl('Amber turn lamp bezel',(side*0.87,F-0.035,0.60),0.063,0.022,M['edge'],'Y','Front details')
    cyl('Amber turn lamp lens',(side*0.87,F-0.050,0.60),0.054,0.016,M['amber'],'Y','Front details')
    # Wipers fit between the glass and sparse exterior guards.
    def yfront(z):
        return F+(z-1.16)*(0.12/0.88)
    tube('Wiper articulated arm',[(side*0.53-0.21,yfront(1.22)-0.042,1.22),(side*0.53+0.18,yfront(1.39)-0.042,1.39)],0.008,M['metal'],'Front details')
    tube('Wiper rubber blade',[(side*0.53-0.13,yfront(1.38)-0.047,1.38),(side*0.53+0.25,yfront(1.40)-0.047,1.40)],0.006,M['rubber'],'Front details')
    ring('Windscreen guard frame',(side*0.506,F+0.052-0.095,1.62),1.015,0.84,0.05,0.010,M['metal'],'Y','Window protection',-math.atan(0.12/0.88))
    for z in (1.48,1.79):
        tube('Windscreen horizontal guard',[(side*0.506-0.48,yfront(z)-0.10,z),(side*0.506+0.48,yfront(z)-0.10,z)],0.008,M['metal'],'Window protection')
    for z in (1.24,2.00):
        bolt('Windscreen frame anchor',(side*1.047,yfront(z)-0.096,z),'Y',0.009)
# Machined bumper winch opening, fairlead, cable drum and shackles.
bumper=box('Reinforced front bumper',(0,F-0.19,0.345),(2.38,0.26,0.23),M['metal'],0.045,'Bumper and winch')
for m in list(bumper.modifiers): apply(bumper,m)
cut(bumper,box('Winch fairlead opening',(0,F-0.21,0.35),(0.72,0.5,0.16),None,0.03))
cyl('Winch cable drum',(0,F-0.14,0.35),0.058,0.43,M['metal'],'X','Bumper and winch')
cyl('Winch electric motor',(0.29,F-0.14,0.35),0.066,0.14,M['metal'],'X','Bumper and winch')
points=[]
for i in range(900):
    a=i/899*2*math.pi*27
    points.append((-0.21+0.42*i/899,F-0.14+0.065*math.cos(a),0.35+0.065*math.sin(a)))
tube('Wound steel recovery cable',points,0.0035,M['edge'],'Bumper and winch')
for z in (0.265,0.435):
    cyl('Horizontal fairlead roller',(0,F-0.338,z),0.020,0.70,M['edge'],'X','Bumper and winch')
for x in (-0.365,0.365):
    cyl('Vertical fairlead roller',(x,F-0.34,0.35),0.020,0.17,M['edge'],'Z','Bumper and winch')
for side in (-1,1):
    x=side*0.77
    box('Recovery mounting lug',(x,F-0.33,0.345),(0.055,0.10,0.10),M['metal'],0.01,'Bumper and winch')
    tube('Recovery bow shackle',[(x-0.042,F-0.39,0.36),(x-0.048,F-0.41,0.29),(x-0.030,F-0.425,0.26),(x+0.030,F-0.425,0.26),(x+0.048,F-0.41,0.29),(x+0.042,F-0.39,0.36)],0.012,M['edge'],'Bumper and winch')
    segment('Shackle pin',(x-0.055,F-0.39,0.36),(x+0.055,F-0.39,0.36),0.013,M['metal'],'Bumper and winch')
    for z in (0.285,0.415):
        for xx in (side*0.52,side*1.05):
            bolt('Bumper flange bolt',(xx,F-0.328,z),'Y',0.009,'Bumper and winch')
# Side armor follows the arches and door cuts; recessed fasteners in coherent rows.
segments=[(F+0.05,F+0.29),(F+0.335,F+1.414),(-1.20,-0.51),(-0.49,0.22),(0.24,0.94),(0.96,1.71),(1.73,R-0.12)]
for side in (-1,1):
    for index,(a,b) in enumerate(segments):
        plate=box(('Driver' if side==1 else 'Passenger')+' armor panel '+str(index+1),(side*(W/2+0.024),(a+b)/2,0.635),(0.026,b-a,0.50),M['armor'],0.012,'Body armor')
        for m in list(plate.modifiers): apply(plate,m)
        for y in AXLES:
            if a-0.45<y<b+0.45: cut(plate,cyl('Armor arch relief',(0,y,0.365),0.452,W+0.8,None,'X'))
        bevel(plate,0.003,2)
        for yy in (a+0.055,(a+b)/2,b-0.055):
            for z in (0.425,0.845):
                if all((yy-y)**2+(z-0.365)**2>0.48**2 for y in AXLES):
                    bolt('Armor countersunk bolt',(side*(W/2+0.043),yy,z),'X',0.008)
        tube('Armor upper return',[(side*(W/2+0.046),a+0.01,0.887),(side*(W/2+0.046),b-0.01,0.887)],0.005,M['edge'],'Body armor')
    for y in AXLES:
        pts=[(side*(W/2+0.045),y+0.45*math.cos(math.pi*i/64),0.365+0.45*math.sin(math.pi*i/64)) for i in range(65)]
        tube('Wheel arch rolled protective lip',pts,0.009,M['edge'],'Body armor')
# Reinforced living-window shutters. Lower steel plate, upper metal mesh, clear seams.
for side in (-1,1):
    x=side*(W/2+0.085)
    ring('Living shutter outer frame',(x,-0.02,1.62),2.23,0.80,0.055,0.017,M['metal'],'X','Window protection')
    box('Living shutter lower plate',(x,-0.02,1.45),(0.026,2.15,0.30),M['metal'],0.012,'Window protection')
    tube('Shutter dividing rail',[(x,-1.08,1.61),(x,1.04,1.61)],0.009,M['edge'],'Window protection')
    for i in range(63):
        yy=-1.055+i*0.0335
        tube('Shutter vertical wire',[(x,yy,1.635),(x,yy,1.965)],0.0017,M['metal'],'Window protection')
    for i in range(11):
        z=1.635+i*0.033
        tube('Shutter horizontal wire',[(x,-1.055,z),(x,1.055,z)],0.0017,M['metal'],'Window protection')
    for yy in (-0.90,0.86):
        for z in (1.285,1.955):
            bolt('Shutter mounting bolt',(x+side*0.02,yy,z),'X',0.009)
    for z in (1.43,1.85):
        cyl('Shutter hinge pin',(x,-1.145,z),0.016,0.13,M['edge'],'Z','Window protection',32)
        box('Shutter latch plate',(x+side*0.008,1.11,z),(0.028,0.065,0.09),M['metal'],0.006,'Window protection')
        bolt('Shutter latch bolt',(x+side*0.026,1.11,z),'X',0.009)
    # Corner glass receives a narrow external louver cage, main cab glazing stays readable.
    ring('Corner window cage',(side*(W/2+0.065),F+0.17,1.62),0.21,0.81,0.035,0.009,M['metal'],'X','Window protection')
    for z in (1.30,1.48,1.66,1.84,1.97):
        tube('Corner louver',[(side*(W/2+0.063),F+0.09,z),(side*(W/2+0.063),F+0.25,z)],0.006,M['metal'],'Window protection')
    # Small service hatches and fuel filler, not painted-on rectangles.
    for yy,z,ww,hh in [(0.20,0.99,0.36,0.18),(2.18,0.62,0.42,0.33)]:
        ring('Service hatch gasket',(side*(W/2+0.018),yy,z),ww,hh,0.025,0.006,M['rubber'],'X','Service fittings')
        box('Service hatch lid',(side*(W/2+0.024),yy,z),(0.014,ww-0.015,hh-0.015),M['plum'],0.006,'Service fittings')
        box('Hatch latch',(side*(W/2+0.041),yy+ww*0.28,z),(0.014,0.035,0.045),M['edge'],0.005,'Service fittings')
    cyl('Fuel filler bezel',(side*(W/2+0.031),-0.72,0.98),0.044,0.016,M['edge'],'X','Service fittings')
    cyl('Fuel filler cap',(side*(W/2+0.043),-0.72,0.98),0.034,0.013,M['metal'],'X','Service fittings')
    for zbase,matx in [(0.96,M['lavender']),(0.90,M['cream'])]:
        # Tapering painted ribbons rise gently rearward and stop short of the rear corner.
        points=[(F+0.36,zbase-0.065),(-1.15,zbase-0.045),(0.40,zbase+0.02),(R-0.18,1.095),(R-0.18,1.102),(0.40,zbase+0.07),(-1.15,zbase+0.02),(F+0.36,zbase+0.005)]
        vs=[(side*(W/2+0.016),yy,z) for yy,z in points]
        ids=tuple(range(len(vs))) if side==1 else tuple(reversed(range(len(vs))))
        objmesh('Tapered side paint ribbon',vs,[ids],matx,'Paint decorations')
checkpoint('03 armor, guards, lights, winch and side details')



# Rear entrance with separate glazed door, hinges, latch and protected window.
rear_door=box('Rear entry door',(-0.23,R+0.012,1.20),(0.79,0.034,1.69),M['plum'],0.025,'Rear details')
for m in list(rear_door.modifiers): apply(rear_door,m)
cut(rear_door,box('Rear door glass aperture',(-0.23,R,1.66),(0.48,0.35,0.70),None,0.05))
window('Rear door divided glass',(-0.23,R+0.040,1.66),0.48,0.70,'Y')
box('Rear window sliding crossbar',(-0.23,R+0.055,1.64),(0.44,0.018,0.020),M['edge'],0.004,'Glass')
box('Rear door waist band',(-0.23,R+0.033,1.13),(0.77,0.009,0.058),M['cream'],0.004,'Rear details')
box('Rear door lower armor',(-0.23,R+0.052,0.64),(0.75,0.025,0.48),M['armor'],0.012,'Body armor')
for x in (-0.54,0.08):
    for z in (0.43,0.85):
        bolt('Rear door armor fixing',(x,R+0.073,z),'Y',0.008)
for z in (0.52,1.12,1.92):
    cyl('Rear hinge barrel',(0.18,R+0.062,z),0.018,0.11,M['metal'],'Z','Rear details',32)
    for x in (0.14,0.22):
        box('Rear hinge leaf',(x,R+0.042,z),(0.07,0.02,0.07),M['metal'],0.005,'Rear details')
        bolt('Rear hinge screw',(x,R+0.06,z),'Y',0.007)
tube('Rear pull handle',[(-0.51,R+0.068,1.08),(-0.51,R+0.095,1.08),(-0.38,R+0.095,1.08)],0.009,M['edge'],'Rear details')
ring('Rear door window guard',(-0.23,R+0.105,1.66),0.58,0.80,0.055,0.014,M['metal'],'Y','Window protection')
box('Rear door shutter lower plate',(-0.23,R+0.11,1.47),(0.52,0.024,0.32),M['metal'],0.01,'Window protection')
for i in range(16):
    x=-0.47+i*0.032
    tube('Rear guard vertical mesh',[(x,R+0.11,1.65),(x,R+0.11,2.00)],0.0017,M['metal'],'Window protection')
for i in range(12):
    z=1.65+i*0.030
    tube('Rear guard horizontal mesh',[(-0.47,R+0.11,z),(0.01,R+0.11,z)],0.0017,M['metal'],'Window protection')
for x in (-0.90,0.77):
    box('Split rear bumper',(x,R+0.11,0.36),(0.47,0.21,0.18),M['metal'],0.03,'Rear details')
for side in (-1,1):
    for x,ma in [(side*0.99,M['red']),(side*0.78,M['lens'])]:
        cyl('Rear lamp bright bezel',(x,R+0.028,1.13),0.061,0.022,M['edge'],'Y','Rear details')
        cyl('Rear lamp lens',(x,R+0.045,1.13),0.051,0.019,ma,'Y','Rear details')
    cyl('Rear lower round reflector',(side*0.98,R+0.032,0.86),0.033,0.012,M['red'],'Y','Rear details')
box('Fold-out entry step',(-0.23,R+0.29,0.19),(0.64,0.35,0.035),M['metal'],0.01,'Rear details')
for x in (-0.49,-0.23,0.03):
    box('Entry step grip', (x,R+0.29,0.212),(0.012,0.29,0.007),M['edge'],0.002,'Rear details')
for x in (-0.49,0.03):
    segment('Entry step support',(x,R+0.05,0.30),(x,R+0.39,0.17),0.012,M['metal'],'Rear details')
# Spare is a transformed duplicate of our own fully detailed wheel.
old=Vector((0.956,AXLES[1],0.365)); new=Vector((0.70,R+0.16,1.61))
transform=Matrix.Translation(new)@Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Translation(-old)
for original in list(collection('Wheels').objects):
    if original.name.startswith('Rear driver'):
        copy=original.copy(); copy.name='Rear spare '+original.name
        collection('Rear details').objects.link(copy); copy.matrix_world=transform@original.matrix_world
for x in (0.46,0.94):
    segment('Spare mounting cradle',(x,R+0.02,1.20),(x,R+0.22,1.20),0.02,M['metal'],'Rear details')
# Ladder is clear of the rear door and spare.
for x in (-1.09,-0.72):
    tube('Rear ladder rail',[(x,R+0.20,0.31),(x,R+0.20,2.48),(x,R+0.17,2.60),(x,R+0.02,2.65),(x,R-0.10,2.58)],0.019,M['metal'],'Roof rack')
for i in range(9):
    z=0.40+i*0.25
    segment('Ladder rung',(-1.09,R+0.20,z),(-0.72,R+0.20,z),0.014,M['edge'],'Roof rack')
# Provisional roof rack supports mounted above the shoulder, not floating.
for y in (-2.18,-1.42,-0.66,0.10,0.86,1.62,2.30):
    for side in (-1,1):
        box('Roof mounting shoe',(side*1.01,y,2.12),(0.17,0.15,0.045),M['metal'],0.008,'Roof rack')
        segment('Roof rack short stanchion',(side*1.01,y,2.13),(side*1.01,y,2.32),0.016,M['metal'],'Roof rack')
        bolt('Rack shoe bolt',(side*1.01,y,2.148),'Z',0.010)
    box('Roof rack crossmember',(0,y,2.31),(2.05,0.035,0.035),M['metal'],0.006,'Roof rack')
for side in (-1,1):
    tube('Roof rack upper perimeter',[(side*1.04,-2.31,2.50),(side*1.04,2.36,2.50)],0.016,M['metal'],'Roof rack')
    tube('Roof rack lower perimeter',[(side*1.04,-2.31,2.34),(side*1.04,2.36,2.34)],0.018,M['metal'],'Roof rack')
    for y in (-2.27,-1.45,-0.63,0.19,1.01,1.83,2.33):
        segment('Roof rack upright',(side*1.04,y,2.34),(side*1.04,y,2.50),0.012,M['metal'],'Roof rack')
for y in (-2.31,2.36):
    segment('Roof rack end rail',(-1.04,y,2.50),(1.04,y,2.50),0.016,M['metal'],'Roof rack')
# Real framed photovoltaic cells and bus bars; two separate panel assemblies.
def solar_panel(name,cx,cy,width,length,cols,rows):
    box(name+' aluminum frame',(cx,cy,2.376),(width,length,0.045),M['edge'],0.012,'Solar')
    box(name+' dark backing',(cx,cy,2.403),(width-0.032,length-0.032,0.012),M['rubber'],0.006,'Solar')
    cell_w=(width-0.07)/cols; cell_l=(length-0.07)/rows
    for col in range(cols):
        for row in range(rows):
            x=cx-(width-0.07)/2+(col+0.5)*cell_w
            y=cy-(length-0.07)/2+(row+0.5)*cell_l
            box(name+' cell',(x,y,2.413),(cell_w-0.004,cell_l-0.004,0.005),M['solar'],0.002,'Solar')
    for col in range(cols):
        x=cx-(width-0.07)/2+(col+0.5)*cell_w
        for dx in (-cell_w*0.23,cell_w*0.23):
            tube(name+' silver bus',[(x+dx,cy-length/2+0.04,2.417),(x+dx,cy+length/2-0.04,2.417)],0.00065,M['edge'],'Solar')
    for x in (cx-width/2+0.055,cx+width/2-0.055):
        for y in (cy-length/2+0.055,cy+length/2-0.055):
            bolt('Solar frame mounting bolt',(x,y,2.405),'Z',0.006,'Solar')
solar_panel('Front solar panel',-0.05,-1.20,1.78,1.02,8,8)
solar_panel('Rear solar panel',-0.50,1.10,0.92,1.24,5,10)
# Vintage roof HVAC shroud with separate louvers and feet.
box('HVAC curb',(0,-0.03,2.245),(0.80,0.76,0.07),M['rubber'],0.04,'Roof equipment')
box('Vintage A/C shroud',(0,-0.03,2.405),(0.82,0.80,0.28),M['roof'],0.085,'Roof equipment')
for side in (-1,1):
    for i in range(13):
        yy=-0.35+i*0.052
        box('HVAC side vent',(side*0.405,yy,2.425),(0.008,0.026,0.115),M['rubber'],0.003,'Roof equipment')
for i in range(14):
    x=-0.34+i*0.052
    box('HVAC front cooling louver',(x,-0.432,2.42),(0.030,0.008,0.10),M['rubber'],0.003,'Roof equipment')
# Weatherproof equipment cases with lids, clasps and handles.
def equipment_case(name,center,size,material):
    x,y,z=center; wx,wy,wz=size
    box(name+' molded body',center,size,material,0.045,'Roof equipment')
    box(name+' gasket',(x,y,z+wz*0.32),(wx+0.008,wy+0.008,0.018),M['rubber'],0.008,'Roof equipment')
    box(name+' lid',(x,y,z+wz*0.40),(wx+0.016,wy+0.016,wz*0.19),material,0.02,'Roof equipment')
    for xx in (x-wx*0.30,x+wx*0.30):
        box(name+' front clasp',(xx,y-wy/2-0.012,z+wz*0.22),(0.052,0.025,0.085),M['metal'],0.008,'Roof equipment')
        for zz in (z-0.02,z+wz*0.08):
            bolt(name+' clasp bolt',(xx,y-wy/2-0.028,zz),'Y',0.006,'Roof equipment')
    tube(name+' folding handle',[(x-0.12,y-wy/2-0.022,z),(x-0.12,y-wy/2-0.055,z+0.045),(x+0.12,y-wy/2-0.055,z+0.045),(x+0.12,y-wy/2-0.022,z)],0.010,M['metal'],'Roof equipment')
equipment_case('Front utility case',(0,-2.05,2.50),(0.76,0.38,0.30),M['case'])
equipment_case('Right rear case',(0.57,0.91,2.49),(0.46,0.54,0.28),M['case'])
equipment_case('Stowed rear generator case',(-0.34,2.04,2.51),(0.96,0.48,0.32),M['metal'])
for i in range(10):
    box('Generator case vent',(-0.34-0.34+i*0.074,2.286,2.49),(0.045,0.006,0.13),M['rubber'],0.004,'Roof equipment')
# Rolled canvas with a softly irregular cloth profile, two broad retaining straps.
vs=[]; fs=[]; count=64; rows=25
for j in range(rows):
    y=-0.93+j*1.72/(rows-1)
    radius=0.128*(0.96+0.04*math.sin(j*1.7))
    for i in range(count):
        a=2*math.pi*i/count; r=radius*(1+0.025*math.sin(5*a+j*0.8))
        vs.append((0.88+r*math.cos(a),y,2.485+r*math.sin(a)))
for j in range(rows-1):
    fs.extend((j*count+i,j*count+(i+1)%count,(j+1)*count+(i+1)%count,(j+1)*count+i) for i in range(count))
fs.extend([tuple(reversed(range(count))),tuple(range((rows-1)*count,rows*count))])
roll=objmesh('Rolled canvas bundle',vs,fs,M['canvas'],'Roof equipment')
for p in roll.data.polygons: p.use_smooth=True
for y in (-0.65,0.45):
    ring('Canvas retaining strap',(0.88,y,2.485),0.27,0.27,0.13,0.012,M['rubber'],'Y','Roof equipment')
    box('Canvas strap buckle',(1.022,y,2.485),(0.014,0.060,0.040),M['edge'],0.006,'Roof equipment')
# Satellite dish is a genuine shallow paraboloid with a feed arm and pivot mount.
center=Vector((0.62,1.56,2.78)); rotation=Matrix.Rotation(math.radians(28),4,'X')
vs=[tuple(center)]
radial=10; angular=64
for k in range(1,radial+1):
    r=0.245*k/radial
    for i in range(angular):
        a=2*math.pi*i/angular
        local=Vector((r*math.cos(a),r*math.sin(a),0.075*(r/0.245)**2))
        vs.append(tuple(center+rotation@local))
fs=[]
for i in range(angular): fs.append((0,1+i,1+(i+1)%angular))
for k in range(radial-1):
    a=1+k*angular; b=a+angular
    fs.extend((a+i,b+i,b+(i+1)%angular,a+(i+1)%angular) for i in range(angular))
dish=objmesh('Satellite reflector dish',vs,fs,M['edge'],'Roof equipment')
for p in dish.data.polygons: p.use_smooth=True
mod=dish.modifiers.new('Dish sheet thickness','SOLIDIFY'); mod.thickness=0.004
rimpts=[tuple(center+rotation@Vector((0.245*math.cos(2*math.pi*i/96),0.245*math.sin(2*math.pi*i/96),0.075))) for i in range(96)]
tube('Dish rolled rim',rimpts,0.005,M['edge'],'Roof equipment',True)
segment('Dish pedestal',(0.62,1.56,2.33),(0.62,1.56,2.74),0.025,M['metal'],'Roof equipment')
segment('Dish feed arm',(0.62,1.36,2.79),(0.62,1.49,3.02),0.012,M['metal'],'Roof equipment')
cyl('Dish receiver',(0.62,1.49,3.02),0.025,0.055,M['rubber'],'Z','Roof equipment',32)
# Two strapped cans stowed upright near the rear corner.
for x,ma in [(0.57,M['case']),(0.83,mat('Faded red fuel can',(0.36,0.055,0.025),0.15,0.57))]:
    box('Utility can body',(x,2.14,2.54),(0.19,0.31,0.40),ma,0.035,'Roof equipment')
    cyl('Can cap',(x,2.06,2.75),0.035,0.025,M['metal'],'Z','Roof equipment',32)
    ring('Can carry handle',(x,2.17,2.76),0.13,0.09,0.03,0.010,ma,'Y','Roof equipment')
    box('Can retaining strap',(x,1.975,2.53),(0.035,0.012,0.34),M['rubber'],0.004,'Roof equipment')
# Passenger-side refrigerator/service ventilation and corner marker lamps.
for z in (1.04,1.40):
    for j in range(7):
        box('Passenger service louver',(-W/2-0.018,2.08,z+j*0.021),(0.018,0.28,0.012),M['metal'],0.003,'Service fittings')
for side in (-1,1):
    for y,material in [(F+0.13,M['amber']),(R-0.13,M['red'])]:
        cyl('Upper side clearance lamp',(side*(W/2+0.018),y,2.00),0.021,0.018,material,'X','Lights',32)
S['dimension_note']='Body width 2.3368m and axle spacing 3.048m owner-reported; roof kit and armor extend envelope. Other dimensions provisional.'
checkpoint('04 complete upgrade kit and rear details; first material review')



# Correct wheel openings through the interior floor; no crossbars through tires.
floor=bpy.data.objects['Floor and cab sill']
for mod in list(floor.modifiers): apply(floor,mod)
for y in AXLES:
    cut(floor,cyl('Floor wheel well clearance',(0,y,0.365),0.449,W+0.8,None,'X'))
for o in bpy.data.objects:
    if 'Wheel arch rolled protective lip' in o.name:
        o.hide_set(False); o.hide_render=False
# Real inner wheel tubs follow each tire, with no metal crossing its rotating volume.
for side in (-1,1):
    for y in AXLES:
        vs=[]; fs=[]
        for x in (side*0.77,side*1.14):
            for i in range(65):
                a=math.pi*i/64
                vs.append((x,y+0.447*math.cos(a),0.365+0.447*math.sin(a)))
        for i in range(64): fs.append((i,i+1,i+66,i+65))
        tub=objmesh('Pressed steel inner wheel tub',vs,fs,M['metal'],'Underbody')
        mod=tub.modifiers.new('Wheel tub sheet thickness','SOLIDIFY'); mod.thickness=0.012
        for p in tub.data.polygons: p.use_smooth=True
# Correct actual geometric overlap of front solar and canvas bundle.
for o in list(collection('Solar').objects):
    coords=[o.matrix_world@Vector(v) for v in o.bound_box]
    if max(v.y for v in coords)<-0.60:
        o.location.x=0.9*o.location.x-0.105
        o.scale.x*=0.9
for o in bpy.data.objects:
    if o.name.startswith('Right rear case'):
        o.location.y+=0.25
# Palette matching is done under rendered light, not the preview HDRI.
for name,color in [('Faded plum paint',(0.068,0.030,0.058)),('Charcoal plum window band',(0.030,0.019,0.029)),('Lavender roof',(0.235,0.155,0.225)),('Lavender side ribbon',(0.40,0.275,0.37))]:
    material=bpy.data.materials['Nightcap | '+name]
    material.diffuse_color=(*color,1)
    node=next(n for n in material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    node.inputs['Base Color'].default_value=(*color,1)
# Curved tire carcasses and proper shadowed wheel wells are now unobstructed.
box('Front case mounting tray',(0,-2.05,2.352),(0.84,0.43,0.025),M['metal'],0.008,'Roof rack')
box('Rear generator mounting tray',(-0.34,2.04,2.345),(1.02,0.53,0.03),M['metal'],0.008,'Roof rack')
checkpoint('05 wheel-floor relief, roof spacing and plum color correction')



# Trim sill plates and traction ribs to the same wheel envelope as the doors.
for o in list(bpy.data.objects):
    if 'metal sill' in o.name or 'sill groove' in o.name:
        for m in list(o.modifiers): apply(o,m)
        cut(o,cyl('Sill wheel clearance',(0,AXLES[0],0.365),0.454,W+0.8,None,'X'))
        if len(o.data.vertices)==0:
            mesh=o.data; bpy.data.objects.remove(o,do_unlink=True)
            if mesh.users==0: bpy.data.meshes.remove(mesh)
# Automotive paint is a dielectric coating, rather than colored bare metal.
for key in ('Faded plum paint','Charcoal plum window band','Lavender roof','Lavender side ribbon','Dark plum armor'):
    material=bpy.data.materials['Nightcap | '+key]
    node=next(n for n in material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    node.inputs['Metallic'].default_value=0.03
    node.inputs['Roughness'].default_value=0.46 if key!='Lavender roof' else 0.53
    if node.inputs.get('Coat Weight'): node.inputs['Coat Weight'].default_value=0.12
metal=bpy.data.materials['Nightcap | Satin dark steel']
node=next(n for n in metal.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
node.inputs['Base Color'].default_value=(0.065,0.068,0.075,1)
metal.diffuse_color=(0.065,0.068,0.075,1)
# Additional close-view cameras without disturbing the review views.
for name,loc,target,lens in [('Front close detail',(3.0,-5.6,2.5),(0,F+0.15,1.0),65),('Roof close detail',(4.1,0.8,5.8),(0,0,2.4),50),('Rear entry detail',(-3.1,5.2,2.4),(-0.2,R,1.3),55)]:
    data=bpy.data.cameras.new(name); data.lens=lens
    o=bpy.data.objects.new(name,data); collection('Studio').objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
S.camera=bpy.data.objects['Front review']
S.camera.data.type='PERSP'; S.camera.data.lens=55
S.cycles.samples=96
S.render.resolution_x=1920; S.render.resolution_y=1440
S['stage']='Detailed dark variant first Blender review; render and geometry inspection'
checkpoint('06 corrected sills, physically painted finishes and detail cameras')



# Correct smooth closed tire normals, including the shared geometry of the spare.
import bmesh
seen=set()
for o in bpy.data.objects:
    if o.type=='MESH' and 'tire carcass' in o.name and o.data.name not in seen:
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(o.data); bm.free()
        seen.add(o.data.name)
# Seat mounting shoes against the actual curved roof shoulder.
for o in bpy.data.objects:
    if o.name.startswith('Roof mounting shoe'): o.location.z+=0.085
    if o.name.startswith('Rack shoe bolt'): o.location.z+=0.085
    if o.name.startswith('Roof rack short stanchion'):
        o.location.z=2.2725
        o.scale.z*=0.5
root=bpy.data.objects.new('65 Cortado Nightcap',None)
collection('Assembly').objects.link(root)
for c in bpy.data.collections:
    if c.name.startswith('Nightcap | ') and c.name not in ('Nightcap | Studio','Nightcap | Assembly'):
        for o in c.objects:
            if o!=root and o.parent is None: o.parent=root
S.camera=bpy.data.objects['Front review']
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        a.spaces.active.show_region_ui=False
        a.spaces.active.shading.type='MATERIAL'
        available=[l.name for l in bpy.context.preferences.studio_lights if l.type=='WORLD']
        if 'studio.exr' in available: a.spaces.active.shading.studio_light='studio.exr'
        a.spaces.active.region_3d.view_perspective='CAMERA'
        a.spaces.active.region_3d.view_camera_zoom=10
checkpoint('07 normals, roof mounts and final assembly organization')



# Keep the rear ladder clear of the circular lamps without moving original lamp positions.
rails=[o for o in bpy.data.objects if o.name.startswith('Rear ladder rail')]
for o in rails:
    x=o.data.splines[0].points[0].co.x
    newx=-1.22 if x<-0.9 else -0.885
    for spline in o.data.splines:
        for p in spline.points: p.co.x=newx
rungs=[o for o in bpy.data.objects if o.name.startswith('Ladder rung')]
for i,o in enumerate(rungs):
    o.location.x=(-1.22-0.885)/2
    o.location.z=0.31+i*0.24
    o.scale.z*=0.335/0.37
for z in (0.50,1.94):
    tube('Ladder offset mounting bracket',[(-1.12,R+0.035,z),(-1.22,R+0.12,z),(-1.22,R+0.20,z)],0.012,M['metal'],'Roof rack')
checkpoint('08 first review hardware clearance complete')



# A new saved version preserves the complete previous review before recoloring.
bpy.ops.wm.save_as_mainfile(filepath=OUT+'Cortado_Nightcap_HD.blend')
charcoal=mat('Roof equipment charcoal',(0.040,0.045,0.052),0.08,0.58)
lidgray=mat('Roof equipment slate lids',(0.064,0.069,0.078),0.10,0.52)
def assign_material(obj,material):
    obj.data.materials.clear()
    obj.data.materials.append(material)
changed=[]
for o in bpy.data.objects:
    if o.type!='MESH': continue
    name=o.name
    is_case=name.startswith(('Front utility case','Right rear case','Stowed rear generator case'))
    if is_case and ('molded body' in name or ' lid' in name):
        assign_material(o,lidgray if ' lid' in name else charcoal); changed.append(name)
    if name=='Vintage A/C shroud':
        assign_material(o,charcoal); changed.append(name)
    if 'solar panel aluminum frame' in name:
        assign_material(o,charcoal); changed.append(name)
# Powder-coated rack rails and stanchions contrast with bright fasteners.
for o in collection('Roof rack').objects:
    if o.type in ('MESH','CURVE') and o.name.startswith(('Roof rack','Roof mounting shoe','Roof mounting tray')):
        assign_material(o,charcoal); changed.append(o.name)
dish=bpy.data.objects.get('Satellite reflector dish')
if dish:
    dish.data.materials.append(charcoal)
    for m in dish.modifiers:
        if m.type=='SOLIDIFY': m.material_offset=1; m.material_offset_rim=1
    changed.append(dish.name+' backside')
S.camera=bpy.data.objects['Front review']
S['roof_contrast_revision']='Dark grey HVAC, case bodies/lids, solar frames and rack; lavender roof, blue cells and beige canvas retained.'
S['previous_review']='nightcap-hd-v001'
checkpoint('09 dark grey roof equipment contrast')
print({'recolored_items':len(changed),'groups':'cases, HVAC, solar frames, rack, dish backside'})



# Final close-view shading cleanup: rounded shrouds and molded lids should not
# show flat bevel facets in the high-resolution roof render.
targets=[]
for o in bpy.data.objects:
    if o.type!='MESH': continue
    if o.name in ('Crowned roof and rounded shoulders','Vintage A/C shroud') or (o.name.startswith(('Front utility case','Right rear case','Stowed rear generator case')) and ('molded body' in o.name or ' lid' in o.name)):
        for p in o.data.polygons: p.use_smooth=True
        for m in o.modifiers:
            if m.type=='BEVEL':
                m.segments=8
                m.harden_normals=True
        wn=o.modifiers.new('Weighted surface normals','WEIGHTED_NORMAL')
        wn.keep_sharp=True
        wn.weight=50
        targets.append(o.name)
for name,color in [('Roof equipment charcoal',(0.015,0.018,0.023)),('Roof equipment slate lids',(0.027,0.032,0.039))]:
    material=bpy.data.materials['Nightcap | '+name]
    material.diffuse_color=(*color,1)
    node=next(n for n in material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    node.inputs['Base Color'].default_value=(*color,1)
S.camera=bpy.data.objects['Front review']
S['stage']='Dark grey roof contrast and close-view smoothing complete'
bpy.ops.wm.save_as_mainfile(filepath=OUT+'Cortado_Nightcap_HD.blend')
print({'smoothed_components':len(targets),'file':bpy.data.filepath})



removed=[]
for o in list(bpy.data.objects):
    name=o.name
    corner=name.startswith(('Separate side corner light ','Corner window cage','Corner louver'))
    old_cab=name.startswith(('Driver cab door ','Passenger cab door ')) or name in ('Driver separate cab door','Passenger separate cab door','Driver upper paint section','Passenger upper paint section','Driver door waist stripe','Passenger door waist stripe','Driver vent window divider','Passenger vent window divider')
    if corner or old_cab:
        removed.append(name)
        bpy.data.objects.remove(o,do_unlink=True)
shell=bpy.data.objects['Cortado welded body shell']
for m in list(shell.modifiers): apply(shell,m)
new_width=1.22
window_y=F+0.70
for side in (-1,1):
    tag='Driver' if side==1 else 'Passenger'
    # The wider door aperture absorbs the old quarter light and intervening pillar.
    # Cutter stays outside the separate frontal windscreen and its A-pillar.
    cut(shell,box(tag+' enlarged doorway cutter',(side*W/2,F+0.7425,1.185),(0.26,1.405,1.72),None,0.025))
    panel=box(tag+' separate cab door',(side*(W/2+0.004),F+0.74,1.185),(0.033,1.37,1.678),M['plum'],0.025,'Doors')
    for m in list(panel.modifiers): apply(panel,m)
    cut(panel,cyl('Wider door wheel relief',(0,AXLES[0],0.365),0.448,W+0.7,None,'X'))
    cut(panel,box('Continuous cab glass opening',(side*W/2,window_y,1.64),(0.26,new_width,0.67),None,0.055))
    upper=box(tag+' upper paint section',(side*(W/2+0.023),F+0.74,1.598),(0.008,1.353,0.862),M['upper'],0.003,'Doors')
    for m in list(upper.modifiers): apply(upper,m)
    cut(upper,box('Upper continuous glass opening',(side*W/2,window_y,1.64),(0.26,new_width,0.67),None,0.055))
    window(tag+' cab door',(side*(W/2+0.033),window_y,1.64),new_width,0.67)
    box(tag+' door waist stripe',(side*(W/2+0.026),F+0.74,1.13),(0.009,1.352,0.058),M['cream'],0.003,'Doors')
    # Two lower hinges now sit on the enlarged door's leading jamb, not in the glass.
    for o in list(bpy.data.objects):
        if o.name.startswith((tag+' hinge barrel',tag+' hinge leaf',tag+' hinge bolt')):
            if o.location.z>1.30:
                bpy.data.objects.remove(o,do_unlink=True)
            else:
                o.location.y-=0.253
    mirror=bpy.data.objects.get(tag+' mirror arm')
    if mirror:
        mirror.data.splines[0].points[0].co.z=1.23
        mirror.data.splines[0].points[1].co.z=1.31
bevel(shell,0.002,3)
root=bpy.data.objects.get('65 Cortado Nightcap')
for c in bpy.data.collections:
    if c.name.startswith('Nightcap | ') and c.name not in ('Nightcap | Studio','Nightcap | Assembly'):
        for o in c.objects:
            if o!=root and o.parent is None: o.parent=root
S['cab_window_revision']='Both narrow side quarter lights and cages removed. Main cab panes expanded forward to 1.22 m; no internal divider.'
S['cab_window_dimensions_m']='width 1.22, height 0.67, Y center F+0.70; lower leading door jamb extended and hinges below glass.'
# Add a dedicated view of the revised pane for inspection.
name='Wide cab window detail'
data=bpy.data.cameras.new(name); data.lens=62
camera=bpy.data.objects.new(name,data); collection('Studio').objects.link(camera)
camera.location=(3.8,-4.2,2.4)
camera.rotation_euler=(Vector((W/2,F+0.73,1.53))-camera.location).to_track_quat('-Z','Y').to_euler()
S.camera=bpy.data.objects['Front review']
checkpoint('10 continuous cab side windows on both sides')
print({'removed_old_window_parts':len(removed),'new_main_window_width_m':new_width,'previous_width_m':0.88})



# Rebuild the widened doors as genuine curved corner panels, not flat plates.
# This mates their leading jambs to the existing rounded, raked body shell.
def body_section(z):
    t=max(0.0,min(1.0,(z-1.16)/0.88))
    return W/2-0.010*t,F+0.12*t
def side_x(y,z):
    half,front=body_section(z)
    dy=max(0.0,min(0.14,y-front))
    if dy>=0.14: return half
    return half-0.14+math.sqrt(max(0.0,0.14**2-(0.14-dy)**2))
def glass_y(y,z):
    # A gently raked leading edge follows the front body, while the rear edge stays fixed.
    low=1.305; high=1.975
    lead=F+0.09+0.08*max(0.0,min(1.0,(z-low)/(high-low)))
    return lead+(y-(F+0.09))/(1.22)*(F+1.31-lead)
def cab_window_cutter(side):
    contour=[(glass_y(F+0.70+u,1.64+v),1.64+v) for u,v in rr(1.22,0.67,0.055,16)]
    n=len(contour)
    verts=[(side*x,y,z) for x in (1.00,1.40) for y,z in contour]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    o=objmesh('Raked continuous window cutter',verts,faces,None)
    if side<0:
        for p in o.data.polygons: p.flip()
    return o
def continuous_glass(side,tag):
    width=1.202; height=0.652; rad=0.050
    rows=41; cols=57; verts=[]
    for depth in (-0.0045,0.0045):
        for j in range(rows):
            z=1.64-height/2+height*j/(rows-1)
            v=abs(z-1.64)
            inset=0.0
            if v>height/2-rad:
                d=v-(height/2-rad)
                inset=rad-math.sqrt(max(0.0,rad*rad-d*d))
            left=F+0.70-width/2+inset; right=F+0.70+width/2-inset
            for i in range(cols):
                y=glass_y(left+(right-left)*i/(cols-1),z)
                verts.append((side*(side_x(y,z)+0.033+depth),y,z))
    plane=rows*cols; faces=[]
    for j in range(rows-1):
        for i in range(cols-1):
            a=j*cols+i
            faces.append((a,a+1,a+cols+1,a+cols))
            faces.append((a+plane,a+cols+plane,a+cols+1+plane,a+1+plane))
    border=list(range(cols))+[j*cols+cols-1 for j in range(1,rows)]+list(reversed(range((rows-1)*cols,(rows)*cols-1)))+[j*cols for j in reversed(range(1,rows-1))]
    for i,a in enumerate(border):
        b=border[(i+1)%len(border)]
        faces.append((a,b,b+plane,a+plane))
    o=objmesh(tag+' cab door glass',verts,faces,M['glass'],'Glass')
    import bmesh
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth=True
for o in list(bpy.data.objects):
    if o.name.startswith(('Driver cab door ','Passenger cab door ','Driver hinge ','Passenger hinge ')) or o.name in ('Driver separate cab door','Passenger separate cab door','Driver upper paint section','Passenger upper paint section','Driver door waist stripe','Passenger door waist stripe'):
        bpy.data.objects.remove(o,do_unlink=True)
for side in (-1,1):
    tag='Driver' if side==1 else 'Passenger'
    levels=(0.346,1.10,1.16,2.024)
    rings=[]
    arc_steps=24
    for z in levels:
        half,front=body_section(z)
        center_x=half-0.14
        angle=math.acos(max(-1.0,min(1.0,(1.038-center_x)/0.14)))
        outer=[];inner=[]
        for i in range(arc_steps+1):
            a=angle*(1-i/arc_steps)
            outer.append((side*(center_x+0.14*math.cos(a)+0.004),front+0.14-0.14*math.sin(a),z))
            inner.append((side*(center_x+0.107*math.cos(a)+0.004),front+0.14-0.107*math.sin(a),z))
        outer.append((side*(half+0.004),F+1.425,z))
        inner.append((side*(half-0.033+0.004),F+1.425,z))
        rings.append(outer+list(reversed(inner)))
    n=len(rings[0]); verts=[v for r in rings for v in r]
    faces=[tuple(reversed(range(n)))]
    for k in range(len(rings)-1):
        faces.extend((k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for i in range(n))
    faces.append(tuple(range((len(rings)-1)*n,len(rings)*n)))
    panel=objmesh(tag+' separate cab door',verts,faces,M['plum'],'Doors')
    panel.data.materials.append(M['cream']);panel.data.materials.append(M['upper'])
    for p in panel.data.polygons:
        z=sum(panel.data.vertices[i].co.z for i in p.vertices)/len(p.vertices)
        p.material_index=1 if 1.10<z<1.16 else (2 if z>=1.16 else 0)
    import bmesh
    bm=bmesh.new();bm.from_mesh(panel.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(panel.data);bm.free()
    cut(panel,cyl('Curved door wheel relief',(0,AXLES[0],0.365),0.448,W+0.7,None,'X'))
    cut(panel,cab_window_cutter(side))
    bevel(panel,0.0025,3)
    continuous_glass(side,tag)
    for suffix,ww,hh,rad,thickness,material in [('rubber seal',1.22,0.67,0.055,0.016,M['rubber']),('metal trim',1.257,0.707,0.065,0.006,M['edge'])]:
        pts=[]
        for u,v in rr(ww,hh,rad,18):
            z=1.64+v;y=glass_y(F+0.70+u,z)
            pts.append((side*(side_x(y,z)+0.033),y,z))
        tube(tag+' cab door '+suffix,pts,thickness,material,'Glass',True)
    for z in (0.57,1.17):
        cyl(tag+' hinge barrel',(side*1.045,F-0.025,z),0.017,0.11,M['metal'],'Z','Doors',32)
        for dx in (-0.036,0.036):
            x=side*(1.045+dx)
            box(tag+' hinge leaf',(x,F-0.008,z),(0.065,0.018,0.068),M['metal'],0.005,'Doors')
            bolt(tag+' hinge bolt',(x,F-0.022,z),'Y',0.007,'Doors')
root=bpy.data.objects.get('65 Cortado Nightcap')
for c in bpy.data.collections:
    if c.name.startswith('Nightcap | ') and c.name not in ('Nightcap | Studio','Nightcap | Assembly'):
        for o in c.objects:
            if o!=root and o.parent is None:o.parent=root
S['cab_corner_repair']='Curved wraparound door leading surfaces follow the original raked body section; pane and seals follow the same surface. No flat-plate gap.'
checkpoint('11 closed curved cab corner and continuous widened glazing')



# A physical raised window reveal joins the curved door skin to the outboard
# glass seal, rather than leaving an air gap behind an ornamental tube.
for side in (-1,1):
    tag='Driver' if side==1 else 'Passenger'
    outlines=[]
    for ww,hh,rad,offset in [(1.257,0.707,0.065,0.004),(1.204,0.654,0.050,0.032)]:
        pts=[]
        for u,v in rr(ww,hh,rad,18):
            z=1.64+v;y=glass_y(F+0.70+u,z)
            pts.append((side*(side_x(y,z)+offset),y,z))
        outlines.append(pts)
    n=len(outlines[0]);verts=outlines[0]+outlines[1]
    faces=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    reveal=objmesh(tag+' cab window raised reveal',verts,faces,M['upper'],'Doors')
    mod=reveal.modifiers.new('Pressed reveal thickness','SOLIDIFY');mod.thickness=0.003
    bevel(reveal,0.0015,3)
    trim=bpy.data.objects[tag+' cab door metal trim']
    for spline in trim.data.splines:
        for p in spline.points:
            y,z=p.co.y,p.co.z
            p.co.x=side*(side_x(y,z)+0.010)
    # Restore the original front A-pillar strip removed by the old quarter-light
    # cutter at the raked upper corner. The new door meets it on a narrow seam.
    verts=[]
    for z in (1.16,2.04):
        half,front=body_section(z)
        verts.extend([(side*1.005,front-0.002,z),(side*1.039,front-0.002,z),(side*1.039,front+0.030,z),(side*1.005,front+0.030,z)])
    faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    pillar=objmesh(tag+' restored front A-pillar',verts,faces,M['upper'],'Body')
    import bmesh
    bm=bmesh.new();bm.from_mesh(pillar.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(pillar.data);bm.free()
    bevel(pillar,0.0015,3)
root=bpy.data.objects.get('65 Cortado Nightcap')
for o in (bpy.data.objects['Driver cab window raised reveal'],bpy.data.objects['Passenger cab window raised reveal'],bpy.data.objects['Driver restored front A-pillar'],bpy.data.objects['Passenger restored front A-pillar']):
    o.parent=root
checkpoint('12 complete corner pillar and structural window reveals')

