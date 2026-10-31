
OUT='/Users/visinescu/Documents/Codex/2026-10-25/clark-cortez-study/outputs/nightcap-hd-v003-wide-cab-windows/'
# Rebuild the widened doors as genuine curved corner panels, not flat plates.
# This mates their leading jambs to the existing rounded, raked body shell.
def body_section(z):
    t=max(0.0,min(1.0,(z-1.16)/0.88))
    return W/2-0.010*t,F+0.12*t
def side_x(y,z):
    half,front=body_section(z)
    dy=max(0.0,min(0.14,y-front))
    if dy>=0.14: return half
    return half-0.14+math.sqrt(max(0.0,0.14**2-(0.14-dy)**2))
def glass_y(y,z):
    # A gently raked leading edge follows the front body, while the rear edge stays fixed.
    low=1.305; high=1.975
    lead=F+0.09+0.08*max(0.0,min(1.0,(z-low)/(high-low)))
    return lead+(y-(F+0.09))/(1.22)*(F+1.31-lead)
def cab_window_cutter(side):
    contour=[(glass_y(F+0.70+u,1.64+v),1.64+v) for u,v in rr(1.22,0.67,0.055,16)]
    n=len(contour)
    verts=[(side*x,y,z) for x in (1.00,1.40) for y,z in contour]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    o=objmesh('Raked continuous window cutter',verts,faces,None)
    if side<0:
        for p in o.data.polygons: p.flip()
    return o
def continuous_glass(side,tag):
    width=1.202; height=0.652; rad=0.050
    rows=41; cols=57; verts=[]
    for depth in (-0.0045,0.0045):
        for j in range(rows):
            z=1.64-height/2+height*j/(rows-1)
            v=abs(z-1.64)
            inset=0.0
            if v>height/2-rad:
                d=v-(height/2-rad)
                inset=rad-math.sqrt(max(0.0,rad*rad-d*d))
            left=F+0.70-width/2+inset; right=F+0.70+width/2-inset
            for i in range(cols):
                y=glass_y(left+(right-left)*i/(cols-1),z)
                verts.append((side*(side_x(y,z)+0.033+depth),y,z))
    plane=rows*cols; faces=[]
    for j in range(rows-1):
        for i in range(cols-1):
            a=j*cols+i
            faces.append((a,a+1,a+cols+1,a+cols))
            faces.append((a+plane,a+cols+plane,a+cols+1+plane,a+1+plane))
    border=list(range(cols))+[j*cols+cols-1 for j in range(1,rows)]+list(reversed(range((rows-1)*cols,(rows)*cols-1)))+[j*cols for j in reversed(range(1,rows-1))]
    for i,a in enumerate(border):
        b=border[(i+1)%len(border)]
        faces.append((a,b,b+plane,a+plane))
    o=objmesh(tag+' cab door glass',verts,faces,M['glass'],'Glass')
    import bmesh
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth=True
for o in list(bpy.data.objects):
    if o.name.startswith(('Driver cab door ','Passenger cab door ','Driver hinge ','Passenger hinge ')) or o.name in ('Driver separate cab door','Passenger separate cab door','Driver upper paint section','Passenger upper paint section','Driver door waist stripe','Passenger door waist stripe'):
        bpy.data.objects.remove(o,do_unlink=True)
for side in (-1,1):
    tag='Driver' if side==1 else 'Passenger'
    levels=(0.346,1.10,1.16,2.024)
    rings=[]
    arc_steps=24
    for z in levels:
        half,front=body_section(z)
        center_x=half-0.14
        angle=math.acos(max(-1.0,min(1.0,(1.038-center_x)/0.14)))
        outer=[];inner=[]
        for i in range(arc_steps+1):
            a=angle*(1-i/arc_steps)
            outer.append((side*(center_x+0.14*math.cos(a)+0.004),front+0.14-0.14*math.sin(a),z))
            inner.append((side*(center_x+0.107*math.cos(a)+0.004),front+0.14-0.107*math.sin(a),z))
        outer.append((side*(half+0.004),F+1.425,z))
        inner.append((side*(half-0.033+0.004),F+1.425,z))
        rings.append(outer+list(reversed(inner)))
    n=len(rings[0]); verts=[v for r in rings for v in r]
    faces=[tuple(reversed(range(n)))]
    for k in range(len(rings)-1):
        faces.extend((k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for i in range(n))
    faces.append(tuple(range((len(rings)-1)*n,len(rings)*n)))
    panel=objmesh(tag+' separate cab door',verts,faces,M['plum'],'Doors')
    panel.data.materials.append(M['cream']);panel.data.materials.append(M['upper'])
    for p in panel.data.polygons:
        z=sum(panel.data.vertices[i].co.z for i in p.vertices)/len(p.vertices)
        p.material_index=1 if 1.10<z<1.16 else (2 if z>=1.16 else 0)
    import bmesh
    bm=bmesh.new();bm.from_mesh(panel.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(panel.data);bm.free()
    cut(panel,cyl('Curved door wheel relief',(0,AXLES[0],0.365),0.448,W+0.7,None,'X'))
    cut(panel,cab_window_cutter(side))
    bevel(panel,0.0025,3)
    continuous_glass(side,tag)
    for suffix,ww,hh,rad,thickness,material in [('rubber seal',1.22,0.67,0.055,0.016,M['rubber']),('metal trim',1.257,0.707,0.065,0.006,M['edge'])]:
        pts=[]
        for u,v in rr(ww,hh,rad,18):
            z=1.64+v;y=glass_y(F+0.70+u,z)
            pts.append((side*(side_x(y,z)+0.033),y,z))
        tube(tag+' cab door '+suffix,pts,thickness,material,'Glass',True)
    for z in (0.57,1.17):
        cyl(tag+' hinge barrel',(side*1.045,F-0.025,z),0.017,0.11,M['metal'],'Z','Doors',32)
        for dx in (-0.036,0.036):
            x=side*(1.045+dx)
            box(tag+' hinge leaf',(x,F-0.008,z),(0.065,0.018,0.068),M['metal'],0.005,'Doors')
            bolt(tag+' hinge bolt',(x,F-0.022,z),'Y',0.007,'Doors')
root=bpy.data.objects.get('65 Cortado Nightcap')
for c in bpy.data.collections:
    if c.name.startswith('Nightcap | ') and c.name not in ('Nightcap | Studio','Nightcap | Assembly'):
        for o in c.objects:
            if o!=root and o.parent is None:o.parent=root
S['cab_corner_repair']='Curved wraparound door leading surfaces follow the original raked body section; pane and seals follow the same surface. No flat-plate gap.'
checkpoint('11 closed curved cab corner and continuous widened glazing')

