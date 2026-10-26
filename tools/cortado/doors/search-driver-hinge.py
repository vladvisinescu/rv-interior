"""Background-only rigid driver hinge-axis search with closed leaf locked.

Moves no body equipment or leaf vertex in the closed pose. Existing decorative
hinge hardware is excluded from screening because it must be relocated to the
candidate coaxial pin and receive original mounting tabs if adopted.
"""
from pathlib import Path
import json,math,runpy,sys
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[3]
n=runpy.run_path(str(ROOT/'tools/cortado/doors/measure-driver-clearance.py'))
fixed=n['fixed'];source=n['source_polygons'];bvh=n['bvh'];intersections=n['actual_intersections'];out=n['OUT']
polys=[];owners=[]
for name,group in n['moving_by_name'].items():
 if name.startswith('Driver hinge'):continue
 polys.extend(group);owners.extend([name]*len(group))
critical=('Cortado welded body shell','Upper side clearance lamp.002','Reinforced front bumper','Twin headlamp bright housing.001','Driver metal sill','Driver restored front A-pillar')
results=[]
fine='--fine' in sys.argv
for x in ((1.215,1.22,1.225,1.23) if fine else (1.17,1.19,1.21,1.23)):
 for y in ((-2.6817,) if fine else (-2.68,-2.72,-2.76,-2.80)):
  pivot=Vector((x,y,.87));records=[]
  for degrees in (range(1,71) if fine else (5,15,25,35,45,55,65,70)):
   r=Matrix.Rotation(math.radians(-degrees),3,'Z')
   posed=[[pivot+r@(p-pivot) for p in poly] for poly in polys];tree=bvh(posed);contact={}
   for name in critical:
    hits=[];byowner={}
    for i,j in tree.overlap(fixed[name]):
     actual=intersections(posed[i],source[name][j])
     if actual:hits.extend(actual);byowner[owners[i]]=byowner.get(owners[i],0)+1
    if hits:contact[name]=dict(owners=byowner,bounds=[[min(p[i] for p in hits) for i in range(3)],[max(p[i] for p in hits) for i in range(3)]])
   records.append(dict(degrees=degrees,contacts=contact))
  score=sum(len(r['contacts']) for r in records)
  results.append(dict(pivot=[x,y,.87],score=score,samples=records))
  print('HINGE_SEARCH',x,y,score,[(r['degrees'],list(r['contacts'])) for r in records],flush=True)
(out/('hinge-search-fine.json' if fine else 'hinge-search.json')).write_text(json.dumps(results,indent=2)+'\n')
print('HINGE_BEST',[(r['pivot'],r['score']) for r in sorted(results,key=lambda r:r['score'])[:5]],flush=True)
