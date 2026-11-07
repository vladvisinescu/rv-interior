"""Pinned preservation contracts for independently checked Cortado revisions.

Candidate geometry is frozen separately from native-game acceptance. Earlier
audit and v003 references remain intact; current native scope is in the docs.
"""
from functools import lru_cache
from pathlib import Path
import copy
import hashlib
import json
import math
import runpy

ROOT = Path(__file__).resolve().parents[2]
MOD_ROOT = ROOT / 'packages/Cortado'
from six_variants import COLORS, EDITIONS, REVISION, MASTER_SHA
SOURCE_PINS = ROOT/'tools/cortado/six-source-manifest.json'
SOURCE_SHA = MASTER_SHA
REFERENCE = ROOT/'tools/cortado/approved-review-20261026/six-reference.json'
REFERENCE_SHA = '4f463c4d2e9a69c46697baa81fa55d1a0c82243954f496521422504850adb91c'
PREVIOUS_REVISION = 'fitted-ladder-roof-v2-20261026'
ARMOUR_REFERENCE = REFERENCE.with_name('pewter-armour-v4-reference.json')
ARMOUR_REFERENCE_SHA = '7b125ab0dda64eda450f13e18f292ca23174680709bd267aeab332956968f0ac'
COLOUR_ARMOUR_REFERENCES = {
    'Sunbrew': (REFERENCE.with_name('armour-v4-sunbrew-reference.json'), '9527d56f0df62e8b502bc747385687b4a303017ba4c27cf35a83925f43229b8c'),
    'CriticalBrew': (REFERENCE.with_name('armour-v4-criticalbrew-reference.json'), 'ab3f334efafc8f8a20940b5df1e59ac73377a03ef92de47d542249894eb75b5b'),
}
BODYWORK_REFERENCE = REFERENCE.with_name('bodywork-v1-reference.json')
BODYWORK_REFERENCE_SHA = '7bfc3fad4f6434d4c0c4a274c9cfa4860a5795f0c2800ce28b782d3f66338c5a'
BUMPER_CLOSEOUT_REFERENCE = REFERENCE.with_name('bumper-closeout-reference.json')
BUMPER_CLOSEOUT_REFERENCE_SHA = '6e24abe976836457a0800ea2a31475b4ff4824157145ff430581a9295c9ad195'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


@lru_cache(None)
def plough_owners():
    path = ROOT/'docs/evidence/cortado-roof-lights-v4-20261027/assembly-manifest.json'
    owners = json.loads(path.read_text())['owners']
    return frozenset(name for name, record in owners.items()
                     if record['assembly'].endswith('01 Snowplough assembly'))


