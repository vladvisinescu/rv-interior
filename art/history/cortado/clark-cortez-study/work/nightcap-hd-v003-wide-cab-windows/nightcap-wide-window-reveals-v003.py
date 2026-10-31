
OUT='/Users/visinescu/Documents/Codex/2026-10-25/clark-cortez-study/outputs/nightcap-hd-v003-wide-cab-windows/'
# A physical raised window reveal joins the curved door skin to the outboard
# glass seal, rather than leaving an air gap behind an ornamental tube.
for side in (-1,1):
    tag='Driver' if side==1 else 'Passenger'
    outlines=[]
    for ww,hh,rad,offset in [(1.257,0.707,0.065,0.004),(1.204,0.654,0.050,0.032)]:
        pts=[]
        for u,v in rr(ww,hh,rad,18):
            z=1.64+v;y=glass_y(F+0.70+u,z)
            pts.append((side*(side_x(y,z)+offset),y,z))
        outlines.append(pts)
    n=len(outlines[0]);verts=outlines[0]+outlines[1]
    faces=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    reveal=objmesh(tag+' cab window raised reveal',verts,faces,M['upper'],'Doors')
    mod=reveal.modifiers.new('Pressed reveal thickness','SOLIDIFY');mod.thickness=0.003
    bevel(reveal,0.0015,3)
    trim=bpy.data.objects[tag+' cab door metal trim']
    for spline in trim.data.splines:
        for p in spline.points:
            y,z=p.co.y,p.co.z
            p.co.x=side*(side_x(y,z)+0.010)
    # Restore the original front A-pillar strip removed by the old quarter-light
    # cutter at the raked upper corner. The new door meets it on a narrow seam.
    verts=[]
    for z in (1.16,2.04):
        half,front=body_section(z)
        verts.extend([(side*1.005,front-0.002,z),(side*1.039,front-0.002,z),(side*1.039,front+0.030,z),(side*1.005,front+0.030,z)])
    faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    pillar=objmesh(tag+' restored front A-pillar',verts,faces,M['upper'],'Body')
    import bmesh
    bm=bmesh.new();bm.from_mesh(pillar.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(pillar.data);bm.free()
    bevel(pillar,0.0015,3)
root=bpy.data.objects.get('65 Cortado Nightcap')
for o in (bpy.data.objects['Driver cab window raised reveal'],bpy.data.objects['Passenger cab window raised reveal'],bpy.data.objects['Driver restored front A-pillar'],bpy.data.objects['Passenger restored front A-pillar']):
    o.parent=root
checkpoint('12 complete corner pillar and structural window reveals')

