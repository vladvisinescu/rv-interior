"""Family armour: actual lamp positions/masks and three unchanged stock trims."""
from pathlib import Path
import importlib.util
import json
import sys

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools/cortado'))
CORTADO_MOD = ROOT / 'packages/Cortado'
import review_contract as rc
from png_rgba import rgba8_png

for edition in ('Nightcap','Sunbrew','CriticalBrew'):
    expected=rc.reference()['editions'][edition];name='Cortado_'+edition
    faces,_=rc.assembly()['geometry'](CORTADO_MOD/'common/media/models_X/vehicles'/(name+'.fbx'))
    groups={}
    for model,r in expected['models'].items():
        part,_=rc.assembly()['geometry'](CORTADO_MOD/'common/media/models_X/vehicles'/(model+'.fbx'))
        for o in r['owners']:groups.setdefault(o['owner'],[]).extend(part[o['start']:o['start']+o['count']])
    assert sum(n.startswith('Roof lamps v4 | Bar standoff ') for n in groups)==2
    assert not any(n.startswith(('Shutter vertical wire','Shutter horizontal wire','Rear guard horizontal mesh','Rear guard vertical mesh')) for n in groups)
    for i,x in enumerate((-.86,-.43,0,.43,.86)):
        pts=[c['p'] for f in groups['Roof lamps v4 | Silver retaining ring '+str(i)] for c in f]
        xs=[-p[0]/10 for p in pts]
        assert abs((max(xs)+min(xs))/2-x)<.00002
        assert abs(max(xs)-min(xs)-.2074)<.00002
        assert min(p[1]/10+.365 for p in pts)>2.36, 'Roof lamp sank into roof'
    mask=CORTADO_MOD/'common/media/textures/Vehicles'/(name+'_Mask.png')
    _,_,mask=rgba8_png(mask.read_bytes())
    _,_,lights=rgba8_png((CORTADO_MOD/'common/media/textures/Vehicles'/(name+'_Lights.png')).read_bytes())
    spec=importlib.util.spec_from_file_location('armour_check',ROOT/'tools/cortado/check-pewter-armour.py')
    checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
    manifest=json.loads((ROOT/'tools/cortado'/('native-assets.json' if edition=='Nightcap' else 'assets-'+edition.lower()+'.json')).read_text())
    assert checker.lamp_check(groups,manifest,mask,lights)==5
before=rc.reference(appearance=False)
for edition in rc.EDITIONS:
    if not edition.endswith('Stock'):continue
    assert rc.reference(bodywork=False)['editions'][edition]==before['editions'][edition]
    # Bodywork splits the bare assembly into removable native parts. Every
    # actual part is pinned; the immutable predecessor and atlas stay intact.
    rc.check(edition)
    for rel,sha in before['editions'][edition]['files'].items():
        if not rel.startswith('textures/'):continue
        assert rc.sha(CORTADO_MOD/'common/media/textures/Vehicles'/Path(rel).name)==sha, 'Unrequested trim changed'
print('Family armour: five 207.4mm roof lamps, two supports, no fine window lattice across any part, native bank masks, three preserved stock trims pass')
