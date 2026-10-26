"""Background geometry check of original offset hardware and bounded seam depths."""
from pathlib import Path
from collections import defaultdict
import ast,json,math,runpy
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[3]
n=runpy.run_path(str(ROOT/'tools/cortado/doors/measure-driver-clearance.py'))
source=n['source_polygons'];fixed=dict(n['fixed']);bvh=n['bvh'];intersections=n['actual_intersections'];out=n['OUT']
module=ast.parse((ROOT/'tools/cortado/doors/driver_export.py').read_text())
body=next(node for node in module.body if isinstance(node,ast.FunctionDef) and node.name=='export_driver').body
functions=[node for node in body if isinstance(node,ast.FunctionDef) and node.name in ('hardware_corner','add_hardware','box','beam','cylinder')]
hardware=next(node for node in body if isinstance(node,ast.If) and isinstance(node.test,ast.Name) and node.test.id=='OFFSET')
ctx=dict(OFFSET=True,PIVOT_SOURCE=(1.225,-2.6817,.87),moving=[],fixed=[],moving_owners=[],fixed_owners=[],new_hardware=[],moving_source_faces=[],fixed_source_faces=[],math=math,Vector=Vector)
exec(compile(ast.Module(body=functions+[hardware],type_ignores=[]),'<original hinge primitives>','exec'),ctx)
def source_poly(poly):return [Vector((-c['p'][0]/10,c['p'][2]/10,c['p'][1]/10+.365)) for c in poly]
moving_by_name=dict(n['moving_by_name'])
for owner,poly in zip(ctx['moving_owners'],ctx['moving']):moving_by_name.setdefault(owner,[]).append(source_poly(poly))
for old in ('Driver hinge barrel','Driver hinge barrel.001','Driver hinge leaf','Driver hinge leaf.002'):fixed.pop(old,None);source.pop(old,None)
for owner,poly in zip(ctx['fixed_owners'],ctx['fixed']):source.setdefault(owner,[]).append(source_poly(poly))
for owner in set(ctx['fixed_owners']):fixed[owner]=bvh(source[owner])
pivot=Vector(ctx['PIVOT_SOURCE']);sweep=[]
critical=('Cortado welded body shell','Upper side clearance lamp.002','Reinforced front bumper','Twin headlamp bright housing.001','Driver metal sill','Driver restored front A-pillar',*sorted(set(ctx['fixed_owners'])))
for degree in range(0,71):
 r=Matrix.Rotation(math.radians(-degree),3,'Z');collisions={}
 for owner,polys in moving_by_name.items():
  # Geometry inside the intentionally coaxial pin is mating hardware, not an
  # independently moving rigid-body collision. Other contacts remain visible.
  posed=[[pivot+r@(p-pivot) for p in poly] for poly in polys];tree=bvh(posed)
  for name in critical:
   if 'moving knuckle' in owner and 'hinge pin' in name:continue
   hits=[]
   for i,j in tree.overlap(fixed[name]):hits.extend(intersections(posed[i],source[name][j]))
   if hits:collisions[owner+' / '+name]=[[min(p[i] for p in hits) for i in range(3)],[max(p[i] for p in hits) for i in range(3)]]
 sweep.append(dict(degrees=degree,collisions=collisions))
# A nearest-surface distance alone cannot distinguish inside from outside.
# Pair it with bounded parity rays through each closed native source solid.
def penetration(point,tree):
 loc,normal,index,distance=tree.find_nearest(point)
 if loc is None or distance>.04:return 0
 direction=Vector((1,.173,.137)).normalized();origin=point+direction*.000001;count=0
 for _ in range(16):
  loc,normal,index,d=tree.ray_cast(origin,direction,10)
  if loc is None:break
  count+=1;origin=loc+direction*.00001
 return distance if count%2 else 0
seams=[]
for degree in (0,1,3,5,7,9,11,13,15):
 r=Matrix.Rotation(math.radians(-degree),3,'Z');bytarget={}
 for target in ('Cortado welded body shell','Driver metal sill'):
  deepest=(0,None,None)
  for owner,polys in moving_by_name.items():
   if owner!='Driver separate cab door' and 'moving tongue' not in owner:continue
   samples=set()
   for poly in polys:
    p=[pivot+r@(v-pivot) for v in poly]
    samples.update(tuple(v) for v in p)
    samples.update(tuple((a+b)/2) for a,b in zip(p,p[1:]+p[:1]))
   for xyz in samples:
    point=Vector(xyz)
    if target=='Cortado welded body shell' and point.y> -2.45:continue
    depth=penetration(point,fixed[target])
    if depth>deepest[0]:deepest=(depth,list(point),owner)
  bytarget[target]=dict(depth_mm=deepest[0]*1000,point=deepest[1],owner=deepest[2])
 seams.append(dict(degrees=degree,penetration=bytarget))
result=dict(pivot_source_m=list(pivot),sweep=sweep,seam_depth_samples=seams,notes=['Closed geometry is unchanged except original new hinge hardware.','Pin-through-knuckle mating is excluded by name; all other triangle contacts reported.','Depth is sampled nearest surface inside parity-tested source solids, not a physics certification.'])
(out/'offset-hinge-clearance.json').write_text(json.dumps(result,indent=2)+'\n')
for row in sweep:
 if row['collisions']:print('OFFSET_CONTACT',row['degrees'],list(row['collisions']),flush=True)
print('OFFSET_SEAMS',json.dumps(seams),flush=True)
