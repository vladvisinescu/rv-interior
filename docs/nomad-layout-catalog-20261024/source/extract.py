from pathlib import Path
import importlib.util,json,collections,hashlib,re,subprocess
ROOT=Path('/Users/visinescu/Zomboid/mods/RVInteriorRepair'); OUT=ROOT/'docs/nomad-layout-catalog-20261024'
spec=importlib.util.spec_from_file_location('codec',ROOT/'scripts/curate-semi-interiors.py'); codec=importlib.util.module_from_spec(spec);spec.loader.exec_module(codec)
regs={k:json.loads((OUT/f'registrations-{k}.json').read_text()) for k in ('current','original','addon')}
pools={r['vehicle']:r for k in ('original','addon','current') for r in regs[k] if r['kind']=='addInterior'}
# Read installed native text definitions, without the game or any renderer.
props={}
media=Path('/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents/Java/media')
for name in ('newtiledefinitions.tiles.txt','tiledefinitions_noiseworks.patch.tiles.txt'):
 for match in re.finditer(r'// ([\w]+)\s+tile\s*\{([^}]+)\}',(media/name).read_text()):
  props.setdefault(match[1],{}).update({a.strip():b.strip() for a,b in re.findall(r'^\s*(\w+)\s*=([^\n]*)',match[2],re.M)})
(OUT/'asset-properties.json').write_text(json.dumps(props,indent=2)+'\n')

def read_map(folder,native):
 grid={}; cs,side,cell=(8,32,256) if native else (10,30,300)
 for h in sorted(folder.glob('*.lotheader')):
  cx,cy=map(int,h.stem.split('_')); palette,_=codec.palette_header(h.read_bytes(),native)
  # Skip pure black background cells, preserve every meaningful square.
  for ci,raw in codec.chunks((folder/f'world_{h.stem}.lotpack').read_bytes(),native):
   for i,room,ids in codec.records(raw):
    tiles=tuple(palette[j] for j in ids)
    if all(t.startswith(('f_rvinterior1_0','blends_street_01_')) for t in tiles):continue
    pos=(cx*cell+ci//side*cs+i//cs%cs,cy*cell+ci%side*cs+i%cs,i//(cs*cs))
    grid[pos]=(room,tiles)
 return grid
old=read_map(ROOT/'upstream/RV_Interior/media/maps/vehicle_interior',False)
new=read_map(ROOT/'common/media/maps/vehicle_interior',True)
print('squares',len(old),len(new),'props',len(props))
# Show first-slot floor dimensions and all apparent room-bearing ground sprites.
for name,p in pools.items():
 x,y,z=p['entry'];g=new if name in ('Base.FordTranscontinentalTrailer','Base.85chevyStepVanTheCompleteRepair') else old
 squares={ (xx-x,yy-y):ts for (xx,yy,zz),(room,ts) in g.items() if zz==0 and x-12<=xx<=x+12 and y-18<=yy<=y+20 and any(t.startswith('floors_') for t in ts)}
 xs=[q[0]for q in squares];ys=[q[1]for q in squares]
 print(name,p['entry'],len(squares),(min(xs),max(xs),min(ys),max(ys)) if squares else '?')
(OUT/'_raw-temporary.json').write_text(json.dumps({'old':[[*p,room,ts]for p,(room,ts)in old.items()],'new':[[*p,room,ts]for p,(room,ts)in new.items()]})+'\n')
