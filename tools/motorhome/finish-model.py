"""Finish a loaded original Nomad review with a hollow shell, cab and door poses.

Blender --background BASELINE.blend --python-exit-code 1 --python
tools/motorhome/finish-model.py -- NEW_OUTPUT_DIRECTORY
3D model authoring only. Does not export, install or modify the baseline file.
"""
import json
import hashlib
import math
from pathlib import Path
import re
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from model_geometry import ModelBuilder,model_points

OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert not OUT.exists(), 'Use a fresh output directory'
SOURCE=Path(bpy.data.filepath)
assert SOURCE.is_file(), 'Load the accepted original model review first'
NAMES=('01 Ivory Base','02 Forest Base','03 Ivory Armored','04 Forest Armored')
assert all(n in bpy.data.scenes and not bpy.data.scenes[n].get('cab_finish_review')
           and bpy.data.scenes[n].get('rear_fittings_review') for n in NAMES), 'Use the rear-review baseline, not an already finished model'
OUT.mkdir(parents=True)


def stem(obj):return re.sub(r'\.\d+$','',obj.name)
def bounds(obj):
    points=model_points(obj)
    return [(min(p[i] for p in points),max(p[i] for p in points)) for i in range(3)]
def remove(obj):bpy.data.objects.remove(obj,do_unlink=True)
def optical_material(name,color,transmission,rough):
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=0
    bs.inputs['Transmission Weight'].default_value=transmission
    bs.inputs['IOR'].default_value=1.45
    mat.diffuse_color=(*color,1)
    return mat


GLASS=optical_material('Nomad cab optical glazing',(.57,.71,.72),1,.12)
LIVING_GLASS=optical_material('Nomad living optical glazing',(.38,.46,.42),.86,.19)
LINER=optical_material('Nomad warm interior liner',(.48,.44,.35),0,.88)
UPHOLSTERY=optical_material('Nomad woven cab upholstery',(.20,.18,.13),0,.91)
FLOOR=optical_material('Nomad cabin rubber floor',(.032,.042,.035),0,.95)
CURTAIN=optical_material('Nomad interior curtain cloth',(.25,.20,.15),0,.95)


def shell(b,body,trim,dark,large):
    side_holes=[(-.92,.32,1.65,2.31),(-2.20,-1.42,1.65,2.31),
                (.415,1.085,.56,2.26),(1.45,2.65,1.57,2.43)]
    for side in (-1,1):
        b.panel('Body side shell','X',side*1.0525,.045,(-2.65,2.65,1.09,2.63),
                side_holes,body,LINER,side,'body_shell')
    b.panel('Front cab shell','Y',2.65,.05,(-1.075,1.075,1.09,2.63),
            [(-1.075,1.075,1.57,2.43)],body,LINER,1,'body_shell')
    b.panel('Rear body cap','Y',-2.6775,.055,(-1.075,1.075,1.09,2.63),
            [(-.35,.35,.59,2.33),(-.72,-.42,1.70,2.28),(.42,.72,1.70,2.28)],
            body,LINER,-1,'body_shell')
    # Floor islands and raised cab deck clear the existing road-wheel envelope.
    rear_start,rear_end=(-2.59,-.81) if large else (-2.19,-1.21)
    for lo,hi in ((-2.65,rear_start),(rear_end,1.04)):
        b.box('Living floor',(0,(lo+hi)/2,.74),(2.02,hi-lo,.04),FLOOR,role='interior_floor')
    b.box('Central rear floor',(0,(rear_start+rear_end)/2,.74),
          (1.28,rear_end-rear_start,.04),FLOOR,role='interior_floor')
    b.box('Raised cab floor',(0,1.82,1.0),(2.02,1.56,.04),FLOOR,role='interior_floor')
    b.box('Cab transition step',(0,1.10,.88),(1.9,.12,.04),FLOOR,role='interior_step')
    for side in (-1,1):
        b.box('Rear inner wheel housing',(side*.6475,(rear_start+rear_end)/2,.89),
              (.015,rear_end-rear_start,.30),LINER,role='interior_well')
        b.box('Rear wheel housing top',(side*.84,(rear_start+rear_end)/2,1.03),
              (.40,rear_end-rear_start,.04),LINER,role='interior_well')
        for y in (rear_start,rear_end):
            b.box('Rear wheel housing end',(side*.84,y,.89),(.40,.03,.30),LINER,role='interior_well')
        b.box('Cab entrance step',(side*.99,.75,.64),(.22,.59,.04),FLOOR,role='interior_step')
    b.box('Rear entrance step',(0,-2.66,.65),(.62,.18,.04),FLOOR,role='interior_step')


