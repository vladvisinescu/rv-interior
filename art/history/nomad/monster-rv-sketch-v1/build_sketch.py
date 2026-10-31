"""Original exterior-only Blender sketch; no game export or installation."""
from pathlib import Path
import math
import json
import bpy
from mathutils import Vector, Quaternion

OUT = Path(__file__).resolve().parent
scene = bpy.context.scene
scene.name = 'Compact six-wheel RV - exterior sketch v1'
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)

def mat(name, color, metallic=0, roughness=.75):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Metallic'].default_value = metallic
    p.inputs['Roughness'].default_value = roughness
    return m

green = mat('Faded forest green', (.085,.13,.105))
ivory = mat('Aged camper ivory', (.65,.60,.48))
stripe = mat('Muted green stripes', (.19,.24,.18))
rubber = mat('Charcoal tire rubber', (.035,.041,.038))
tread = mat('Raised tread', (.055,.063,.054))
steel = mat('Dull steel', (.25,.27,.25), .55)
dark = mat('Frame and seams', (.045,.055,.05), .25)
glass = mat('Smoked cab glass', (.085,.135,.15), .25, .3)
amber = mat('Amber lenses', (.75,.29,.035), .15)
red = mat('Rear red lenses', (.45,.035,.025), .1)
lamp = mat('Headlamp lens', (.67,.70,.62), .25, .3)
generator_red = mat('Generator red tank', (.42,.08,.045))
olive = mat('Olive fuel cans', (.22,.24,.12))
ground = mat('Studio slate', (.13,.15,.145))

groups = {}
for name in ['01 Chassis', '02 Cab', '03 Camper - windowless', '04 Six wheels', '05 Rear equipment', '06 Review setup']:
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    groups[name] = c
active_group = groups['01 Chassis']

def move(obj, name, material):
    obj.name = name
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    active_group.objects.link(obj)
    if material:
        obj.data.materials.append(material)
    return obj

def box(name, pos, size, material, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    obj = move(bpy.context.object, name, material)
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        m = obj.modifiers.new('Small practical edge chamfer', 'BEVEL')
        m.width = bevel
        m.segments = 1
    return obj

def cyl(name, pos, radius, depth, material, axis='Z', vertices=20):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=pos)
    obj = move(bpy.context.object, name, material)
    if axis == 'X':
        obj.rotation_euler[1] = math.pi/2
    elif axis == 'Y':
        obj.rotation_euler[0] = math.pi/2
    return obj

def quad(name, verts, material):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], [(0,1,2,3)])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    active_group.objects.link(obj)
    obj.data.materials.append(material)
    return obj

def bar(name, a, b, radius=.025, material=steel):
    a,b = Vector(a),Vector(b)
    obj = cyl(name, (a+b)/2, radius, (b-a).length, material, vertices=8)
    obj.rotation_euler = (b-a).to_track_quat('Z','Y').to_euler()
    return obj

# Simple sturdy ladder frame and visible three-axle arrangement.
for x in [-.83,.83]:
    box('Longitudinal chassis rail', (x,.45,1.02), (.14,5.75,.22), dark)
for y in [-1.45,1.25,2.62]:
    cyl('Axle', (0,y,.65), .085, 2.7, dark, 'X', 12)
    box('Differential housing', (0,y,.65), (.38,.32,.3), dark,.06)
    for x in [-.83,.83]:
        box('Leaf spring pack', (x,y,.85), (.13,.85,.07), steel)
box('Fuel tank', (-.98,-.12,.97), (.48,.65,.39), dark,.05)