@lru_cache(None)
def reference(revision=REVISION, appearance=True, bodywork=True, bumper_closeout=True):
    if revision == 'approved-audit-20261026':
        path = REFERENCE.with_name('accepted-reference.json')
        digest = '842c776eb2ddb282541fa3e4bc0f18507387a763e25e2a33ea6512720983808f'
        source = '5eb88ee3d0e5480172595b5123e5fbe68fe4741e98a01d7c9e4f3a275c4cb460'
    elif revision == 'concealed-cab-20261026':
        path = REFERENCE.with_name('concealed-reference.json')
        digest = 'aef631c147538cab2fef3e603c434eaa659d4fb9d68948981877a7fdaa17c20d'
        source = '9bffede191f7347453862ba6315e1a19e6f33751e57e3fe3ac339e40483a0d37'
    elif revision == 'fitted-ladder-roof-20261026':
        path = REFERENCE.with_name('detail-reference.json')
        digest = '5826cac48aa0cac818a395dd61f3e116b01c033059ba9fdb5315bab3f0ca09a4'
        source = '327531f3b7ab1187ee8f19820eb0b8a45deddf1c86ace559f8ade5e11c0d2973'
    elif revision == 'clean-seam-cab-20261026':
        path = REFERENCE.with_name('clean-seam-reference.json')
        digest = 'eb2888823b43111b85dbe0cd7316f47de4139eec4b17ccb148664dffdee739ec'
        source = 'a187a54fda2d942b3b2c69751663b25476c5d86ce19ffb7e8433f2f3b428c812'
    elif revision == PREVIOUS_REVISION:
        path = REFERENCE.with_name('detail-v2-reference.json')
        digest = '6d81d536f873a53d0931e25bad24d2b4763662fabdee66a3ff19de1cf9c97faa'
        source = '446f40c922af69c175e533aa027c6eaceb644ca64616a4419f62545a73f59d74'
    else:
        assert revision == REVISION
        path, digest, source = REFERENCE, REFERENCE_SHA, SOURCE_SHA
    assert sha(path) == digest, 'Preservation reference changed'
    value = json.loads(path.read_text())
    assert value['revision'] == revision and value['source_sha256'] == source
    if revision == REVISION:
        assert sha(SOURCE_PINS) == value['source_manifest_sha256']
        pins = json.loads(SOURCE_PINS.read_text())['editions']
        assert set(value['editions']) == set(EDITIONS)
        assert all(value['editions'][e]['source_sha256'] == pins[e]['source_sha256'] for e in EDITIONS)
        if appearance:
            assert sha(ARMOUR_REFERENCE)==ARMOUR_REFERENCE_SHA, 'Grey armour reference changed'
            armour=json.loads(ARMOUR_REFERENCE.read_text())
            pin_path=ROOT/'tools/cortado/pewter-armour-delivery-source.json'
            assert sha(pin_path)==armour['source_pin_sha256']
            pin=json.loads(pin_path.read_text())
            assert armour['edition']==pin['edition']=='Nightcap'
            assert armour['source_sha256']==pin['source_sha256']
            assert armour['appearance_revision']==pin['appearance_revision']
            assert armour['predecessor_reference_sha256']==REFERENCE_SHA
            value['editions']['Nightcap']=armour
            for edition,(path,digest) in COLOUR_ARMOUR_REFERENCES.items():
                assert sha(path)==digest, 'Colour armour reference changed'
                armour=json.loads(path.read_text())
                pin_path=ROOT/'tools/cortado/armour-family-sources.json'
                assert sha(pin_path)==armour['source_pin_sha256']
                pin=json.loads(pin_path.read_text())['editions'][edition]
                assert armour['edition']==pin['edition']==edition
                assert armour['source_sha256']==pin['source_sha256']
                assert armour['appearance_revision']==pin['appearance_revision']
                assert armour['predecessor_reference_sha256']==REFERENCE_SHA
                value['editions'][edition]=armour
            if bodywork and BODYWORK_REFERENCE_SHA:
                assert sha(BODYWORK_REFERENCE)==BODYWORK_REFERENCE_SHA, 'Bodywork reference changed'
                parts=json.loads(BODYWORK_REFERENCE.read_text())
                assert parts['predecessors']==dict(six=REFERENCE_SHA,grey=ARMOUR_REFERENCE_SHA,
                    **{e:d for e,(_,d) in COLOUR_ARMOUR_REFERENCES.items()})
                for edition,entry in parts['editions'].items():
                    old=value['editions'][edition]
                    assert entry['predecessor_files']==old['files']
                    assert entry['source_sha256']==old['source_sha256']
                    old['models']=entry['models'];old['files']=entry['files']
                    old['bodywork_revision']=parts['revision']
                if bumper_closeout:
                    assert sha(BUMPER_CLOSEOUT_REFERENCE)==BUMPER_CLOSEOUT_REFERENCE_SHA
                    closeout=json.loads(BUMPER_CLOSEOUT_REFERENCE.read_text())
                    assert closeout['predecessor']==BODYWORK_REFERENCE_SHA
                    assert set(closeout['editions'])==set(COLORS)
                    for edition, entry in closeout['editions'].items():
                        old=value['editions'][edition]
                        name='Cortado_'+edition+'_FrontAssembly'
                        assert entry['model']==name
                        before=old['models'][name]['owners']
                        after=entry['geometry']['owners']
                        retained=[dict(o, start=0) for o in before if o['owner'] not in plough_owners()]
                        assert retained==[dict(o, start=0) for o in after]
                        old['models'][name]=entry['geometry']
                        old['files']['models/'+name+'.fbx']=entry['sha256']
    return value


