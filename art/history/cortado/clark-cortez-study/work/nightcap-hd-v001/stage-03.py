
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

