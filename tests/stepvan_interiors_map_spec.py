"""Independent decoded-map acceptance for shared Chevy Step-Van theme pruning."""
from collections import Counter
from io import BytesIO
import hashlib
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / 'common/media/maps/vehicle_interior'
UPSTREAM = ROOT / 'upstream/RV_Interior/media/maps/vehicle_interior'
CELLS = {(96, 48), (96, 49), (97, 48), (97, 49)}
# Golden pre-curation B42 room/building/light/zombie metadata. Palette edits may
# add art identifiers, but must never reorder/move/rename these native records.
METADATA = {
    '96_48': '672892a16fabecc97a3b56271bd865736dfc6c4354c68b8c6ac3de1123f4e186',
    '96_49': '93a8f3ccf2cafdc2fb7cd4f3836c29d87076f244f5ba685f92659fbdaf778ec7',
    '97_48': '4e3c27e4a400d9d2defffbf10504adc821cf5b68e3f5f4b1949bba12c5df524f',
    '97_49': '93a8f3ccf2cafdc2fb7cd4f3836c29d87076f244f5ba685f92659fbdaf778ec7',
}
# Golden pre-curation native square/room associations, independent of tile IDs.
ROOM_REFERENCES = {
    '96_48': '3c789e87037b051531ec965bfec3214442073fb15928fa1e800a8b2759c0c738',
    '96_49': '25532ee9da009bb59ad37c4eeab70bedc96c8d5b6784f72969b2bd7c745bff57',
    '97_48': '9a687b6e2aa5eef76e07fa419baacc194deff9f352259d571b321fe0765e7b49',
    '97_49': '16117e218f23b52c5ac8db1b968c10ad2ad70c4dec02e23ee153bb31d4711618',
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
        room_hash = hashlib.sha256()
        for j, (ci, pos) in enumerate(entries):
            end = entries[j + 1][1] if j + 1 < len(entries) else len(data)
            index = 0
            while pos < end:
                n = struct.unpack_from('<i', data, pos)[0]; pos += 4
                if n == -1:
                    index += struct.unpack_from('<i', data, pos)[0]; pos += 4
                    continue
                assert n >= 1
                room = struct.unpack_from('<i', data, pos)[0]; pos += 4
                room_hash.update(struct.pack('<iii', ci, index, room))
                ids = struct.unpack_from('<' + str(n - 1) + 'i', data, pos); pos += 4 * (n - 1)
                x = cx * cell_size + ci // side * size + index // size % size
                y = cy * cell_size + ci % side * size + index % size
                if (x // 256, y // 256) in CELLS:
                    result[x, y, index // (size * size)] = tuple(palette[k] for k in ids)
                index += 1
            assert pos == end
        if native:
            assert room_hash.hexdigest() == ROOM_REFERENCES[header.stem], 'Native square/room association changed'
    return result


original, current = decode(UPSTREAM, False), decode(WORK, True)
footprints = {(24600 + c * 60 + dx, 12300 + r * 60 + dy, 0)
              for c in range(5) for r in range(5) for dx in range(2) for dy in range(4)}
for pos in original.keys() | current.keys():
    if pos not in footprints:
        assert original.get(pos, ()) == current.get(pos, ()), ('Unrelated tile changed', pos)


def pattern(grid, slot):
    x, y = 24600 + (slot - 1) % 5 * 60, 12300 + (slot - 1) // 5 * 60
    return tuple(grid[x + dx, y + dy, 0] for dx in range(2) for dy in range(4))


# Independently identify all six source themes using original slot exemplars.
retained = {pattern(original, slot): name for slot, name in
            [(1, 'empty'), (4, 'oak_double_bed'), (5, 'cold_storage'), (7, 'bed_toaster')]}
removed = {pattern(original, 2), pattern(original, 3)}
assert len(retained) == 4 and not (retained.keys() & removed)
assert {pattern(original, n) for n in range(1, 26)} == retained.keys() | removed
retained_slots = {1, 4, 5, 6, 7, 10, 11, 12, 13, 16, 19, 20, 22, 23, 24, 25}
themes = Counter()
changed = set()
for slot in range(1, 26):
    value = pattern(current, slot)
    assert value in retained, ('Removed or invented theme selectable', slot)
    themes[retained[value]] += 1
    if slot in retained_slots:
        assert value == pattern(original, slot), ('Retained original room changed', slot)
    elif value != pattern(original, slot):
        changed.add(slot)
assert changed == {2, 3, 8, 9, 14, 15, 17, 18, 21}
assert themes == {'empty': 7, 'oak_double_bed': 6, 'cold_storage': 6, 'bed_toaster': 6}
print('Shared Chevy curation: all 25 native room identities, four original themes (7/6/6/6), all retained rooms and unrelated tiles preserved')
