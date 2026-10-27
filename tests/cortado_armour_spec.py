"""Family armour: actual lamp positions/masks and three unchanged stock trims."""
from pathlib import Path
import importlib.util
import json
import sys

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools/cortado'))
import review_contract as rc
from png_rgba import rgba8_png

for edition in ('Nightcap','Sunbrew','CriticalBrew'):
    expected=rc.reference()['editions'][edition];name='Cortado_'+edition
    faces,_=rc.assembly()['geometry'](ROOT/'common/media/models_X/vehicles'/(name+'.fbx'))
    groups={o['owner']:faces[o['start']:o['start']+o['count']] for o in expected['models'][name]['owners']}
    assert sum(n.startswith('Roof lamps v4 | Bar standoff ') for n in groups)==2
    assert not any(n.startswith(('Shutter vertical wire','Shutter horizontal wire','Rear guard horizontal mesh','Rear guard vertical mesh')) for n in groups)
    for i,x in enumerate((-.86,-.43,0,.43,.86)):
        pts=[c['p'] for f in groups['Roof lamps v4 | Silver retaining ring '+str(i)] for c in f]
        xs=[-p[0]/10 for p in pts]
        assert abs((max(xs)+min(xs))/2-x)<.00002
        assert abs(max(xs)-min(xs)-.2074)<.00002
        assert min(p[1]/10+.365 for p in pts)>2.36, 'Roof lamp sank into roof'
    mask=ROOT/'common/media/textures/Vehicles'/(name+'_Mask.png')
    _,_,mask=rgba8_png(mask.read_bytes())
    _,_,lights=rgba8_png((ROOT/'common/media/textures/Vehicles'/(name+'_Lights.png')).read_bytes())
    spec=importlib.util.spec_from_file_location('armour_check',ROOT/'tools/cortado/check-pewter-armour.py')
    checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
    manifest=json.loads((ROOT/'tools/cortado'/('native-assets.json' if edition=='Nightcap' else 'assets-'+edition.lower()+'.json')).read_text())
    assert checker.lamp_check(groups,manifest,mask,lights)==5
before=rc.reference(appearance=False)
for edition in rc.EDITIONS:
    if not edition.endswith('Stock'):continue
    assert rc.reference()['editions'][edition]==before['editions'][edition]
    for rel,sha in before['editions'][edition]['files'].items():
        directory='models_X/vehicles' if rel.startswith('models/') else 'textures/Vehicles'
        assert rc.sha(ROOT/'common/media'/directory/Path(rel).name)==sha, 'Unrequested trim changed'
print('Grey armour: five 207.4mm roof lamps, two supports, no fine window lattice, native bank masks, three untouched stock trims pass')