@lru_cache(None)
def assembly():
    return runpy.run_path(str(ROOT/'tools/cortado/doors/check-assembly.py'))


def budget(manifest):
    if manifest.get('revision') not in (REVISION, PREVIOUS_REVISION, 'clean-seam-cab-20261026', 'fitted-ladder-roof-20261026', 'concealed-cab-20261026', 'approved-audit-20261026'):
        return 75000
    contract = reference(manifest['revision'])
    expected = contract['editions'][manifest['edition']]['source_sha256'] if manifest['revision'] == REVISION else contract['source_sha256']
    assert manifest['source_sha256'] == expected
    return reference(manifest['revision'])['triangle_limit']


def check_mesh(faces, expected):
    a = assembly()
    assert len(faces) == expected['polygons'], 'Approved polygon count changed'
    assert a['digest'](faces) == expected['digest'], 'Approved positions/normals/UVs changed'
    offset = 0
    for owner in expected['owners']:
        assert owner['start'] == offset, 'Owner ranges do not cover the assembly'
        group = faces[offset:offset+owner['count']]
        assert a['digest'](group) == owner['digest'], 'Changed owner: '+owner['owner']
        offset += owner['count']
    assert offset == len(faces), 'Missing owner coverage'
    triangles = sum(len(face)-2 for face in faces)
    assert triangles == expected['triangles'] and triangles < reference()['triangle_limit']
    split = set()
    for face in faces:
        for corner in face:
            assert len(corner['uv']) == 2
            assert abs(sum(v*v for v in corner['n'])-1) < .002
            u, v = corner['uv'][1]
            assert u == v == -1 or 0 <= u <= 1 and 0 <= v <= .5
            split.add(tuple(corner['p']+corner['n']+sum(corner['uv'], [])))
    assert len(split) < reference()['native_vertex_limit'], 'Native vertex ceiling'
    return dict(polygons=len(faces), triangles=triangles, split_vertices=len(split))


def aperture(fixed, leaf, pivot=None):
    a = assembly()
    pivot = pivot or [-12.25, 5.05, -26.817]
    angle = math.radians(-70)
    cosine, sine = math.cos(angle), math.sin(angle)
    opened = []
    for face in leaf:
        poly = []
        for corner in face:
            x, y, z = [p-q for p, q in zip(corner['p'], pivot)]
            poly.append({'p': [pivot[0]+cosine*x+sine*z, pivot[1]+y, pivot[2]-sine*x+cosine*z]})
        opened.append(poly)
    fixed, closed, opened = [a['ray_surfaces'](faces) for faces in (fixed, leaf, opened)]
    for y in (6.35, 9.35, 12.35):
        for z in (-18., -17., -16.):
            assert a['first_hit'](fixed, y, z, x_max=-9) is None, 'Fixed body blocks driver entry'
            assert a['first_hit'](closed, y, z, x_max=-9) is not None, 'Closed leaf leaves a hole'
            assert a['first_hit'](opened, y, z, x_max=-9) is None, 'Opened leaf blocks driver entry'
    return 9


def roof(faces, expected):
    groups = {o['owner']: faces[o['start']:o['start']+o['count']] for o in expected['owners']}
    crown = groups['Crowned roof and rounded shoulders']
    brow = groups['Projecting front brow']
    heights = [c['p'][1]/10+.365 for p in crown for c in p]
    assert abs(max(heights)-2.220) < .00001
    assert len({round(h, 4) for h in heights}) >= 4, 'Flattened crown shoulders'
    assert len({round(c['p'][1], 4) for p in brow for c in p}) >= 4, 'Flattened brow lip'
    normals = [c['n'][1] for p in crown for c in p]
    assert max(normals) > .98 and min(normals) < .85
    # check_mesh independently protects every corner in both named owners,
    # including the revised brow shape and its distinct dark material tile.
    return 2.220


