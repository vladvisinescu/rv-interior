"""Reproduce the 2026-10-26 Cortado Nightcap audit correction in a fresh WORKING copy.

Start with the approved checkpoint (SHA-256
feb51ffa2aa423aefa7b5c528887a186b43ecbd8169b8a68ee177f85515d6b79),
save it under .local/cortado-audit-fixes-20261026/ first, then run this
script in Blender. It intentionally refuses the approved filepath and a
second application. It edits only the active preview scene and saves that
working copy. No exports, game changes or deployments are performed.
"""

import bpy,math,json,bmesh
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;s.frame_set(1)
assert s.name=='Nightcap - compact rack vehicle preview', 'Select the approved vehicle preview scene'
assert 'cortado-audit-fixes-20261026' in bpy.data.filepath
col=bpy.data.collections.get('AUDIT FIXES - supports and mounts')
if col is None:col=bpy.data.collections.new('AUDIT FIXES - supports and mounts');s.collection.children.link(col)
root=s.objects['Nightcap preview | 65 Cortado Nightcap'];roofroot=s.objects['Vehicle roof | Roof rack study']
steel=bpy.data.materials['Door concept | satin graphite hardware'];paint=bpy.data.materials['Nightcap | Faded plum paint'];rubber=bpy.data.materials['Door concept | soft black seals'];alloy=bpy.data.materials['Solar study | cast aluminum']
faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(n,center,dims,mat,parent,bevel=.003):
 if n in s.objects:bpy.data.objects.remove(s.objects[n],do_unlink=True)
 verts=[(x*dims[0]/2,y*dims[1]/2,z*dims[2]/2) for x,y,z in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 me=bpy.data.meshes.new(n);me.from_pydata(verts,[],faces);me.materials.append(mat)
 o=bpy.data.objects.new(n,me);col.objects.link(o);o.parent=parent;o.matrix_world=Matrix.Translation(Vector(center))
 if bevel:
  m=o.modifiers.new('Small formed edge','BEVEL');m.width=bevel;m.segments=3
 return o
def beam(n,a,b,width,depth,mat,parent,bevel=.002):
 a=Vector(a);b=Vector(b);o=box(n,(a+b)/2,(width,depth,(b-a).length),mat,parent,bevel);o.matrix_world=Matrix.Translation((a+b)/2)@(b-a).to_track_quat('Z','Y').to_matrix().to_4x4();return o
def geom(n):
 dg=bpy.context.evaluated_depsgraph_get();e=s.objects[n].evaluated_get(dg);m=e.to_mesh();v=[e.matrix_world@p.co for p in m.vertices];f=[tuple(p.vertices) for p in m.polygons];b=BVHTree.FromPolygons(v,f);e.to_mesh_clear();return b

# F01/F02: fixed opening and wheel-tub clearance.
assert len(s.objects)==1266, 'Open a fresh copy of the approved 1266-object checkpoint first'
assert not any(o.name.startswith('Audit fix |') for o in s.objects), 'Refinement already applied'
assert not any(len(o.users_scene)>1 for o in s.objects), 'Unexpected shared scene objects'
for o in s.objects:
 if o.type in {'MESH','CURVE','FONT'} and o.data.users>1:o.data=o.data.copy()
def applymod(o,m):
 bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.modifier_apply(modifier=m.name);o.select_set(False)
def cutbox(o,center,dimensions,label):
 bpy.ops.mesh.primitive_cube_add(size=1,location=center);c=bpy.context.object;c.name=label
 for v in c.data.vertices:
  for i in range(3):v.co[i]*=dimensions[i]
 m=o.modifiers.new(label,'BOOLEAN');m.object=c
 m.operation=next(i.identifier for i in m.bl_rna.properties['operation'].enum_items if i.identifier=='DIFFERENCE')
 m.solver=next(i.identifier for i in m.bl_rna.properties['solver'].enum_items if i.identifier=='EXACT')
 applymod(o,m);bpy.data.objects.remove(c,do_unlink=True)
floor=s.objects['Nightcap preview | Floor and cab sill']
for side,sign in [('Driver',1),('Passenger',-1)]:
 cutbox(floor,(sign*1.177,-2.61,.385),(.30,.38,.20),'Audit fix | '+side+' swept floor relief')
 seal=s.objects['Door concept | '+side+' inner perimeter seal']
 for sp in seal.data.splines:
  for p in sp.points:
   if p.co.y < -2.30:p.co.x=sign*.995
 ret=s.objects['Door concept | '+side+' front return']
 for v in ret.data.vertices:
  if abs(v.co.x)<1.046:v.co.x=sign*1.046
 ret.data.update();outer=set()
 for p in ret.data.polygons:
  if p.normal.x*sign>.9 and all(abs(abs(ret.data.vertices[i].co.x)-1.046)<.00001 for i in p.vertices):outer.update(p.vertices)
 for i in outer:ret.data.vertices[i].co.x=sign*1.047
 ret.data.update()
 door=s.objects['Nightcap preview | '+side+' separate cab door']
 for v in door.data.vertices:
  if abs(v.co.x)<1.045 and v.co.y < -2.30:v.co.x=sign*1.045
 names=['Door concept | Wheel arch rolled protective lip'+('.002' if side=='Driver' else '')+' - fixed','Door concept | Tapered side paint ribbon'+('.002' if side=='Driver' else '')+' - fixed','Door concept | Tapered side paint ribbon'+('.003' if side=='Driver' else '.001')+' - fixed']
 for n in names:
  o=s.objects[n]
  for v in o.data.vertices:
   w=o.matrix_world@v.co
   if w.y < -1.2257:w.y=-1.2257;v.co=o.matrix_world.inverted()@w
for an,bn in [('Nightcap preview | Pressed steel inner wheel tub','Nightcap preview | Pressed steel inner wheel tub.002'),('Nightcap preview | Pressed steel inner wheel tub.001','Nightcap preview | Pressed steel inner wheel tub.003')]:
 a=s.objects[an];b=s.objects[bn];a.data=b.data.copy()
 for v in a.data.vertices:
  w=b.matrix_world@v.co;w.x=-w.x;v.co=a.matrix_world.inverted()@w
 for p in a.data.polygons:p.flip()
 for m in a.modifiers:
  if m.type=='SOLIDIFY':
   sm=next(mb for mb in b.modifiers if mb.type=='SOLIDIFY');m.thickness=sm.thickness;m.offset=sm.offset
bpy.context.view_layer.update()

# F04/F07/F12: mounting seats, mirrors, small finish consistency.
# Split the tiny tread grooves at the existing fixed/moving sill seam.
for side,sign in [('Driver',1),('Passenger',-1)]:
 pivot=s.objects['Door concept | '+side+' pivot']
 for i in range(4):
  n='Nightcap preview | '+side+' sill groove'+('' if i==0 else '.'+str(i).zfill(3));o=s.objects[n]
  for v in o.data.vertices:
   w=o.matrix_world@v.co
   if abs(w.x)<1.140:w.x=sign*1.140;v.co=o.matrix_world.inverted()@w
  if i<3:
   y=-2.2567+i*.07;box('Audit fix | '+side+' fixed sill groove '+str(i+1),(sign*1.13145,y,.385),(.0081,.006,.004),rubber,root,.0007)
 # A sculpted mounting plinth follows the curved skin behind each hinge gasket.
 skin=geom('Nightcap preview | '+side+' separate cab door')
 for i in [1,2]:
  z=.57 if i==1 else 1.17;ys=[-2.629,-2.608,-2.587,-2.566,-2.543];zs=[z-.054,z,z+.054]
  vs=[]
  for front in [False,True]:
   for zz in zs:
    for yy in ys:
     h=skin.ray_cast(Vector((sign*1.4,yy,zz)),Vector((-sign,0,0)),1)
     assert h[0] is not None
     xx=sign*1.1732 if front else h[0].x-sign*.0015
     vs.append((xx,yy,zz))
  fs=[];ny=len(ys);nz=len(zs);layer=ny*nz
  for iz in range(nz-1):
   for iy in range(ny-1):
    a=iz*ny+iy;b=a+1;c=b+ny;d=a+ny
    fs.extend([(a,d,c,b),(a+layer,b+layer,c+layer,d+layer)])
  perimeter=[i for i in range(ny)]+[iz*ny+ny-1 for iz in range(1,nz)]+[(nz-1)*ny+iy for iy in range(ny-2,-1,-1)]+[iz*ny for iz in range(nz-2,0,-1)]
  for k in range(len(perimeter)):
   a=perimeter[k];b=perimeter[(k+1)%len(perimeter)];fs.append((a,b,b+layer,a+layer))
  if sign<0:fs=[tuple(reversed(f)) for f in fs]
  n='Audit fix | '+side+' hinge '+str(i)+' formed mounting plinth';me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.materials.append(paint);o=bpy.data.objects.new(n,me);col.objects.link(o);o.parent=pivot;o.matrix_world=Matrix.Identity(4)
 # Compact mirror boss on the actual skin; arm remains in the door hierarchy.
 box('Audit fix | '+side+' mirror mounting boss',(sign*1.1858,-2.18094,1.23),(.036,.056,.067),steel,pivot,.006)
# Rear hinge pads bridge to the real rear body and the leaf without changing the axis.
for i,z in [(1,.52),(2,1.12),(3,1.92)]:
 pivot=s.objects['Door concept | Rear pivot']
 box('Audit fix | Rear hinge '+str(i)+' door mounting pad',(.141,2.6896,z),(.074,.0112,.108),paint,pivot,.002)
 box('Audit fix | Rear hinge '+str(i)+' body mounting pad',(.218,2.6754,z),(.074,.0402,.108),paint,root,.003)
 for suffix in ['', '.001']:
  o=s.objects['Door concept | Rear hinge '+str(i)+' leaf gasket'+suffix]
  for v in o.data.vertices:
   w=o.matrix_world@v.co
   if w.y>2.697:w.y=2.700;v.co=o.matrix_world.inverted()@w
# Lamp bases reach the fixed roof shoulder and receive their existing lenses.
for i in range(4):
 n='Nightcap preview | Upper side clearance lamp'+('' if i==0 else '.'+str(i).zfill(3));o=s.objects[n];pts=[o.matrix_world@Vector(c) for c in o.bound_box];x=sum(p.x for p in pts)/8;y=sum(p.y for p in pts)/8;sign=1 if x>0 else -1
 box('Audit fix | Clearance lamp '+str(i+1)+' roof base',(sign*1.1714,y,2.014),(.030,.056,.056),steel,root,.005)
# Match the very small bilateral raised-reveal discrepancy to the driver-side source.
a=s.objects['Nightcap preview | Passenger cab window raised reveal'];b=s.objects['Nightcap preview | Driver cab window raised reveal'];a.data=b.data.copy()
for v in a.data.vertices:
 w=b.matrix_world@v.co;w.x=-w.x;v.co=a.matrix_world.inverted()@w
for p in a.data.polygons:p.flip()
bpy.context.view_layer.update()
print('Added seated hinge plinths, mirror bosses, fixed grooves and lamp bases. Objects',len(s.objects))

# F03/F10/F11: bearing grid, equipment feet and rear carrier.
rackmat=bpy.data.materials['Rack study | Nightcap | Roof equipment charcoal']
# Weld lower side rails into the crossmembers.
for i in range(3,7):
 o=s.objects['Vehicle roof | Rack study | Roof rack crossmember.'+str(i).zfill(3)]
 for v in o.data.vertices:
  w=o.matrix_world@v.co;w.x*=1.05/1.025;v.co=o.matrix_world.inverted()@w
# A shallow welded bearer grid ties the existing trays and new feet to all four beams.
for i,x in enumerate([-.90,-.54,-.16,.25,.46,.85]):
 box('Audit fix | Rack longitudinal bearer '+str(i+1),(x,1.20,2.320),(.025,2.235,.021),rackmat,roofroot,.002)
for i,x in enumerate([-.90,-.16]):
 for j,y in enumerate([.22,1.30]):
  box('Audit fix | Solar support foot '+str(i+1)+'-'+str(j+1),(x,y,2.3425),(.090,.080,.026),alloy,roofroot,.002)
for i,x in enumerate([.25,.46]):
 for j,y in enumerate([1.04,1.44]):
  box('Audit fix | Case bearing pad '+str(i+1)+'-'+str(j+1),(x,y,2.341),(.055,.080,.023),rubber,roofroot,.002)
 for j,y in enumerate([1.71,1.89]):
  box('Audit fix | Aux shoe bearing pad '+str(i+1)+'-'+str(j+1),(x,y,2.3345),(.055,.060,.010),rubber,roofroot,.0015)
box('Audit fix | Twin can carrier tray',(.70,2.14,2.3355),(.57,.36,.012),rackmat,roofroot,.003)
for j,y in enumerate([.33,1.43]):
 box('Audit fix | Canvas strap saddle '+str(j+1),(.85,y,2.335),(.12,.065,.011),rubber,roofroot,.002)
for i in range(6,14):
 o=s.objects['Vehicle roof | Rack study | Rack shoe bolt.'+str(i).zfill(3)];m=o.matrix_world.copy();m.translation.x=.96 if m.translation.x>0 else -.96;m.translation.z-=.0035;o.matrix_world=m
# Rear tire carrier: saddle heights sampled on the real tire arc.
t=geom('Nightcap preview | Rear spare Rear driver tire carcass')
for i,x in enumerate([.46,.94]):
 q=t.ray_cast(Vector((x,2.82,1.1)),Vector((0,0,1)),1);assert q[0] is not None
 top=q[0].z+.001;name='Nightcap preview | Spare mounting cradle'+('' if i==0 else '.001');o=s.objects[name];oldtop=max((o.matrix_world@Vector(c)).z for c in o.bound_box);m=o.matrix_world.copy();m.translation.z+=top-oldtop;o.matrix_world=m
 box('Audit fix | Rear spare saddle rubber '+str(i+1),(x,2.82,top-.001),(.045,.115,.008),rubber,root,.002)
 beam('Audit fix | Rear spare cradle riser '+str(i+1),(x,2.682,1.18),(x,2.682,top-.018),.044,.038,steel,root,.003)
 box('Audit fix | Rear spare carrier body pad '+str(i+1),(x,2.668,1.25),(.075,.030,.18),steel,root,.003)
box('Audit fix | Rear spare central carrier base',(.7,2.669,1.61),(.20,.030,.20),steel,root,.004)
beam('Audit fix | Rear spare central carrier post',(.7,2.67,1.61),(.7,2.95,1.61),.075,.075,steel,root,.004)
bpy.context.view_layer.update()
print('Installed connected rack bearers, load feet/trays, exposed shoe bolts and rear spare carrier',len(s.objects))

# F05/F06/F08: fixed guard joints, glass contact, cable terminations.
# Weld the guard bars to intersections of the frame centreline at the bar height.
for idx in range(4):
 name='Nightcap preview | Windscreen horizontal guard'+('' if idx==0 else '.'+str(idx).zfill(3));o=s.objects[name]
 frame=s.objects['Nightcap preview | Windscreen guard frame'+('' if idx<2 else '.001')];sp=frame.data.splines[0];pts=[frame.matrix_world@Vector(p.co[:3]) for p in sp.points];pts.append(pts[0]);z=(o.matrix_world@Vector(o.data.splines[0].points[0].co[:3])).z;targets=[]
 for a,b in zip(pts,pts[1:]):
  if abs(b.z-a.z)>1e-7 and min(a.z,b.z)<=z<=max(a.z,b.z):targets.append(a+(b-a)*((z-a.z)/(b.z-a.z)))
 assert len(targets)>=2
 for p in o.data.splines[0].points:
  w=o.matrix_world@Vector(p.co[:3]);best=targets[0]
  for t in targets:
   if (t-w).length<(best-w).length:best=t
  v=o.matrix_world.inverted()@best;p.co=(*v,1)
# Short fixed guard brackets connect to the cowl and roof; all heads seat on brackets.
for side,sign in [('Passenger',-1),('Driver',1)]:
 beam('Audit fix | '+side+' lower guard bracket',(sign*.94,-2.671,1.18),(sign*1.012,-2.739,1.232),.020,.024,steel,root,.003)
 box('Audit fix | '+side+' lower guard body plate',(sign*.94,-2.669,1.18),(.060,.025,.042),steel,root,.003)
 box('Audit fix | '+side+' upper guard roof bracket',(sign*1.04,-2.454,2.022),(.060,.025,.065),steel,root,.004)
 for upper in [False,True]:
  idx=(0 if side=='Passenger' else 2)+(1 if upper else 0);n='Nightcap preview | Windscreen frame anchor'+('' if idx==0 else '.'+str(idx).zfill(3));o=s.objects[n];m=o.matrix_world.copy();m.translation=Vector((sign*(1.047 if upper else .94),-2.470 if upper else -2.685,2.010 if upper else 1.18));o.matrix_world=m
# Wiping edges follow the actual raked glass. Their arms finish on the blade and cowl boot.
body=geom('Nightcap preview | Cortado welded body shell')
for half,suffix in [('-1',''),('1','.001')]:
 blade=s.objects['Nightcap preview | Wiper rubber blade'+suffix];glass=geom('Nightcap preview | Split windshield '+half+' glass');old=[];new=[]
 for sp in blade.data.splines:
  for p in sp.points:
   w=blade.matrix_world@Vector(p.co[:3]);q=glass.find_nearest(w);normal=q[1].copy()
   if normal.y>0:normal=-normal
   t=q[0]+normal*(blade.data.bevel_depth-.0005);old.append(w);new.append(t);v=blade.matrix_world.inverted()@t;p.co=(*v,1)
 arm=s.objects['Nightcap preview | Wiper articulated arm'+suffix];ps=arm.data.splines[0].points
 first=arm.matrix_world@Vector(ps[0].co[:3]);hit=body.ray_cast(Vector((first.x,-3,1.175)),Vector((0,1,0)),1);assert hit[0] is not None
 first=Vector((first.x,hit[0].y-.020,1.175));v=arm.matrix_world.inverted()@first;ps[0].co=(*v,1)
 end=arm.matrix_world@Vector(ps[-1].co[:3]);a=old[0];b=old[-1];u=max(0,min(1,(end-a).dot(b-a)/(b-a).length_squared));target=new[0]+(new[-1]-new[0])*u
 v=arm.matrix_world.inverted()@target;ps[-1].co=(*v,1)
 box('Audit fix | Wiper pivot boot '+half,(first.x,hit[0].y-.009,1.175),(.039,.025,.039),rubber,root,.009)
# Correct the bare output-loom end into a real roof gland behind the rack.
loom=s.objects['Vehicle roof | Solar study | sheathed output loom'];sp=loom.data.splines[0];extra=[(-.975,2.35,2.365),(-.91,2.43,2.31)]
roof=geom('Nightcap preview | Crowned roof and rounded shoulders');q=roof.ray_cast(Vector((-.74,2.46,3)),Vector((0,0,-1)),2);assert q[0] is not None;z=q[0].z
extra.append((-.74,2.46,z+.039));ps=sp.bezier_points if sp.type=='BEZIER' else sp.points;oldcount=len(ps)
if oldcount==4:ps.add(len(extra))
for i,v in enumerate(extra):
 p=loom.matrix_world.inverted()@Vector(v)
 if sp.type=='BEZIER':ps[4+i].co=p
 else:ps[4+i].co=(*p,1)
if sp.type=='BEZIER':
 for p in sp.bezier_points:
  opts=[a.identifier for a in p.bl_rna.properties['handle_left_type'].enum_items];p.handle_left_type=next(a for a in opts if a=='AUTO');p.handle_right_type=next(a for a in opts if a=='AUTO')
box('Audit fix | Output loom roof gland base',(-.74,2.46,z+.005),(.080,.075,.012),rubber,root,.006)
box('Audit fix | Output loom sealed gland neck',(-.74,2.46,z+.025),(.035,.035,.038),steel,root,.009)
for i,y in enumerate([1.82,2.10,2.30]):
 box('Audit fix | Loom clip rail tab '+str(i+1),(-1.004,y,2.359),(.094,.026,.020),alloy,roofroot,.002)
 if i==2:box('Audit fix | Added output loom saddle',(-.975,y,2.371),(.037,.018,.018),alloy,roofroot,.003)
# The antenna lead enters an explicit underside boot.
o=s.objects['Vehicle roof | Antenna study | weatherproof lead'];sp=o.data.splines[0];p=(sp.bezier_points if sp.type=='BEZIER' else sp.points)[0];w=o.matrix_world@Vector(p.co[:3]);housing=geom('Vehicle roof | Antenna study | angular phased array housing');q=housing.find_nearest(w);normal=q[1].normalized();tip=q[0]-normal*.004;v=o.matrix_world.inverted()@tip
if sp.type=='BEZIER':
 delta=v-p.co;p.co=v;p.handle_left+=delta;p.handle_right+=delta
else:p.co=(*v,1)
beam('Audit fix | Antenna array cable gland',q[0]+normal*.014,q[0]-normal*.005,.024,.024,rubber,roofroot,.006)
bpy.context.view_layer.update()
print('Guard joints, body brackets, wiper contact and cable terminations corrected',len(s.objects))

# F09: full-width cargo envelopes and matching buckles.
dg=bpy.context.evaluated_depsgraph_get()
def section_points(names,y,width):
 out=[]
 for name in names:
  o=s.objects[name];e=o.evaluated_get(dg);m=e.to_mesh();vs=[e.matrix_world@v.co for v in m.vertices]
  for p in vs:
   if y-width/2-.000001<=p.y<=y+width/2+.000001:out.append((p.x,p.z))
  for ed in m.edges:
   a,b=[vs[i] for i in ed.vertices]
   for yy in [y-width/2,y,y+width/2]:
    if abs(b.y-a.y)>.0000001 and min(a.y,b.y)<=yy<=max(a.y,b.y):
     p=a+(b-a)*((yy-a.y)/(b.y-a.y));out.append((p.x,p.z))
  e.to_mesh_clear()
 return out
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def upper_hull(points):
 chain=[]
 for p in sorted(set(points)):
  while len(chain)>=2 and cross(chain[-2],chain[-1],p)>=-.0000000001:chain.pop()
  chain.append(p)
 return chain
for kind,y,suffix in [('case',1.10,''),('case',1.38,'.001'),('can',2.12,''),('can',2.12,'.001')]:
 n='Vehicle roof | Tiedown study | '+('gray case wrap' if kind=='case' else 'can wrap')+suffix;o=s.objects[n];old=[o.matrix_world@v.co for v in o.data.vertices];left=(old[0]+old[1])/2;right=(old[-2]+old[-1])/2;width=sum((old[i+1]-old[i]).length for i in range(0,len(old),2))/(len(old)/2)
 cargo=['Vehicle roof | Loadout study | Right rear case '+k for k in ['molded body','gasket','lid']] if kind=='case' else ['Vehicle roof | Loadout study | Utility can body'+suffix,'Vehicle roof | Loadout study | Can cap'+suffix,'Vehicle roof | Loadout study | Can carry handle'+suffix]
 hull=upper_hull(section_points(cargo,y,width)+[(left.x,left.z),(right.x,right.z)]);points=[]
 for i,(x,z) in enumerate(hull):
  if i==0:points.append(left.copy());continue
  if i==len(hull)-1:points.append(right.copy());continue
  a=Vector((x-hull[i-1][0],z-hull[i-1][1])).normalized();b=Vector((hull[i+1][0]-x,hull[i+1][1]-z)).normalized();na=Vector((-a.y,a.x));nb=Vector((-b.y,b.x));offset=(na+nb)*(.002/max(.1,1+na.dot(nb)));points.append(Vector((x+offset.x,y,z+offset.y)))
 verts=[]
 for i,p in enumerate(points):
  if i==0:verts.extend([old[0],old[1]])
  elif i==len(points)-1:verts.extend([old[-2],old[-1]])
  else:verts.extend([p-Vector((0,width/2,0)),p+Vector((0,width/2,0))])
 me=bpy.data.meshes.new(n+' fitted envelope');me.from_pydata([tuple(o.matrix_world.inverted()@p) for p in verts],[],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(len(points)-1)])
 for mat in o.data.materials:me.materials.append(mat)
 o.data=me
 # Fit the right-side buckle and its grip to the new taut segment at its existing height.
 bn='Vehicle roof | Tiedown study | '+('case ratchet' if kind=='case' else 'can ratchet')+suffix;buckle=s.objects[bn];oldm=buckle.matrix_world.copy();bz=oldm.translation.z;seg=None
 for a,b in zip(points,points[1:]):
  if a.x>(left.x+right.x)/2 and min(a.z,b.z)<=bz<=max(a.z,b.z) and abs(a.z-b.z)>.00001:seg=(a,b)
 if seg:
  a,b=seg;u=(bz-a.z)/(b.z-a.z);p=a+(b-a)*u;tangent=(a-b).normalized()
  if tangent.z<0:tangent=-tangent
  tangent.y=0;tangent.normalize();normal=Vector((tangent.z,0,-tangent.x));m=Matrix(((normal.x,0,tangent.x),(0,1,0),(normal.z,0,tangent.z))).to_4x4();m.translation=p+normal*.004
  delta=m@oldm.inverted();buckle.matrix_world=m
  grip='Vehicle roof | Tiedown study | '+('case ratchet grip' if kind=='case' else 'can buckle grip')+suffix
  if grip in s.objects:s.objects[grip].matrix_world=delta@s.objects[grip].matrix_world
 print(n,'profile nodes',len(points),'width',round(width,4))
