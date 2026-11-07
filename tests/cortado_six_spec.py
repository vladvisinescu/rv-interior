"""Six installed identities, stock omissions and unchanged mechanical contracts."""
from pathlib import Path
import json, sys
ROOT=Path(__file__).resolve().parents[1]
CORTADO_MOD = ROOT / 'packages/Cortado'
sys.path.insert(0,str(ROOT/'tools/cortado'))
import review_contract as rc
from six_variants import EDITIONS,COLORS,DISPLAY,semantic
from png_rgba import rgba8_png

contract=rc.reference()
pins=json.loads((ROOT/'tools/cortado/six-source-manifest.json').read_text())['editions']
labels=json.loads((CORTADO_MOD/'common/media/lua/shared/Translate/EN/IG_UI.json').read_text())
palettes={}
for edition in EDITIONS:
    name='Cortado_'+edition
    path=ROOT/'tools/cortado'/('native-assets.json' if edition=='Nightcap' else 'assets-'+edition.lower()+'.json')
    m=json.loads(path.read_text())
    assert m['vehicle']=='Base.Cortado65'+edition and m['edition']==edition
    rc.check(edition,manifest=m)
    for suffix in ('_FixedShell',):
        assert not (CORTADO_MOD/'common/media/models_X/vehicles'/(name+suffix+'.fbx')).exists(), 'Unbound optional model shipped'
    expected=contract['editions'][edition]
    owners={o['owner']:o for v in expected['models'].values() for o in v['owners']}
    assert not any('fairlead roller' in n for n in owners), 'Requested front frame survived'
    for n in ('Cortado welded body shell','Driver separate cab door','Passenger separate cab door',
              'Rear entry door','Cab revision | central floor pan','Cab revision | rear inner bulkhead'):
        assert n in owners, 'Essential bodywork omitted: '+n
    script=(CORTADO_MOD/'common/media/scripts/vehicles'/('Cortado65'+edition+'.txt')).read_text()
    # The stock model changes visual trim, never physics, seats or wheel contacts.
    if edition.endswith('Stock'):
        # Native bodywork legitimately adds distinct bare/equipped bumper and
        # armour slots. Protect the unchanged inherited mechanical prefix.
        sun=(CORTADO_MOD/'common/media/scripts/vehicles/Cortado65SunbrewStock.txt').read_text()
        assert script.replace(edition,'SunbrewStock')==sun
        # Stock retains its original factory vents/bodywork while grey equipped
        # gains the reviewed coarse guards and folded armour. Compare stock's
        # exact original omission policy to the immutable six-variant master.
        equipped=rc.reference(appearance=False)['editions'][edition.removesuffix('Stock')]
        original={o['owner']:o for v in equipped['models'].values() for o in v['owners']}
        removed={semantic(n) for n in pins[edition]['removed_stock_owners']}
        assert set(owners)==set(original)-removed
        # Full digests also include atlas/contact UVs, which legitimately repack.
        assert not any(n.startswith(('Armor ','Rear spare ','Rear ladder rail','Ladder rung','Loadout study |','Nightcap vent |')) for n in owners)
    for wheel in ('Driver','Passenger'):
        assert 'mesh = vehicles/Cortado_Wheel'+wheel+'|Cortado_Wheel'+wheel in script
    assert script.count('showPassenger = true')==2
    _,_,rows=rgba8_png((CORTADO_MOD/'common/media/textures/Vehicles'/(name+'.png')).read_bytes())
    tile=next(t['tile'] for t in m['materials'] if t['alias']=='Nightcap | Faded plum paint')
    x,y=tile%8*128+64,tile//8*64+32
    palettes[edition]=rows[y][x*4:x*4+3]
    label=next(v for k,v in labels.items() if k.endswith('Cortado65'+edition))
    assert DISPLAY[edition.removesuffix('Stock')] in label
    assert ('(Stock)' if edition.endswith('Stock') else '(Equipped)') in label
    assert not any(edition in p.read_text() for p in (CORTADO_MOD/'common/media/lua').rglob('*VehicleZoneDistribution*.lua'))
for color in COLORS:assert palettes[color]==palettes[color+'Stock']
assert len({palettes[c] for c in COLORS})==3
assert len(set(palettes['Nightcap']))==1, 'Pewter body is not neutral grey'
print('Six Cortados: independent IDs, exact stock omissions, essential shells/doors, shared wheels, six labels and three paired palettes pass')
