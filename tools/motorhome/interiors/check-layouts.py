"""Check proposed new rooms against actual native tile metadata; no installation."""
from pathlib import Path
from collections import defaultdict,deque
import json,sys
from native_tiles import catalogue
HERE=Path(__file__).resolve().parent;props,sources=catalogue();reports=[]
for family in ('compact','large'):
    layout=json.loads((HERE/(family+'-layout.json')).read_text());w,h=layout['size'];assert (w,h)==(3,5 if family=='compact' else 8)
    passage={(r['x'],r['y']+dy) for r in layout['clear_floor_runs'] for dy in range(r['length'])}
    assert passage=={(1,y) for y in range(h)} and tuple(layout['entry']) in passage
    squares=defaultdict(list);grids=defaultdict(set);lamps=[];beds=[]
    for item in layout['furniture']:
        x,y=item['x'],item['y'];assert 0<=x<w and 0<=y<h and (x,y) not in passage
        p=props[item['sprite']];squares[x,y].append(p)
        assert p.get('CustomName') not in ('Chair','Television'),'Unrequested seating/TV'
        if 'IsTableTop' in p and p.get('CustomName')=='Lamp':
            lamps.append((item,p));assert p.get('GroupName')=='Red' and p.get('CustomName')=='Lamp'
            assert p.get('lightR')=='181' and p.get('lightG')=='45' and p.get('lightB')=='70' and 'lightswitch' in p
        if 'bed' in p:beds.append(item)
        if 'SpriteGridPos' in p:
            dx,dy=map(int,p['SpriteGridPos'].split(','));key=(p.get('GroupName'),p.get('CustomName'),p.get('Facing'),x-dx,y-dy)
            grids[key].add((dx,dy))
        if 'container' in p:
            assert any((x+dx,y+dy) in passage for dx,dy in ((-1,0),(1,0),(0,-1),(0,1))),'Container not adjacent to clear route'
            if p.get('CustomName') in ('Locker','Wardrobe'):
                assert p['Facing']==('E' if x==0 else 'W'),'Storage faces away from aisle'
    assert len(lamps)==1 and len(beds)==2
    for key,positions in grids.items():
        g,c,f,x,y=key
        required={tuple(map(int,p['SpriteGridPos'].split(','))) for p in props.values()
            if p.get('GroupName')==g and p.get('CustomName')==c and p.get('Facing')==f and 'SpriteGridPos' in p}
        assert positions==required,(family,key,'Incomplete native multi-tile object',positions,required)
    for item,p in lamps:
        supports=[v for v in squares[item['x'],item['y']] if 'IsTable' in v and 'IsTableTop' not in v]
        assert len(supports)==1 and supports[0]['Surface']=='32';assert p['Surface']=='34'
    for item in layout['floor_overlays']:
        assert (item['x'],item['y']) in passage;props2=props[item['sprite']]
        assert props2.get('GroupName')=='Grey Shag' and props2.get('MoveType')=='FloorRug'
        assert not any(k in props2 for k in ('solid','solidtrans','BlocksPlacement'))
    assert {tuple((i['x'],i['y'])) for i in beds}==({(0,3),(0,4)} if family=='compact' else {(2,6),(2,7)})
    reports.append(dict(family=family,size=[w,h],clear_aisle=len(passage),complete_native_multi_tile_groups=len(grids),
        full_sleeping_tiles=len(beds),red_lamp_sprite=lamps[0][0]['sprite'],red_lamp_rgb=[181,45,70],native_tabletop_offset=-2,
        shag_tiles=len(layout['floor_overlays']),storage_faces_aisle=True,scope='static native footprint/flags; placement, light, access and sleeping require actual game checks'))
result=dict(source_definitions=sources,layouts=reports)
if len(sys.argv)>1:Path(sys.argv[1]).write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
