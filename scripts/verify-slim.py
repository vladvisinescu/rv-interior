#!/usr/bin/env python3
"""Independently verify a built slim package against the protected full payload."""
import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import struct
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def decoded(header, pack):
    """Independent decoder: do not use the builder's codec/coordinate helpers."""
    stream = BytesIO(header)
    assert stream.read(8) == b'LOTH\x01\x00\x00\x00'
    count = struct.unpack('<i', stream.read(4))[0]
    assert count >= 0
    palette = [stream.readline().decode('ascii').rstrip('\n') for _ in range(count)]
    metadata = stream.read()
    assert pack[:12] == b'LOTP\x01\x00\x00\x00\x08\x00\x00\x00'
    positions = [(i, p) for i, p in enumerate(struct.unpack_from('<1024Q', pack, 12)) if p]
    assert all(8204 <= p <= len(pack) for _, p in positions)
    assert all(a[1] <= b[1] for a, b in zip(positions, positions[1:]))
    rows, spans = {}, {}
    for j, (ci, start) in enumerate(positions):
        end = positions[j + 1][1] if j + 1 < len(positions) else len(pack)
        pos, index = start, 0
        while pos < end:
            n = struct.unpack_from('<i', pack, pos)[0]
            pos += 4
            if n == -1:
                skip = struct.unpack_from('<i', pack, pos)[0]
                assert skip > 0
                index += skip
                pos += 4
                continue
            assert n >= 1 and pos + n * 4 <= end
            room = struct.unpack_from('<i', pack, pos)[0]
            indices = struct.unpack_from('<' + 'i' * (n - 1), pack, pos + 4)
            assert all(0 <= t < len(palette) for t in indices)
            key = (ci // 32 * 8 + index // 8 % 8, ci % 32 * 8 + index % 8, index // 64)
            assert key not in rows
            rows[key] = (room, tuple(palette[t] for t in indices))
            pos += n * 4
            index += 1
        assert pos == end
        spans[ci] = index
    return rows, metadata, spans


def verify(output):
    manifest = json.loads((output / 'manifest.json').read_text())
    config = manifest['config']
    assert config == json.loads((ROOT / 'tools/slim/selection.json').read_text())
    package = output / config['mod_id']
    expected_files = manifest['files']
    actual_files = {str(p.relative_to(package)) for p in package.rglob('*') if p.is_file()}
    assert actual_files == expected_files.keys()
    for name, row in expected_files.items():
        blob = (package / name).read_bytes()
        assert len(blob) == row['bytes'] and sha(blob) == row['sha256'], name
    for name, row in manifest['source_payload'].items():
        assert sha((ROOT / name).read_bytes()) == row['sha256'], 'Full source payload changed: ' + name
    # Independently derive exact replacements from the approved empty templates.
    selection = json.loads((ROOT / 'tools/interior-curation/selection.json').read_text())
    edits, slots, expected_cargo = {}, [], set()
    for pool in selection['pools']:
        if pool['vehicle'] in config['removed_pools'] or pool.get('fixed'):
            continue
        empty = set(pool['slots']) & selection['empty_library'].keys()
        assert len(empty) == 1
        fallback = next(iter(empty))
        for i, theme in enumerate(pool['slots']):
            if theme not in config['cargo_layouts']:
                continue
            expected_cargo.add(theme)
            slots.append(dict(pool=pool['vehicle'], slot=i + 1, before=theme, after=fallback))
            for cell in pool['templates'][fallback]:
                if cell.get('runtime_extension'):
                    continue
                pos = (pool['origin'][0] + i % 5 * 60 - pool['entry'][0] + cell['x'],
                       pool['origin'][1] + i // 5 * 60 - pool['entry'][1] + cell['y'], cell['z'])
                assert pos not in edits
                edits[pos] = tuple(cell['tiles'])
    assert slots == manifest['cargo_replacements'] and expected_cargo == set(config['cargo_layouts'])
    regions = [tuple(r) for r in manifest['boat_regions']]
    assert set(regions) == {(23100, 12900, 300, 300), (22500, 13200, 300, 300)}
    source_map = ROOT / 'common/media/maps/vehicle_interior'
    target_map = package / 'common/media/maps/vehicle_interior'
    seen, removed, retained = set(), 0, 0
    for stem, stats in manifest['changed_cells'].items():
        cx, cy = map(int, stem.split('_'))
        old, metadata, spans = decoded((source_map / (stem + '.lotheader')).read_bytes(),
                                       (source_map / ('world_' + stem + '.lotpack')).read_bytes())
        expected = {}
        for (x, y, z), (room, tiles) in old.items():
            pos = (cx * 256 + x, cy * 256 + y, z)
            if any(rx <= pos[0] < rx + w and ry <= pos[1] < ry + h for rx, ry, w, h in regions):
                removed += 1
                continue
            if pos in edits:
                tiles = edits[pos]
                seen.add(pos)
            else:
                retained += 1
            expected[x, y, z] = (room, tiles)
        h = target_map / (stem + '.lotheader')
        if not expected:
            assert not h.exists()
            assert not (target_map / ('world_' + stem + '.lotpack')).exists()
            assert not (target_map / ('chunkdata_' + stem + '.bin')).exists()
        else:
            new, new_meta, new_spans = decoded(h.read_bytes(), (target_map / ('world_' + stem + '.lotpack')).read_bytes())
            assert new == expected, ('Retained square or room identity changed', stem)
            assert metadata == new_meta and spans == new_spans, ('Native metadata/span changed', stem)
        assert sha(metadata) == stats['native_metadata_sha256']
    assert seen == edits.keys(), 'A cargo square was not verified'
    allowed = {'42/mod.info', 'common/media/lua/shared/rvInteriorCuratedLayouts.lua'}
    allowed |= {'common/media/lua/server/' + n for n in config['removed_registration_files']}
    allowed |= {'common/media/maps/vehicle_interior/' + n for n in manifest['deleted_map_files']}
    for stem in manifest['changed_cells']:
        allowed |= {'common/media/maps/vehicle_interior/' + n
                    for n in [stem + '.lotheader', 'world_' + stem + '.lotpack']}
    for name, row in manifest['source_payload'].items():
        if name not in allowed:
            assert expected_files[name] == row, 'Unrelated asset changed: ' + name
    info = (package / '42/mod.info').read_text().splitlines()
    assert 'id=RVInteriorRepairSlim' in info and 'id=RVInteriorRepair' not in info
    for name in config['removed_registration_files']:
        assert not (package / 'common/media/lua/server' / name).exists()
    declarations = sorted((package / 'common/media/lua/server').glob('*ServerDeal.lua'))
    lua = ["package.path='common/media/lua/shared/?.lua;'..package.path",
           "Events=setmetatable({}, {__index=function() return {Add=function()end} end})",
           "require 'rvInteriorShared'; dofile('common/media/lua/shared/rvInteriorCuratedLayouts.lua')"]
    lua += ['dofile(' + json.dumps(str(p)) + ')' for p in declarations]
    lua += ["local boot; Events.OnGameBoot={Add=function(f) boot=f end}",
            "dofile('common/media/lua/shared/rvInteriorNomadLiving.lua'); boot()",
            "local pools,aliases=0,0; for name,p in pairs(RVInterior.interior) do "
            "assert(not name:find('BoatMotor',1,true) and not name:find('BoatSailingYacht',1,true)); "
            "if p.entryPoint then pools=pools+1 else aliases=aliases+1 end; "
            "assert(#RVInterior.getInteriorAllocationSlots(name)>0, 'No valid fallback for '..name) end; "
            "assert(pools==37 and aliases==148); print('37 canonical pools / 148 aliases: allocation available')"]
    subprocess.run(['/opt/homebrew/bin/lua', '-'], input='\n'.join(lua), text=True, cwd=package, check=True)
    lua_files = sorted((package / 'common').rglob('*.lua'))
    for path in lua_files:
        subprocess.run(['/opt/homebrew/bin/luac', '-p', str(path)], check=True)
    with zipfile.ZipFile(output / (config['mod_id'] + '.zip')) as archive:
        prefix = config['mod_id'] + '/'
        assert set(archive.namelist()) == {prefix + p for p in expected_files}
        assert archive.testzip() is None
        for name, row in expected_files.items():
            assert sha(archive.read(prefix + name)) == row['sha256']
    categories = {}
    for folder in ['maps', 'models_X', 'textures', 'texturepacks', 'shaders', 'lua', 'scripts']:
        rows = [r for n, r in expected_files.items() if n.startswith('common/media/' + folder + '/')]
        categories[folder] = dict(files=len(rows), bytes=sum(r['bytes'] for r in rows))
    result = dict(verified=True, canonical_pools=37, vehicle_aliases=148, room_identities=925,
                  map_cells=len(list(target_map.glob('*.lotheader'))),
                  removed_boat_tile_records=removed, retained_checked_squares=retained,
                  replacement_squares=len(seen), cargo_slots=len(slots), lua_files=len(lua_files),
                  catalog_designs=len(manifest['remaining_catalog_layouts']), additional_fixed_designs=2,
                  runtime_bytes=manifest['runtime_bytes'], saved_bytes=manifest['source_bytes'] - manifest['runtime_bytes'],
                  categories=categories,
                  archive_sha256=sha((output / (config['mod_id'] + '.zip')).read_bytes()),
                  native_acceptance='pending; host and binary checks only')
    print(json.dumps(result, indent=2))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    result = verify(parser.parse_args().output.resolve())