def cab_glazing(b,col,body,dark):
    for obj in list(col.objects):
        if obj.name.startswith(('Single continuous wraparound windshield','Windshield perimeter')):remove(obj)
    path=[(-1.105,1.45),(-1.105,2.42),(-1.085,2.57),(-1.01,2.68),
          (-.91,2.709),(.91,2.709),(1.01,2.68),(1.085,2.57),(1.105,2.42),(1.105,1.45)]
    glass=[]
    for i,(x,y) in enumerate(path):
        a=Vector(path[max(0,i-1)]);c=Vector(path[min(len(path)-1,i+1)])
        tangent=c-a;normal=Vector((tangent.y,-tangent.x)).normalized()
        glass.append((x+normal.x*.008,y+normal.y*.008))
    n=len(glass)
    pane=b.mesh('Single continuous wraparound windshield',[(x,y,z) for z in (1.59,2.41) for x,y in glass],
        [(i+n,i+n+1,i+1,i) for i in range(n-1)],GLASS,role='glazing')
    mod=pane.modifiers.new('Laminated glass depth','SOLIDIFY');mod.thickness=.006;mod.offset=-1
    for z in (1.59,2.41):
        for i in range(n-1):
            b.rod('Windshield perimeter',(glass[i][0],glass[i][1],z),
                  (glass[i+1][0],glass[i+1][1],z),.012,dark,8,role='glazing_seal')
    b.reveal('Windshield lower reveal',path,1.565,.075,.04,body)
    b.reveal('Windshield upper reveal',path,2.435,.075,.04,body)
    for side,index in ((-1,0),(1,n-1)):
        x,y=glass[index]
        b.rod('Cab glass end seal',(x,y,1.59),(x,y,2.41),.012,dark,8,role='glazing_seal')
        b.box('Cab glass end reveal',(side*1.085,1.4425,2.0),(.055,.025,.87),body,role='glazing_reveal')
    for x in (-.52,.52):
        b.rod('Wiper blade link',(x-.19,2.735,1.83),(x-.19,2.708,1.83),.006,dark,8)
        b.rod('Wiper blade',(x-.13,2.708,1.74),(x-.27,2.708,1.96),.007,dark,8)


def living_glazing(b,col,dark,armored):
    for obj in list(col.objects):
        if stem(obj) in ('Original living area window','Rear window'):
            obj.data.materials.clear();obj.data.materials.append(LIVING_GLASS)
            obj['model_role']='glazing'
    curtain=CURTAIN
    for side in (-1,1):
        for y,length in ((-.30,1.24),(-1.81,.78)):
            rect=(y-length/2-.025,y+length/2+.025,1.625,2.335)
            hole=(y-length/2+.015,y+length/2-.015,1.67,2.29)
            b.panel('Living window depth gasket','X',side*1.073,.026,rect,[hole],dark,role='window_frame')
            if armored:
                b.box('Living glazing behind barricade',(side*1.052,y,1.98),
                      (.008,length-.02,.62),LIVING_GLASS,role='glazing')
            for end in (-1,1):
                center=y+end*length*.32;span=length*.24
                verts=[]
                for z in (1.69,2.27):
                    for i in range(13):
                        verts.append((side*(1.004+.007*math.cos(i*math.pi)),center-span/2+i*span/12,z))
                drape=b.mesh('Interior folded curtain',verts,[(i,i+1,i+14,i+13) for i in range(12)],
                             curtain,role='interior_curtain')
                mod=drape.modifiers.new('Curtain cloth depth','SOLIDIFY');mod.thickness=.002
            b.rod('Interior curtain rail',(side*1.008,y-length*.52,2.325),
                  (side*1.008,y+length*.52,2.325),.008,dark,8,role='cab_fixture')


