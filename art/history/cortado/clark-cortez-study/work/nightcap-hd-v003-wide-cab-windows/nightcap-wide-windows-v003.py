
OUT='/Users/visinescu/Documents/Codex/2026-10-25/clark-cortez-study/outputs/nightcap-hd-v003-wide-cab-windows/'
assert 'nightcap-hd-v003-wide-cab-windows' in bpy.data.filepath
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

