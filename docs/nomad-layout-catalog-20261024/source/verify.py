"""Verify this read-only research catalogue; never write gameplay files."""
from pathlib import Path
from PIL import Image
import collections,hashlib,json,subprocess,re
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parents[1]
a=json.loads((OUT/'catalog.json').read_text());raw=json.loads((OUT/'_raw-temporary.json').read_text());ids=json.loads((OUT/'layout-ids.json').read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
inputs=[]
for folder in ['common','42','upstream']:
 inputs.extend(p for p in (ROOT/folder).rglob('*')if p.is_file())
inputs.extend(ROOT/p for p in ['tools/ford-interior/layout.json','tools/stepvan-interior/layout.json','tools/semi-interiors/selection.json','tools/stepvan-interiors/selection.json','scripts/curate-semi-interiors.py','scripts/curate-stepvan-interiors.py','scripts/build-ford-interior.py','scripts/build-stepvan-interior.py'])
media=Path('/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents/Java/media')
inputs.extend(media/p for p in ['newtiledefinitions.tiles','tiledefinitions_noiseworks.patch.tiles','tiledefinitions_overlays.tiles'])
snapshot={str(p):sha(p)for p in sorted(set(inputs))}
for row in json.loads((ROOT/'upstream/manifest.json').read_text())['files']:
 p=ROOT/'upstream'/row['path'];assert p.stat().st_size==row['bytes']and sha(p)==row['sha256'],p
covered=set();compiled_new={tuple(r[:3]):r[4]for r in raw['new']};counts=collections.Counter()
for pool in a['pools']:
 for state,gs in pool['states'].items():
  slots=[n for g in gs for n in g['slots']];assert sorted(slots)==list(range(1,26)),(pool['id'],state)
  for g in gs:
   assert g['layout_id']==ids[g['fingerprint']]
   assert len(g['cells'])in [4,6,8,9,10,12,15,18,21,24,27,32,33,39,48]
   if state=='original':
    ex,ey,ez=g['entry'];o=pool['origins'].get('original',pool['origins'].get('addon'))
    for n in g['slots']:
     x,y=o[0]+(n-1)%5*60,o[1]+(n-1)//5*60
     covered.update((x+c['x']-ex,y+c['y']-ey,c['z'])for c in g['cells'])
 if pool['id']not in ('P27','P31','P38','P39')and 'current'in pool['states']and 'original'in pool['states']:
  assert {g['fingerprint']for g in pool['states']['current']}=={g['fingerprint']for g in pool['states']['original']},pool['id']
 for kind,r in pool['registrations'].items():
  source=Path(r['source']);assert 'RVInterior.addInterior'in source.read_text().splitlines()[r['line']-1]
 for aliases in pool['aliases'].values():
  for r in aliases:assert '"'+r['vehicle']+'"'in Path(r['source']).read_text()
actual={tuple(r[:3])for r in raw['old']if r[3]>=0};assert covered==actual,(len(actual-covered),len(covered-actual))
assert len(actual)==15275
for pid,rel in [('P38','tools/ford-interior/layout.json'),('P39','tools/stepvan-interior/layout.json')]:
 pool=next(p for p in a['pools']if p['id']==pid);layout=json.loads((ROOT/rel).read_text());assert len(pool['states']['current'])==1
 expected=collections.defaultdict(list)
 for item in layout['furniture']:expected[item['x'],item['y']].append(item['sprite'])
 g=pool['states']['current'][0];assert g['size']==layout['size'];assert g['entry'][:2]==layout['entry']
 actual_f={(c['x'],c['y']):c['sprites']for c in g['furniture']};assert dict(expected)==actual_f,pid
 for n in range(25):
  ox=layout['cell'][0]*256+layout['origin'][0]+n%5*60;oy=layout['cell'][1]*256+layout['origin'][1]+n//5*60
  for cell in g['cells']:assert compiled_new[ox+cell['x'],oy+cell['y'],0]==cell['tiles'],(pid,n,cell)
for pid,want in [('P31',[7,6,6,6]),('P27',[13,12])]:
 pool=next(p for p in a['pools']if p['id']==pid);assert [len(g['slots'])for g in pool['states']['current']]==want
u=next(u for u in a['layouts']if u['id']=='L030');assert u['entry']==[-1,-8,0]and u['uses'][0]['slots']==[20]
assert (22741,12184,0)not in compiled_new
for u in a['layouts']:
 assert ids[u['fingerprint']]==u['id']
 path=OUT/'images'/f"{u['id']}.png"
 with Image.open(path)as im:im.verify()
 counts[u['area']]+=1
assert len(a['layouts'])==143 and sum(u['current']for u in a['layouts'])==140
current=json.loads((OUT/'registrations-current.json').read_text());assert len(current)==172 and len(set(r['vehicle']for r in current))==172
assert len([r for r in current if r['kind']=='addInterior'])==37
assert len((OUT/'inline-view.html').read_bytes())<1000000
# Verify all Markdown image references and every literal source-link location.
links=0
for md in OUT.glob('*.md'):
 for match in re.finditer(r'\]\(([^)]+)\)',md.read_text()):
  url=match[1]
  if '://'in url:continue
  target=url.split('#')[0]
  target=re.sub(r':\d+$','',target)
  p=Path(target)if target.startswith('/')else md.parent/target
  assert p.exists(),(md,url);links+=1
# No input may change during verification.
assert snapshot=={str(p):sha(p)for p in sorted(set(inputs))}
(OUT/'source-snapshot.json').write_text(json.dumps({'git_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'sha256':snapshot},indent=2)+'\n')
result={'unique_layouts':143,'current_layouts':140,'current_pools':37,'current_exact_vehicle_scripts':172,'original_enclosed_floor_squares':len(actual),'upstream_floor_coverage':'exact; no missing or extra squares','all_25_slots_per_pool':'pass','custom_map_json_vs_all_25_compiled_rooms':'pass','chevy_distribution':[7,6,6,6],'semi_distribution':[13,12],'source_links_checked':links,'stable_ids':'pass','upstream_manifest':'all entries verified','input_hashes_unchanged_during_verification':True,'floor_size_counts':dict(sorted(counts.items())),'runtime_game_checks':'not performed; no game launched or controlled'}
(OUT/'verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
