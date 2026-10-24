"""Inspect shipped native assets: room isolation, access and real furniture coverage."""
from io import BytesIO
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / 'common/media/maps/vehicle_interior'
f = BytesIO((MAP / '100_54.lotheader').read_bytes())
assert f.read(4) == b'LOTH'
def integer():
    return struct.unpack('<i', f.read(4))[0]
assert integer() == 1
tiles = [f.readline().decode().rstrip('\n') for _ in range(integer())]
assert [integer() for _ in range(4)] == [8, 8, 0, 1]
rooms = []
for _ in range(integer()):
    assert f.readline() == b'rvfordhome\n'
    assert integer() == 0 and integer() == 1
    rooms.append(tuple(integer() for _ in range(4)))
    assert integer() == 0
assert len(rooms) == 25 and len(set(rooms)) == 25
assert integer() == 25
for i in range(25):
    assert integer() == 1 and integer() == i, 'rooms share a building'
assert f.read() == bytes(1024)
data = (MAP / 'world_100_54.lotpack').read_bytes()
assert data[:12] == b'LOTP\x01\x00\x00\x00\x08\x00\x00\x00'
offsets = struct.unpack_from('<1024Q', data, 12)
grid = {}
for ci, offset in enumerate(offsets):
    p, i = offset, 0
    end = offsets[ci + 1] if ci + 1 < 1024 else len(data)
    while p < end:
        count = struct.unpack_from('<i', data, p)[0]; p += 4
        if count == -1:
            i += struct.unpack_from('<i', data, p)[0]; p += 4
            continue
        room = struct.unpack_from('<i', data, p)[0]; p += 4
        assert room == -1
        ids = struct.unpack_from('<' + 'i' * (count - 1), data, p); p += 4 * (count - 1)
        grid[ci // 32 * 8 + i // 8 % 8, ci % 32 * 8 + i % 8, i // 64] = tuple(tiles[j] for j in ids)
        i += 1
    assert p == end and i == 128, 'truncated chunk or wrong level ordering'
for x, y, w, h in rooms:
    assert (w, h) == (3, 13)
    for dx in range(3):
        for dy in range(13):
            assert grid[x + dx, y + dy, 0][0] == 'floors_interior_tilesandwood_01_42'
            assert grid[x + dx, y + dy, 1] == ('floors_exterior_street_01_14',)
    # Enter via C1-C3, then use the clear B2-B13 passage beside storage/kitchen.
    assert grid[x + 2, y, 0] == ('floors_interior_tilesandwood_01_42', 'f_rvinterior1_61', 'lighting_indoor_01_0')
    for dy in (1, 2, 7, 8, 9):
        assert grid[x + 2, y + dy, 0] == ('floors_interior_tilesandwood_01_42',)
    assert grid[x+2,y+10,0][-2:]==('furniture_tables_high_01_16','appliances_com_01_11')
    assert grid[x, y + 11, 0][-1] == 'furniture_bedding_01_77'
    assert grid[x, y + 12, 0][-1] == 'furniture_bedding_01_76'
    assert grid[x, y + 10, 0][-2:] == ('furniture_tables_low_01_13', 'appliances_television_01_1')
    assert 'location_business_machinery_01_33' not in grid[x, y + 10, 0]
    assert 'fixtures_counters_01_203' not in grid[x, y + 10, 0]
    # Armory fronts, kitchen fronts and bedside floor remain clear. A9 is
    # now accessible directly from the cleared B9 floor.
    for dy in range(1, 13):
        expected = ('floors_interior_tilesandwood_01_42',)
        assert grid[x + 1, y + dy, 0] == expected, 'blocked fixture front'
    assert grid[x, y, 0][-1] == 'location_military_generic_01_22'
    assert grid[x + 1, y, 0][-1] == 'location_military_generic_01_22'
    assert grid[x, y + 1, 0] == ('floors_interior_tilesandwood_01_42', 'f_rvinterior1_60')
    for dy in range(3, 7):
        assert grid[x + 2, y + dy, 0] == ('floors_interior_tilesandwood_01_42', 'carpentry_01_16')
    assert grid[x, y + 9, 0][-1] == 'location_business_office_generic_01_48'
    assert grid[x, y + 2, 0][-2:] == ('appliances_refrigeration_01_21', 'fixtures_bathroom_01_29')
    assert grid[x, y + 4, 0] == ('floors_interior_tilesandwood_01_42', 'f_rvinterior1_60', 'fixtures_counters_01_35', 'fixtures_counters_01_31')
    assert grid[x + 1, y + 9, 0] == ('floors_interior_tilesandwood_01_42',)
    assert grid[x + 2, y + 11, 0][-1] == 'furniture_storage_02_21'
    assert grid[x + 2, y + 12, 0][-1] == 'furniture_storage_02_20'
    assert not any(t in ('crafted_01_70', 'crafted_01_71') for dx in range(3) for dy in range(13) for t in grid[x + dx, y + dy, 0])
    assert all('seating' not in t for dx in range(3) for dy in range(13) for t in grid[x + dx, y + dy, 0])
    for dx, dy in [(0, 8)]:
        assert grid[x + dx, y + dy, 0][-3:] == tuple(f'carpentry_01_{n}' for n in (16, 17, 18))
    for dy in (4, 5, 6):
        assert 'fixtures_counters_01_31' in grid[x, y + dy, 0], 'missing overhead storage'
    assert 'fixtures_counters_01_35' in grid[x, y + 6, 0]
    assert grid[x, y + 7, 0][-1] == 'appliances_refrigeration_01_13'
    assert 'fixtures_counters_01_31' not in grid[x, y + 7, 0], 'cupboard intersects tall fridge'
    assert all('appliances_cooking_01_29' not in grid[x + dx, y + dy, 0] for dx in range(3) for dy in range(13))
    assert 'fixtures_counters_01_35' not in grid[x, y + 7, 0], 'removed counter remains'
    assert grid[x, y + 3, 0][-1] == 'appliances_refrigeration_01_20'
    assert 'f_rvinterior1_40' in grid[x + 3, y + 12, 0]
    assert 'f_rvinterior1_41' in grid[x + 2, y + 13, 0]
    assert grid[x + 2, y + 14, 0] == ('f_rvinterior1_0',), 'service generator is inside furniture'
assert (MAP / 'chunkdata_100_54.bin').read_bytes() == b'\x00\x01' + bytes(1024)
print('Ford map: 25 independent roofed homes, matching bed/wardrobe halves, water dispenser, clear passages and no seating')
# The eight native neighbor cells contain only black ground, no rooms/buildings
# or spawn density. This covers the screenshot's grass beyond the north edge
# and all other room-grid edges without changing any interior coordinates.
for cx in range(99, 102):
    for cy in range(53, 56):
        if (cx, cy) == (100, 54):
            continue
        stem = f'{cx}_{cy}'
        h = BytesIO((MAP / f'{stem}.lotheader').read_bytes())
        assert h.read(12) == b'LOTH' + struct.pack('<ii', 1, 1)
        assert h.readline() == b'f_rvinterior1_0\n'
        assert h.read() == struct.pack('<iiiiii', 8, 8, 0, 1, 0, 0) + bytes(1024)
        p = (MAP / f'world_{stem}.lotpack').read_bytes()
        assert p[:12] == b'LOTP' + struct.pack('<ii', 1, 8)
        offsets = struct.unpack_from('<1024Q', p, 12)
        # 64 black floor records then 64 empty upper-level squares per chunk.
        expected_chunk = struct.pack('<iii', 2, -1, 0) * 64 + struct.pack('<ii', -1, 64)
        for ci, offset in enumerate(offsets):
            end = offsets[ci + 1] if ci < 1023 else len(p)
            assert p[offset:end] == expected_chunk, 'terrain leaked into black halo'
        assert (MAP / f'chunkdata_{stem}.bin').read_bytes() == b'\x00\x01' + bytes(1024)
print('Ford background: eight empty native black cells cover every boundary')
