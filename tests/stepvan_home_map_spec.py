"""Decode the shipping Step-Van assets independently of their authoring JSON."""
from io import BytesIO
from pathlib import Path
import struct

MAP = Path(__file__).resolve().parent.parent / 'common/media/maps/vehicle_interior'
f = BytesIO((MAP / '103_54.lotheader').read_bytes())
rd = lambda: struct.unpack('<i', f.read(4))[0]
assert f.read(4) == b'LOTH' and rd() == 1
palette = [f.readline().decode().rstrip('\n') for _ in range(rd())]
assert [rd() for _ in range(4)] == [8, 8, 0, 1]
rooms = []
for _ in range(rd()):
    assert f.readline() == b'rvstepvanhome\n'
    assert rd() == 0 and rd() == 1
    rooms.append(tuple(rd() for _ in range(4)))
    assert rd() == 0
assert len(rooms) == 25 and len(set(rooms)) == 25
assert rd() == 25
for i in range(25):
    assert rd() == 1 and rd() == i, 'vehicles share a native building'
assert f.read() == bytes(1024)
pack = (MAP / 'world_103_54.lotpack').read_bytes()
assert pack[:12] == b'LOTP\x01\x00\x00\x00\x08\x00\x00\x00'
offsets = struct.unpack_from('<1024Q', pack, 12)
grid = {}
for ci, p in enumerate(offsets):
    end = offsets[ci+1] if ci < 1023 else len(pack)
    i = 0
    while p < end:
        count = struct.unpack_from('<i', pack, p)[0]; p += 4
        if count == -1:
            i += struct.unpack_from('<i', pack, p)[0]; p += 4
            continue
        assert struct.unpack_from('<i', pack, p)[0] == -1; p += 4
        ids = struct.unpack_from('<'+'i'*(count-1), pack, p); p += 4*(count-1)
        grid[ci//32*8+i//8%8,ci%32*8+i%8,i//64] = tuple(palette[t] for t in ids)
        i += 1
    assert p == end and i == 128
for x,y,w,h in rooms:
    assert (w,h)==(3,8)
    for dx in range(3):
        for dy in range(8):
            assert grid[x+dx,y+dy,0][0]=='floors_interior_tilesandwood_01_42'
            assert grid[x+dx,y+dy,1]==('floors_exterior_street_01_14',)
    assert grid[x+2,y,0]==('floors_interior_tilesandwood_01_42','f_rvinterior1_61','lighting_indoor_01_0')
    for dy in range(8):
        expected=('floors_interior_tilesandwood_01_42',)
        if dy==0:expected+=('f_rvinterior1_61',)
        assert grid[x+1,y+dy,0]==expected,'blocked B aisle or entry route'
    assert grid[x,y,0][-2:]==('furniture_tables_high_01_16','appliances_com_01_9')
    assert grid[x,y+1,0][-1]=='location_military_generic_01_23'
    for dy in (1,4):
        assert grid[x+2,y+dy,0]==('floors_interior_tilesandwood_01_42',), 'freed C-side tile blocked'
    assert grid[x,y+2,0][-2:]==('appliances_cooking_01_12','fixtures_counters_01_31')
    assert grid[x,y+3,0][-3:]==('fixtures_counters_01_35','fixtures_sinks_01_8','fixtures_counters_01_31')
    assert grid[x,y+4,0][-1]=='appliances_refrigeration_01_13'
    assert 'fixtures_counters_01_31' not in grid[x,y+4,0],'cupboard intersects tall fridge'
    assert grid[x,y+5,0][-1]=='location_business_office_generic_01_48'
    assert grid[x+2,y+6,0][-2:]==('furniture_bedding_01_77','fixtures_bathroom_01_38')
    assert grid[x+2,y+7,0][-1]=='furniture_bedding_01_76'
    assert grid[x+2,y+2,0][-3:]==('carpentry_01_16','carpentry_01_17','carpentry_01_18')
    assert grid[x+2,y+3,0][-2:]==('fixtures_counters_01_39','fixtures_counters_01_28')
    assert grid[x+2,y+5,0][-1]=='carpentry_01_16'
    assert grid[x,y+6,0][-1]=='furniture_storage_01_37'
    assert grid[x,y+7,0][-1]=='furniture_storage_01_36'
    assert all(t not in ('appliances_refrigeration_01_20','appliances_refrigeration_01_21')
               for dx in range(3) for dy in range(8) for t in grid[x+dx,y+dy,0]), 'popsicle freezer remains'
    assert all('seating' not in t and 'television' not in t
               for dx in range(3) for dy in range(8) for t in grid[x+dx,y+dy,0])
    assert 'f_rvinterior1_40' in grid[x+3,y+7,0]
    assert 'f_rvinterior1_41' in grid[x+2,y+8,0]
    assert grid[x+2,y+9,0]==('f_rvinterior1_0',),'generator is inside furniture or room'
# The exterior mask includes every neighboring cell. No extra room may allocate there.
for cx in range(102,105):
    for cy in range(53,56):
        if (cx,cy)==(103,54):continue
        h=BytesIO((MAP/f'{cx}_{cy}.lotheader').read_bytes())
        assert h.read(8)==b'LOTH\x01\x00\x00\x00'
        assert struct.unpack('<i',h.read(4))[0]==1 and h.readline()==b'f_rvinterior1_0\n'
        assert struct.unpack('<6i',h.read(24))==(8,8,0,1,0,0)
        assert h.read()==bytes(1024)
print('Complete Repair map: 25 separate roofed 3x8 homes, clear full aisle, correct-facing storage/radio, no TV or seating')