def doors(b,col,body,stripe,dark,trim,armored):
    groups={}
    for side in (-1,1):
        group='right_cab' if side>0 else 'left_cab';members=[]
        for obj in list(col.objects):
            if obj.type!='MESH':continue
            label=stem(obj);ob_side=1 if sum(bounds(obj)[0])>0 else -1
            if ob_side!=side:continue
            if label=='Cab door seam':remove(obj)
            elif obj.name.startswith(('Closed cab door gasket','Cab door belt stripe','Cab door stripe pinline',
                                      'Cab door handle','Closed cab door hinge')):
                if label in ('Cab door belt stripe','Cab door stripe pinline'):
                    for v in obj.data.vertices:v.co.x+=side*.009
                members.append(obj)
        before=set(col.objects)
        b.box('Cab door seam',(side*1.08,.75,1.41),(.045,.64,1.66),body,.005,'door_skin')
        b.box('Cab door inner card',(side*1.055,.75,1.41),(.014,.53,1.40),LINER,.012,'door_inner')
        b.box('Cab door inner armrest',(side*1.025,.75,1.30),(.06,.32,.055),dark,.012,'door_inner')
        b.box('Cab door inner pocket',(side*1.025,.75,.86),(.06,.40,.17),dark,.009,'door_inner')
        b.rod('Cab door inner pull',(side*1.031,.51,1.46),(side*1.031,.64,1.46),.012,trim,12,role='door_inner')
        for z in (.88,1.98):
            b.box('Cab hinge leaf strap',(side*1.104,1.045,z),(.012,.07,.055),trim,.003)
        members.extend(set(col.objects)-before)
        for z in (.88,1.98):
            b.rod('Cab fixed hinge pin',(side*1.117,1.077,z-.055),
                  (side*1.117,1.077,z+.055),.012,trim,12,role='hinge_pin')
        groups[group]=(members,(side*1.117,1.077*b.factor,1.41),side*75)
    members=[]
    for obj in list(col.objects):
        if obj.type!='MESH':continue
        label=stem(obj)
        if label in ('Rear door','Rear door mounting gasket'):
            remove(obj);continue
        if label in ('Rear door handle','Rear door belt stripe','Closed rear door hinge'):
            members.append(obj)
        elif obj.name.startswith(('Rear window','Rear shutter')) and abs(sum(bounds(obj)[0])/2)<.30:
            members.append(obj)
    b.panel('Rear door mounting gasket','Y',-2.708,.018,(-.35,.35,.58,2.34),
            [(-.326,.326,.605,2.315)],dark,role='door_jamb')
    before=set(col.objects)
    b.panel('Rear door','Y',-2.725,.036,(-.33,.33,.60,2.32),[(-.205,.205,1.70,2.28)],
            body,LINER,-1,'door_skin')
    b.panel('Rear door inner card','Y',-2.699,.018,(-.29,.29,.68,2.29),[(-.205,.205,1.70,2.28)],
            LINER,role='door_inner')
    b.box('Rear door inner kick panel',(0,-2.682,.88),(.50,.025,.25),dark,.007,'door_inner')
    b.rod('Rear door inner pull',(.23,-2.677,1.21),(.23,-2.677,1.35),.012,trim,12,role='door_inner')
    if armored:
        b.box('Rear door glazing behind barricade',(0,-2.747,1.99),(.41,.006,.59),
              LIVING_GLASS,role='glazing')
    members.extend(set(col.objects)-before)
    for z in (.93,2.14):
        b.rod('Rear fixed hinge pin',(-.333,-2.742,z-.06),(-.333,-2.742,z+.06),.012,trim,12,role='hinge_pin')
    groups['rear']=(members,(-.333,-2.742*b.factor,1.46),-80)
    for group,(members,hinge,angle) in groups.items():
        pivot=bpy.data.objects.new(b.collection.name+' '+group+' hinge',None)
        b.collection.objects.link(pivot);pivot.parent=b.root;pivot.location=hinge
        pivot['door_group']=group;pivot['open_angle_deg']=angle
        for obj in set(members):
            for vertex in obj.data.vertices:vertex.co-=Vector(hinge)
            obj.parent=pivot;obj['door_group']=group
        for frame,degrees in ((1,0),(40,angle)):
            pivot.rotation_euler.z=math.radians(degrees)
            pivot.keyframe_insert(data_path='rotation_euler',index=2,frame=frame)
        pivot.rotation_euler.z=0


def torus(b,name,center,axis,radius,tube,mat):
    center,axis=Vector(center),Vector(axis).normalized()
    u=Vector((1,0,0));v=axis.cross(u).normalized()
    verts=[]
    for i in range(32):
        radial=u*math.cos(i*math.tau/32)+v*math.sin(i*math.tau/32)
        for j in range(8):
            verts.append(tuple(center+radial*(radius+tube*math.cos(j*math.tau/8))+axis*tube*math.sin(j*math.tau/8)))
    return b.mesh(name,verts,[(i*8+j,i*8+(j+1)%8,((i+1)%32)*8+(j+1)%8,((i+1)%32)*8+j)
                             for i in range(32) for j in range(8)],mat,True,'cab_fixture')


