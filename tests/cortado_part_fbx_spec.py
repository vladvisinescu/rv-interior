"""Native part derivation preserves real corners, UVs and unsupported rig guards."""
from pathlib import Path
import sys,tempfile

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools/cortado'))
CORTADO_MOD = ROOT / 'packages/Cortado'
import review_contract as rc
from part_fbx import extract

name='Cortado_Nightcap';path=CORTADO_MOD/'common/media/models_X/vehicles'/(name+'.fbx')
faces,_=rc.assembly()['geometry'](path)
owners=rc.reference()['editions']['Nightcap']['models'][name]['owners']
selected=[]
for label in ('Crowned roof and rounded shoulders','Driver living window glass','Split windshield 1 glass'):
    owner=next(o for o in owners if o['owner']==label)
    selected.extend(range(owner['start'],owner['start']+owner['count']))
blob=extract(path.read_bytes(),faces,selected,'CortadoFixturePart')
with tempfile.TemporaryDirectory() as directory:
    derived=Path(directory)/'part.fbx';derived.write_bytes(blob)
    actual,_=rc.assembly()['geometry'](derived)
    assert rc.assembly()['digest'](actual)==rc.assembly()['digest']([faces[i] for i in selected])
    mesh=rc.assembly()['geometry'](derived,_raw_names={'Geometry'})[0]
    assert mesh[1][1]==b'CortadoFixturePart\x00\x01Geometry'
    # Moving one emitted corner fails the independent whole-geometry digest.
    actual[0][0]['p'][0]+=.1
    assert rc.assembly()['digest'](actual)!=rc.assembly()['digest']([faces[i] for i in selected])
for indices in ([],[selected[0],selected[0]],[-1],[len(faces)]):
    try:extract(path.read_bytes(),faces,indices,'Bad')
    except AssertionError:pass
    else:raise AssertionError('Invalid/duplicate source face accepted')
rig=CORTADO_MOD/'common/media/models_X/vehicles/Cortado_Nightcap_DriverDoor.fbx'
moving,_=rc.assembly()['geometry'](rig)
try:extract(rig.read_bytes(),moving,[0],'BadRig')
except AssertionError as error:assert 'Static subsets only' in str(error)
else:raise AssertionError('Rigid skin silently discarded')
print('Cortado part extraction: actual roof/glass positions, normals, UV0/UV1 and name preserved; moved corner, invalid coverage and skinned-source controls pass')
