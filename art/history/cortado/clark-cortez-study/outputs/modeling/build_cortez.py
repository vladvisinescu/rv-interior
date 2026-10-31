#!/usr/bin/env python3
"""Standalone original Cortez blockout. Standard Python --dry-run needs no bpy.

Run geometry creation only in a separate Blender background process. This script
refuses interactive Blender, never opens/saves the user's live file, and does
not read any other vehicle project. See README.md beside this file.
"""
import argparse
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent


def arguments():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config', type=Path, default=HERE / 'cortez_parameters.json')
    p.add_argument('--output', type=Path, default=PROJECT / 'outputs' / 'blockout-v001')
    p.add_argument('--dry-run', action='store_true', help='Validate and print plan without importing Blender or writing files')
    p.add_argument('--barricades', choices=('basic', 'none'), default='basic')
    p.add_argument('--palette', choices=('light', 'dark'), default='light')
    p.add_argument('--render', action='store_true', help='Render front, rear and side previews after saving')
    return p.parse_args(argv)


def within_project(path):
    path = path.expanduser().resolve()
    try:
        path.relative_to(PROJECT.resolve())
    except ValueError:
        raise ValueError('All inputs and outputs must stay inside the separate Cortez study: ' + str(PROJECT))
    return path


def plan(config, barricades, palette):
    if config.get('schema_version') != 1:
        raise ValueError('Unsupported parameter schema')
    d, e = config['owner_reported_m'], config['estimated_m']
    if palette not in config['palettes']:
        raise ValueError('Unknown paint palette')
    for name in ('body', 'upper', 'stripe', 'accent', 'accent_light', 'roof'):
        rgb = config['palettes'][palette][name]
        if len(rgb) != 3 or not all(isinstance(v, (int, float)) and math.isfinite(v) and 0 <= v <= 1 for v in rgb):
            raise ValueError('Invalid linear RGB palette color: ' + name)
    for key, value in {**d, **e}.items():
        if not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError('Non-finite dimension: ' + key)
    if not (0 < e['shell_thickness'] < 0.1 and 0 < e['tire_radius'] < e['arch_radius']):
        raise ValueError('Invalid shell thickness or tire/arch fit')
    if not (e['body_bottom'] < e['window_bottom'] < e['window_top'] < e['wall_top'] < e['roof_crown']):
        raise ValueError('Body/window/roof heights are out of order')
    if not (0 < e['body_length'] < d['overall_length'] and 0 < d['wheelbase'] < e['body_length']):
        raise ValueError('Invalid body length or wheelbase')
    if e['wheel_track'] / 2 + e['tire_width'] / 2 >= d['body_width'] / 2:
        raise ValueError('Road tires must be recessed within the body')
    for prefix in ('cab', 'living'):
        if not (-e['body_length']/2 < e[prefix + '_window_front'] < e[prefix + '_window_rear'] < e['body_length']/2):
            raise ValueError('Invalid ' + prefix + ' window bounds')
    if e['cab_window_rear'] >= e['living_window_front']:
        raise ValueError('Cab and living windows overlap')
    if abs(e['rear_door_center_x']) + e['rear_door_width']/2 >= d['body_width']/2:
        raise ValueError('Rear door exceeds body width')
    front_axle = -d['overall_length']/2 + e['front_overhang']
    rear_axle = front_axle + d['wheelbase']
    if not (-e['body_length']/2 < front_axle < rear_axle < e['body_length']/2):
        raise ValueError('Axle centers fall outside the body')
    return {
        'subject': config['subject'], 'axes': 'X width (driver +X), front -Y, Z up',
        'owner_reported_m': d, 'provisional_estimated_m': e,
        'front_axle_y': front_axle, 'rear_axle_y': rear_axle,
        'wheelbase_m': rear_axle-front_axle,
        'wheel_count': 4, 'barricades': barricades, 'palette': palette,
        'paint_description': config['palettes'][palette]['description'],
        'barricaded_windows': ['driver living', 'passenger living', 'rear door'] if barricades == 'basic' else [],
        'cab_glass_clear': True, 'uncertainties': config['uncertainties'],
        'execution': 'separate background Blender only; no live scene or game access'
    }


