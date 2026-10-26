"""Offline staged-FBX door sweep and closed outer-coverage evidence.

Run in background Blender solely for its mathutils BVH; no blend file is saved.
Reads actual staged meshes, not reconstructed master approximations.
"""
from pathlib import Path
from collections import defaultdict
import ast,importlib.util,json,math,sys
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon,intersect_ray_tri
ROOT=Path(__file__).resolve().parents[3]
spec=importlib.util.spec_from_file_location('assembly',ROOT/'tools/cortado/doors/check-assembly.py');assembly=importlib.util.module_from_spec(spec);spec.loader.exec_module(assembly)
path=Path(sys.argv[sys.argv.index('--')+1]).resolve();report=json.loads((path/'manifest.json').read_text());owners=json.loads((path/'face-owners.json').read_text());prefix='Cortado_'+report['edition']
module=ast.parse((ROOT/'tools/cortado/doors/measure-driver-clearance.py').read_text());helpers=[n for n in module.body if isinstance(n,ast.FunctionDef) and n.name in ('bvh','actual_intersections')];exec(compile(ast.Module(body=helpers,type_ignores=[]),'<independent BVH geometry screen>','exec'))
def ray_bvh(polys):
 verts=[];faces=[]
 for poly in polys:
  for triangle in tessellate_polygon([poly]):
   triangle=[poly[i] if isinstance(i,int) else i for i in triangle]
   ids=list(range(len(verts),len(verts)+3));verts.extend(triangle);faces.append(ids)
 return BVHTree.FromPolygons(verts,faces,all_triangles=True,epsilon=.000001)
def convert(polys):return [[Vector((-c['p'][0]/10,c['p'][2]/10,c['p'][1]/10+.365)) for c in poly] for poly in polys]
fixed_faces,_=assembly.geometry(path/'models'/(prefix+'.fbx'));moving_faces,_=assembly.geometry(path/'models'/(prefix+'_DriverDoor.fbx'));baseline,_=assembly.geometry(report['source_fbx'])
fixed=defaultdict(list);moving=defaultdict(list)
for name,poly in zip(owners['fixed'],convert(fixed_faces)):fixed[name].append(poly)
for name,poly in zip(owners['moving'],convert(moving_faces)):moving[name].append(poly)
trees={name:bvh(polys) for name,polys in fixed.items()};pivot=Vector(report['pivot_source_m']);sweep=[]
critical=('Cortado welded body shell','Upper side clearance lamp.002','Reinforced front bumper','Twin headlamp bright housing.001','Driver metal sill','Driver restored front A-pillar','Driver front jamb relief cap',*sorted(n for n in fixed if n.startswith('Driver offset hinge')))
for degree in range(0,71):
 r=Matrix.Rotation(math.radians(-degree),3,'Z');contacts=[]
 for owner,polys in moving.items():
  posed=[[pivot+r@(p-pivot) for p in poly] for poly in polys];tree=bvh(posed)
  for name in critical:
   if name not in fixed:continue
   # The center tongue+knuckle is a single welded solid around its through pin.
   if ('moving knuckle' in owner or 'moving tongue' in owner) and 'hinge pin' in name:continue
   hits=[]
   for i,j in tree.overlap(trees[name]):hits.extend(actual_intersections(posed[i],fixed[name][j]))
   if hits:contacts.append(dict(moving=owner,fixed=name,bounds=[[min(p[i] for p in hits) for i in range(3)],[max(p[i] for p in hits) for i in range(3)]]))
 sweep.append(dict(degrees=degree,contacts=contacts))
# Compare outermost closed body-shell + leaf surfaces around the precise local
# relief. Old/new hinge hardware is deliberately outside this exterior union.
base_closed=ray_bvh([p for p,name in zip(convert(baseline),owners['source_owners']) if not name.startswith(('Driver hinge barrel','Driver hinge leaf','Driver hinge bolt'))]);now_closed=ray_bvh([p for name,polys in fixed.items() if not name.startswith('Driver offset hinge') for p in polys]+[p for name,polys in moving.items() if not name.startswith('Driver offset hinge') for p in polys]);coverage=[]
def check_ray(origin,direction):
 old=base_closed.ray_cast(origin,direction,2);new=now_closed.ray_cast(origin,direction,2)
 if (old[0] is None)!=(new[0] is None) or (old[0] is not None and abs(old[3]-new[3])>.00001):coverage.append(dict(origin=list(origin),direction=list(direction),old=None if old[0] is None else list(old[0]),new=None if new[0] is None else list(new[0])))
for iy in range(42):
 for iz in range(89):check_ray(Vector((1.5,-2.69+iy*.005,.30+iz*.02)),Vector((-1,0,0)))
for ix in range(46):
 for iz in range(89):check_ray(Vector((1.0+ix*.005,-3,.30+iz*.02)),Vector((0,1,0)))
entry=[];r=Matrix.Rotation(math.radians(-70),3,'Z');open_tree=bvh([[pivot+r@(p-pivot) for p in poly] for polys in moving.values() for poly in polys])
for z in (.85,1.05,1.25,1.45,1.65,1.85):
 origin=Vector((1.65,-1.70,z));direction=Vector((-1,0,0));hits=[]
 for name,tree in trees.items():
  loc,n,i,d=tree.ray_cast(origin,direction,.81)
  if loc is not None:hits.append(name)
 loc,n,i,d=open_tree.ray_cast(origin,direction,.81);entry.append(dict(source_z=z,fixed_hits=hits,open_leaf_hit=None if loc is None else list(loc)))
result=dict(edition=report['edition'],sweep=sweep,closed_exterior_rays=42*89+46*89,closed_exterior_differences=coverage,entry_corridor=entry,notes=['Actual triangulated staged FBX screen at each integer degree; pin-through-knuckle mating excluded.','Outer closed shell+leaf ray coverage checks local engineering relief from side and front.','Entry rays verify geometric station only; player envelope/native animation acceptance remains separate.'])
(path/'clearance.json').write_text(json.dumps(result,indent=2)+'\n');print('STAGED_CLEARANCE',report['edition'],'contact_angles',[(r['degrees'],len(r['contacts'])) for r in sweep if r['contacts']],'closed_differences',len(coverage),'entry',entry)
