"""Freeze a checked equipped colour reference after independent export/import checks.

Usage: python3 tools/cortado/capture-armour-colour-reference.py STAGE_ROOT EDITION
Never overwrites the six-variant predecessor or an existing reference.
"""
from pathlib import Path
import importlib.util
import json
import sys

import review_contract as rc

stage=Path(sys.argv[1]).resolve();edition=sys.argv[2];assert edition in ('Sunbrew','CriticalBrew')
out=stage/edition;prefix='Cortado_'+edition
pin_path=rc.ROOT/'tools/cortado/armour-family-sources.json'
pin=json.loads(pin_path.read_text())['editions'][edition];proof=json.loads((stage/(edition+'-armour-verification.json')).read_text())
assert proof['passed'] and proof['source_sha256']==pin['source_sha256']
native=(stage/'native-verification.log').read_text()
assert prefix+'.fbx' in native and 'imported vertices' in native and 'PASS negative control: incorrect native hinge pivot rejected' in native
target=rc.ROOT/'tools/cortado/approved-review-20261026'/('armour-v4-'+edition.lower()+'-reference.json')
assert not target.exists()
m=json.loads((out/'manifest.json').read_text());p=json.loads((out/'partitions.json').read_text())
names=json.loads((out/'reference/face-owners.json').read_text());models={};files={}
for suffix in ('','_DriverDoor'):
    name=prefix+suffix;faces,_=rc.assembly()['geometry'](out/'models'/(name+'.fbx'));owners=[]
    for index,source in enumerate(p['parts'][name]):
        owner=names[source]
        if not owners or owners[-1]['owner']!=owner:owners.append(dict(owner=owner,start=index,count=0))
        owners[-1]['count']+=1
    for owner in owners:owner['digest']=rc.assembly()['digest'](faces[owner['start']:owner['start']+owner['count']])
    models[name]=dict(digest=rc.assembly()['digest'](faces),polygons=len(faces),triangles=sum(len(f)-2 for f in faces),owners=owners)
    path=out/'models'/(name+'.fbx');files[str(path.relative_to(out))]=rc.sha(path)
for suffix in ('','_Mask','_Lights','_Surface'):
    path=out/'textures'/(prefix+suffix+'.png');files[str(path.relative_to(out))]=rc.sha(path)
spec=importlib.util.spec_from_file_location('optics',Path(__file__).with_name('derive-opaque-glass.py'))
optics=importlib.util.module_from_spec(spec);spec.loader.exec_module(optics)
_,_,rows=optics.rgba8_png((out/'textures'/(prefix+'.png')).read_bytes())
optical=dict(window_tiles=[{k:t[k] for k in ('alias','tile','surface')} for t in optics.windows(m['materials'])],
    window_texels=len(optics.window_pixels(m['materials'])),nonwindow_rgba_sha256=optics.nonwindow_digest(rows,m['materials']),
    unchanged_support_pngs={s:rc.sha(out/'textures'/(prefix+s+'.png')) for s in ('_Mask','_Lights','_Surface')})
result=dict(appearance_revision=pin['appearance_revision'],edition=edition,source_pin_sha256=rc.sha(pin_path),
    predecessor_reference='six-reference.json',predecessor_reference_sha256='4f463c4d2e9a69c46697baa81fa55d1a0c82243954f496521422504850adb91c',
    native_game_acceptance='Recorded separately; this snapshot proves export geometry, not gameplay',
    models=models,files=files,materials=m['materials'],source_sha256=m['source_sha256'],
    source_objects=m['reference_geometry']['objects'],native_lod=m['native_lod'],optical_reference=optical)
with target.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
print(target,rc.sha(target))
