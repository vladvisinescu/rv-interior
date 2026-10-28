"""Revise the saved T2: full side plating, fitted window bars, front/rear guards.

Background Blender CURRENT.blend --python THIS -- FRESH_OUTPUT
Preserves all unrelated meshes/materials/transforms and the original source.
"""
from collections import Counter
from pathlib import Path
import hashlib
import json
import math
import sys

import bpy
from mathutils import Vector

out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert not out.exists();out.mkdir(parents=True)
scene=bpy.context.scene
source=next(o for o in scene.objects if o.get('source_creator')=='TheoClarke')
m=source.data;world=source.matrix_world;inverse=world.inverted()
points=[world@v.co for v in m.vertices]
def signature(o):
    if o.type!='MESH':return None
    return hashlib.sha256(repr((list(tuple(v.co) for v in o.data.vertices),
        list(tuple(p.vertices) for p in o.data.polygons),
        list(tuple(tuple(x.uv) for x in uv.data) for uv in o.data.uv_layers),
        list(tuple(n.vector) for n in o.data.corner_normals),
        list(tuple(row) for row in o.matrix_world))).encode()).hexdigest()
old_groups=[c for c in scene.collection.children if c.name[:2] in {'01','02','05'}]
removed=[o.name for c in old_groups for o in c.objects]
protected={o.name:signature(o) for o in scene.objects if o.type=='MESH' and o.name not in removed}
for c in old_groups:
    for o in list(c.objects):bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.collections.remove(c)
groups={}
for label in ['01 | full side plating', '02 | window-fitted bars', '05 | front and rear steel guards']:
    c=bpy.data.collections.new(label);scene.collection.children.link(c);groups[label[:2]]=c
active=groups['01']
blue=bpy.data.materials['Poly Haven CC0 | blue_metal_plate']
steel=bpy.data.materials['Blackened rack steel']
zinc=bpy.data.materials['Worn zinc bolt heads']

# Discover actual source UV regions. This source uses one material and one
# connected shell, but its UV seams distinguish side paint, trim and glass.
uv=m.uv_layers[0].data
parents=list(range(len(m.polygons)))
def find(i):
    while parents[i]!=i:parents[i]=parents[parents[i]];i=parents[i]
    return i
edges={}
for p in m.polygons:
    loops=list(p.loop_indices)
    for a,b in zip(loops,loops[1:]+loops[:1]):
        key=tuple(sorted([(m.loops[a].vertex_index,tuple(round(x,5) for x in uv[a].uv)),
                          (m.loops[b].vertex_index,tuple(round(x,5) for x in uv[b].uv))]))
        if key in edges:parents[find(p.index)]=find(edges[key])
        else:edges[key]=p.index
islands={}
for p in m.polygons:islands.setdefault(find(p.index),[]).append(p.index)
regions=[]
for key,polys in islands.items():
    ids=set(v for i in polys for v in m.polygons[i].vertices)
    pts=[points[v] for v in ids]
    regions.append(dict(id=key,polys=polys,lo=Vector([min(p[i] for p in pts) for i in range(3)]),
                        hi=Vector([max(p[i] for p in pts) for i in range(3)])))

def own(o,name,material):
    o.name=name
    for c in list(o.users_collection):c.objects.unlink(o)
    active.objects.link(o);o.data.materials.clear();o.data.materials.append(material)
    return o
def beam(name,a,b,width,material):
    a,b=Vector(a),Vector(b);d=b-a
    bpy.ops.mesh.primitive_cube_add(size=1,location=(a+b)/2)
    o=bpy.context.object;o.dimensions=(width,width,d.length)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.rotation_euler=d.to_track_quat('Z','Y').to_euler();own(o,name,material)
    bevel=o.modifiers.new('Soft steel edges','BEVEL');bevel.width=.003;bevel.segments=2
    o.modifiers.new('Broad face normals','WEIGHTED_NORMAL')
    return o
def tube(name,path,radius,material,closed=False,sides=12):
    verts=[];path=[Vector(p) for p in path]
    for i,p in enumerate(path):
        prev=path[(i-1)%len(path)] if closed or i else path[0]
        nex=path[(i+1)%len(path)] if closed or i<len(path)-1 else path[-1]
        tangent=(nex-prev).normalized()
        ref=Vector((1,0,0)) if abs(tangent.x)<.9 else Vector((0,0,1))
        u=(ref-tangent*ref.dot(tangent)).normalized();v=tangent.cross(u).normalized()
        for j in range(sides):
            angle=math.tau*j/sides;verts.append(p+radius*(math.cos(angle)*u+math.sin(angle)*v))
    faces=[]
    for i in range(len(path) if closed else len(path)-1):
        k=(i+1)%len(path)
        for j in range(sides):faces.append((i*sides+j,i*sides+(j+1)%sides,k*sides+(j+1)%sides,k*sides+j))
    if not closed:faces += [tuple(reversed(range(sides))),tuple((len(path)-1)*sides+j for j in range(sides))]
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);active.objects.link(o);mesh.materials.append(material)
    for p in mesh.polygons:p.use_smooth=len(p.vertices)==4
    return o
