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
    for record in manifest['assets']:
        name = record['name']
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
(ROOT/'tools/motorhome/finished-native-assets.json').write_text(json.dumps(
    {'sources':sources,'assets':records,'rendering':rendering_record(ROOT)},indent=2)+'\n')
print('Installed eight finished native exterior previews; no game files changed')
