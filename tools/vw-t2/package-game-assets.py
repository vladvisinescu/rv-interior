"""Package verified offline T2 assets without audit blends or generated classes.

python3 THIS ASSET_DIRECTORY FRESH_ZIP EVIDENCE_DIRECTORY
"""
from pathlib import Path
import hashlib
import json
import shutil
import sys
import zipfile

out, archive, evidence = map(lambda s: Path(s).resolve(), sys.argv[1:])
assert not archive.exists(), archive
master = out.parent/'survival-review-v13/T2_Exterior_APPROVED_20261028.blend'
accepted = '8fb14c8af29d02ad91f640d76c02752d6062f877b1ba7619447af6bcd331b539'
def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()
def write(path, data):
    path.write_text(json.dumps(data, indent=2)+'\n')
assert sha(master) == accepted
rigs = json.loads((out/'rigs.json').read_text())
exports = json.loads((out/'exports.json').read_text())
native = json.loads((out/'native-corner-verification.json').read_text())
source = json.loads((out/'source-verification.json').read_text())
assert len(exports['assets']) == len(native['models']) == 36
assert source['master_preserved'] and native['bad_uv_corner_rejected']
for asset in exports['assets']:
    assert sha(out/asset['path']) == asset['sha256'], asset['path']
(out/'reference').mkdir(exist_ok=True)
shutil.copy2(master, out/'reference'/master.name)
(out/'provenance').mkdir(exist_ok=True)
shutil.copy2(out.parent/'assets-v1/manifest.json', out/'provenance/polyhaven-assets.json')
shutil.copy2(out.parent/'source-manifest.json', out/'provenance/t2-source.json')
repo = Path(__file__).resolve().parents[2]
shutil.copy2(repo/'docs/vw-t2-coding-handoff-20261028.md', out/'CODING_HANDOFF.md')
(out/'README.md').write_text('''# Survival VW T2 — offline asset delivery

Open **T2_Game_Source_READY.blend** (packed textures), not the reference master.
Frame 51 is closed/stowed; frame 1 is all open, with Closing actions assigned.
Read CODING_HANDOFF.md for native axes, UV conventions, part ownership and code tasks.
Its original repository/local paths identify this Mac's build; within this ZIP use
relative models/, textures/, reference/, provenance/ and JSON filenames directly.

20 prepared render parts, 140,490 triangles; 36 FBX files, including 7 optional roof
alternatives. Use combined T2_RoofEquipment OR those seven, never both. Opening and
Closing FBX variants also repeat geometry: do not draw both variants of one part.

Albedo is unlit RGBA. Optional PBR maps are for authoring. SemanticID is an
arbitrary palette, NOT a native PZ _Mask; make appropriate game masks in the code
project. FBX V is already preflipped for the actual B42 loader; do not flip PNGs.

Checks cover saved source and actual bundled importer, not in-game acceptance.
No game was launched or payload installed. Read ATTRIBUTION.md before distribution.
package-manifest.json pins every delivered file except the manifest itself.
''')
(out/'ATTRIBUTION.md').write_text('''# Attribution and private-use boundary

Volkswagen T2 Campervan by **TheoClarke**:
https://sketchfab.com/3d-models/volkswagen-t2-campervan-96ec638bcdbd44a08be3197d9dece5d5
License: CC BY 4.0 https://creativecommons.org/licenses/by/4.0/
Adaptations: survival exterior hardware/materials, optimization, shared texture
atlas, separated wheels/glass/doors, inner returns and baked door/awning rigs.
The original author's endorsement is not implied.

Poly Haven props/materials: CC0 https://polyhaven.com/license
Exact source URLs, names and acquisition hashes: provenance/polyhaven-assets.json.
Added brackets, guards, rack, awning mechanism and finish are adaptation geometry.
No replacement license is applied to any third-party source.

The user-supplied electrical-box archive has no creator/license statement inside.
Archive SHA-256: 6ec008590b815a7b7289e9b11ccd85e84eea80399d53e5be42636429565e20f6
Keep this package private; resolve its provenance before any public distribution.
No publishing is authorized by this asset-preparation task.

Original T2 acquisition and hashes: provenance/t2-source.json.
Accepted master SHA-256:
8fb14c8af29d02ad91f640d76c02752d6062f877b1ba7619447af6bcd331b539
''')
reference = dict(scope='Measured asset reference; physics/vehicle placement untested',
    source_coordinates=exports['source_coordinates'],
    fbx_raw_point_formula=exports['fbx_raw_point_formula'],
    native_imported_point_formula='(-10*x, 10*(z-axleZ), -10*y)',
    wheel_local_native_point_formula='(-10*x, 10*z, -10*y)',
    axle_origin_z_m=rigs['axle_origin_z_m'], model_scale_hint=.1,
    model_scale_requires_integration_verification=True,
    default_closed_frame=51, all_open_frame=1, fps=30,
    total_triangles=sum(p['triangles'] for p in rigs['parts']),
    total_vertices=sum(p['vertices'] for p in rigs['parts']),
    parts=rigs['parts'], wheels=rigs['wheels'], animations=rigs['animations'],
    wheelbase_m=2.374185, track_m=1.430426,
    native_clips=[dict(file=m['file'], clip=m['clip'], seconds=m['seconds'])
                  for m in native['models'] if m['clip']],
    game_testing=False)