def hit(origin,direction):
    ok,p,n,f=source.ray_cast(inverse@Vector(origin),(inverse.to_3x3()@Vector(direction)).normalized())
    assert ok,(origin,direction)
    return world@p
def bolt(name,p,axis):
    p=Vector(p);axis=Vector(axis)
    return tube(name,[p,p+axis*.009],.0105,zinc,sides=10)

# Clip source surfaces instead of drawing rectangular panels over wheel arches.
def clip(poly,axis,value,above):
    if not poly:return []
    result=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        ia=(a[axis]>=value) if above else (a[axis]<=value)
        ib=(b[axis]>=value) if above else (b[axis]<=value)
        if ia:result.append(a)
        if ia!=ib:
            t=(value-a[axis])/(b[axis]-a[axis]);result.append(a+(b-a)*t)
    return result
def rect_outside(poly,rect):
    result=[];remainder=poly
    for axis,value,above in [(1,rect[0],True),(1,rect[1],False),(2,rect[2],True),(2,rect[3],False)]:
        outside=clip(remainder,axis,value,not above)
        if len(outside)>=3:result.append(outside)
        remainder=clip(remainder,axis,value,above)
    return result
def area(poly):
    return abs(sum(a.y*b.z-b.y*a.z for a,b in zip(poly,poly[1:]+poly[:1])))/2
plate_rows=[]
for side in [-1,1]:
    lower=[r for r in regions if len(r['polys'])>2000 and r['hi'].z<1.22 and min(side*r['lo'].x,side*r['hi'].x)>.7]
    upper=[r for r in regions if len(r['polys'])==1059 and min(side*r['lo'].x,side*r['hi'].x)>.65]
    assert len(lower)==len(upper)==1
    original=[]
    for r in lower+upper:
        for face in r['polys']:
            poly=[points[v].copy() for v in m.polygons[face].vertices]
            poly=clip(poly,2,1.274,False)
            if len(poly)>=3:original.append(poly)
    full_area=sum(area(p) for p in original);covered=0
    holes=[(-.99,-.79,1.018,1.092)]
    if side<0:holes.append((-.675,-.475,1.018,1.092))
    for index,(y0,y1) in enumerate([(-2.02,-.745),(-.735,.49),(.50,2.04)]):
        polygons=[]
        for poly in original:
            poly=clip(clip(poly,1,y0,True),1,y1,False)
            pieces=[poly] if len(poly)>=3 else []
            for hole in holes:pieces=[q for p in pieces for q in rect_outside(p,hole)]
            polygons+=pieces
        verts=[];faces=[];lookup={}
        for poly in polygons:
            covered+=area(poly);face=[]
            for p in poly:
                p=p+Vector((side*.018,0,0));key=tuple(round(x,6) for x in p)
                if key not in lookup:lookup[key]=len(verts);verts.append(p)
                face.append(lookup[key])
            if len(set(face))>=3:faces.append(face)
        mesh=bpy.data.meshes.new('Side armour');mesh.from_pydata(verts,[],faces);mesh.update()
        o=bpy.data.objects.new(f'Side {side:+d} | continuous steel section {index+1}',mesh);active.objects.link(o);mesh.materials.append(blue)
        for p in mesh.polygons:p.use_smooth=True
        solid=o.modifiers.new('Steel skin thickness','SOLIDIFY');solid.thickness=.008;solid.offset=0
        o['source_uv_regions']=[r['id'] for r in lower+upper];o['side_only']=True
        # Put fasteners on the actual clipped plate, never through wheel openings.
        for y in [y0+.035,y1-.035]+[y0+.18+j*.28 for j in range(int((y1-y0-.3)/.28)+1)]:
            for z in [.405,1.245]:
                ok,p,n,f=o.ray_cast(Vector((side*3,y,z)),Vector((-side,0,0)))
                if ok:bolt('Side plating | visible fastener',p+Vector((side*.005,0,0)),(side,0,0))
        for y in [y0+.035,y1-.035]:
            for z in [.60,.82,1.02]:
                ok,p,n,f=o.ray_cast(Vector((side*3,y,z)),Vector((-side,0,0)))
                if ok:bolt('Side plating | seam fastener',p+Vector((side*.005,0,0)),(side,0,0))
    assert covered/full_area>.97,(side,covered/full_area)
    plate_rows.append(dict(side=side,source_uv_regions=[r['id'] for r in lower+upper],
                           projected_coverage=covered/full_area,handle_apertures=holes,top_z=1.274))

active=groups['02'];window_rows=[]
glass=[r for r in regions if len(r['polys']) in {54,234} and r['lo'].z>1.29 and r['hi'].z<1.701
       and r['hi'].x-r['lo'].x<.10 and r['lo'].y>-.70 and r['hi'].y<1.70]
