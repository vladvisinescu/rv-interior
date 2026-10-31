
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