bpy.context.view_layer.update()
print('All four case/can webs refitted to cargo upper envelopes; anchors retained')
for n in ['Vehicle roof | Tiedown study | gray case wrap','Vehicle roof | Tiedown study | gray case wrap.001','Vehicle roof | Tiedown study | can wrap','Vehicle roof | Tiedown study | can wrap.001']:
 for m in s.objects[n].modifiers:
  if m.type=='SOLIDIFY':m.thickness=abs(m.thickness);m.offset=1

# Review corrections: preserve swing clearance and fit the outer tire hull.
# Lift the front fixed lamps above the cab-leaf top; keep them on the roof shoulder.
for idx in [0,2]:
 n='Nightcap preview | Upper side clearance lamp'+('' if idx==0 else '.'+str(idx).zfill(3));o=s.objects[n];m=o.matrix_world.copy();m.translation.z=2.055;o.matrix_world=m
 sign=-1 if idx==0 else 1
 box('Audit fix | Clearance lamp '+str(idx+1)+' roof base',(sign*1.1714,-2.34439,2.055),(.030,.056,.056),steel,root,.005)
# Form steel saddles and a thin rubber liner to the rear tire's full outer radial hull.
dg=bpy.context.evaluated_depsgraph_get();rad=0
for n in ['Nightcap preview | Rear spare Rear driver tire carcass','Nightcap preview | Rear spare Rear driver staggered tire tread']:
 e=s.objects[n].evaluated_get(dg);me=e.to_mesh()
 for v in me.vertices:
  p=e.matrix_world@v.co;rad=max(rad,math.sqrt((p.x-.7)**2+(p.z-1.61)**2))
 e.to_mesh_clear()