active_group = groups['04 Six wheels']
wheel_centres = []
def wheel(name, pos, axis='X', spare=False):
    x,y,z = pos
    cyl(name+' tire', pos, .63, .43, rubber, axis, 24)
    for side in [-1,1]:
        if axis == 'X':
            p = (x+side*.222,y,z)
        else:
            p = (x,y+side*.222,z)
        cyl(name+' rim', p, .31,.025,steel,axis,16)
        cyl(name+' hub', p, .12,.07,dark,axis,12)
        for i in range(6):
            angle = math.tau*i/6
            if axis == 'X':
                hp=(p[0]+side*.018,y+math.sin(angle)*.225,z+math.cos(angle)*.225)
            else:
                hp=(x+math.sin(angle)*.225,p[1]+side*.018,z+math.cos(angle)*.225)
            cyl(name+' rim recess',hp,.045,.009,dark,axis,8)
    for i in range(24):
        angle = math.tau*i/24
        for side in [-1,1]:
            if axis == 'X':
                p=(x+side*.112,y+math.sin(angle)*.61,z+math.cos(angle)*.61)
                o=box(name+' tread block',p,(.2,.14,.085),tread,.012)
                o.rotation_euler[0]=-angle
            else:
                p=(x+math.sin(angle)*.61,y+side*.112,z+math.cos(angle)*.61)
                o=box(name+' tread block',p,(.14,.2,.085),tread,.012)
                o.rotation_euler[1]=angle
    if not spare:
        wheel_centres.append(list(pos))

for axle,y in enumerate([-1.45,1.25,2.62]):
    for side in [-1,1]:
        wheel('Axle %s %s'%(axle+1,'left' if side<0 else 'right'),(side*1.27,y,.65))

active_group = groups['02 Cab']
box('Short cab-over lower body',(0,-1.43,1.63),(2.42,1.83,.63),green,.075)
box('Cab upper shell',(0,-1.34,2.24),(2.38,1.60,1.08),green,.07)
box('Cab roof',(0,-1.32,2.82),(2.47,1.73,.12),green,.045)
box('Windshield rubber surround',(0,-2.155,2.34),(2.18,.035,.72),dark,.035)
for x in [-.54,.54]:
    box('Split cab windshield',(x,-2.18,2.35),(1.04,.025,.62),glass,.02)
    bar('Windshield wiper',(x-.28,-2.205,2.08),(x+.12,-2.205,2.19),.012,dark)
box('Grille surround',(0,-2.375,1.61),(1.30,.035,.43),steel,.02)
box('Dark grille',(0,-2.40,1.61),(1.18,.025,.34),dark)
for z in [1.49,1.60,1.71]:
    box('Grille horizontal slat',(0,-2.42,z),(1.14,.022,.025),steel)
box('Heavy front bumper',(0,-2.43,1.01),(2.58,.23,.27),steel,.04)
box('Front number plate',(0,-2.56,1.01),(.43,.02,.16),ivory)
for side in [-1,1]:
    box('Headlamp',(side*.95,-2.375,1.68),(.37,.045,.25),lamp,.015)
    box('Front indicator',(side*.95,-2.38,1.45),(.37,.05,.12),amber,.01)
    box('Cab side door',(side*1.217,-1.28,1.91),(.025,1.23,.85),green,.025)
    box('Cab side window rubber',(side*1.23,-1.27,2.40),(.028,1.19,.60),dark,.02)
    box('Cab side glass',(side*1.25,-1.27,2.40),(.018,1.09,.51),glass,.015)
    box('Cab door handle',(side*1.26,-.87,1.99),(.04,.18,.045),steel,.01)
    bar('Mirror support',(side*1.20,-1.95,2.15),(side*1.51,-2.06,2.22))
    box('Mirror housing',(side*1.52,-2.06,2.28),(.09,.20,.31),steel,.025)
    box('Cab wheel brow',(side*1.27,-1.45,1.35),(.46,1.39,.12),dark,.035)
    box('Cab access step',(side*1.22,-.62,1.05),(.39,.37,.09),steel,.015)
for x in [-.95,-.48,0,.48,.95]:
    box('Roof marker',(x,-2.08,2.91),(.13,.12,.055),amber,.015)