def cab_interior(b,dark,trim):
    amber=bpy.data.materials['Amber marker lenses']
    red=bpy.data.materials['Rear lamp lenses']
    for side in (-1,1):
        x=side*.54
        b.rod('Seat pedestal',(x,1.65,1.02),(x,1.65,1.23),.065,trim,16,role='cab_fixture')
        b.box('Seat base frame',(x,1.65,1.215),(.46,.45,.04),dark,.012,'cab_fixture')
        b.box('Seat cushion',(x,1.65,1.28),(.46,.47,.11),UPHOLSTERY,.035,'cab_fixture')
        b.box('Seat back',(x,1.395,1.59),(.46,.12,.58),UPHOLSTERY,.035,'cab_fixture')
        b.box('Seat headrest',(x,1.385,1.99),(.30,.12,.16),UPHOLSTERY,.025,'cab_fixture')
        for dx in (-.09,.09):
            b.rod('Headrest post',(x+dx,1.385,1.84),(x+dx,1.385,1.96),.010,trim,10,role='cab_fixture')
        for dx in (-.25,.25):
            b.rod('Seat armrest bracket',(x+dx,1.57,1.28),(x+dx,1.57,1.44),.012,trim,10,role='cab_fixture')
            b.box('Seat armrest',(x+dx,1.57,1.44),(.045,.30,.05),dark,.015,'cab_fixture')
        b.box('Seat belt buckle',(side*.29,1.53,1.31),(.045,.045,.065),dark,.005,'cab_fixture')
        b.box('Seat belt release',(side*.29,1.53,1.345),(.035,.035,.008),red,role='cab_fixture')
    b.box('Dashboard',(0,2.35,1.39),(1.94,.45,.28),dark,.025,'cab_fixture')
    b.box('Instrument binnacle',(-.54,2.21,1.59),(.43,.20,.16),dark,.018,'cab_fixture')
    for i,x in enumerate((-.66,-.54,-.42)):
        b.rod('Gauge bezel',(x,2.115,1.59),(x,2.102,1.59),.043,trim,20,role='cab_fixture')
        b.rod('Gauge face',(x,2.101,1.59),(x,2.098,1.59),.035,dark,20,role='cab_fixture')
        a=(.3+i*.8)
        b.rod('Gauge needle',(x,2.094,1.59),(x+.026*math.cos(a),2.094,1.59+.026*math.sin(a)),
              .002,amber,6,role='cab_fixture')
    center=Vector((-.54,2.04*b.factor,1.62));axis=Vector((0,-.8,.6))
    torus(b,'Steering wheel rim',center,axis,.17,.012,dark)
    u=Vector((1,0,0));v=axis.cross(u).normalized()
    for i in range(3):
        a=i*math.tau/3
        b.rod('Steering wheel spoke',center,center+(u*math.cos(a)+v*math.sin(a))*.16,.012,trim,10,True,'cab_fixture')
    b.rod('Steering wheel boss',center-axis*.022,center+axis*.022,.043,dark,16,True,'cab_fixture')
    b.rod('Steering column',(-.54,2.24,1.40),(-.54,2.04,1.62),.025,dark,16,role='cab_fixture')
    for x in (-.73,.73):
        b.box('Dashboard vent',(x,2.38,1.534),(.30,.15,.008),trim,role='cab_fixture')
        for i in range(5):
            b.box('Dashboard vent slot',(x-.12+i*.06,2.38,1.540),(.032,.12,.004),dark,role='cab_fixture')
    b.box('Radio surround',(0,2.117,1.41),(.29,.014,.10),trim,.004,'cab_fixture')
    b.box('Radio face',(0,2.107,1.41),(.25,.01,.07),dark,role='cab_fixture')
    for x in (-.102,.102):
        b.rod('Radio knob',(x,2.10,1.41),(x,2.085,1.41),.015,trim,12,role='cab_fixture')
    b.box('Glovebox seam',(.54,2.117,1.38),(.49,.012,.16),trim,.004,'cab_fixture')
    b.box('Glovebox face',(.54,2.108,1.38),(.47,.012,.14),dark,.004,'cab_fixture')
    b.box('Glovebox pull',(.54,2.097,1.42),(.08,.014,.017),trim,role='cab_fixture')
    for x in (-.64,-.45):
        b.rod('Pedal stem',(x,2.42,1.25),(x,2.25,1.12),.010,trim,10,role='cab_fixture')
        b.box('Pedal pad',(x,2.25,1.12),(.07,.11,.025),dark,.008,'cab_fixture')
    b.rod('Gear lever',(-.13,1.99,1.02),(-.16,1.94,1.47),.012,trim,12,role='cab_fixture')
    b.box('Gear knob',(-.16,1.94,1.49),(.065,.065,.065),dark,.025,'cab_fixture')


