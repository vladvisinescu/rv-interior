"""Install certified staged exports into this mod; never writes to a game."""
from pathlib import Path
import hashlib
import json
import shutil
import sys

from finished_native import vehicle_dimensions, rendering_record

ROOT = Path(__file__).resolve().parents[2]
assert len(sys.argv) == 3, 'Provide the compact and larger staging directories'
records = []
sources = []
pending = []
for directory in map(Path, sys.argv[1:]):
    manifest = json.loads((directory/'manifest.json').read_text())
    assert len(manifest['assets']) == 4
    sources.append({key: manifest[key] for key in ('source_sha256', 'atlas_size', 'tile_size', 'native_doors')})
    refinement=any(r.get('native_lod') for r in manifest['assets'])
    contact=any(r.get('surface') for r in manifest['assets'])
    if refinement:
        checked=json.loads((directory/('surface-checks.json' if contact else 'export-checks.json')).read_text())
        imported=json.loads((directory/'native-import-checks.json').read_text())
        assert checked['source_sha256']==manifest['source_sha256']
        assert {r['name'] for r in checked['assets']}=={r['name'] for r in manifest['assets']}
        assert len(imported)==4
        if contact:
            from contact_contract import digest
            reference=ROOT/'tools/motorhome/contact-reference.json'
            assert checked['reference_sha256']==digest(reference.read_bytes())
            imported_contact=json.loads((directory/'native-contact-checks.json').read_text())
            assert len(imported_contact)==4
    for record in manifest['assets']:
        name = record['name']
        if refinement:
            source_check=next(r for r in checked['assets'] if r['name']==name)
            assert source_check['fbx_sha256']==record['fbx_sha256']
            assert source_check['ownership_sha256']==record['ownership_sha256']
            if contact:
                assert source_check['mask_sha256']==record['texture_sha256']['mask']
                native_contact=next(r for r in imported_contact if r['name']==name)
                assert native_contact['sha256']==record['fbx_sha256']
                assert native_contact['imported_vertices']==next(r for r in imported if r['name']==name)['imported_vertices']
            native=next(r for r in imported if r['name']==name)
            assert native['sha256']==record['fbx_sha256'] and 0<native['imported_vertices']<65000
            record['native_imported_vertices']=native['imported_vertices']
            owner=directory/record['ownership_file']
            assert hashlib.sha256(owner.read_bytes()).hexdigest()==record['ownership_sha256']
            destination=ROOT/'tools/motorhome/owners'/owner.name
            destination.parent.mkdir(exist_ok=True)
            pending.append((owner,destination))
            record['ownership_path']=str(destination.relative_to(ROOT))
        files = []
        for suffix, subdir, extension, digest in [
            ('', 'models', '.fbx', record['fbx_sha256']),
            *[(suffix, 'textures', '.png', record['texture_sha256'][key]) for key, suffix in
              [('texture', ''), ('mask', '_Mask'), ('lights', '_Lights')]],
        ]:
            source = directory/subdir/(name+suffix+extension)
            assert hashlib.sha256(source.read_bytes()).hexdigest() == digest
            target = ROOT/'common/media'/('models_X/vehicles' if subdir == 'models' else 'textures/Vehicles')/source.name
            pending.append((source, target))
            files.append({'path': str(target.relative_to(ROOT)), 'sha256': digest})
        records.append(dict(record, files=files, source_sha256=manifest['source_sha256']))
assert len(records) == 8 and len({r['name'] for r in records}) == 8
assert sum(bool(r['large']) for r in records) == 4
if any(r.get('surface') for r in records):
    assert all(r.get('surface') for r in records), 'Deliver contact consistently across both families'
for source, target in pending:
    shutil.copy2(source, target)

lines = ['module Base', '{', '    /* Finished exterior preview. Closed visual doors; four physics contacts.',
         '       The larger rear tandem pair is cosmetic. No spawn distribution. */']
for record in records:
    name = record['name']
    lines += [f'    model {name[3:]}', '    {', f'        mesh = vehicles/{name}|{name},',
              f'        texture = Vehicles/{name},', '        shader = NW_MotorhomeBody,',
              '        static = TRUE,', '        scale = 0.1,', '    }']
