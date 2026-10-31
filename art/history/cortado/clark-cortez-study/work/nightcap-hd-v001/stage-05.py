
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