def spare_finish(b,col,dark,trim):
    if not any(stem(o)=='Roof spare tire' for o in col.objects):return
    center=Vector((.085,-1.44*b.factor,0))
    for obj in list(col.objects):
        if obj.name.startswith(('Roof spare tire','Spare wheel hub','Spare cradle')):
            remove(obj)
        elif obj.name.startswith(('Spare retaining','Spare hold-down')):
            for v in obj.data.vertices:
                v.co.x+=.235;v.co.y+=.14*b.factor
            obj['rigid_roof_center_y']=-1.44
        elif obj.name.startswith(('Dish pedestal','Small conventional satellite dish','Dish receiver')):
            for v in obj.data.vertices:
                v.co.x+=.075
                if stem(obj)=='Dish pedestal foot':v.co.x+=.03 if v.co.x>.725 else -.03
    b.box('Spare cradle',(.085,-1.44,2.86),(.50,.42,.10),bpy.data.materials['Graphite steel armor'],role='spare_mount')
    profile=[(.19,2.91),(.29,2.91),(.32,2.935),(.32,3.095),(.29,3.12),(.19,3.12)]
    verts=[tuple(center+Vector((r*math.cos(i*math.tau/32),r*math.sin(i*math.tau/32),z)))
           for r,z in profile for i in range(32)]
    faces=[(j*32+i,j*32+(i+1)%32,((j+1)%len(profile))*32+(i+1)%32,((j+1)%len(profile))*32+i)
           for j in range(len(profile)) for i in range(32)]
    b.mesh('Roof spare tire',verts,faces,bpy.data.materials['Tire rubber'],True,'spare_tire')
    # Six actual vent apertures in a watertight polar steel-rim mesh.
    radii=(.075,.115,.185,.225);count=48
    cells={(i,j) for i in range(3) for j in range(count) if not (i==1 and j%8 in (0,7))}
    rv,rf,indices=[],[],{}
    def vertex(layer,i,j):
        j%=count;key=(layer,i,j)
        if key not in indices:
            a=j*math.tau/count;indices[key]=len(rv)
            rv.append(tuple(center+Vector((radii[i]*math.cos(a),radii[i]*math.sin(a),3.12+layer*.02))))
        return indices[key]
    for i,j in sorted(cells):
        for layer in (0,1):
            rf.append((vertex(layer,i,j),vertex(layer,i+1,j),vertex(layer,i+1,j+1),vertex(layer,i,j+1)))
        for neighbor,edge in [((i-1,j),((i,j),(i,j+1))),((i+1,j),((i+1,j+1),(i+1,j))),
                              ((i,(j-1)%count),((i+1,j),(i,j))),((i,(j+1)%count),((i,j+1),(i+1,j+1)))]:
            if neighbor not in cells:
                (a,c),(d,e)=edge
                rf.append((vertex(0,a,c),vertex(0,d,e),vertex(1,d,e),vertex(1,a,c)))
    rim=b.mesh('Spare wheel hub',rv,rf,bpy.data.materials['Period steel rims'],True,'spare_rim')
    bevel=rim.modifiers.new('Pressed rim edges','BEVEL');bevel.width=.002;bevel.segments=1
    for row,z in enumerate((2.965,3.055)):
        for i in range(32):
            angle=(i+row*.5)*math.tau/32
            radial=Vector((math.cos(angle),math.sin(angle),0));tangent=Vector((-math.sin(angle),math.cos(angle),0))
            mid=center+radial*.321+Vector((0,0,z))
            vs=[tuple(mid+radial*dr+tangent*dt+Vector((0,0,dz)))
                for dr,dt,dz in ((-.005,-.0225,-.0275),(-.005,-.0225,.0275),(-.005,.0225,-.0275),(-.005,.0225,.0275),
                                 (.005,-.0225,-.0275),(.005,-.0225,.0275),(.005,.0225,-.0275),(.005,.0225,.0275))]
            b.mesh('Spare tread block',vs,[(0,2,6,4),(1,5,7,3),(0,4,5,1),(2,3,7,6),(0,1,3,2),(4,6,7,5)],
                   dark,True,'spare_tread')
    for i in range(6):
        a=i*math.tau/6
        p=center+Vector((.09*math.cos(a),.09*math.sin(a),3.142))
        b.rod('Spare rim lug',p,p+Vector((0,0,.013)),.011,trim,6,True,'spare_rim')


