"""Add the four remaining source-shaped window guards and strengthen bullbars.

Background Blender LIVE_CHECKPOINT.blend --python THIS -- FRESH_OUTPUT
Art only. Preserves the source, existing side guards, roof, cargo and awning.
"""
from collections import Counter
from pathlib import Path
import hashlib
import json
import math
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

out=Path(sys.argv[sys.argv.index('--')+1]).resolve();assert not out.exists();out.mkdir(parents=True)
scene=bpy.context.scene;scene.frame_set(1);bpy.context.view_layer.update()
input_file=bpy.data.filepath
source=next(o for o in scene.objects if o.get('source_creator')=='TheoClarke')
m=source.data;world=source.matrix_world;inverse=world.inverted();points=[world@v.co for v in m.vertices]
steel=bpy.data.materials['Blackened rack steel'];zinc=bpy.data.materials['Worn zinc bolt heads']
windows=next(c for c in scene.collection.children if c.name.startswith('02 |'))
bumper=next(c for c in scene.collection.children if c.name.startswith('05 |'))
def signature(o):
    return hashlib.sha256(repr((list(tuple(v.co) for v in o.data.vertices),
        list(tuple(p.vertices) for p in o.data.polygons),
        list(tuple(tuple(v.uv) for v in uv.data) for uv in o.data.uv_layers),
        list(tuple(n.vector) for n in o.data.corner_normals),list(tuple(r) for r in o.matrix_world))).encode()).hexdigest()
touched=[o.name for o in scene.objects if o.name.startswith('Front bumper guard |') and
         ('crossbar' in o.name or 'upright' in o.name or 'contacting bumper mount' in o.name)]
touched += [o.name for o in scene.objects if o.name.startswith(('Rack | rubber foot pad',
            'Rack | contacting gutter foot','Awning | source-contacting housing mount'))]
protected={o.name:signature(o) for o in scene.objects if o.type=='MESH' and o.name not in touched}
active=windows
def tube(name,path,radius,mat,closed=False,sides=12):
    path=[Vector(p) for p in path];verts=[];faces=[]
    for i,p in enumerate(path):
        a=path[(i-1)%len(path)] if closed or i else p
        b=path[(i+1)%len(path)] if closed or i<len(path)-1 else p
        tangent=(b-a).normalized();ref=Vector((1,0,0)) if abs(tangent.x)<.9 else Vector((0,0,1))
        u=(ref-tangent*ref.dot(tangent)).normalized();v=tangent.cross(u)
        for j in range(sides):
            angle=math.tau*j/sides;verts.append(p+radius*(math.cos(angle)*u+math.sin(angle)*v))
    for i in range(len(path) if closed else len(path)-1):
        k=(i+1)%len(path)
        for j in range(sides):faces.append((i*sides+j,i*sides+(j+1)%sides,k*sides+(j+1)%sides,k*sides+j))
    if not closed:faces += [tuple(reversed(range(sides))),tuple((len(path)-1)*sides+j for j in range(sides))]
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);active.objects.link(o);mesh.materials.append(mat)
    for p in mesh.polygons:p.use_smooth=len(p.vertices)==4
    return o
def box(name,center,dims,mat):
    bpy.ops.mesh.primitive_cube_add(size=1,location=center);o=bpy.context.object;o.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    for c in list(o.users_collection):c.objects.unlink(o)
    active.objects.link(o);o.name=name;o.data.materials.append(mat)
    bevel=o.modifiers.new('Rounded steel edges','BEVEL');bevel.width=.004;bevel.segments=2
    o.modifiers.new('Broad face normals','WEIGHTED_NORMAL');return o
def beam(name,a,b,width,mat):
    a,b=Vector(a),Vector(b);d=b-a
    o=box(name,(a+b)/2,(width,width,d.length),mat);o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return o
def source_hit(origin,direction):
    ok,p,n,f=source.ray_cast(inverse@Vector(origin),(inverse.to_3x3()@Vector(direction)).normalized());assert ok
    return world@p
def area(loop,axis):
    pts=[points[v] for v in loop]
    return abs(sum(a[axis]*b.z-b[axis]*a.z for a,b in zip(pts,pts[1:]+pts[:1])))/2

# Identify semantic panes from the supplied source's actual UV seams.
uv=m.uv_layers[0].data;parents=list(range(len(m.polygons)));edges={}
def find(i):
    while parents[i]!=i:parents[i]=parents[parents[i]];i=parents[i]
    return i
for p in m.polygons:
    loops=list(p.loop_indices)
    for a,b in zip(loops,loops[1:]+loops[:1]):
        edge=tuple(sorted([(m.loops[a].vertex_index,tuple(round(x,5) for x in uv[a].uv)),
                           (m.loops[b].vertex_index,tuple(round(x,5) for x in uv[b].uv))]))
        if edge in edges:parents[find(p.index)]=find(edges[edge])
        else:edges[edge]=p.index