active_group = groups['03 Camper - windowless']
camper = box('Intact windowless living box',(0,1.38,2.53),(2.70,3.72,2.14),ivory,.04)
camper['interior_gameplay_target'] = '3 x 4 tiles; separate mapped room, no interior geometry in this sketch'
camper['scale_note'] = 'Exterior concept proportions; not a legal or engineering certification'
box('Camper lower frame',(0,1.38,1.43),(2.77,3.80,.15),dark,.02)
box('Roof cap',(0,1.38,3.63),(2.78,3.80,.11),ivory,.03)
for x in [-1.363,1.363]:
    for z,height in [(2.05,.105),(1.84,.055)]:
        box('Side green stripe',(x,1.38,z),(.018,3.68,height),stripe)
    box('Tandem fender top',(x,1.935,1.37),(.40,2.77,.12),dark,.04)
    for y in [.59,3.28]:
        box('Tandem fender end',(x,y,1.19),(.40,.12,.36),dark,.02)
for y in [-.495,3.255]:
    for z,height in [(2.05,.105),(1.84,.055)]:
        box('End green stripe',(0,y,z),(2.67,.018,height),stripe)
for x in [-1.36,1.36]:
    for y in [-.48,3.24]:
        box('Camper corner trim',(x,y,2.55),(.045,.045,2.08),steel)
        box('Camper amber marker',(x,y,3.43),(.06,.09,.09),amber,.01)
box('Solid camper door surround',(1.381,.04,2.39),(.025,.79,1.78),dark,.025)
box('Solid windowless camper door',(1.403,.04,2.39),(.025,.71,1.69),ivory,.015)
box('Entry door handle',(1.43,-.19,2.31),(.035,.11,.045),steel,.01)
for y in [-.27,.35]:
    for z in [1.75,2.8]:
        box('Entry hinge',(1.429,y,z),(.04,.055,.12),steel,.008)
for index,(x,z) in enumerate([(1.52,1.19),(1.75,.94)]):
    box('Folding entry tread %s'%index,(x,.04,z),(.30,.66,.075),steel,.015)
for y in [-.24,.32]:
    bar('Entry stair rail',(1.36,y,1.39),(1.87,y,.90),.023)
box('Roof vent frame',(0,1.4,3.71),(.73,.73,.075),steel,.025)
box('Roof vent lid',(0,1.4,3.76),(.61,.61,.045),dark,.015)

active_group = groups['05 Rear equipment']
box('Shallow rear utility platform',(0,3.50,1.37),(2.72,.53,.12),dark,.025)
box('Rear bumper',(0,3.80,1.15),(2.78,.17,.28),steel,.035)
for x in [-1.12,1.12]:
    box('Tail lamp black frame',(x,3.901,1.17),(.38,.028,.18),dark,.012)
    box('Red tail lamp',(x-.075,3.921,1.17),(.18,.017,.13),red,.01)
    box('Amber rear indicator',(x+.1,3.921,1.17),(.11,.017,.13),amber,.008)
box('Rear number plate',(0,3.90,1.17),(.45,.025,.16),ivory)
box('Spare mounting bracket',(-.62,3.31,2.60),(.32,.17,.80),dark)
wheel('Rear mounted spare',(-.62,3.51,2.69),axis='Y',spare=True)
for x in [.36,.82]:
    box('Secured jerry can',(x,3.42,2.65),(.37,.25,.62),olive,.04)
    bar('Jerry can handle',(x-.10,3.42,3.0),(x+.1,3.42,3.0),.034,dark)
    box('Jerry can retaining strap',(x,3.56,2.66),(.04,.035,.63),dark)
box('Rear utility box',(.58,3.43,2.10),(.94,.29,.35),steel,.025)
box('Utility box latch',(.58,3.59,2.12),(.08,.02,.09),dark)
box('Generator engine',(-.62,3.49,1.69),(.68,.35,.41),dark,.04)
cyl('Generator alternator',(-.82,3.52,1.72),.16,.29,steel,'X',12)
box('Generator fuel tank',(-.62,3.49,1.99),(.73,.38,.13),generator_red,.035)
cyl('Generator fuel cap',(-.57,3.49,2.07),.055,.035,dark,vertices=12)
for x in [-1.07,-.17]:
    for y in [3.28,3.72]:
        bar('Generator protective frame upright',(x,y,1.45),(x,y,2.08),.026,dark)
    bar('Generator carry frame',(x,3.28,2.08),(x,3.72,2.08),.026,dark)
