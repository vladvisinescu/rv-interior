"""Promote the checked Mac bodywork candidate; never deploy or change mod lists.

Usage: python3 tools/cortado/install-bodywork.py [--check]
Requires separately archived native acceptance and immutable geometry contracts.
"""
from pathlib import Path
import argparse,copy,json,shutil
import review_contract as rc

p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');args=p.parse_args()
base=rc.ROOT/'.local/cortado-bodywork-20261027'
parts=base/'parts-v3';payload=base/'payload-v9';shaders=base/'shaders-v6'
proof=json.loads((base/'runtime-2/acceptance.json').read_text())
assert proof['world']=='RVInteriorRepair_CortadoBodywork_20261027_Run47' and proof['mac_singleplayer_passed']
assert proof['deck_deferred'] and not proof['multiplayer_claimed']
assert rc.sha(base/'runtime-2/native-accepted-console.txt')==proof['native_console_sha256']
assert 'PASS negative: oversized scale-1 world model rejected' in (base/'manual-dimensions.log').read_text()
assert 'PASS negative: vehicle-long roof-stripe projection rejected' in (base/'shader-check-v6.log').read_text()
assert rc.sha(rc.BODYWORK_REFERENCE)==rc.BODYWORK_REFERENCE_SHA
copies={};manifests=[]
before=rc.reference(bodywork=False);after=rc.reference(bumper_closeout=False)
for edition in rc.EDITIONS:
    old=before['editions'][edition];new=after['editions'][edition]
    for rel,digest in old['files'].items():
        folder='models_X/vehicles' if rel.startswith('models/') else 'textures/Vehicles'
        assert rc.sha(rc.ROOT/'common/media'/folder/Path(rel).name)==digest, 'Intervening approved asset edit'
    for name,r in new['models'].items():
        source=parts/edition/'models'/(name+'.fbx')
        assert rc.sha(source)==new['files']['models/'+source.name]
        faces,_=rc.assembly()['geometry'](source);rc.check_mesh(faces,r)
        copies[rc.ROOT/'common/media/models_X/vehicles'/source.name]=source
    target=rc.ROOT/'tools/cortado'/('native-assets.json' if edition=='Nightcap' else 'assets-'+edition.lower()+'.json')
    current=json.loads(target.read_text())
    assert all(rc.sha(rc.ROOT/f['path'])==f['sha256'] for f in current['files']), 'Intervening payload edit'
    candidate=copy.deepcopy(current)
    candidate.update(bodywork_revision='removable-bodywork-v1-20261027',
        bodywork_reference=str(rc.BODYWORK_REFERENCE.relative_to(rc.ROOT)),bodywork_reference_sha256=rc.BODYWORK_REFERENCE_SHA,
        bodywork_assets={n:{k:r[k] for k in ('polygons','triangles','split_vertices')} for n,r in new['models'].items()},
        runtime_status='Mac SP Run47: native learning/crafting/fitting/repair/reload and six identities; see bodywork delivery record. Deck deferred; MP unverified.')
    manifests.append((target,candidate,edition))
for source in payload.rglob('*'):
    if source.is_file() and source.name!='catalogue.json':
        copies[rc.ROOT/'common/media'/source.relative_to(payload)]=source
for name,digest in json.loads((shaders/'manifest.json').read_text())['files'].items():
    source=shaders/name;assert rc.sha(source)==digest
    copies[rc.ROOT/'common/media/shaders'/name]=source
for source,rel in ((base/'manual-art/Item_CortadoBodyworkManual.png','textures/Item_CortadoBodyworkManual.png'),
                   (base/'manual-art/CortadoManual.png','textures/WorldItems/CortadoManual.png'),
                   (base/'manual-world-v2/CortadoManual.fbx','models_X/WorldItems/CortadoManual.fbx')):
    copies[rc.ROOT/'common/media'/rel]=source
record=json.loads((base/'runtime-2/session.json').read_text())
assert record['candidate_files']==proof['candidate_files'], 'Staging receipt changed after native acceptance'
for dest,source in copies.items():
    assert source.is_file()
    runtime=Path(record['helper']).parents[3]/dest.relative_to(rc.ROOT/'common')
    if dest==rc.ROOT/'common/media/lua/shared/Translate/EN/IG_UI.json':
        native=base/'payload-v8/lua/shared/Translate/EN/IG_UI.json'
        assert record['candidate_files'][str(runtime)]==rc.sha(native)
        data=json.loads(native.read_text())
        assert data.pop('IGUI_VehiclePartWindowRearLeft')=='Living-area window (left)'
        assert data.pop('IGUI_VehiclePartWindowRearRight')=='Living-area window (right)'
        assert data==json.loads(source.read_text()), 'Unreviewed translation change'
    else:
        assert record['candidate_files'].get(str(runtime))==rc.sha(source), 'Candidate differs from native-tested bytes: '+str(dest)
for target,candidate,edition in manifests:
    records={r['path']:r['sha256'] for r in candidate['files']}
    for dest,source in copies.items():
        rel=str(dest.relative_to(rc.ROOT))
        # Shared shader/manual definitions belong to every edition; vehicle
        # model/script records retain their own identity-specific inventory.
        if dest.suffix=='.fbx' and dest.parent.name=='vehicles' and dest.stem not in after['editions'][edition]['models']:continue
        if dest.stem.startswith('Cortado65') and dest.stem!='Cortado65'+edition:continue
        records[rel]=rc.sha(source)
    candidate['files']=[dict(path=k,sha256=v) for k,v in sorted(records.items())]
if not args.check:
    for dest,source in copies.items():dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,dest)
    for target,candidate,_ in manifests:target.write_text(json.dumps(candidate,indent=2)+'\n')
    shutil.copy2(rc.ROOT/'common/media/scripts/vehicles/Cortado65Nightcap.txt',rc.ROOT/'tools/cortado/vehicle-script.txt')
print(('Checked' if args.check else 'Installed'),len(copies),'assets: native-tested runtime bytes plus scoped translation cleanup; six stable IDs; no deployment')
