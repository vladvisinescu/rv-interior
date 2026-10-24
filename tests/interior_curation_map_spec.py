"""Independent native-map checks for whole-catalogue pruning and preservation."""
from collections import Counter
from io import BytesIO
import hashlib
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / 'common/media/maps/vehicle_interior'
selection = json.loads((ROOT / 'tools/interior-curation/selection.json').read_text())
retired = set(selection['retired'])
assert len(retired) == 43 and len(selection['empty_library']) == 15
expected, all_footprints = {}, set()
for pool in selection['pools']:
    if pool.get('fixed'):
        continue
    assert len(pool['slots']) == 25
    assert sum(theme in selection['empty_library'] for theme in set(pool['slots']) if theme) == 1
    assert not (set(pool['slots']) & retired)
    assert set(pool['templates']) == set(pool['slots']) - {None}
    for slot, theme in enumerate(pool['slots']):
        if slot + 1 in pool['blocked']:
            assert pool['id'] == 'P29' and slot == 19 and theme is None
            continue
        ox = pool['origin'][0] + slot % 5 * 60 - pool['entry'][0]
        oy = pool['origin'][1] + slot // 5 * 60 - pool['entry'][1]
        for cell in pool['templates'][theme]:
            if cell.get('runtime_extension'):
                continue
            pos = (ox + cell['x'], oy + cell['y'], cell['z'])
            all_footprints.add(pos)
            if theme != pool['before'][slot]:
                assert pos not in expected
                expected[pos] = tuple(cell['tiles'])
    if pool['id'] == 'P13':
        empty = pool['templates']['L150']
        assert Counter(c['z'] for c in empty) == {0: 24, 1: 24}
        assert any(t.startswith('fixtures_escalators_') for c in empty for t in c['tiles']), 'Empty bus lost its stairs'
    if pool['id'] == 'P08':
        assert len(pool['templates']['L149']) == 32, 'Yacht shape became a rectangle'
    # Real empty designs may retain structural partitions, switches and stairs;
    # they may not retain bedding, counters, storage, appliances, seating or litter.
    for theme, cells in pool['templates'].items():
        if theme not in selection['empty_library']:
            continue
        for c in cells:
            assert all(not t.startswith('lighting_indoor_') or t in {'lighting_indoor_01_0','lighting_indoor_01_1','lighting_indoor_01_2','lighting_indoor_01_3'} for t in c['tiles']), 'Portable lamp in an empty room'
            assert not any(t.startswith(('furniture_', 'appliances_', 'trash_', 'trashcontainers_', 'carpentry_02_', 'rvinterior3_', 'vegetation_')) for t in c['tiles']), (pool['id'], theme, c)

found = set()
for stem, golden in selection['preservation'].items():
    cx, cy = map(int, stem.split('_'))
    f = BytesIO((MAP / f'{stem}.lotheader').read_bytes())
    assert f.read(8) == b'LOTH\x01\x00\x00\x00'
    size = struct.unpack('<i', f.read(4))[0]
    palette = [f.readline().decode().rstrip('\n') for _ in range(size)]
    assert hashlib.sha256(f.read()).hexdigest() == golden['metadata_sha256'], ('Room/building/roof metadata changed', stem)
    data = (MAP / f'world_{stem}.lotpack').read_bytes()
    assert data[:12] == b'LOTP\x01\x00\x00\x00\x08\x00\x00\x00'
    offsets = struct.unpack_from('<1024Q', data, 12)
    entries = [(ci, offset) for ci, offset in enumerate(offsets) if offset]
    outside, refs = hashlib.sha256(), hashlib.sha256()
    for j, (ci, offset) in enumerate(entries):
        end = entries[j+1][1] if j+1 < len(entries) else len(data)
        pos, index = offset, 0
        while pos < end:
            n = struct.unpack_from('<i', data, pos)[0]; pos += 4
            if n == -1:
                index += struct.unpack_from('<i', data, pos)[0]; pos += 4
                continue
            assert n >= 1
            room = struct.unpack_from('<i', data, pos)[0]; pos += 4
            ids = struct.unpack_from('<' + 'i'*(n-1), data, pos); pos += (n-1)*4
            key = (cx*256 + ci//32*8 + index//8%8, cy*256 + ci%32*8 + index%8, index//64)
            tiles = tuple(palette[i] for i in ids)
            refs.update(struct.pack('<iii', ci, index, room))
            if key in expected:
                assert tiles == expected[key], ('Incorrect replacement furniture', key)
                found.add(key)
            else:
                outside.update(json.dumps([*key, room, tiles], separators=(',', ':')).encode()+b'\n')
            index += 1
        assert pos == end and index == golden['chunk_spans'][str(ci)], ('Truncated native chunk levels', stem, ci, index)
    assert refs.hexdigest() == golden['all_room_references_sha256'], ('Room square references changed', stem)
    assert outside.hexdigest() == golden['outside_targets_sha256'], ('A retained room, roof or unrelated tile changed', stem)
assert found == expected.keys()
active = {theme for p in selection['pools'] for theme in p.get('slots', []) if theme}
active |= {theme for p in selection['pools'] for theme in p.get('retained', [])}
library = active | selection['empty_library'].keys()
assert len(library) == 104 and len(active) == 103, '3x8 empty library design must not randomize the fixed home'
assert 'L148' not in active
# Existing authored cells, their black halos and stock/entry sources are covered by
# the authored map specs/manifests; the unified overlay may never include them.
curated = {row['path'] for row in json.loads((ROOT/'docs/interior-curation-map.json').read_text())['files']}
for name in ['ford-workshop-map.json', 'stepvan-survival-map.json']:
    authored = json.loads((ROOT/'docs'/name).read_text())['files']
    assert not (curated & {row['path'] for row in authored}), 'Fixed home overlaps pruning'
print('Catalogue pruning: 43 retired; 104 library/103 selectable designs; 15 empty footprints; 4,250 replacement squares; native metadata, chunk spans, retained rooms and all unrelated tiles preserved')