for large in (False, True):
    family = 'Motorhome' if large else 'Compact'
    d = vehicle_dimensions(large)
    f = d['factor']
    lines += [f'    template vehicle NWFinished{family}', '    {', '        template! = NWBlockCamper,']
    if large:
        lines += [f'        extents = 2.18 2.25 {d["length"]:.3f},',
                  f'        physicsChassisShape = 2.18 2.25 {d["length"]:.3f},',
                  '        shadowExtents = 2.25 6.65,']
    for side, x in [('Left', .84), ('Right', -.84)]:
        for axle, y in [('Front', d['front']), ('Rear', d['rear'])]:
            lines += [f'        wheel {axle}{side}', '        {',
                      f'            front = {str(axle=="Front").lower()},',
                      f'            offset = {x:.2f} 0.0 {y:.4f},',
                      '            radius = 0.365,', '            width = 0.26,', '        }']
    if large:
        for side, x in [('Left', .55), ('Right', -.55)]:
            lines += [f'        passenger Front{side}', '        {', '            showPassenger = false,',
                      f'            position inside {{ offset = {x:.2f} 0.50 {1.84*f:.4f}, rotate = 0.0 0.0 0.0, }}',
                      f'            position outside {{ offset = {1.55 if x>0 else -1.55} -0.40 {d["door"]:.4f}, rotate = 0.0 0.0 0.0, area = SeatFront{side}, }}', '        }']
        for area, x, y, w, h in [('SeatFrontLeft',1.5,d['door'],.7,.67),('SeatFrontRight',-1.5,d['door'],.7,.67),
                                 ('Engine',0,3.15*f,2,.8),('TruckBed',0,d['cargo'],1,.8),('GasTank',-1.5,-f,.7,.7),
                                 ('TireFrontLeft',1.5,d['front'],.7,.75),('TireFrontRight',-1.5,d['front'],.7,.75),
                                 ('TireRearLeft',1.5,d['rear'],.7,.75),('TireRearRight',-1.5,d['rear'],.7,.75)]:
            lines += [f'        area {area} {{ xywh = {x:.2f} {y:.4f} {w:.2f} {h:.2f}, }}']
        for attachment, y, z in [('trailer',-2.83*f,-1),('trailerfront',2.83*f,1)]:
            lines += [f'        attachment {attachment} {{ offset = 0.0 -0.25 {y:.4f}, rotate = 0.0 0.0 0.0, zoffset = {z:.1f}, }}']
    lines += ['    }']
translations_path = ROOT/'common/media/lua/shared/Translate/EN/IG_UI.json'
translations = json.loads(translations_path.read_text())
for record in records:
    name = record['name']
    family = 'Motorhome' if record['large'] else 'Compact'
    suffix = name.split(family, 1)[1]
    vehicle = 'NWNomad'+family+suffix.removesuffix('Base')
    record['vehicle'] = 'Base.'+vehicle
    lines += [f'    vehicle {vehicle}', '    {', f'        template! = NWFinished{family},',
              f'        textureMask = Vehicles/{name}_Mask,', f'        textureLights = Vehicles/{name}_Lights,',
              f'        model {{ file = {name[3:]}, scale = 1.0, offset = 0.0 0.0 0.0, }}',
              f'        skin {{ texture = Vehicles/{name}, }}', '    }']
    translations['IGUI_VehicleName'+vehicle] = f'Nomad {family} - '+suffix.replace('Armored',' Armored').replace('Base',' Base')
lines += ['}', '']
(ROOT/'common/media/scripts/vehicles/NW_FinishedMotorhomes.txt').write_text('\n'.join(lines))
translations_path.write_text(json.dumps(translations, indent=2)+'\n')
delivery={'sources':sources,'assets':records,'rendering':rendering_record(ROOT)}
if any(r.get('native_lod') for r in records):
    delivery['refinement']=dict(revision='shell-cab-v1',evidence='docs/motorhome-refinement-20261027.md',
        scope='source/export/import checked; full runtime matrix pending for each delivery')
if any(r.get('surface') for r in records):
    delivery['surface']=dict(revision='mask-alpha-contact-v1',evidence='docs/motorhome-contact-20261027.md',
        scope='protected primary data and native contact UV checked; runtime acceptance scoped by dated evidence')
(ROOT/'tools/motorhome/finished-native-assets.json').write_text(json.dumps(delivery,indent=2)+'\n')
print('Installed eight finished native exterior previews; no game files changed')