def check(edition, model_dir=None, texture_dir=None, manifest=None):
    revision = manifest['revision'] if manifest is not None else REVISION
    contract = reference(revision)
    expected = contract['editions'][edition]
    model_dir = model_dir or MOD_ROOT/'common/media/models_X/vehicles'
    texture_dir = texture_dir or MOD_ROOT/'common/media/textures/Vehicles'
    if manifest is not None:
        assert manifest['source_sha256'] == (expected['source_sha256'] if revision == REVISION else contract['source_sha256'])
        if revision == REVISION:assert manifest['source_master_sha256'] == SOURCE_SHA
        assert manifest['materials'] == expected['materials']
    for rel, digest in expected['files'].items():
        directory = model_dir if rel.startswith('models/') else texture_dir
        assert sha(directory/Path(rel).name) == digest, 'Accepted file changed: '+rel
    a = assembly(); models = {}
    for name, model_contract in expected['models'].items():
        faces, _ = a['geometry'](model_dir/(name+'.fbx'))
        check_mesh(faces, model_contract); models[name] = faces
    prefix = 'Cortado_'+edition
    fixed, leaf = models[prefix], models[prefix+'_DriverDoor']
    cab = runpy.run_path(str(ROOT/'tools/cortado/doors/cab_contents.py'))['CAB_CONTENT_OWNERS']
    owners = {o['owner'] for c in expected['models'].values() for o in c['owners']}
    assert not owners & cab and len(cab) == 31
    roof(fixed, expected['models'][prefix])
    if revision in (REVISION, PREVIOUS_REVISION, 'clean-seam-cab-20261026', 'fitted-ladder-roof-20261026', 'concealed-cab-20261026'):
        enclosure(fixed, expected['models'][prefix])
    return dict(protected_fixed=len(fixed), protected_moving=len(leaf),
        omitted_cab_owners=len(cab), aperture_rays=aperture(fixed, leaf, contract.get('driver_pivot_fbx')),
        native_script=a['script_contract'](MOD_ROOT/'common/media/scripts/vehicles'/('Cortado65'+edition+'.txt')),
        skeletal=a['skeletal_contract'](model_dir/(prefix+'_DriverDoor.fbx')))


def enclosure(faces, expected):
    """Independent down-rays detect a missing centre pan or wheel enclosure."""
    groups = {o['owner']: faces[o['start']:o['start']+o['count']] for o in expected['owners']}
    liners = [p for name, polys in groups.items() if name.startswith('Cab revision | ') and 'hinge' not in name for p in polys if p]
    turned = [[{'p': [c['p'][1], c['p'][0], c['p'][2]]} for c in p] for p in liners]
    a = assembly(); surfaces = a['ray_surfaces'](turned, -2, 18)
    for x, z in [(0,-24), (0,-21), (0,-18), (0,-14), (-9.5,-23), (9.5,-23), (-9.5,-17), (9.5,-17)]:
        hit = a['first_hit'](surfaces, x, z, x_min=0, x_max=18)
        assert hit is not None, 'Cab enclosure leaves ground visible at '+str((x,z))
    assert 'Cab revision | rear inner bulkhead' in groups
    assert 'Cab revision | lower inner firewall' in groups
    assert not any('Door concept | Driver hinge ' in name or 'Audit fix | Driver hinge ' in name for name in groups)
    return 8


def negative_controls():
    edition = 'Nightcap'; name = 'Cortado_'+edition
    expected = reference()['editions'][edition]['models'][name]
    faces, _ = assembly()['geometry'](MOD_ROOT/'common/media/models_X/vehicles'/(name+'.fbx'))
    rejected = []
    for field in ('p', 'n', 'uv'):
        changed = list(faces); changed[0] = copy.deepcopy(changed[0])
        target = changed[0][0][field][0] if field == 'uv' else changed[0][0][field]
        target[0] += .01
        try:
            check_mesh(changed, expected)
        except AssertionError:
            rejected.append(field)
        else:
            raise AssertionError('Accepted mutation: '+field)
    changed = list(faces)
    pan = next(o for o in expected['owners'] if o['owner'] == 'Cab revision | central floor pan')
    for i in range(pan['start'], pan['start']+pan['count']):changed[i] = []
    try:
        enclosure(changed, expected)
    except AssertionError:
        rejected.append('missing centre floor pan')
    else:
        raise AssertionError('Accepted missing centre floor pan')
    return rejected


if __name__ == '__main__':
    for edition in EDITIONS:
        print(edition, check(edition))
    print('Rejected mutations:', negative_controls())
