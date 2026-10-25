"""Original Blender review model; not a vehicle export or shipping payload.

Run Blender --background --factory-startup --python tools/motorhome/build-preview.py
-- OUTPUT_DIRECTORY. Four review scenes and a comparison scene are saved together.
No imported vehicle mesh, texture, or unrelated live Blender file is modified.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

OUT = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
LARGE = '--large' in sys.argv
WHEEL_REVIEW = '--wheel-review' in sys.argv
DETAIL_REVIEW = '--detail-review' in sys.argv
assert not (WHEEL_REVIEW and LARGE) or DETAIL_REVIEW, (
    'Larger wheel review requires --detail-review for its continuous tandem opening')
assert not DETAIL_REVIEW or WHEEL_REVIEW or LARGE, (
    'Compact detail review requires --wheel-review; use --large for the larger concept')
WHEEL_X = .84 if WHEEL_REVIEW else 1.06
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for scene in list(bpy.data.scenes)[1:]:
    bpy.data.scenes.remove(scene)


def rgba(hexcode):
    values = [int(hexcode[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(v/12.92 if v < .04045 else ((v+.055)/1.055)**2.4 for v in values)+(1,)


def material(name, color, metallic=0, rough=.65, aged=False):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = rgba(color)
    mat.use_nodes = True
    bs = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value = rgba(color)
    bs.inputs['Metallic'].default_value = metallic
    bs.inputs['Roughness'].default_value = rough
    if aged:
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        noise = nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 115
        noise.inputs['Detail'].default_value = 2
        ramp = nodes.new('ShaderNodeValToRGB')
        c = rgba(color)
        ramp.color_ramp.elements[0].position = .24
        ramp.color_ramp.elements[0].color = tuple(v*.72 for v in c[:3])+(1,)
        ramp.color_ramp.elements[1].position = .78
        ramp.color_ramp.elements[1].color = tuple(min(1, v*1.25+.015) for v in c[:3])+(1,)
        links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
        links.new(ramp.outputs['Color'], bs.inputs['Base Color'])
    return mat


M = {
    'trim': material('Brushed dull aluminium', '9c9b92', .75, .38),
    'dark': material('Rubber seals', '202322', 0, .84),
    'glass': material('Smoky panoramic cab glass', '243941', .38, .19),
    'window': material('Dark living area glazing', '394844', .22, .26),
    'tire': material('Tire rubber', '252725', 0, .93),
    'wheel': material('Period steel rims', '9b9689', .65, .45),
    'armor': material('Graphite steel armor', '424842', .65, .58),
    'bolt': material('Zinc fasteners', 'acaaa0', .8, .32),
    'roof': material('Ivory roof and AC', 'd4cbb3', .1, .72, True),
    'solar': material('Blue photovoltaic cells', '244561', .4, .28),
    'grid': material('Solar cell grid', 'a6bac1', .65, .4),
    'case': material('Olive utility cases', '515644', .1, .82),
    'brown': material('Brown travel cases', '6b5036', .05, .82),
    'canvas': material('Rolled canvas bedding', '89816a', 0, .92),
    'strap': material('Securing straps', '40372d', 0, .9),
    'lamp': material('Headlight glass', 'd8d4b8', .12, .26),
    'amber': material('Amber marker lenses', 'ba6017', .1, .32),
    'red': material('Rear lamp lenses', '971d19', .1, .33),
    'curtain': material('Faded interior curtains', '8b7964', 0, .95),
}
collection = None
root = None


def mesh(name, vertices, faces, mat):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    obj.parent = root
    if mat:
        data.materials.append(mat)
    return obj


def box(name, pos, dims, mat, bevel=0):
    signs = [(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),
             (1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]
    verts = [tuple(pos[i]+s[i]*dims[i]/2 for i in range(3)) for s in signs]
    obj = mesh(name, verts, [(0,2,6,4),(1,5,7,3),(0,4,5,1),
                             (2,3,7,6),(0,1,3,2),(4,6,7,5)], mat)
    if bevel:
        mod = obj.modifiers.new('Small manufactured edge', 'BEVEL')
        mod.width = bevel
        mod.segments = 1
    return obj


def rod(name, a, b, radius, mat, sides=12):
    a, b = Vector(a), Vector(b)
    axis = (b-a).normalized()
    u = axis.cross(Vector((0,0,1)))
    if u.length < .1:
        u = axis.cross(Vector((0,1,0)))
    u.normalize()
    v = axis.cross(u)
    points = [tuple(p+radius*(math.cos(i*2*math.pi/sides)*u+
                             math.sin(i*2*math.pi/sides)*v))
              for p in (a,b) for i in range(sides)]
    return mesh(name, points, [tuple(range(sides-1,-1,-1)),
                              tuple(range(sides,2*sides))]+
                [(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)], mat)


def outline(name, points, radius, mat, closed=True):
    pairs = list(zip(points, points[1:]))
    if closed:
        pairs.append((points[-1], points[0]))
    for i, (a,b) in enumerate(pairs):
        rod(name+str(i), a, b, radius, mat, 6)


def side_panel(name, side, y, z, length, height, mat, trim=True):
    obj = box(name, (side*1.087,y,z), (.016,length,height), mat, .008)
    if trim:
        outline(name+' trim', [(side*1.102,y-length/2,z-height/2),
            (side*1.102,y+length/2,z-height/2),
            (side*1.102,y+length/2,z+height/2),
            (side*1.102,y-length/2,z+height/2)], .013, M['trim'])
    return obj


def bolts_side(side, y, z, length, height):
    for dy in (-length*.42, length*.42):
        for dz in (-height*.39, height*.39):
            rod('Armor bolt', (side*1.11,y+dy,z+dz),
                (side*1.122,y+dy,z+dz), .014, M['bolt'], 6)


def shutter(side, y, z, length, height):
    side_panel('Closed living window barricade', side,y,z,length+.045,height+.045,M['armor'])
    for dz in (-height*.30, height*.30):
        box('Shutter cross brace',(side*1.12,y,z+dz),(.03,length+.08,.042),M['dark'])
    for dy in (-length*.38, length*.38):
        box('Shutter hinge',(side*1.14,y+dy,z+height*.44),(.045,.075,.045),M['bolt'])
    bolts_side(side,y,z,length,height)


def wheel(side, y):
    before = set(collection.objects)
    x = side*WHEEL_X
    rod('Tire', (x-side*.13,y,.40),(x+side*.13,y,.40),.365,M['tire'],24)
    rod('Rim', (x+side*.131,y,.40),(x+side*.151,y,.40),.245,M['wheel'],24)
    rod('Hub cap',(x+side*.153,y,.40),(x+side*.18,y,.40),.13,M['trim'],16)
    for i in range(6):
        a = i*math.tau/6
        yy, zz = y+.18*math.sin(a), .40+.18*math.cos(a)
        rod('Rim vent',(x+side*.153,yy,zz),(x+side*.158,yy,zz),.034,M['dark'],8)
    for i in range(24):
        a = i*math.tau/24
        for sx in (-.075,.075):
            ob = box('Tread block',(x+sx,y+.363*math.sin(a),.40+.363*math.cos(a)),
                     (.095,.055,.012),M['dark'])
            # Object geometry is already world-local: rotate about axle with a matrix.
            from mathutils import Matrix
            center = Vector((x+sx,y+.363*math.sin(a),.40+.363*math.cos(a)))
            rot = Matrix.Rotation(-a,4,'X')
            for vert in ob.data.vertices:
                vert.co = center+rot.to_3x3()@(vert.co-center)
    for obj in set(collection.objects)-before:
        obj['wheel_axle_y'] = y


def aircon():
    box('Small rooftop AC',(0,-.18,2.86),(.62,.73,.22),M['roof'],.035)
    box('AC mounting gasket',(0,-.18,2.739),(.66,.77,.025),M['dark'])
    for side in (-1,1):
        for i in range(8):
            box('AC louvre',(side*.314,-.44+i*.073,2.85),(.008,.045,.105),M['dark'])
    box('Low roof vent',(-.55,.66,2.77),(.4,.4,.075),M['roof'],.018)


def travel_case(x,y,z,sx,sy,sz,mat,canvas_load=False):
    box('Secured roof case',(x,y,z),(sx,sy,sz),mat,.025)
    if DETAIL_REVIEW:
        box('Case mounting pad',(x,y,z-sz/2-.0075),
            (sx*.65,sy*.72,.015),M['dark'])
    box('Case lid seam',(x,y,z+sz*.25),(sx+.008,sy+.008,.016),M['strap'])
    for off in (-sx*.28,sx*.28):
        if not canvas_load:
            box('Case securing strap',(x+off,y,z+sz/2+.009),(.035,sy+.015,.018),M['strap'])
        if DETAIL_REVIEW:
            for end in (-1,1):
                box('Case strap return',(x+off,y+end*(sy/2+.008),z),
                    (.035,.016,sz+.018),M['strap'])
            box('Case strap buckle',(x+off,y+sy/2+.024,z+.02),
                (min(.063,sx*.15),.018,.065),M['trim'],.003)
            box('Case buckle webbing',(x+off,y+sy/2+.035,z+.02),(.033,.006,.041),M['strap'])
    handle_width=min(.12,sx*.30) if DETAIL_REVIEW else .12
    box('Case handle',(x,y+sy/2+.012,z),(handle_width,.022,.035),M['trim'])


def secured_canvas():
    # Rest the roll on the large olive case rather than bridging unrelated gear.
    rod('Rolled canvas',(-.875,-1.13,3.325),(-.305,-1.13,3.325),.13,M['canvas'],12)
    for x in (-.59-.62*.28,-.59+.62*.28):
        box('Canvas saddle pad',(x,-1.13,3.19),(.065,.20,.01),M['dark'])
        path=[(-1.4775,3.194),(-1.263,3.194)]
        path += [(-1.13-.133*math.cos(i*math.pi/12),3.325+.133*math.sin(i*math.pi/12))
                 for i in range(13)]
        path += [(-.997,3.194),(-.7825,3.194)]
        verts=[(x+dx,y,z) for y,z in path for dx in (-.0175,.0175)]
        band=mesh('Canvas securing band',verts,
                  [(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(path)-1)],M['strap'])
        mod=band.modifiers.new('Webbing thickness','SOLIDIFY')
        mod.thickness=.004
        mod.offset=0


def roof_spare():
    before=set(collection.objects)
    rod('Roof spare tire',(-.15,-1.58,2.91),(-.15,-1.58,3.12),.32,M['tire'],24)
    if DETAIL_REVIEW:
        box('Spare cradle',(-.15,-1.58,2.86),(.22,.20,.10),M['armor'])
    rod('Spare wheel hub',(-.15,-1.58,3.12 if DETAIL_REVIEW else 3.125),
        (-.15,-1.58,3.14),.15,M['wheel'],16)
    if DETAIL_REVIEW:
        rod('Spare retaining plate',(-.15,-1.58,3.14),(-.15,-1.58,3.153),.085,M['armor'],16)
        rod('Spare retaining washer',(-.15,-1.58,3.153),(-.15,-1.58,3.158),.035,M['trim'],16)
        rod('Spare hold-down nut',(-.15,-1.58,3.158),(-.15,-1.58,3.185),.025,M['bolt'],6)
        rod('Spare hold-down stud',(-.15,-1.58,2.86),(-.15,-1.58,3.193),.012,M['trim'],12)
        for obj in set(collection.objects)-before:
            obj['rigid_roof_center_y']=-1.58
    else:
        box('Spare strap',(-.15,-1.58,3.151),(.055,.65,.02),M['strap'])


def roof_gear():
    for x in (-.98,.98):
        for y in (-2.4,-1.1,.4,1.9,2.4):
            rod('Rack foot',(x,y,2.69),(x,y,3.03 if DETAIL_REVIEW else 2.89),.025,M['armor'])
    for z in (2.80,3.03):
        outline('Rack rail',[(-1.01,-2.48,z),(-1.01,2.48,z),
                              (1.01,2.48,z),(1.01,-2.48,z)],.021,M['armor'])
    if DETAIL_REVIEW:
        # Rear crossmembers and bearers support the existing case/generator
        # positions. Keep the middle roof's AC and the forward vent clear.
        for y in (-2.28,-1.50,-.66):
            box('Rack load crossmember',(0,y,2.7925),(2.02,.04,.035),M['armor'])
            for x in (-.94,.94):
                box('Rack crossmember foot',(x,y,2.7475),(.045,.06,.055),M['armor'])
        box('Rack left load bearer',(-.75,-1.205,2.8275),(.055,2.55,.035),M['armor'])
        box('Rack right load bearer',(.65,-1.52,2.8275),(.055,1.92,.035),M['armor'])
        for y in (-.53,-.05):
            box('Utility case support bridge',(-.77,y,2.7925),(.31,.04,.035),M['armor'])
            for x in (-.89,-.65):
                box('Utility case support foot',(x,y,2.7475),(.04,.05,.055),M['armor'])
        for y in (1.05,2.12):
            box('Solar rack crossmember',(0,y,2.815),(2.02,.035,.045),M['armor'])
            for x in (-.90,.90):
                box('Solar support foot',(x,y,2.75625),(.04,.055,.0725),M['armor'])
    for x in (-.47,.47):
        box('Solar frame',(x,1.43,2.86),(.86,1.70,.045),M['trim'],.008)
        box('Solar cells',(x,1.43,2.888),(.81,1.65,.006),M['solar'])
        for i in range(1,6):
            box('Solar grid',(x-.405+i*.135,1.43,2.893),(.004,1.65,.003),M['grid'])
        for i in range(1,11):
            box('Solar grid',(x,1.43-.825+i*.15,2.894),(.81,.004,.003),M['grid'])
    travel_case(-.59,-1.13,3.015,.62,.68,.34,M['case'],canvas_load=DETAIL_REVIEW)
    travel_case(-.52,-2.08,3.00,.78,.54,.30,M['brown'])
    travel_case(.40,-2.10,3.00,.70,.54,.30,M['case'])
    travel_case(-.77,-.29,2.97,.27,.66,.23,M['case'])
    # A compact enclosed generator; grille geometry is original, with no brand markings.
    box('Compact enclosed generator',(.57,-.76,3.015),(.48,.55,.34),M['roof'],.025)
    if DETAIL_REVIEW:
        box('Generator mounting pad',(.57,-.76,2.8375),(.36,.40,.015),M['dark'])
    for i in range(6):
        box('Generator ventilation grille',(.813,-.96+i*.069,3.01),(.008,.035,.20),M['dark'])
    roof_spare()
    rod('Dish pedestal',(.65,-1.52,2.82),(.65,-1.52,3.14),.026,M['trim'])
    if DETAIL_REVIEW:
        box('Dish pedestal foot',(.65,-1.52,2.815),(.12,.16,.02),M['armor'])
    # Small parabolic dish, shallow bowl with a restrained period appearance.
    origin = Vector((.65,-1.52,3.20))
    axis = Vector((0,.65,.76)).normalized()
    u = Vector((1,0,0)); v = axis.cross(u)
    verts = [tuple(origin)]
    for ring in range(1,5):
        rr = .27*ring/4
        for i in range(24):
            a = i*math.tau/24
            verts.append(tuple(origin+u*rr*math.cos(a)+v*rr*math.sin(a)+axis*(rr/.27)**2*.065))
    faces = [(0,1+i,1+(i+1)%24) for i in range(24)]
    for ring in range(3):
        start = 1+ring*24
        faces += [(start+i,start+(i+1)%24,start+24+(i+1)%24,start+24+i) for i in range(24)]
    mesh('Small conventional satellite dish',verts,faces,M['roof'])
    rod('Dish receiver arm',origin+Vector((0,-.20,.04)),origin+axis*.23,.011,M['trim'])
    box('Dish receiver',origin+axis*.23,(.07,.07,.06),M['dark'])
    if DETAIL_REVIEW:
        secured_canvas()
    else:
        rod('Rolled canvas',(-.76,-.61,3.20),(-.19,-.61,3.20),.13,M['canvas'],12)


def build_variant(name, palette, armored, center):
    global collection, root
    collection = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(collection)
    root = bpy.data.objects.new(name+' | select to move entire vehicle',None)
    collection.objects.link(root)
    root.location = center
    body = material(name+' paint',palette[0],.12,.68 if armored else .84,not armored)
    stripe = material(name+' belt stripe',palette[1],.10,.74,not armored)
    box('Flat upper body',(0,0,1.86),(2.15,5.30,1.54),body,.055 if LARGE else .009)
    box('Dead flat roof',(0,0,2.66),(2.19,5.36,.12),M['roof'],.055 if LARGE else .009)
    box('Squared front brow',(0,2.665,2.56),(2.20,.17,.21),body,.008)
    if DETAIL_REVIEW:
        box('Rear body cap',(0,-2.6775,1.86),(2.15,.055,1.54),body,.009)
    if WHEEL_REVIEW:
        # Keep the broad middle clear of the rear tires and relieve the front
        # for the native 0.9-rad steering envelope. A narrower track alone
        # intersects the old full-width chassis.
        box('Underbody chassis middle',(0,-.74,.60),(1.34,3.56,.18),M['dark'])
        box('Underbody chassis front',(0,1.76,.60),(.84,1.44,.18),M['dark'])
        for side in (-1,1):
            if LARGE:
                box('Wheel well backing tandem',(side*.665,-1.70,.72),
                    (.02,1.66,.48),M['dark'])
            for axle in ((1.66,) if LARGE else (-1.70,1.66)):
                inner_x = .425 if axle > 0 else .665
                box('Wheel well backing',(side*inner_x,axle,.72),
                    (.02,.86,.48),M['dark'])
    else:
        box('Underbody chassis',(0,-.04,.60),(1.78,4.96,.18),M['dark'])
    # Lower sides leave real wheel gaps rather than painting arches onto a box.
    intervals = ([(-2.65,-2.57),(-.83,1.19),(2.13,2.65)] if LARGE else
                 [(-2.65,-2.17),(-1.23,1.19),(2.13,2.65)])
    for side in (-1,1):
        for lo,hi in intervals:
            box('Lower body panel',(side*1.04,(lo+hi)/2,.80),(.07,hi-lo,.55),body)
        for y in ((-2.10,-1.30,1.66) if LARGE else (-1.70,1.66)):
            arch_lift = .04 if WHEEL_REVIEW else 0
            if not (LARGE and DETAIL_REVIEW and y < 0):
                outline('Angular wheel arch',[(side*1.09,y-.47,.52),
                    (side*1.09,y-.47,.91+arch_lift),(side*1.09,y-.34,1.02+arch_lift),
                    (side*1.09,y+.34,1.02+arch_lift),(side*1.09,y+.47,.91+arch_lift),
                    (side*1.09,y+.47,.52)],.026,M['trim'],False)
            wheel(side,y)
        if LARGE and DETAIL_REVIEW:
            # One shared tandem opening: separate 0.94m arches overlap at
            # this axle spacing, crossing their trim and adding central legs.
            outline('Continuous tandem wheel arch',[(side*1.09,-2.57,.52),
                (side*1.09,-2.57,.95),(side*1.09,-2.44,1.02),
                (side*1.09,-.96,1.02),(side*1.09,-.83,.95),
                (side*1.09,-.83,.52)],.026,M['trim'],False)
        box('Horizontal belt stripe',(side*1.082,0,1.25),(.012,5.30,.27),stripe)
        box('Stripe pinline',(side*1.091,0,1.089),(.009,5.30,.019),M['trim'])
        box('Upper drip rail',(side*1.10,-.12,2.48),(.022,4.98,.025),M['trim'])
        for y,length in ((-.30,1.24),(-1.81,.78)):
            if armored:
                shutter(side,y,1.98,length,.66)
            else:
                side_panel('Original living area window',side,y,1.98,length,.66,M['window'])
                if not DETAIL_REVIEW:
                    for i in (-1,1):
                        box('Curtain behind glass',(side*1.099,y+i*length*.37,1.98),
                            (.006,length*.18,.59),M['curtain'])
        # Cab side door and its handle remain distinct from the wraparound glass return.
        # Entry is behind the front wheel arch, with a real gap on both sides.
        side_panel('Cab door seam',side,.75,1.41,.67,1.70,body)
        if DETAIL_REVIEW:
            outline('Closed cab door gasket',[(side*1.107,.435,.580),
                (side*1.107,1.065,.580),(side*1.107,1.065,2.240),
                (side*1.107,.435,2.240)],.007,M['dark'])
            box('Cab door belt stripe',(side*1.099,.75,1.25),(.006,.63,.27),stripe)
            box('Cab door stripe pinline',(side*1.099,.75,1.089),(.006,.63,.019),M['trim'])
            box('Closed cab door threshold',(side*1.105,.75,.560),(.07,.63,.04),M['trim'])
            box('Cab door handle recess',(side*1.103,.54,1.38),(.009,.19,.085),M['dark'],.004)
            for z in (.88,1.98):
                box('Closed cab door hinge',(side*1.117,1.055,z),(.024,.036,.09),M['trim'],.003)
        box('Cab door handle',(side*1.12,.54,1.38),(.035,.14,.035),M['dark'])
        for y in (-.92,.30):
            panel_y, panel_length = y, .95 if armored else .62
            if DETAIL_REVIEW and LARGE and y < 0:
                # The tandem front arch ends at -.83 before the body stretch.
                # Keep this hatch/armor on the solid panel ahead of that arch.
                panel_y, panel_length = -.52, .50
            if DETAIL_REVIEW and y > 0:
                # Keep the original rear edge while clearing the closed door;
                # the base hatch's 13mm trim also stays behind its seam.
                rear_edge = y-panel_length/2
                panel_y, panel_length = (rear_edge+.395)/2, .395-rear_edge
            if armored:
                side_panel('Fitted lower armor',side,panel_y,.83,panel_length,.40,M['armor'],False)
                bolts_side(side,panel_y,.83,panel_length,.40)
            else:
                side_panel('Lower service hatch',side,panel_y,.79,panel_length,.31,body)
        for i in range(5):
            box('Side utility vent',(side*1.113,-1.02,1.47+i*.027),(.01,.34,.012),M['dark'])
        rod('Mirror support',(side*1.09,2.22,1.58),(side*1.32,2.26,1.67),.016,M['trim'])
        box('Cab mirror',(side*1.34,2.26,1.82),(.06,.15,.26),M['trim'],.012)
        if DETAIL_REVIEW:
            box('Rear-facing cab mirror pane',(side*1.34,2.182,1.82),(.038,.006,.216),M['glass'],.002)
    # One continuous panoramic glazing mesh wraps onto both side returns.
    path = [(-1.105,1.45),(-1.105,2.42),(-1.085,2.57),(-1.01,2.68),
            (-.91,2.709),(.91,2.709),(1.01,2.68),(1.085,2.57),
            (1.105,2.42),(1.105,1.45)]
    vertices = [(x,y,z) for z in (1.57,2.43) for x,y in path]
    n = len(path)
    mesh('Single continuous wraparound windshield',vertices,
         [(i+n,i+1+n,i+1,i) for i in range(n-1)],M['glass'])
    for z in (1.57,2.43):
        outline('Windshield perimeter',[(x,y,z) for x,y in path],.014,M['dark'],False)
    for x in (-.52,.52):
        rod('Windshield wiper',(x,2.735,1.57),(x-.19,2.735,1.83),.009,M['dark'])
    for y in (-2.67,2.67):
        box('Front/rear lower body',(0,y,.92),(2.15,.07,.75),body)
        box('Front/rear belt stripe',(0,y+(.041 if y>0 else -.041),1.25),(2.15,.012,.27),stripe)
        box('Period bumper',(0,y+(.12 if y>0 else -.12),.54),
            (2.23,.16,.18 if armored else .105),M['armor'] if armored else M['trim'],.01)
    box('Front grille surround',(0,2.72,.94),(1.22,.022,.42),M['trim'])
    box('Dark radiator grille',(0,2.737,.94),(1.16,.012,.37),M['dark'])
    for i in range(7):
        box('Horizontal grille bar',(0,2.75,.78+i*.053),(1.14,.015,.012),M['trim'])
    for side in (-1,1):
        box('Headlight bezel',(side*.86,2.73,.95),(.31,.04,.32),M['trim'],.008)
        rod('Round sealed beam',(side*.86,2.755,.96),(side*.86,2.77,.96),.115,M['lamp'],20)
        box('Front indicator',(side*.88,2.744,.705),(.18,.025,.08),M['amber'],.006)
        for z in (1.38,1.52):
            box('Rear light',(side*(.57 if DETAIL_REVIEW else .94),-2.724,z),
                (.13,.025,.105),M['red'] if z>1.4 else M['amber'],.005)
        if DETAIL_REVIEW:
            box('Rear lamp housing',(side*.57,-2.716,1.45),(.19,.036,.31),M['trim'],.009)
        for y in (-2.52,2.55):
            box('Roof marker',(side*.91,y,2.62),(.10,.06,.065),M['red'] if y<0 else M['amber'],.005)
    # Rear center door, two flank windows and door window.
    box('Rear door',(0,-2.725 if DETAIL_REVIEW else -2.701,1.46),
        (.66,.036 if DETAIL_REVIEW else .024,1.72),body)
    outline('Rear door seal',[(-.34,-2.72,.59),(.34,-2.72,.59),
                            (.34,-2.72,2.33),(-.34,-2.72,2.33)],.012,M['dark'])
    box('Rear door handle',(.25,-2.744,1.27),(.035,.025,.15),M['trim'])
    if DETAIL_REVIEW:
        box('Rear door mounting gasket',(0,-2.708,1.46),(.70,.018,1.76),M['dark'])
        box('Rear door belt stripe',(0,-2.741,1.25),(.62,.006,.27),stripe)
        box('Closed rear door threshold',(0,-2.742,.59),(.64,.06,.035),M['trim'])
        for z in (.93,2.14):
            box('Closed rear door hinge',(-.30,-2.742,z),(.04,.035,.10),M['trim'],.003)
    rear_windows=((-.57,.34),(0,.43),(.57,.34)) if DETAIL_REVIEW else ((-.73,.45),(0,.43),(.73,.45))
    for x,width in rear_windows:
        offset=-.03 if DETAIL_REVIEW and x==0 else 0
        if DETAIL_REVIEW:
            box('Rear window mounting gasket',(x,-2.716+offset,1.99),
                (width+.04,.026,.65),M['dark'],.008)
        box('Rear window shutter' if armored else 'Rear window',(x,-2.728+offset,1.99),
            (width,.025,.61),M['armor'] if armored else M['window'],.008)
        outline('Rear window frame',[(x-width/2,-2.75+offset,1.68),(x+width/2,-2.75+offset,1.68),
            (x+width/2,-2.75+offset,2.30),(x-width/2,-2.75+offset,2.30)],.012,M['trim'])
        if armored:
            for z in (1.78,2.18):
                box('Rear shutter brace',(x,-2.76+offset,z),(width+.04,.025,.035),M['dark'])
    ladder_x=(.80,1.04) if DETAIL_REVIEW else (.43,.78)
    for x in ladder_x:
        rod('Rear ladder upright',(x,-2.83,.70),(x,-2.83,2.76),.018,M['trim'])
        if DETAIL_REVIEW:
            for z in (.88,2.42):
                box('Rear ladder mount plate',(x,-2.708,z),(.07,.030,.10),M['trim'],.004)
                rod('Rear ladder standoff',(x,-2.72,z),(x,-2.83,z),.012,M['trim'])
            outline('Ladder roof return',[(x,-2.83,2.76),(x,-2.77,2.86),
                (x-.10,-2.57,2.86),(x-.10,-2.57,2.72)],.018,M['trim'],False)
            box('Ladder roof foot plate',(x-.10,-2.57,2.725),(.07,.07,.01),M['trim'],.003)
    for i in range(8):
        z = .81+i*.255
        rod('Ladder rung',(ladder_x[0],-2.83,z),(ladder_x[1],-2.83,z),.015,M['trim'])
    aircon()
    if armored:
        roof_gear()
        for x in (-.96,-.57,.57,.96):
            rod('Front brushguard upright',(x,2.92,.54),(x,2.92,1.33),.03,M['armor'])
        for z in (.66,1.31):
            rod('Front brushguard crossbar',(-1.06,2.92,z),(1.06,2.92,z),.03,M['trim'])
    collection['status'] = 'Blender concept review only; not game-ready'
    collection['palette'] = 'Ivory and orange' if palette[0]=='d8cdb6' else 'Dark faded forest green'
    collection['specification'] = 'Armored equipped' if armored else 'Civilian base'
    collection['wheel_axles'] = 3 if LARGE else 2
    if LARGE:
        # Stretch the room/body, keeping round wheels and the width unchanged.
        for obj in collection.objects:
            if obj.type != 'MESH':
                continue
            axle_y = obj.get('wheel_axle_y')
            rigid_y = obj.get('rigid_roof_center_y')
            for vert in obj.data.vertices:
                if rigid_y is not None:
                    vert.co.y += rigid_y*.18
                elif axle_y is None:
                    vert.co.y *= 1.18
                else:
                    vert.co.y += axle_y*.18
    return collection,root


variants = []
specs = [
    ('01 Ivory Base',('d8cdb6','9e5b36'),False,(-3.3,3.6,0)),
    ('02 Forest Base',('293e32','64694b'),False,(3.3,3.6,0)),
    ('03 Ivory Armored',('d8cdb6','9e5b36'),True,(-3.3,-3.6,0)),
    ('04 Forest Armored',('293e32','64694b'),True,(3.3,-3.6,0)),
]
for spec in specs:
    variants.append((spec[0],)+build_variant(*spec))

studio = bpy.data.collections.new('Studio lights and floor')
bpy.context.scene.collection.children.link(studio)
collection,root = studio,None
floor = material('Warm neutral studio floor','777975',0,.94)
box('Studio floor',(0,0,-.055),(200,200,.10),floor)
for name,pos,power,size in [('Key',(-8,7,14),2600,10),('Fill',(9,5,9),1800,9),('Rim',(0,-10,13),3000,8)]:
    data = bpy.data.lights.new(name,'AREA'); data.energy=power; data.shape='DISK';data.size=size
    ob=bpy.data.objects.new(name,data);studio.objects.link(ob);ob.location=pos
    ob.rotation_euler=(Vector((0,0,1.0))-ob.location).to_track_quat('-Z','Y').to_euler()


def camera(scene,name,center,direction,scale):
    data=bpy.data.cameras.new(name);data.type='ORTHO';data.ortho_scale=scale;data.lens=50
    ob=bpy.data.objects.new(name,data);scene.collection.objects.link(ob)
    target=Vector(center)+Vector((0,0,1.3))
    ob.location=target+Vector(direction)
    ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
    return ob


def setup(scene):
    scene.render.engine='CYCLES'
    scene.cycles.samples=24
    scene.cycles.use_denoising=True
    scene.render.resolution_x=1500;scene.render.resolution_y=1100
    scene.render.resolution_percentage=100
    scene.world=bpy.data.worlds.new(scene.name+' World');scene.world.use_nodes=True
    bg=next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs['Color'].default_value=(.23,.25,.28,1);bg.inputs['Strength'].default_value=.55
    scene.view_settings.view_transform='AgX'


overview=bpy.context.scene
overview.name='00 Four Variant Comparison'
setup(overview)
overview.camera=camera(overview,'Comparison camera',(0,0,0),(14,19,17),27)
for name,col,vehicle_root in variants:
    scene=bpy.data.scenes.new(name)
    scene.collection.children.link(col);scene.collection.children.link(studio)
    setup(scene)
    scene.camera=camera(scene,name+' Front',vehicle_root.location,(7,9,6.6),9 if LARGE else 8)
    camera(scene,name+' Rear',vehicle_root.location,(-7,-9,6.6),9 if LARGE else 8)
    camera(scene,name+' Top',vehicle_root.location,(.01,.01,12),7)
    scene['review_note']='Original hand-built Blender concept. Review exterior first; no game export/install yet.'
    scene['wheel_review'] = WHEEL_REVIEW
    scene['wheel_center_x_m'] = WHEEL_X
    scene['large_review'] = LARGE
    scene['continuous_tandem_arch'] = LARGE and DETAIL_REVIEW
    scene['secured_canvas_review'] = DETAIL_REVIEW
    scene['rear_fittings_review'] = DETAIL_REVIEW
    if DETAIL_REVIEW:
        scene['detail_review'] = True
    # Useful solid/material viewport starting position as well as named cameras.
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.clip_end=500
                area.spaces.active.shading.type='MATERIAL'

# Open on all four variants for immediate comparison.
review=bpy.data.scenes['04 Forest Armored']
bpy.context.window.scene=overview
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.overlay.show_overlays=False
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/('Nomad_Large_Motorhome_Review.blend' if LARGE else 'Nomad_Block_Camper_Review.blend')))
review.render.filepath=str(OUT/'forest-armored-preview.png')
bpy.ops.render.render(write_still=True,scene=review.name)
overview.render.filepath=str(OUT/'four-variant-preview.png')
bpy.ops.render.render(write_still=True,scene=overview.name)
print('Saved four original vehicle review variants; no runtime payload changed.')