rad+=.0006
for idx,x in enumerate([.46,.94]):
 xs=[x-.0225+i*.045/16 for i in range(17)];ys=[2.74,2.875];tops=[1.61-math.sqrt(rad*rad-(xx-.7)**2) for xx in xs];base=min(tops)-.012
 n='Nightcap preview | Spare mounting cradle'+('' if idx==0 else '.001');o=s.objects[n];oldtop=max((o.matrix_world@Vector(c)).z for c in o.bound_box);m=o.matrix_world.copy();m.translation.z+=base-oldtop;o.matrix_world=m
 old='Audit fix | Rear spare saddle rubber '+str(idx+1)
 if old in s.objects:bpy.data.objects.remove(s.objects[old],do_unlink=True)
 for kind in ['formed saddle','saddle rubber']:
  vs=[]
  for layer in [0,1]:
   for yy in ys:
    for j,xx in enumerate(xs):
     zz=(base-.0005 if layer==0 else tops[j]-.0035) if kind=='formed saddle' else tops[j]+(-.004 if layer==0 else 0)
     vs.append((xx,yy,zz))
  nx=len(xs);ln=nx*2;fs=[]
  for j in range(nx-1):fs.extend([(j,j+nx,j+nx+1,j+1),(j+ln,j+1+ln,j+nx+1+ln,j+nx+ln)])
  perimeter=[j for j in range(nx)]+[nx+j for j in range(nx-1,-1,-1)]
  for j,a in enumerate(perimeter):
   b=perimeter[(j+1)%len(perimeter)];fs.append((a,b,b+ln,a+ln))
  nn='Audit fix | Rear spare '+kind+' '+str(idx+1)
  if nn in s.objects:bpy.data.objects.remove(s.objects[nn],do_unlink=True)
  me=bpy.data.meshes.new(nn);me.from_pydata(vs,[],fs);me.materials.append(rubber if kind=='saddle rubber' else steel);ob=bpy.data.objects.new(nn,me);col.objects.link(ob);ob.parent=root;ob.matrix_world=Matrix.Identity(4)
 # Riser ends under the load-bearing cradle rather than passing into the tire.
 beam('Audit fix | Rear spare cradle riser '+str(idx+1),(x,2.682,1.18),(x,2.682,base-.018),.044,.038,steel,root,.003)