write(out/'integration-reference.json', reference)
files = [out/n for n in ('T2_Game_Source_READY.blend','README.md','ATTRIBUTION.md',
    'CODING_HANDOFF.md','integration-reference.json','exports.json','rigs.json',
    'atlas.json','preparation.json','accessories.json','uv-ownership.json.gz',
    'native-corners.tsv','source-verification.json','native-corner-verification.json',
    'prepared-closed.png','prepared-open.png')]
for folder in ('models','textures','reference','provenance'):
    files += sorted(p for p in (out/folder).rglob('*') if p.is_file())
assert len(list((out/'models').glob('*.fbx'))) == 36
assert len(list((out/'textures').glob('*.png'))) == 12
manifest = dict(scope='Private offline T2 asset delivery; no game acceptance',
    accepted_master_sha256=accepted,
    files=[dict(path=str(p.relative_to(out)),bytes=p.stat().st_size,sha256=sha(p)) for p in files])
write(out/'package-manifest.json', manifest)
files.append(out/'package-manifest.json')
with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for p in files:
        z.write(p, p.relative_to(out))
with zipfile.ZipFile(archive) as z:
    assert len(z.namelist()) == len(files)
    for row in manifest['files']:
        h=hashlib.sha256()
        with z.open(row['path']) as f:
            for chunk in iter(lambda:f.read(1024*1024), b''):h.update(chunk)
        assert h.hexdigest() == row['sha256'], row['path']
    assert json.loads(z.read('package-manifest.json')) == manifest
assert sha(master) == accepted
# Only compact evidence is committed; binary delivery stays ignored/local.
evidence.mkdir(parents=True, exist_ok=True)
for name in ('source-verification.json','native-corner-verification.json',
             'integration-reference.json','prepared-closed.png','prepared-open.png',
             'package-manifest.json'):
    shutil.copy2(out/name, evidence/name)
write(evidence/'delivery.json', dict(asset_directory=str(out), archive=str(archive),
    archive_sha256=sha(archive), archive_bytes=archive.stat().st_size,
    archive_member_count=len(files), every_member_hash_verified=True,
    ready_sha256=sha(out/'T2_Game_Source_READY.blend'), accepted_master_sha256=accepted,
    triangles=reference['total_triangles'], source_vertices=reference['total_vertices'],
    primary_parts=len(rigs['parts']), fbx_files=36, optional_roof_files=7,
    native_max_vertices=max(m['vertices'] for m in native['models']),
    native_source_corners_checked=native['source_corners_checked'], game_testing=False))
print('T2_PACKAGE_PASS', archive, archive.stat().st_size, 'bytes;', len(files), 'verified members')
