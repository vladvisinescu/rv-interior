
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

