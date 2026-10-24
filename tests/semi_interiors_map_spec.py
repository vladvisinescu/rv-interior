"""Independent decoded-map acceptance for shared semi theme pruning."""
from collections import Counter
from io import BytesIO
import hashlib
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / 'common/media/maps/vehicle_interior'
UPSTREAM = ROOT / 'upstream/RV_Interior/media/maps/vehicle_interior'
CELLS = {(91, 51), (91, 52), (92, 51), (92, 52)}
# Golden pre-curation B42 room/building/light/zombie metadata. Palette edits may
# add art identifiers, but must never reorder/move/rename these native records.
METADATA = {
    '91_51': 'bf663cc1b70ba15eaae7984cec9100d8c69d8a8a0671a819cd7747125998978c',
    '91_52': '7b555c0883903592d1c7af7bbf0318e32eb006ecad668a78432b457f87cc8246',
    '92_51': 'cbd7dbe20adc3cbcc0b9114fd8355e90b680b2a8a87ab406576e753cb34b72a4',
    '92_52': '0d3e5b888294283199610768209fcc29ee83a094556098b64d51b9663469dfeb',
}


def decode(folder, native):
    result = {}
    size, side, start = (8, 32, 12) if native else (10, 30, 4)
    for header in folder.glob('*.lotheader'):
        cx, cy = map(int, header.stem.split('_'))
        cell_size = size * side
        if native and (cx, cy) not in CELLS:
            continue
        if not native and not any(cx * cell_size < (nx + 1) * 256 and (cx + 1) * cell_size > nx * 256
                and cy * cell_size < (ny + 1) * 256 and (cy + 1) * cell_size > ny * 256 for nx, ny in CELLS):
            continue
        f = BytesIO(header.read_bytes())
        f.seek(8 if native else 4)
        count = struct.unpack('<i', f.read(4))[0]
        palette = [f.readline().decode().rstrip('\n') for _ in range(count)]
        if native:
            assert hashlib.sha256(f.read()).hexdigest() == METADATA[header.stem], 'Native room IDs/geometry/metadata changed'
        data = (folder / ('world_' + header.stem + '.lotpack')).read_bytes()
        offsets = struct.unpack_from('<' + str(side * side) + 'Q', data, start)
        entries = [(i, off) for i, off in enumerate(offsets) if off]
        for j, (ci, pos) in enumerate(entries):
            end = entries[j + 1][1] if j + 1 < len(entries) else len(data)
            index = 0
            while pos < end:
                n = struct.unpack_from('<i', data, pos)[0]; pos += 4
                if n == -1:
                    index += struct.unpack_from('<i', data, pos)[0]; pos += 4
                    continue
                assert n >= 1
                pos += 4  # Existing pack's native room reference.
                ids = struct.unpack_from('<' + str(n - 1) + 'i', data, pos); pos += 4 * (n - 1)
                x = cx * cell_size + ci // side * size + index // size % size
                y = cy * cell_size + ci % side * size + index % size
                if (x // 256, y // 256) in CELLS:
                    result[x, y, index // (size * size)] = tuple(palette[k] for k in ids)
                index += 1
            assert pos == end
    return result


original, current = decode(UPSTREAM, False), decode(WORK, True)
footprints = {(23400 + c * 60 + dx, 13200 + r * 60 + dy, 0)
              for c in range(5) for r in range(5) for dx in range(3) for dy in range(6)}
# Other pools sharing these native cells are now intentionally curated too.
selection = json.loads((ROOT / 'tools/interior-curation/selection.json').read_text())
allowed = set(footprints)
for pool in selection['pools']:
    if pool.get('fixed'):
        continue
    for i, theme in enumerate(pool['slots']):
        if not theme or theme == pool['before'][i]:
            continue
        for cell in pool['templates'][theme]:
            if not cell.get('runtime_extension'):
                allowed.add((pool['origin'][0] + i%5*60 - pool['entry'][0] + cell['x'],
                             pool['origin'][1] + i//5*60 - pool['entry'][1] + cell['y'], cell['z']))
for pos in original.keys() | current.keys():
    if pos not in allowed:
        assert original.get(pos, ()) == current.get(pos, ()), ('Unrelated tile changed', pos)

def pattern(grid, x, y):
    return tuple(grid[x + dx, y + dy, 0] for dx in range(3) for dy in range(6))

living = pattern(original, 23460, 13320)
mixed = pattern(original, 23400, 13260)
assert living != mixed
assert any('furniture_bedding_01_1' in tiles for tiles in living)
assert not any('furniture_bedding_01_1' in tiles for tiles in mixed)
assert any('appliances_cooking_01_7' in tiles for tiles in mixed)
themes = Counter()
for slot in range(1, 26):
    x, y = 23400 + (slot - 1) % 5 * 60, 13200 + (slot - 1) // 5 * 60
    value = pattern(current, x, y)
    if slot == 1:
        assert all(not any(t.startswith(('furniture_', 'appliances_', 'carpentry_', 'trash')) for t in tiles) for tiles in value)
        themes['empty'] += 1
    else:
        assert value in (living, mixed), ('Removed theme still selectable', slot)
        themes['living' if value == living else 'mixed'] += 1
    if slot in (4, 6, 10, 12, 19, 22, 24):
        assert value == pattern(original, x, y), ('Retained original theme changed', slot)
assert themes == {'living': 12, 'mixed': 12, 'empty': 1}
print('Semi curation: 25 unchanged native room slots, two original furnished themes plus one empty design; retained layouts and unrelated tiles preserved')
