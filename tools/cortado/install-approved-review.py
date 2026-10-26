"""Promote the six independently checked Cortado exports, without rebaking.

Only twelve compatible FBXs, twenty-four textures and six manifests are written.
All checks complete before the first copy. --check is read-only.
"""
from pathlib import Path
import argparse
import copy
import json
import shutil

from review_contract import ROOT, EDITIONS, REVISION, PREVIOUS_REVISION, SOURCE_SHA, REFERENCE, REFERENCE_SHA, reference, sha, check


def plan(stage, edition):
    out = stage/edition
    exported = json.loads((out/'manifest.json').read_text())
    assert exported['source_master_sha256'] == SOURCE_SHA and exported['revision'] == REVISION
    check(edition, out/'models', out/'textures', exported)
    filename = 'native-assets.json' if edition == 'Nightcap' else 'assets-'+edition.lower()+'.json'
    path = ROOT/'tools/cortado'/filename
    color = edition.removesuffix('Stock')
    legacy_filename = 'native-assets.json' if color == 'Nightcap' else 'assets-'+color.lower()+'.json'
    legacy_path = REFERENCE.parent/('legacy-'+legacy_filename)
    legacy = json.loads(legacy_path.read_text())
    current = json.loads(path.read_text()) if path.exists() else None
    if current is not None:
        assert current == legacy or current.get('revision') in (PREVIOUS_REVISION, 'fitted-ladder-roof-20261026', REVISION), 'Unreviewed manifest changes'
        assert all(sha(ROOT/f['path']) == f['sha256'] for f in current['files']), 'Intervening payload changes'
    else:
        assert edition.endswith('Stock'), 'Missing equipped manifest'
    candidate = copy.deepcopy(legacy)
    for obsolete in ('source_full_body', 'driver_door', 'omitted_cab_faces', 'omitted_cab_source_faces'):
        candidate.pop(obsolete, None)
    for key in ('source_name', 'source_sha256', 'materials', 'omitted_micro_details', 'native_lod'):
        candidate[key] = exported[key]
    candidate.update(revision=REVISION, edition=edition, vehicle='Base.Cortado65'+edition,
        source_master_sha256=SOURCE_SHA, trim=exported['trim'], geometry_source_shared_across_editions=True,
        acceptance_reference=str(REFERENCE.relative_to(ROOT)), acceptance_reference_sha256=REFERENCE_SHA,
        previous_manifest=str(legacy_path.relative_to(ROOT)), previous_manifest_sha256=sha(legacy_path),
        native_doors=exported['native_door_behavior'],
        runtime_status='See docs/cortado-approved-game-check-20261026.md for exact native acceptance scope; source/host checks alone are not a game result')
    prefix = 'Cortado_'+edition
    assets = [copy.deepcopy(a) for a in legacy['assets'] if 'Wheel' in a['name']] if edition == 'Nightcap' else []
    if edition.endswith('Stock'):
        candidate['shader'] = 'CortadoSatinBody'
        candidate['wheel_shader'] = 'CortadoSatinWheel'
        candidate['shared_wheel_meshes'] = ['Cortado_WheelDriver','Cortado_WheelPassenger']
        candidate['files'] = []
    expected = reference()['editions'][edition]
    for suffix in ('', '_DriverDoor'):
        asset = copy.deepcopy(next(a for a in exported['assets'] if a['name'] == prefix+suffix))
        asset['faces'] = asset.pop('polygons')
        asset['surface_bake'] = exported['surface_bake']
        # Object inventory records the closed source assembly, as before; native
        # fixed/moving membership is in the pinned acceptance owner ranges.
        asset['objects'] = expected['source_objects'] if not suffix else []
        assets.append(asset)
    candidate['assets'] = assets
    copies = []
    for rel, digest in expected['files'].items():
        target = ROOT/('common/media/models_X/vehicles' if rel.startswith('models/') else 'common/media/textures/Vehicles')/Path(rel).name
        if current is None:assert not target.exists(), 'Untracked destination already exists: '+str(target)
        copies.append((out/rel, target))
        record = dict(path=str(target.relative_to(ROOT)), sha256=digest)
        candidate['files'] = [f for f in candidate['files'] if f['path'] != record['path']]+[record]
    if current is not None and current.get('revision') == REVISION:
        assert current == candidate, 'Intervening approved manifest changes'
    return path, candidate, copies


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    plans = [plan(args.stage.resolve(), e) for e in EDITIONS]
    if not args.check:
        for path, candidate, copies in plans:
            for source, target in copies:
                shutil.copy2(source, target)
            path.write_text(json.dumps(candidate, indent=2)+'\n')
    print(('Checked' if args.check else 'Installed'), 'six editions: twelve FBXs and twenty-four textures; shared wheel meshes unchanged')


if __name__ == '__main__':
    main()
