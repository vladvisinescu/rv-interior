"""Promote checked Sunbrew/Critical Brew armour, preserving all stable IDs.

Usage: python3 tools/cortado/install-armour-colours.py STAGE_ROOT [--check]
Requires frozen appearance references and unchanged current payload hashes.
"""
from pathlib import Path
import argparse,copy,json,shutil
import review_contract as rc

p=argparse.ArgumentParser(description=__doc__);p.add_argument('stage',type=Path);p.add_argument('--check',action='store_true');args=p.parse_args()
pending=[]
for edition in ('Sunbrew','CriticalBrew'):
    out=args.stage.resolve()/edition;exported=json.loads((out/'manifest.json').read_text())
    rc.check(edition,out/'models',out/'textures',exported)
    target=rc.ROOT/'tools/cortado'/('assets-'+edition.lower()+'.json')
    current=json.loads(target.read_text());candidate=copy.deepcopy(current)
    assert all(rc.sha(rc.ROOT/f['path'])==f['sha256'] for f in current['files']), 'Intervening payload change'
    assert current['revision']==rc.REVISION
    for key in ('source_name','source_sha256','materials','omitted_micro_details','native_lod','appearance_revision','roof_lamp_banks','source_visibility_filtered'):
        candidate[key]=exported[key]
    ref,digest=rc.COLOUR_ARMOUR_REFERENCES[edition]
    candidate.update(acceptance_reference=str(ref.relative_to(rc.ROOT)),acceptance_reference_sha256=digest,
        geometry_source_shared_across_editions=False,
        runtime_status='Armour family staging: Blender/export/native importer checked; see family delivery record for gameplay acceptance')
    expected=rc.reference()['editions'][edition];assets=[]
    for suffix in ('','_DriverDoor'):
        asset=copy.deepcopy(next(a for a in exported['assets'] if a['name']=='Cortado_'+edition+suffix))
        asset['faces']=asset.pop('polygons');asset['surface_bake']=exported['surface_bake']
        asset['objects']=expected['source_objects'] if not suffix else [];assets.append(asset)
    candidate['assets']=assets;copies=[]
    for rel,digest in expected['files'].items():
        dest=rc.ROOT/('common/media/models_X/vehicles' if rel.startswith('models/') else 'common/media/textures/Vehicles')/Path(rel).name
        record=dict(path=str(dest.relative_to(rc.ROOT)),sha256=digest)
        candidate['files']=[f for f in candidate['files'] if f['path']!=record['path']]+[record]
        copies.append((out/rel,dest))
    if current.get('appearance_revision'):assert current==candidate, 'Intervening armour revision'
    pending.append((target,candidate,copies))
if not args.check:
    for target,candidate,copies in pending:
        for source,dest in copies:shutil.copy2(source,dest)
        target.write_text(json.dumps(candidate,indent=2)+'\n')
print(('Checked' if args.check else 'Installed'),'two equipped colours: four FBXs/eight textures; grey, three stock trims and vehicle scripts preserved')
