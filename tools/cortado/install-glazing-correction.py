"""Promote the narrowly scoped correction after owned native pane acceptance.

Usage: python3 THIS [--check]
No runtime access, preview sync, Deck or enabled-list mutation.
"""
from pathlib import Path
import argparse,json,shutil
import review_contract as rc

p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');args=p.parse_args()
base=rc.ROOT/'.local/cortado-bodywork-20261027';stage=base/'shaders-v7';work=base/'runtime-handedness'
proof=json.loads((work/'acceptance.json').read_text())
assert proof['world']=='RVInteriorRepair_CortadoGlazing_20261027_Run50'
assert proof['mac_singleplayer_individual_panes_passed'] and proof['deck_deferred']
assert rc.sha(work/'native-accepted-console.txt')==proof['native_console_sha256']
console=(work/'native-accepted-console.txt').read_text()
for edition in ('Nightcap','NightcapStock'):
    for pane in ('Windshield','WindshieldRear','WindowFrontLeft','WindowFrontRight','WindowRearLeft','WindowRearRight'):
        for condition in (0,50):
            assert 'CORTADO_GLAZING\tCASE\tBase.Cortado65'+edition+'\t'+pane+'\t'+str(condition)+'\tother_panes=100' in console
assert len(proof['visual_review'])>=6
for view in proof['visual_review']:
    assert rc.sha(work/view['image'])==view['sha256'] and view['observed']
manifest=json.loads((stage/'manifest.json').read_text())['files']
assert manifest==proof['shaders'] and len(manifest)==18
assert 'PASS negative: omitted native handedness recovery rejected' in (stage/'offscreen-results.txt').read_text()
assert 'PASS negative: incorrect native matrix upload rejected' in (stage/'offscreen-results.txt').read_text()
reference=json.loads((rc.ROOT/'docs/evidence/cortado-glazing-handedness-20261027/candidate-diff.json').read_text())['changes']
copies={}
for name,digest in manifest.items():
    source=stage/name;target=rc.ROOT/'common/media/shaders'/name;rel=str(target.relative_to(rc.ROOT))
    assert rc.sha(source)==digest==reference[rel]['candidate']
    assert rc.sha(target)==reference[rel]['before'],'Intervening shader change: '+name
    copies[target]=source
manifests=[]
for edition in rc.EDITIONS:
    path=rc.ROOT/'tools/cortado'/('native-assets.json' if edition=='Nightcap' else 'assets-'+edition.lower()+'.json')
    data=json.loads(path.read_text())
    for row in data['files']:
        target=rc.ROOT/row['path'];assert rc.sha(target)==row['sha256'],'Intervening manifested asset change'
        if target in copies:row['sha256']=rc.sha(copies[target])
    data['damage_coordinate_revision']='source-space-from-B42-left-handed-import-20261027'
    manifests.append((path,data))
if not args.check:
    for target,source in copies.items():shutil.copy2(source,target)
    for path,data in manifests:path.write_text(json.dumps(data,indent=2)+'\n')
print(('Checked' if args.check else 'Installed'),'18 native-tested shader sources; six manifests; no model/script/texture or deployment changes')