assert len(glass)==4
for r in glass:
    boundary=Counter()
    for i in r['polys']:
        ids=list(m.polygons[i].vertices)
        for a,b in zip(ids,ids[1:]+ids[:1]):boundary[tuple(sorted((a,b)))]+=1
    adjacency={}
    for (a,b),count in boundary.items():
        if count==1:adjacency.setdefault(a,[]).append(b);adjacency.setdefault(b,[]).append(a)
    assert all(len(v)==2 for v in adjacency.values())
    loops=[];remaining=set(adjacency)
    while remaining:
        start=next(iter(remaining));loop=[start];previous=None;current=start
        while True:
            nex=next(v for v in adjacency[current] if v!=previous)
            if nex==start:break
            loop.append(nex);previous,current=current,nex
        remaining.difference_update(loop);loops.append(loop)
    ids=max(loops,key=lambda loop:area([points[v] for v in loop]))
    border=[points[v] for v in ids];side=1 if r['lo'].x>0 else -1;offset=Vector((side*.045,0,0))
    frame=tube(f'Window {r["id"]} | source-fitted perimeter',[p+offset for p in border],.0135,steel,closed=True)
    frame['source_boundary_vertices']=ids;frame['ring_sides']=12;frame['source_offset']=list(offset)
    for fraction in [.24,.50,.76]:
        z=r['lo'].z+(r['hi'].z-r['lo'].z)*fraction;cross=[]
        for a,b in zip(border,border[1:]+border[:1]):
            if (a.z<=z<b.z) or (b.z<=z<a.z):cross.append(a+(b-a)*((z-a.z)/(b.z-a.z)))
        assert len(cross)>=2
        a,b=min(cross,key=lambda p:p.y),max(cross,key=lambda p:p.y)
        bar=[]
        for j in range(7):
            p=a+(b-a)*j/6
            if j not in {0,6}:p=hit((side*3,p.y,p.z),(-side,0,0))
            bar.append(p+offset)
        tube(f'Window {r["id"]} | coarse horizontal bar',bar,.0125,steel)
    center=(r['lo']+r['hi'])/2
    for sy in [-1,1]:
        for sz in [-1,1]:
            target=Vector((center.x, r['lo'].y if sy<0 else r['hi'].y,r['lo'].z if sz<0 else r['hi'].z))
            p=min(border,key=lambda p:(p-target).length)
            anchor=hit((side*3,p.y+sy*.017,p.z+sz*.017),(-side,0,0))
            beam('Window guard | frame contact bracket',anchor,p+offset,.023,steel)
            bolt('Window guard | frame bolt',p+offset+Vector((side*.012,0,0)),(side,0,0))
    window_rows.append(dict(uv_region=r['id'],side=side,frame=frame.name,boundary_vertices=ids,
                            source_bounds=[list(r['lo']),list(r['hi'])],stand_off=.045))

active=groups['05'];guard_rows=[]
for end,label,heights in [(-1,'Front bumper guard',[.43,.67,1.035]),(1,'Rear engine guard',[.51,.89,1.11])]:
    def guardpoint(x,z):
        p=hit((x,end*4,z),(0,-end,0));return p+Vector((0,end*.105,0))
    for z in heights:
        path=[guardpoint(x,z) for x in [-.76,-.60,-.38,0,.38,.60,.76]]
        tube(label+' | curved crossbar',path,.023,steel)
    for x in [-.76,-.37,.37,.76]:
        path=[guardpoint(x,z) for z in [heights[0],(heights[0]+heights[-1])/2,heights[-1]]]
        tube(label+' | upright',path,.023,steel)
    for x in [-.52,.52]:
        p=hit((x,end*4,.40),(0,-end,0));q=guardpoint(x,heights[0])
        beam(label+' | contacting bumper mount',p,q,.045,steel)
        bolt(label+' | attachment bolt',q,(0,end,0))
    guard_rows.append(dict(end=label,heights=heights,plating=False))

for name,digest in protected.items():assert signature(bpy.data.objects[name])==digest,name
assert not any(o.name.startswith('Plow |') for o in scene.objects)
scene.name='T2 | Full side steel and fitted bars | review v5'
scene['latest_direction']='No plow; steel bars at front and rear; full side-only plating; bars fitted to actual living windows.'
scene['source_geometry_preserved']=True
scene.camera=bpy.data.objects['Front | survival overall']
report=dict(scope='Blender proposal only; no game/export/deployment',removed_objects=removed,
            protected_meshes_exact=len(protected),source_geometry_exact=True,side_plating=plate_rows,
            windows=window_rows,guards=guard_rows,plow_removed=True,front_rear_plating=False,
            preceding_review=str(Path(bpy.data.filepath).resolve()))
(out/'protection-manifest.json').write_text(json.dumps(report,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'T2_Survival_Review.blend'))
for name,filename in [('Front | survival overall','front.png'),('Rear | medical and roof','rear.png')]:
    scene.camera=bpy.data.objects[name];scene.render.filepath=str(out/filename)
    bpy.ops.render.render(write_still=True)
print('T2_PROTECTION',json.dumps(dict(protected=len(protected),coverage=plate_rows,windows=len(window_rows))))
