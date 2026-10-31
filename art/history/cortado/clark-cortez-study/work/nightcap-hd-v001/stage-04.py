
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

