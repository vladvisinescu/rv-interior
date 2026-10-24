from pathlib import Path
import json,collections,hashlib,re
ROOT=Path('/Users/visinescu/Zomboid/mods/RVInteriorRepair');OUT=ROOT/'docs/nomad-layout-catalog-20261024'
raw=json.loads((OUT/'_raw-temporary.json').read_text());grids={k:{tuple(r[:3]):(r[3],r[4]) for r in v}for k,v in raw.items()}; props=json.loads((OUT/'asset-properties-all-temporary.json').read_text())
regs={k:json.loads((OUT/f'registrations-{k}.json').read_text()) for k in ('current','original','addon')}
pools={}
for k in ('original','addon','current'):
 for r in regs[k]:
  if r['kind']=='addInterior':pools.setdefault(r['vehicle'],{'vehicle':r['vehicle'],'origins':{},'registrations':{},'aliases':{}})['origins'][k]=r['entry'];pools[r['vehicle']]['registrations'][k]=r
for k,rs in regs.items():
 for r in rs:
  if r['kind']=='shareInterior':pools[r['pool']]['aliases'].setdefault(k,[]).append(r)
structural=('f_rvinterior','walls_','overlay_','lighting_','fixtures_doors_','fixtures_windows_')
def items(tiles):return [t for t in tiles if not t.startswith(structural) and 'solidfloor' not in props.get(t,{}) and not t.startswith('floors_')]
def room(g,entry,n,shape=None):
 x,y,z=entry;x+=(n-1)%5*60;y+=(n-1)//5*60
 if shape is None:shape=[(dx,dy,zz)for zz in range(8)for dx in range(-12,13)for dy in range(-18,21) if (x+dx,y+dy,zz)in g and g[x+dx,y+dy,zz][0]>=0]
 assert shape,(entry,n)
 mx,my=min(q[0]for q in shape),min(q[1]for q in shape)
 cells=[{'x':dx-mx,'y':dy-my,'z':zz,'tiles':g.get((x+dx,y+dy,zz),(-1,[]))[1]}for dx,dy,zz in sorted(shape,key=lambda q:(q[2],q[1],q[0]))]
 return {'slot':n,'entry':[ -mx,-my,z],'world_entry':[x,y,z],'size':[max(q[0]for q in shape)-mx+1,max(q[1]for q in shape)-my+1],'cells':cells},shape
used=set();stats=[];variants=[]
for idx,(name,pool)in enumerate(pools.items(),1):
 pool['id']=f'P{idx:02}';pool['states']={}
 for state in ('original','current'):
  if state=='original' and not any(k in pool['origins']for k in ('original','addon')):continue
  if state=='current' and 'current'not in pool['origins']:continue
  entry=pool['origins'].get('current') if state=='current'else pool['origins'].get('original',pool['origins'].get('addon'))
  iscustom=name in ('Base.FordTranscontinentalTrailer','Base.85chevyStepVanTheCompleteRepair')
  groups={}
  for n in range(1,26):
   if iscustom:
    layout=json.loads((ROOT/('tools/ford-interior/layout.json'if 'FordTranscontinental'in name else 'tools/stepvan-interior/layout.json')).read_text());w,h=layout['size'];ex,ey=layout['entry'];shape=[(dx-ex,dy-ey,0)for dx in range(w)for dy in range(h)]
   else:
    oldentry=pool['origins'].get('original',pool['origins'].get('addon'));_,shape=room(grids['old'],oldentry,n)
   r,shape=room(grids['new'if state=='current'else'old'],entry,n,shape)
   if state=='current' and name=='Base.Trailersemi':
    for yy in range(6,13):
     for xx in range(3):r['cells'].append({'x':xx,'y':yy,'z':0,'tiles':['floors_interior_tilesandwood_01_42'],'runtime_extension':True})
    r['size'][1]=13
   floor={(c['x'],c['y'],c['z'])for c in r['cells']}
   for c in r['cells']:
    flags={k for t in c['tiles']for k in props.get(t,{})};edges=[]
    for direction,dx,dy,keys in [('N',0,-1,{'WallN','WallNW','WallNTrans','DoorWallN'}),('W',-1,0,{'WallW','WallNW','WallWTrans','DoorWallW'})]:
     if flags&keys and(c['x']+dx,c['y']+dy,c['z'])in floor:edges.append(direction+(' opening'if 'DoorWall'+direction in flags else ''))
    c['internal_edges']=edges
   r['furniture']=[{**{k:c[k]for k in ('x','y','z')},'sprites':items(c['tiles'])} for c in r['cells']if items(c['tiles'])]
   for c in r['furniture']:used.update(c['sprites'])
   # Keep real floor materials; ignore cosmetic perimeter/light layers for layout identity.
   key=json.dumps([r['entry'],[(c['x'],c['y'],c['z'],[t for t in c['tiles']if not t.startswith(structural)],c['internal_edges'])for c in r['cells']]],separators=(',',':'))
   digest=hashlib.sha256(key.encode()).hexdigest()
   if digest not in groups:groups[digest]={**r,'fingerprint':digest,'slots':[]}
   groups[digest]['slots'].append(n)
  pool['states'][state]=list(groups.values())
 stats.append((pool['id'],name,{s:len(gs)for s,gs in pool['states'].items()}))
for t in sorted(used):
 p=props.get(t,{});label=' '.join(v for v in (p.get('GroupName'),p.get('CustomName'))if v)
 print(t,':',label or '?', ';container=',p.get('container'),';cap=',p.get('ContainerCapacity'))
print('STATS')
for row in stats:print(*row)
(OUT/'inventory-raw.json').write_text(json.dumps({'pools':list(pools.values()),'used_sprites':sorted(used)},indent=2)+'\n')
(OUT/'asset-properties.json').write_text(json.dumps({t:props.get(t,{})for t in sorted(used)},indent=2)+'\n')