def build(config, layout, destination, render):
    import bpy
    from mathutils import Vector
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError('Refusing interactive or already-loaded Blender. Use a separate --background process; preserve the live scene.')
    # A background invocation starts its own file. No read_factory_settings,
    # open_mainfile, dependency on RV assets, or interactive-window operations.
    scene = bpy.data.scenes.new('Cortez 1965 Blockout')
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    d, e = config['owner_reported_m'], config['estimated_m']
    w, length = d['body_width'], e['body_length']
    front, rear = -length/2, length/2
    group_names = ('Body', 'Glass and seals', 'Wheels', 'Cab', 'Details', 'Basic barricades', 'Studio', 'Cameras')
    groups = {}
    for name in group_names:
        col = bpy.data.collections.new('Cortez | ' + name)
        scene.collection.children.link(col)
        groups[name] = col
    def material(name, color, metallic=0.0, roughness=0.5, transmission=0.0):
        mat = bpy.data.materials.new('Cortez | ' + name)
        mat.diffuse_color = (*color, 1)
        mat.use_nodes = True
        node = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        for key, value in [('Base Color', (*color,1)), ('Metallic',metallic), ('Roughness',roughness), ('Transmission Weight',transmission), ('IOR',1.45)]:
            socket = node.inputs.get(key)
            if socket is not None:
                socket.default_value = value
        return mat
    colors = config['palettes'][layout['palette']]
    cream = material('Body paint', tuple(colors['body']),0.08,0.42)
    taupe = material('Upper paint', tuple(colors['upper']),0.06,0.48)
    roof_paint = material('Roof paint', tuple(colors['roof']),0.06,0.49)
    white = material('Waist stripe', tuple(colors['stripe']),0.05,0.42)
    accent = material('Side paint accent', tuple(colors['accent']),0.06,0.47)
    accent2 = material('Pale side accent', tuple(colors['accent_light']),0.06,0.47)
    # A broad, soft linear transition through the two accent tones.
    nodes=accent.node_tree.nodes; links=accent.node_tree.links
    coord=nodes.new('ShaderNodeTexCoord'); separate=nodes.new('ShaderNodeSeparateXYZ'); ramp=nodes.new('ShaderNodeValToRGB')
    links.new(coord.outputs['Generated'],separate.inputs[0]); links.new(separate.outputs['Y'],ramp.inputs[0])
    ramp.color_ramp.elements[0].color=(*colors['accent'],1)
    ramp.color_ramp.elements[1].color=(*colors['accent_light'],1)
    shader=next(n for n in nodes if n.type=='BSDF_PRINCIPLED'); links.new(ramp.outputs['Color'],shader.inputs['Base Color'])
    rubber = material('Rubber and seals', (0.018,0.021,0.022),0,0.8)
    chrome = material('Bright metal', (0.57,0.61,0.62),0.85,0.24)
    glass = material('Glass', (0.24,0.32,0.31),0,0.13,1)
    lens = material('Headlight lenses', (0.70,0.74,0.71),0.15,0.17,0.25)
    amber = material('Amber lenses', (0.55,0.14,0.018),0,0.24)
    red = material('Red lenses', (0.38,0.018,0.012),0,0.24)
    wood = material('Rough timber', (0.23,0.13,0.055),0,0.91)
    wood2 = material('Faded timber', (0.32,0.24,0.14),0,0.94)
    steel = material('Plain barricade straps', (0.13,0.14,0.13),0.45,0.73)
    floor = material('Studio floor', (0.43,0.45,0.43),0,0.85)
    # Operators run in this new scene's own view layer, never the default scene.
    layer = scene.view_layers[0]
    def cube(name, loc, size, mat, bevel=0.0, group='Body'):
        mesh = bpy.data.meshes.new(name + ' Mesh')
        x,y,z = (v/2 for v in size)
        verts = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
        mesh.from_pydata(verts, [], [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        groups[group].objects.link(obj)
        obj.location = loc
        obj['cortez_study'] = True
        if mat:
            mesh.materials.append(mat)
        if bevel:
            mod = obj.modifiers.new('Soft edges', 'BEVEL')
            mod.width = min(bevel, min(size)/2*0.95)
            mod.segments = 4
        return obj
    def apply_mod(obj, mod):
        layer.update()
        with bpy.context.temp_override(scene=scene, view_layer=layer, object=obj, active_object=obj, selected_objects=[obj], selected_editable_objects=[obj]):
            bpy.ops.object.modifier_apply(modifier=mod.name)
    def difference(obj, cutter):
        for modifier in list(cutter.modifiers):
            apply_mod(cutter, modifier)
        mod = obj.modifiers.new('Aperture', 'BOOLEAN')
        mod.operation = 'DIFFERENCE'
        mod.solver = 'EXACT'
        mod.object = cutter
        apply_mod(obj, mod)
        mesh = cutter.data
        bpy.data.objects.remove(cutter, do_unlink=True)
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)
    def cylinder(name, loc, radius, depth, mat, axis='X', group='Details', count=40):
        # Construct with Z as local cylinder axis, then rotate for axle/lamp use.
        verts=[]
        for z in (-depth/2,depth/2):
            verts.extend([(radius*math.cos(2*math.pi*i/count),radius*math.sin(2*math.pi*i/count),z) for i in range(count)])
        faces=[tuple(reversed(range(count))),tuple(range(count,count*2))]
        faces += [(i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count)]
        mesh=bpy.data.meshes.new(name+' Mesh'); mesh.from_pydata(verts,[],faces); mesh.update()
        obj=bpy.data.objects.new(name,mesh); groups[group].objects.link(obj)
        obj.location=loc
        if axis=='X': obj.rotation_euler[1]=math.pi/2
        elif axis=='Y': obj.rotation_euler[0]=math.pi/2
        if mat: mesh.materials.append(mat)
        for poly in mesh.polygons[2:]: poly.use_smooth=True
        obj['cortez_study']=True
        return obj
    def curve(name, points, radius, mat, group='Details'):
        data=bpy.data.curves.new(name,'CURVE'); data.dimensions='3D'; data.bevel_depth=radius; data.bevel_resolution=2
        spline=data.splines.new('POLY'); spline.points.add(len(points)-1)
        for point,co in zip(spline.points,points): point.co=(*co,1)
        obj=bpy.data.objects.new(name,data); groups[group].objects.link(obj); data.materials.append(mat)
        return obj
    def frame(name, center, width, height, axis='X'):
        outer=(0.055,width,height) if axis=='X' else (width,0.055,height)
        inner=(0.15,width-0.065,height-0.065) if axis=='X' else (width-0.065,0.15,height-0.065)
        ring=cube(name+' seal',center,outer,rubber,0.025,'Glass and seals')
        for mod in list(ring.modifiers): apply_mod(ring,mod)
        difference(ring,cube(name+' seal opening',center,inner,None,0.02))
        pane_size=(0.009,width-0.055,height-0.055) if axis=='X' else (width-0.055,0.009,height-0.055)
        cube(name+' pane',center,pane_size,glass,0.003,'Glass and seals')
        return ring
    shell=cube('Hollow body shell',(0,0,(e['body_bottom']+e['wall_top'])/2),(w,length,e['wall_top']-e['body_bottom']),cream,0.09)
    for mod in list(shell.modifiers): apply_mod(shell,mod)
    t=e['shell_thickness']
    difference(shell,cube('Cabin void',(0,0,(e['body_bottom']+e['wall_top'])/2),(w-2*t,length-2*t,e['wall_top']-e['body_bottom']-2*t),None,0.055))
    for y in (layout['front_axle_y'],layout['rear_axle_y']):
        difference(shell,cylinder('Wheel arch cutter',(0,y,e['tire_radius']),e['arch_radius'],w+0.6,None))
    win_z=(e['window_bottom']+e['window_top'])/2
    win_h=e['window_top']-e['window_bottom']
    for side in (-1,1):
        tag='Driver' if side==1 else 'Passenger'
        upper=cube(tag+' taupe belt',(side*(w/2+0.002),0,(1.18+e['wall_top']-0.06)/2),(0.012,length-0.14,e['wall_top']-0.06-1.18),taupe,0.004)
        # Separate side corner light; the front panes remain divided.
        cy=front+0.125
        for obj in (shell,upper):
            difference(obj,cube('Corner light cutter',(side*w/2,cy,1.63),(0.36,0.13,0.79),None,0.025))
        frame(tag+' corner light',(side*(w/2+0.014),cy,1.63),0.13,0.79)
        for prefix in ('cab','living'):
            a,b=e[prefix+'_window_front'],e[prefix+'_window_rear']
            cy=(a+b)/2; wide=b-a
            for obj in (shell,upper):
                difference(obj,cube('Window cutter',(side*w/2,cy,win_z),(0.36,wide,win_h),None,0.05))
            frame(tag+' '+prefix+' window',(side*(w/2+0.014),cy,win_z),wide,win_h)
            cube(tag+' '+prefix+' divider',(side*(w/2+0.024),cy+(0.21 if prefix=='cab' else 0),win_z),(0.025,0.019,win_h-0.06),chrome,0.006,'Glass and seals')
        cube(tag+' waist stripe',(side*(w/2+0.014),0,1.105),(0.017,length-0.1,0.15),white,0.006)
        # Door seam is an outline marker only; no hinge/animation claim.
        curve(tag+' cab door seam',[(side*(w/2+0.025),-1.23,1.99),(side*(w/2+0.025),-1.23,0.93),(side*(w/2+0.025),-1.33,0.84)],0.007,rubber)
        cube(tag+' door handle',(side*(w/2+0.04),-1.38,1.11),(0.035,0.13,0.025),chrome,0.01,'Details')
        curve(tag+' mirror arm',[(side*w/2,-2.26,1.39),(side*(d['overall_width']/2-0.05),-2.34,1.45),(side*(d['overall_width']/2-0.05),-2.34,1.72)],0.012,chrome)
        cube(tag+' mirror',(side*(d['overall_width']/2-0.04),-2.34,1.68),(0.065,0.13,0.23),chrome,0.03,'Details')
    # Requested paint decorations, kept in their own collection for easy comparison.
    paint_group=bpy.data.collections.new('Cortez | Side paint decorations')
    scene.collection.children.link(paint_group)
    for side in (-1,1):
        x=side*(w/2+0.024)
        # Tapered ribbons stay above the wheel openings and below the waist stripe.
        for index,mat in enumerate((accent,accent2)):
            dz=index*0.065
            outline=[(-1.13,0.88+dz),(-0.66,0.91+dz),(0.48,0.95+dz),(1.84,1.005+dz),(2.46,1.005+dz),(1.78,0.97+dz),(0.41,0.91+dz),(-0.63,0.86+dz)]
            mesh=bpy.data.meshes.new('Side ribbon Mesh')
            verts=[(x,y,z) for y,z in outline]
            # Face winding points outwards on each side.
            mesh.from_pydata(verts,[],[tuple(range(len(verts))) if side==1 else tuple(reversed(range(len(verts))))]); mesh.update()
            obj=bpy.data.objects.new('Side ribbon '+str(side)+' '+str(index),mesh)
            paint_group.objects.link(obj); mesh.materials.append(mat)
            obj['note']='User paint decoration, not a factory decal reconstruction.'
    # Front split glazing: intentionally simple flat panes for first proportion review.
    for side in (-1,1):
        cx=side*0.52
        difference(shell,cube('Windshield cutter',(cx,front,1.63),(0.99,0.38,0.81),None,0.05))
        frame('Windshield '+str(side),(cx,front-0.013,1.63),0.99,0.81,'Y')
        curve('Wiper '+str(side),[(cx-0.23,front-0.055,1.20),(cx+0.18,front-0.055,1.31)],0.012,chrome)
        cube('Twin headlight housing '+str(side),(side*0.87,front-0.04,0.88),(0.43,0.07,0.23),chrome,0.07,'Details')
        for dx in (-0.10,0.10):
            cylinder('Round headlight',(side*0.87+dx,front-0.085,0.88),0.083,0.034,lens,'Y')
        cylinder('Amber marker',(side*0.88,front-0.065,0.61),0.064,0.028,amber,'Y')
    # Roof crown mesh is a swept arch; brow is a separate shallow overhang.
    xs=[-w/2,-w/2+0.07,-w/2+0.18,0,w/2-0.18,w/2-0.07,w/2]
    zs=[e['wall_top']-0.035,e['wall_top']+0.055,e['roof_crown']-0.02,e['roof_crown'],e['roof_crown']-0.02,e['wall_top']+0.055,e['wall_top']-0.035]
    verts=[(x,y,z) for y in (front-0.025,rear+0.025) for x,z in zip(xs,zs)]
    n=len(xs); faces=[(i,i+1,i+1+n,i+n) for i in range(n-1)]
    mesh=bpy.data.meshes.new('Roof crown Mesh'); mesh.from_pydata(verts,[],faces); mesh.update()
    roof=bpy.data.objects.new('Roof crown',mesh); groups['Body'].objects.link(roof); mesh.materials.append(roof_paint)
    mod=roof.modifiers.new('Roof thickness','SOLIDIFY'); mod.thickness=0.03
    cube('Front roof brow',(0,front-e['visor_projection']/2,2.065),(w+0.01,e['visor_projection']+0.07,0.065),roof_paint,0.025)
    cube('Central grille',(0,front-0.045,0.68),(0.94,0.055,0.40),rubber,0.04,'Details')
    for x in [i*0.035 for i in range(-12,13)]:
        cube('Grille slat',(x,front-0.08,0.68),(0.009,0.012,0.36),chrome,0.002,'Details')
    cube('Raised front badge panel',(0,front-0.05,0.965),(0.94,0.06,0.14),cream,0.025,'Details')
    for y in (-d['overall_length']/2+0.065,d['overall_length']/2-0.065):
        cube('Bumper',(0,y,0.36),(w+0.015,0.13,0.15),white,0.045,'Details')
    # Rear door aperture and removable stand-in door, with an actual window hole.
    door_x=e['rear_door_center_x']; door_w=e['rear_door_width']
    difference(shell,cube('Rear entrance cutter',(door_x,rear,1.19),(door_w,0.30,1.70),None,0.025))
    rear_upper=cube('Rear taupe belt',(0,rear+0.003,1.60),(w-0.14,0.012,0.88),taupe,0.004)
    difference(rear_upper,cube('Rear door upper cutter',(door_x,rear,1.60),(door_w,0.20,1.10),None))
    door=cube('Rear door stand-in',(door_x,rear+0.002,1.19),(door_w-0.022,0.036,1.69),cream,0.015,'Details')
    difference(door,cube('Rear door glass cutter',(door_x,rear,1.61),(0.47,0.25,0.70),None,0.05))
    frame('Rear door window',(door_x,rear+0.027,1.61),0.47,0.70,'Y')
    cube('Rear waist stripe',(0,rear+0.038,1.105),(w-0.10,0.018,0.15),white,0.005,'Details')
    cube('Rear door handle',(door_x-0.24,rear+0.06,1.04),(0.13,0.03,0.025),chrome,0.01,'Details')
    cube('Rear folding step',(door_x,rear+0.27,0.16),(0.68,0.36,0.045),steel,0.012,'Details')
    cylinder('Rear spare tire',(0.73,rear+0.14,1.63),e['tire_radius'],e['tire_width'],rubber,'Y','Wheels')
    cylinder('Rear spare rim',(0.73,rear+0.275,1.63),0.235,0.035,cream,'Y','Wheels')
    for side in (-1,1):
        for offset,mat in ((0,red),(-side*0.20,lens)):
            cylinder('Rear circular lamp',(side*0.94+offset,rear+0.058,1.105),0.061,0.028,mat,'Y')
    for y in (layout['front_axle_y'],layout['rear_axle_y']):
        for side in (-1,1):
            x=side*e['wheel_track']/2
            cylinder('Road tire',(x,y,e['tire_radius']),e['tire_radius'],e['tire_width'],rubber,'X','Wheels')
            cylinder('Painted steel rim',(x+side*(e['tire_width']/2+0.008),y,e['tire_radius']),0.235,0.025,cream,'X','Wheels')
            cylinder('Hub',(x+side*(e['tire_width']/2+0.025),y,e['tire_radius']),0.089,0.035,steel,'X','Wheels')
    # Cab masses allow actual transmission through the hollow shell.
    cube('Dashboard',(0,front+0.35,1.12),(w-0.20,0.42,0.13),taupe,0.045,'Cab')
    for x in (-0.57,0.57):
        cube('Seat base',(x,front+0.80,0.65),(0.48,0.46,0.18),taupe,0.06,'Cab')
        cube('Seat back',(x,front+1.01,0.94),(0.48,0.12,0.60),taupe,0.04,'Cab')
    # Provisional historical-reference roof fittings: positions deliberately editable.
    cube('Roof equipment placeholder A',(0,-0.85,e['roof_crown']+0.11),(0.84,0.74,0.22),roof_paint,0.045,'Details')
    cube('Roof equipment placeholder B',(0,0.32,e['roof_crown']+0.08),(0.67,0.60,0.16),white,0.04,'Details')
    if layout['barricades']=='basic':
        # Three irregular horizontal planks per living window, with plain straps.
        for side in (-1,1):
            a,b=e['living_window_front'],e['living_window_rear']; mid=(a+b)/2
            for i,z in enumerate((1.36,1.58,1.80)):
                obj=cube(('Driver' if side==1 else 'Passenger')+' rough board '+str(i+1),(side*(w/2+0.075),mid+(-0.025,0.025,0)[i],z),(0.045,b-a+0.14-(i%2)*0.08,0.15),(wood,wood2,wood)[i],0.006,'Basic barricades')
                obj.rotation_euler[0]=(-0.015,0.022,-0.010)[i]*side
            for y in (a+0.18,b-0.18):
                cube('Plain side strap',(side*(w/2+0.11),y,1.59),(0.025,0.045,0.78),steel,0.005,'Basic barricades')
                for z in (1.36,1.58,1.80):
                    cylinder('Side board bolt',(side*(w/2+0.128),y,z),0.012,0.012,steel,'X','Basic barricades',12)
        for i,z in enumerate((1.36,1.58,1.80)):
            obj=cube('Rear door rough board '+str(i+1),(door_x,rear+0.09,z),(0.58,0.045,0.15),(wood2,wood,wood2)[i],0.006,'Basic barricades')
            obj.rotation_euler[1]=(-0.018,0.012,-0.01)[i]
        for x in (door_x-0.19,door_x+0.19):
            cube('Plain rear strap',(x,rear+0.125,1.59),(0.035,0.022,0.77),steel,0.004,'Basic barricades')
            for z in (1.36,1.58,1.80):
                cylinder('Rear board bolt',(x,rear+0.145,z),0.012,0.012,steel,'Y','Basic barricades',12)
    groups['Basic barricades']['note']='User modification. Toggle collection to inspect original exterior. Cab glass stays clear.'
    cube('Ground',(0,0,-0.04),(200,200,0.07),floor,0,'Studio')
    world=bpy.data.worlds.new('Cortez Studio World'); world.use_nodes=True; scene.world=world
    bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs['Color'].default_value=(0.6,0.65,0.72,1); bg.inputs['Strength'].default_value=0.35
    for name,loc,power,size in [('Key',(4,-4,7),1700,5),('Fill',(-4,-1,5),1100,4),('Rim',(1,5,6),1800,4)]:
        data=bpy.data.lights.new(name,'AREA'); data.energy=power; data.shape='DISK'; data.size=size
        obj=bpy.data.objects.new(name,data); groups['Studio'].objects.link(obj); obj.location=loc
        obj.rotation_euler=(Vector((0,0,1.0))-obj.location).to_track_quat('-Z','Y').to_euler()
    cameras={}
    for name,loc in [('Front three quarter',(7,-9,4.5)),('Rear three quarter',(-7,9,4.5)),('Driver side',(10,0,1.4))]:
        data=bpy.data.cameras.new(name); data.type='ORTHO'; data.ortho_scale=7.4
        obj=bpy.data.objects.new(name,data); groups['Cameras'].objects.link(obj); obj.location=loc
        obj.rotation_euler=(Vector((0,0,1.2))-obj.location).to_track_quat('-Z','Y').to_euler(); cameras[name]=obj
    scene.camera=cameras['Front three quarter']
    # Enum validity is established by Blender itself rather than assumed globally.
    try: scene.render.engine='CYCLES'
    except TypeError as exc: raise RuntimeError('Cycles unavailable; choose a supported renderer explicitly: '+str(exc))
    scene.cycles.samples=32
    scene.cycles.use_denoising=True
    scene.render.resolution_x=1280; scene.render.resolution_y=960; scene.render.resolution_percentage=100
    formats={v.identifier for v in scene.render.image_settings.bl_rna.properties['file_format'].enum_items}
    if 'PNG' not in formats: raise RuntimeError('This Blender build does not support PNG output')
    scene.render.image_settings.file_format='PNG'
    scene['cortez_evidence']=json.dumps(layout)
    note=bpy.data.texts.new('Cortez modeling evidence'); note.write(json.dumps({'parameters':config,'layout':layout},indent=2))
    # Remove only the untouched startup scenes of this independent process so the
    # saved file opens directly on the Cortez, with no confusing default cube.
    for old in list(bpy.data.scenes):
        if old != scene: bpy.data.scenes.remove(old)
    if bpy.context.window:
        bpy.context.window.scene=scene
    blend_path=destination/'Cortez_1965_Blockout.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    report={'blender_version':bpy.app.version_string,'scene':scene.name,'object_count':len(scene.objects),'blend_file':str(blend_path),'plan':layout,'rendered_files':[]}
    if render:
        for name,camera in cameras.items():
            scene.camera=camera; path=destination/(name.lower().replace(' ','-')+'.png'); scene.render.filepath=str(path)
            bpy.ops.render.render(write_still=True,scene=scene.name); report['rendered_files'].append(str(path))
    (destination/'build-report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


def main():
    args=arguments()
    config_path=within_project(args.config)
    destination=within_project(args.output)
    config=json.loads(config_path.read_text())
    layout=plan(config,args.barricades,args.palette)
    if args.dry_run:
        print(json.dumps({'output':str(destination),'plan':layout},indent=2))
        return
    # Do not create an output folder before confirming this is a separate process.
    import bpy
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError('Interactive or already-loaded Blender is protected. Launch this script with --background.')
    if destination.exists():
        raise FileExistsError('Choose a fresh output directory; no existing study output will be overwritten: '+str(destination))
    destination.mkdir(parents=True,exist_ok=False)
    build(config,layout,destination,args.render)


if __name__=='__main__':
    main()
