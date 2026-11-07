"""Extract the original equipped bumpers from the pinned pre-closeout FBXs.

Usage: python3 tools/cortado/stage-bumper-closeout.py BODYWORK_V1_STAGE FRESH_DIRECTORY
"""
import argparse
import json
from pathlib import Path

import review_contract as rc
from part_fbx import extract
from six_variants import COLORS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True)
    original = rc.reference(bumper_closeout=False)['editions']
    geometry = rc.assembly()['geometry']
    digest = rc.assembly()['digest']
    removed = rc.plough_owners()
    records = {}
    for edition in COLORS:
        name = 'Cortado_' + edition + '_FrontAssembly'
        relative = 'models/' + name + '.fbx'
        source = args.source / edition / relative
        expected = original[edition]
        assert rc.sha(source) == expected['files'][relative], source
        faces, _ = geometry(source)
        model = expected['models'][name]
        rc.check_mesh(faces, model)

        indices = []
        owners = []
        assert {owner['owner'] for owner in model['owners']} & removed == removed
        for owner in model['owners']:
            if owner['owner'] in removed:
                continue
            assert owner['owner'].startswith(('Reinforced front bumper', 'Bumper flange bolt'))
            owners.append(dict(owner, start=len(indices)))
            indices.extend(range(owner['start'], owner['start'] + owner['count']))

        target = args.output / edition / relative
        target.parent.mkdir(parents=True)
        target.write_bytes(extract(source.read_bytes(), faces, indices, name))
        actual, _ = geometry(target)
        contract = dict(model, polygons=len(indices), digest=digest([faces[i] for i in indices]), owners=owners,
                        triangles=sum(len(faces[i]) - 2 for i in indices))
        metrics = rc.check_mesh(actual, contract)
        records[edition] = dict(model=name, sha256=rc.sha(target), geometry=dict(contract, **metrics))
        print(f'{edition}: {model["triangles"] - metrics["triangles"]} plough triangles removed, '
              f'{metrics["triangles"]} bumper triangles preserved')

    reference = dict(revision='bumper-closeout-20261107', predecessor=rc.BODYWORK_REFERENCE_SHA, editions=records)
    (args.output / 'bumper-closeout-reference.json').write_text(json.dumps(reference, indent=2) + '\n')


if __name__ == '__main__':
    main()