groups={}
for p in m.polygons:groups.setdefault(find(p.index),[]).append(p.index)
regions=[]
for key,polys in groups.items():
    ids=set(v for i in polys for v in m.polygons[i].vertices);pts=[points[v] for v in ids]
    lo=Vector([min(p[i] for p in pts) for i in range(3)]);hi=Vector([max(p[i] for p in pts) for i in range(3)])
    if len(polys)==162 and lo.z>1.29 and hi.z<1.70 and hi.y<-.79 and hi.y-lo.y>.8:
        regions.append(dict(id=key,polys=polys,lo=lo,hi=hi,role='cab side',axis=1,normal=Vector((1 if lo.x>0 else -1,0,0))))
    elif len(polys)==256 and lo.y<-2 and hi.y<-1.6 and lo.z>1.29:
        regions.append(dict(id=key,polys=polys,lo=lo,hi=hi,role='windshield',axis=0,normal=Vector((0,-1,0))))
    elif len(polys)==158 and lo.y>1.9 and lo.z>1.29 and hi.z<1.66:
        regions.append(dict(id=key,polys=polys,lo=lo,hi=hi,role='rear window',axis=0,normal=Vector((0,1,0))))
assert len(regions)==4
window_rows=[]
for r in regions:
    counts=Counter()
    for i in r['polys']:
        ids=list(m.polygons[i].vertices)
        for a,b in zip(ids,ids[1:]+ids[:1]):counts[tuple(sorted((a,b)))]+=1
    adjacency={}
    for (a,b),count in counts.items():
        if count==1:adjacency.setdefault(a,[]).append(b);adjacency.setdefault(b,[]).append(a)
    assert all(len(v)==2 for v in adjacency.values())
    loops=[];todo=set(adjacency)
    while todo:
        first=next(iter(todo));loop=[first];prev=None;cur=first
        while True:
            nex=next(v for v in adjacency[cur] if v!=prev)
            if nex==first:break
            loop.append(nex);prev,cur=cur,nex
        todo.difference_update(loop);loops.append(loop)
    ids=max(loops,key=lambda loop:area(loop,r['axis']));border=[points[v] for v in ids]
    offset=r['normal']*(.055 if r['role']=='windshield' else .045)
    frame=tube(f'Window {r["id"]} | {r["role"]} fitted perimeter',[p+offset for p in border],.0135,steel,True)
    frame['source_boundary_vertices']=ids;frame['source_offset']=list(offset);frame['ring_sides']=12;frame['window_role']=r['role']
    tree=BVHTree.FromPolygons(points,[list(m.polygons[i].vertices) for i in r['polys']],all_triangles=False)
    for fraction in [.24,.50,.76]:
        z=r['lo'].z+(r['hi'].z-r['lo'].z)*fraction;cross=[]
        for a,b in zip(border,border[1:]+border[:1]):
            if (a.z<=z<b.z) or (b.z<=z<a.z):cross.append(a+(b-a)*((z-a.z)/(b.z-a.z)))
        assert len(cross)>=2
        a,b=min(cross,key=lambda p:p[r['axis']]),max(cross,key=lambda p:p[r['axis']]);path=[]
        for j in range(13):
            p=a+(b-a)*j/12
            if j not in {0,12}:
                location,normal,index,distance=tree.ray_cast(p+r['normal']*2,-r['normal'])
                assert location is not None;p=location
            path.append(p+offset)
        tube(f'Window {r["id"]} | coarse horizontal bar',path,.0125,steel)
    center=(r['lo']+r['hi'])/2
    for h in [-1,1]:
        for zsign in [-1,1]:
            target=center.copy();target[r['axis']]=r['lo'][r['axis']] if h<0 else r['hi'][r['axis']]
            target.z=r['lo'].z if zsign<0 else r['hi'].z
            p=min(border,key=lambda p:(p-target).length)
            outside=p.copy();outside[r['axis']]+=h*.016;outside.z+=zsign*.016
            anchor=source_hit(outside+r['normal']*2,-r['normal'])
            beam(f'Window {r["id"]} | frame-contact bracket',anchor,p+offset,.024,steel)
            tube(f'Window {r["id"]} | bracket bolt',[p+offset,p+offset+r['normal']*.012],.0105,zinc,sides=10)
    window_rows.append(dict(role=r['role'],region=r['id'],frame=frame.name,boundary_vertices=ids,offset=list(offset)))

active=bumper;reinforced=[]
for o in scene.objects:
    if not o.name.startswith('Front bumper guard |'):continue
    if 'crossbar' in o.name or 'upright' in o.name:
        assert len(o.data.vertices)%12==0
        for start in range(0,len(o.data.vertices),12):
            ring=list(o.data.vertices)[start:start+12];center=sum((v.co for v in ring),Vector())/12
            for v in ring:v.co=center+(v.co-center)*(.034/.023)
        o.data.update();o['reinforced_tube_radius_m']=.034
        reinforced.append(dict(object=o.name,diameter_m=.068))
    elif 'contacting bumper mount' in o.name:
        for v in o.data.vertices:v.co.x*=.065/.045;v.co.y*=.065/.045
        o.data.update();o['reinforced_mount_gauge_m']=.065
