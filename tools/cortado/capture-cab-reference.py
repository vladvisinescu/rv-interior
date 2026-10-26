"""Capture a fresh preservation reference after independent staged checks.

This records candidate bytes, not native-game acceptance. Never overwrites a
reference. The frozen predecessor and source approvals remain separate.
"""
from pathlib import Path
import hashlib,json,runpy,sys

ROOT=Path(__file__).resolve().parents[2];stage=Path(sys.argv[1]).resolve()
six=len(sys.argv)>2 and sys.argv[2]=='--six'
from six_variants import EDITIONS as SIX_EDITIONS, REVISION as SIX_REVISION, MASTER_SHA
detail=len(sys.argv)>2 and sys.argv[2] in ('--detail','--detail-v2')
v2=len(sys.argv)>2 and sys.argv[2]=='--detail-v2'
target=ROOT/'tools/cortado/approved-review-20261026'/('six-reference.json' if six else 'detail-v2-reference.json' if v2 else 'detail-reference.json' if detail else 'clean-seam-reference.json')
assert not target.exists()
SOURCE='a187a54fda2d942b3b2c69751663b25476c5d86ce19ffb7e8433f2f3b428c812'
if detail:SOURCE='327531f3b7ab1187ee8f19820eb0b8a45deddf1c86ace559f8ade5e11c0d2973'
if v2:SOURCE='446f40c922af69c175e533aa027c6eaceb644ca64616a4419f62545a73f59d74'
if six:SOURCE=MASTER_SHA
proof=json.loads((stage/'verification.json').read_text())
assert proof['passed'] and proof['source_sha256']==SOURCE and len(proof['editions'])==(6 if six else 3)
native=(stage/'native-verification.log').read_text()
assert 'PASS negative control: incorrect native hinge pivot rejected' in native
a=runpy.run_path(str(ROOT/'tools/cortado/doors/check-assembly.py'))
optics=runpy.run_path(str(ROOT/'tools/cortado/derive-opaque-glass.py'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
result=dict(revision=SIX_REVISION if six else 'fitted-ladder-roof-v2-20261026' if v2 else 'fitted-ladder-roof-20261026' if detail else 'clean-seam-cab-20261026',source_sha256=SOURCE,
    predecessor_reference_sha256='6d81d536f873a53d0931e25bad24d2b4763662fabdee66a3ff19de1cf9c97faa' if six else 'eb2888823b43111b85dbe0cd7316f47de4139eec4b17ccb148664dffdee739ec' if detail else '842c776eb2ddb282541fa3e4bc0f18507387a763e25e2a33ea6512720983808f',
    native_game_acceptance='Recorded separately in docs/cortado-approved-game-check-20261026.md',
    native_vertex_limit=65000,triangle_limit=100000,driver_pivot_fbx=[-11.,5.05,-26.4],editions={})
pins=json.loads((ROOT/'tools/cortado/six-source-manifest.json').read_text())['editions'] if six else {}
if six:result['source_manifest_sha256']=sha(ROOT/'tools/cortado/six-source-manifest.json')
for edition in SIX_EDITIONS if six else ('Nightcap','Sunbrew','CriticalBrew'):
 out=stage/edition;prefix='Cortado_'+edition;m=json.loads((out/'manifest.json').read_text())
 assert m['source_sha256']==(pins[edition]['source_sha256'] if six else SOURCE)
 p=json.loads((out/'partitions.json').read_text());names=json.loads((out/'reference/face-owners.json').read_text())
 models={};files={}
 for suffix in ('','_DriverDoor'):
  name=prefix+suffix;faces,_=a['geometry'](out/'models'/(name+'.fbx'));owners=[]
  for index,source in enumerate(p['parts'][name]):
   owner=names[source]
   if not owners or owners[-1]['owner']!=owner:owners.append(dict(owner=owner,start=index,count=0))
   owners[-1]['count']+=1
  for owner in owners:owner['digest']=a['digest'](faces[owner['start']:owner['start']+owner['count']])
  models[name]=dict(digest=a['digest'](faces),polygons=len(faces),triangles=sum(len(f)-2 for f in faces),owners=owners)
  path=out/'models'/(name+'.fbx');files[str(path.relative_to(out))]=sha(path)
 for suffix in ('','_Mask','_Lights','_Surface'):
  path=out/'textures'/(prefix+suffix+'.png');files[str(path.relative_to(out))]=sha(path)
 _,_,rows=optics['rgba8_png']((out/'textures'/(prefix+'.png')).read_bytes())
 optical=dict(window_tiles=[{k:t[k] for k in ('alias','tile','surface')} for t in optics['windows'](m['materials'])],
   window_texels=len(optics['window_pixels'](m['materials'])),
   nonwindow_rgba_sha256=optics['nonwindow_digest'](rows,m['materials']),
   unchanged_support_pngs={s:sha(out/'textures'/(prefix+s+'.png')) for s in ('_Mask','_Lights','_Surface')})
 result['editions'][edition]=dict(models=models,files=files,materials=m['materials'],source_sha256=m['source_sha256'],
   source_objects=m['reference_geometry']['objects'],native_lod=m['native_lod'],optical_reference=optical)
with target.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
print(target,sha(target))
