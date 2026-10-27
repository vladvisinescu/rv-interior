"""Independent B42 LOTH/LOTP reader and new-room safety/footprint assertions."""
from io import BytesIO
from pathlib import Path
import struct

def read_header(data):
    stream=BytesIO(data);integer=lambda:struct.unpack('<i',stream.read(4))[0]
    assert stream.read(4)==b'LOTH' and integer()==1
    palette=[stream.readline().decode().rstrip('\n') for _ in range(integer())]
    assert [integer() for _ in range(4)]==[8,8,0,1]
    rooms=[]
    for _ in range(integer()):
        name=stream.readline().decode().rstrip('\n');assert integer()==0 and integer()==1
        rooms.append((name,tuple(integer() for _ in range(4))));assert integer()==0
    assert integer()==len(rooms)
    for index in range(len(rooms)):assert integer()==1 and integer()==index,'Rooms share a native building'
    assert stream.read()==bytes(1024)
    return palette,rooms

def read_pack(data,palette):
    assert data[:12]==b'LOTP\x01\0\0\0\x08\0\0\0';offsets=struct.unpack_from('<1024Q',data,12);grid={}
    for ci,p in enumerate(offsets):
        end=offsets[ci+1] if ci<1023 else len(data);i=0
        while p<end:
            count=struct.unpack_from('<i',data,p)[0];p+=4
            if count==-1:i+=struct.unpack_from('<i',data,p)[0];p+=4;continue
            assert count>=1 and i<128 and struct.unpack_from('<i',data,p)[0]==-1;p+=4
            indices=struct.unpack_from('<'+'i'*(count-1),data,p);p+=4*(count-1)
            grid[ci//32*8+i//8%8,ci%32*8+i%8,i//64]=tuple(palette[n] for n in indices);i+=1
        assert p==end and i==128,'Truncated or wrong native chunk levels'
    return grid

def verify(rooms,grid,family):
    length=5 if family=='compact' else 8;assert len(rooms)==25 and len(set(rooms))==25
    assert {name for name,box in rooms}=={'rvnomad'+family}
    for name,(x,y,w,h) in rooms:
        assert (w,h)==(3,length)
        for dx in range(3):
            for dy in range(h):
                assert grid[x+dx,y+dy,0][0]=='floors_interior_tilesandwood_01_42'
                assert grid[x+dx,y+dy,1]==('floors_exterior_street_01_14',),'Roof missing above usable room'
        for dy in range(h):
            tile=grid[x+1,y+dy,0];allowed={'floors_interior_tilesandwood_01_42','floors_rugs_02_6'}
            if dy==0:allowed|={'f_rvinterior1_61','lighting_indoor_01_0'}
            assert set(tile)<=allowed,'Blocked arrival or central circulation'
        assert 'lighting_indoor_01_0' in grid[x+1,y,0]
        assert grid[x,y,0][-2:]==('carpentry_01_16','lighting_indoor_01_10'),'Red lamp has no native crate surface'
        assert grid[x,y+1,0][-1]=='location_military_generic_01_23'
        sleeping=[(x,y+3,'carpentry_02_79'),(x,y+4,'carpentry_02_78')] if family=='compact' else [(x+2,y+6,'furniture_bedding_01_77'),(x+2,y+7,'furniture_bedding_01_76')]
        for sx,sy,sprite in sleeping:
            assert sprite in grid[sx,sy,0],'Incomplete native sleeping footprint'
            assert 'floors_rugs_02_6' in grid[x+1,sy,0],'Shag missing beside sleeping space'
        assert sum('lighting_indoor_01_10' in grid[x+dx,y+dy,0] for dx in range(3) for dy in range(h))==1
        assert all('seating' not in s and 'television' not in s for dx in range(3) for dy in range(h) for s in grid[x+dx,y+dy,0])
        for dy in range(h):assert 'f_rvinterior1_40' in grid[x+3,y+dy,0]
        for dx in range(3):assert 'f_rvinterior1_41' in grid[x+dx,y+h,0]
        assert grid[x+4,y+h+2,0]==('f_rvinterior1_0',),'Generator intersects a room or furniture'
    return dict(family=family,independent_rooms=25,size=[3,length],full_roofs=True,clear_aisles=True,complete_beds=True,red_lamps=25,shag_tiles=50)