def inspection_camera(scene,root,label,position,target,lens=None,scale=None):
    data=bpy.data.cameras.new(scene.name+' '+label)
    if scale is not None:data.type='ORTHO';data.ortho_scale=scale
    else:data.type='PERSP';data.lens=lens
    camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera)
    camera.location=root.location+Vector(position)
    camera.rotation_euler=(root.location+Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()


for name in NAMES:
    scene=bpy.data.scenes[name]
    assert scene.get('rear_fittings_review') and scene.get('wheel_review'), 'Use the current rear/wheel review'
    col=bpy.data.collections[name]
    root=next(o for o in col.objects if o.type=='EMPTY' and o.parent is None)
    large=bool(scene.get('large_review'));factor=1.18 if large else 1
    b=ModelBuilder(col,root,factor)
    body=next(o for o in col.objects if stem(o)=='Flat upper body').data.materials[0]
    stripe=next(o for o in col.objects if stem(o)=='Horizontal belt stripe').data.materials[0]
    dark=bpy.data.materials['Rubber seals'];trim=bpy.data.materials['Brushed dull aluminium']
    for obj in list(col.objects):
        if obj.type!='MESH':continue
        label=stem(obj)
        if label in ('Flat upper body','Rear body cap'):
            remove(obj)
        elif label=='Lower body panel':
            old=bounds(obj);side=1 if sum(old[0])>0 else -1
            rect=(old[1][0]/factor,old[1][1]/factor,old[2][0],old[2][1])
            remove(obj)
            b.panel(label,'X',side*1.04,.07,rect,[(.415,1.085,.56,2.26)],body,LINER,side,'body_shell')
        elif label in ('Horizontal belt stripe','Stripe pinline'):
            old=bounds(obj);side=1 if sum(old[0])>0 else -1
            material=obj.data.materials[0];center=sum(old[0])/2;thick=old[0][1]-old[0][0]
            remove(obj)
            b.panel(label,'X',center,thick,(-2.65,2.65,old[2][0],old[2][1]),
                    [(.415,1.085,.5,2.4)],material,role='body_stripe')
        elif label in ('Front/rear lower body','Front/rear belt stripe') and sum(bounds(obj)[1])<0:
            old=bounds(obj);material=obj.data.materials[0]
            center=sum(old[1])/2/factor;thick=(old[1][1]-old[1][0])/factor
            remove(obj)
            b.panel(label,'Y',center,thick,(old[0][0],old[0][1],old[2][0],old[2][1]),
                    [(-.35,.35,.59,2.33)],material,LINER if label=='Front/rear lower body' else None,-1,'body_shell')
    shell(b,body,trim,dark,large)
    cab_glazing(b,col,body,dark)
    living_glazing(b,col,dark,'Armored' in name)
    cab_interior(b,dark,trim)
    doors(b,col,body,stripe,dark,trim,'Armored' in name)
    spare_finish(b,col,dark,trim)
    scene['cab_finish_review']=True
    scene['closed_door_frame']=1;scene['open_door_frame']=40
    scene.frame_end=40;scene.frame_set(1)
    scene.cycles.samples=32
    col['finish_status']='3D exterior and cab finishing review; native integration separate'
    inspection_camera(scene,root,'Cab interior',(0,1.25*factor,2.28),(0,2.30*factor,1.39),lens=18)
    inspection_camera(scene,root,'Roof cargo',(.085,-1.44*factor,8),(.085,-1.44*factor,3),scale=2.65)

bpy.context.window.scene=bpy.data.scenes['01 Ivory Base']
filename='Nomad_Large_Motorhome_Finished_Review.blend' if large else 'Nomad_Block_Camper_Finished_Review.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/filename))
(OUT/'source.json').write_text(json.dumps({'source':str(SOURCE),'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
    'review':filename,'scope':'3D model only','door_frames':{'closed':1,'open':40}},indent=2)+'\n')
print('Saved finished exterior/cab review; native payload unchanged')