for y in [3.28,3.72]:
    bar('Generator top crossbar',(-1.07,y,2.08),(-.17,y,2.08),.026,dark)
for x in [-1.27,1.27]:
    bar('Rack guard post',(x,3.73,1.44),(x,3.73,1.77),.028)
bar('Rack guard',(-1.27,3.73,1.77),(1.27,3.73,1.77),.025)

active_group = groups['06 Review setup']
box('Studio floor',(0,0,-.09),(200,200,.1),ground)
world = bpy.data.worlds.new('Soft grey studio')
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs['Color'].default_value = (.26,.29,.29,1)
bg.inputs['Strength'].default_value = .45
scene.world = world
def area(name,pos,power,size):
    d=bpy.data.lights.new(name,'AREA'); d.energy=power; d.shape='DISK'; d.size=size
    o=bpy.data.objects.new(name,d); active_group.objects.link(o); o.location=pos
    o.rotation_euler=(Vector((0,.5,1.3))-o.location).to_track_quat('-Z','Y').to_euler()
area('Large soft key',(2,-4,9),1900,6)
area('Soft fill',(-5,-1,5),1100,5)
area('Rear rim',(1,6,7),1700,4)
def camera(name,pos):
    d=bpy.data.cameras.new(name); d.type='ORTHO'; d.ortho_scale=9.1
    o=bpy.data.objects.new(name,d); active_group.objects.link(o); o.location=pos
    o.rotation_euler=(Vector((0,.55,1.75))-o.location).to_track_quat('-Z','Y').to_euler()
    return o
front=camera('Front three-quarter review',(8,-10,7.6))
rear=camera('Rear equipment review',(8,11,7.4))
scene.camera=front
try:
    scene.render.engine='CYCLES'
except TypeError:
    raise
scene.cycles.samples=24
scene.cycles.use_denoising=True
scene.render.resolution_x=1200
scene.render.resolution_y=1000
scene.render.resolution_percentage=100
formats=[i.identifier for i in bpy.types.ImageFormatSettings.bl_rna.properties['file_format'].enum_items]
assert 'PNG' in formats
scene.render.image_settings.file_format='PNG'
try:
    scene.view_settings.view_transform='AgX'
except TypeError:
    pass
scene['design_status']='Initial exterior sketch only; no game deployment; mapped 3x4 interior reserved'
scene['window_rule']='No camper windows; cab glazing retained'
scene['source']='Original procedural geometry created for this concept'
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            a.spaces.active.region_3d.view_distance=10
            a.spaces.active.region_3d.view_location=(0,.55,1.7)
            a.spaces.active.region_3d.view_rotation=front.rotation_euler.to_quaternion()
            a.spaces.active.region_3d.view_perspective='ORTHO'
            a.spaces.active.shading.type='MATERIAL'

assert len(wheel_centres)==6
assert len(set(p[1] for p in wheel_centres))==3
assert not any('window' in o.name.lower() for o in groups['03 Camper - windowless'].objects if o!=camper and 'windowless' not in o.name.lower())
scene.render.filepath=str(OUT/'front-three-quarter.png')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Compact_Monster_RV_Sketch_v1.blend'))
bpy.ops.render.render(write_still=True)
scene.camera=rear
scene.render.filepath=str(OUT/'rear-equipment.png')
bpy.ops.render.render(write_still=True)
(OUT/'sketch-checks.json').write_text(json.dumps({'status':'exterior sketch','wheel_count':6,'axle_count':3,'wheel_centres':wheel_centres,'camper_windows':0,'interior_target_tiles':[3,4],'interior_modeled':False,'game_exported':False},indent=2))
print('SKETCH COMPLETE', OUT)
