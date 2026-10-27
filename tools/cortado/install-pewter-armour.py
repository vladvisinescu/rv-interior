"""Promote the independently checked grey equipped assets only.

Usage: python3 tools/cortado/install-pewter-armour.py STAGE_ROOT [--check]
Native gameplay evidence and Deck deployment are separate acceptance steps.
"""
from pathlib import Path
import argparse
import copy
import json
import shutil

import review_contract as rc


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('stage',type=Path)
    parser.add_argument('--check',action='store_true');args=parser.parse_args()
    out=args.stage.resolve()/'Nightcap';exported=json.loads((out/'manifest.json').read_text())
    rc.check('Nightcap',out/'models',out/'textures',exported)
    target=rc.ROOT/'tools/cortado/native-assets.json';current=json.loads(target.read_text())
    assert all(rc.sha(rc.ROOT/f['path'])==f['sha256'] for f in current['files']), 'Intervening payload change'
    assert current['revision']==rc.REVISION
    candidate=copy.deepcopy(current)
    for key in ('source_name','source_sha256','materials','omitted_micro_details','native_lod',
                'appearance_revision','roof_lamp_banks','source_visibility_filtered'):
        candidate[key]=exported[key]
    candidate.update(acceptance_reference=str(rc.ARMOUR_REFERENCE.relative_to(rc.ROOT)),
        acceptance_reference_sha256=rc.ARMOUR_REFERENCE_SHA,
        geometry_source_shared_across_editions=False,
        runtime_status='Grey armour delivery: see docs/cortado-pewter-armour-delivery-20261027.md for exact acceptance and pending scope')
    expected=rc.reference()['editions']['Nightcap'];assets=[a for a in candidate['assets'] if 'Wheel' in a['name']]
    for suffix in ('','_DriverDoor'):
        asset=copy.deepcopy(next(a for a in exported['assets'] if a['name']=='Cortado_Nightcap'+suffix))
        asset['faces']=asset.pop('polygons');asset['surface_bake']=exported['surface_bake']
        asset['objects']=expected['source_objects'] if not suffix else [];assets.append(asset)
    candidate['assets']=assets;copies=[]
    for rel,digest in expected['files'].items():
        dest=rc.ROOT/('common/media/models_X/vehicles' if rel.startswith('models/') else 'common/media/textures/Vehicles')/Path(rel).name
        record=dict(path=str(dest.relative_to(rc.ROOT)),sha256=digest)
        candidate['files']=[f for f in candidate['files'] if f['path']!=record['path']]+[record]
        copies.append((out/rel,dest))
    if current.get('appearance_revision'):assert current==candidate, 'Intervening armour revision'
    if not args.check:
        for source,dest in copies:shutil.copy2(source,dest)
        target.write_text(json.dumps(candidate,indent=2)+'\n')
    print(('Checked' if args.check else 'Installed'),'grey equipped: two FBXs and four textures; other five variants and all vehicle scripts preserved')


if __name__=='__main__':main()