# Recalculate outward normals for the new closed formed pads/supports.
for ob in col.objects:
 if ob.type=='MESH':
  bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free()
bpy.context.view_layer.update()
print('Front lamps clear leaf height; rear saddles follow full tire radial hull',rad)
# Seat the solar-controller mounting plate on thin isolating strips over the bearer grid.
for i,x in enumerate([-.90,-.54,-.16]):box('Audit fix | Controller plate bedding '+str(i+1),(x,1.615,2.3315),(.030,.28,.003),rubber,roofroot,.0007)
# Keep the generator front restraints clear of the controller mounting plate.
for suffix in ['', '.001']:
 o=s.objects['Vehicle roof | Tiedown study | generator ratchet strap'+suffix]
 for v in o.data.vertices:
  w=o.matrix_world@v.co
  if w.y<1.64:w.y+=.20;v.co=o.matrix_world.inverted()@w
 h=s.objects['Vehicle roof | Tiedown study | generator front crossmember hook'+suffix];m=h.matrix_world.copy();m.translation.y+=.20;h.matrix_world=m
bpy.context.view_layer.update();print('Controller bedding seated; generator forward hooks on longitudinal bearers behind controller')
for sign,side in [(-1,'Passenger'),(1,'Driver')]:
 box('Audit fix | '+side+' lower guard body plate',(sign*.94,-2.655,1.18),(.060,.025,.032),steel,root,.003)
 for upper in [False,True]:
  idx=(0 if side=='Passenger' else 2)+(1 if upper else 0);n='Nightcap preview | Windscreen frame anchor'+('' if idx==0 else '.'+str(idx).zfill(3));o=s.objects[n];ps=[o.matrix_world@Vector(c) for c in o.bound_box];center=sum(ps,Vector())/8;target=Vector((sign*(1.04 if upper else .94),-2.4685 if upper else -2.6703,2.022 if upper else 1.18));m=o.matrix_world.copy();m.translation+=target-center;o.matrix_world=m
bpy.context.view_layer.update()
for idx,x in enumerate([.46,.94]):
 box('Audit fix | Rear spare carrier body pad '+str(idx+1),(x,2.668,1.28),(.075,.030,.14),steel,root,.003)
 name='Nightcap preview | Spare mounting cradle'+('' if idx==0 else '.001');o=s.objects[name];base=max((o.matrix_world@Vector(c)).z for c in o.bound_box)
 beam('Audit fix | Rear spare cradle riser '+str(idx+1),(x,2.682,1.21),(x,2.682,base-.018),.044,.038,steel,root,.003)
bpy.context.view_layer.update()
print('Rear carrier risers and backing pads clear the lamp bezels')

s.frame_set(2);s.frame_set(1)
s['cortado_audit_refinement']='2026-10-26 F01-F12; Blender review pending'
for o in s.objects:o.select_set(False)
bpy.context.view_layer.objects.active=root
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('Saved Cortado audit refinement:',bpy.data.filepath)