def frontpoint(x,z):return source_hit((x,-4,z),(0,1,0))+Vector((0,-.105,0))
for side in [-1,1]:
    a=frontpoint(side*.76,.43);b=frontpoint(side*.37,.67)
    tube('Front bumper guard | lower diagonal brace',[a,b],.023,steel)
    beam('Front bumper guard | chassis tie',(side*.43,-1.78,.31),frontpoint(side*.37,.43),.060,steel)
    # Small mounting gussets are hardware, not front armour plating.
    p=frontpoint(side*.37,.43)
    verts=[p+Vector((0,.01,0)),p+Vector((0,.13,0)),p+Vector((0,.01,.10))]
    mesh=bpy.data.meshes.new('Front mount gusset');mesh.from_pydata(verts,[],[(0,1,2)]);mesh.update()
    o=bpy.data.objects.new('Front bumper guard | triangular mount gusset',mesh);active.objects.link(o);mesh.materials.append(steel)
    sol=o.modifiers.new('Gusset thickness','SOLIDIFY');sol.thickness=.010

# The earlier x=.73 downward probes could land on sloped glazing. New cab
# guards expose that conflict. Anchor on the identified solid-roof region and
# tilt the rubber pads with the actual contact normal instead.
roof=[polys for polys in groups.values() if len(polys)==2816 and
      min(points[v].z for i in polys for v in m.polygons[i].vertices)>1.73]
assert len(roof)==1;roof_faces=set(roof[0]);mount_rows=[]
def roof_anchor(x,y):
    ok,p,n,index=source.ray_cast(inverse@Vector((x,y,3)),(inverse.to_3x3()@Vector((0,0,-1))).normalized())
    assert ok and index in roof_faces,('Anchor must contact solid roof',x,y,index)
    p=world@p;n=(world.inverted().transposed().to_3x3()@n).normalized()
    mount_rows.append(dict(point=list(p),normal=list(n),source_face=index,solid_roof=True))
    return p,n
rack=next(c for c in scene.collection.children if c.name.startswith('03 |'))
awning=next(c for c in scene.collection.children if c.name.startswith('04 |'))
for o in list(scene.objects):
    if o.name.startswith(('Rack | rubber foot pad','Rack | contacting gutter foot','Awning | source-contacting housing mount')):
        bpy.data.objects.remove(o,do_unlink=True)
active=rack
rubber=bpy.data.materials['Poly Haven CC0 | rubber_tiles']
for side in [-1,1]:
    for y in [-1.25,.10,1.40]:
        p,n=roof_anchor(side*.66,y)
        pad=box('Rack | rubber foot pad',p+n*.006,(.11,.14,.012),rubber)
        pad.rotation_euler=n.to_track_quat('Z','Y').to_euler()
        beam('Rack | contacting gutter foot',p+n*.012,(side*.61,y,2.02),.034,steel)
active=awning
for y in [-1.15,.10,1.35]:
    p,n=roof_anchor(-.66,y)
    beam('Awning | source-contacting housing mount',p+n*.012,(-.89,y,2.03),.028,steel)
for name,digest in protected.items():assert signature(bpy.data.objects[name])==digest,name
frames=[o for o in scene.objects if 'source_boundary_vertices' in o]
assert len(frames)==8
scene.name='T2 | All windows guarded | review v8'
scene['latest_direction']='Bars over all eight glazing regions including windshield; stronger front bumper guard. Side-only plating retained.'
scene.frame_set(1);scene.camera=bpy.data.objects['Front | survival overall']
report=dict(scope='Blender art only; no native strength/collision/game result',input=input_file,
            protected_existing_meshes=len(protected),added_window_guards=window_rows,total_window_guards=8,
            reinforced_tubes=reinforced,main_tube_diameter_before_m=.046,main_tube_diameter_after_m=.068,
            mount_gauge_before_m=.045,mount_gauge_after_m=.065,diagonal_braces=2,chassis_ties=2,gussets=2,
            solid_roof_anchors=mount_rows,
            side_only_plating_retained=True,plow_removed=True)
(out/'all-window-manifest.json').write_text(json.dumps(report,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'T2_Survival_Review.blend'))
for camera,filename in [('Front | survival overall','front.png'),('Rear | medical and roof','rear.png')]:
    scene.camera=bpy.data.objects[camera];scene.render.filepath=str(out/filename);bpy.ops.render.render(write_still=True)
print('T2_ALL_WINDOWS',json.dumps(dict(added=len(window_rows),total=len(frames),protected=len(protected),reinforced_tubes=len(reinforced))))
