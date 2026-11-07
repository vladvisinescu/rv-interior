"""Native-format geometry checks for mounted ladders and readable roof housings."""
from pathlib import Path
import copy,json,sys
ROOT=Path(__file__).resolve().parents[1]
CORTADO_MOD = ROOT / 'packages/Cortado'
sys.path.insert(0,str(ROOT/'tools/cortado'))
import review_contract as rc
from png_rgba import rgba8_png


def source_faces(faces):
    # Reverse rear depth so the existing first-hit helper traces inward.
    return [[{'p':[-c['p'][2]/10,-c['p'][0]/10,c['p'][1]/10+.365]} for c in f] for f in faces]


def mounts(groups):
    a=rc.assembly()
    body=a['ray_surfaces'](source_faces(groups['Cortado welded body shell']),-2.8,-2.4)
    def bounds(name):
        p=[c['p'] for f in source_faces(groups[name]) for c in f]
        return [[min(c[i] for c in p) for i in range(3)],[max(c[i] for c in p) for i in range(3)]]
    def overlaps(left,right):
        lo,hi=bounds(left);l2,h2=bounds(right)
        assert all(min(hi[i],h2[i])-max(lo[i],l2[i])>0 for i in range(3)), 'Disconnected ladder joint'
    checked=0
    for rail,x in [('outer',-1.13),('inner',-.885)]:
        for level,z in [('lower',.50),('upper',1.94)]:
            stem='Detail fix | Ladder '+rail+' '+level
            shoe,arm,collar=[stem+' '+part for part in ('fitted body shoe','standoff','rail collar')]
            turned=source_faces(groups[shoe])
            surfaces=a['ray_surfaces'](turned,-2.8,-2.4)
            front=a['ray_surfaces']([[{'p':[-c['p'][0],*c['p'][1:]]} for c in f] for f in turned],2.4,2.8)
            for dx in (-.011,.011):
                for dz in (-.016,.016):
                    wall=a['first_hit'](body,x+dx,z+dz,x_min=-2.8,x_max=-2.4)
                    back=a['first_hit'](surfaces,x+dx,z+dz,x_min=-2.8,x_max=-2.4)
                    foot=a['first_hit'](front,x+dx,z+dz,x_min=2.4,x_max=2.8)
                    assert wall is not None and foot is not None and back is not None and foot<=-wall+.001 and -back>=-wall, ('Floating body mount',stem,dx,dz,wall,foot,back)
                    checked+=1
            overlaps(shoe,arm);overlaps(arm,collar)
            overlaps(collar,'Rear ladder rail'+('' if rail=='outer' else '.001'))
    # The outer rail must be inside the body width, with lamps/entry retained.
    lo,hi=bounds('Rear ladder rail')
    assert max(abs(lo[1]),abs(hi[1])) < 1.169
    assert 'Rear entry door' in groups
    return checked


def sample(rows,tile):
    i=(tile%8*128+64)*4
    return rows[tile//8*64+32][i:i+3]


def luminance(rgb):return sum(c*w for c,w in zip(rgb,(.2126,.7152,.0722)))

for edition in ('Nightcap','Sunbrew','CriticalBrew'):
    name='Cortado_'+edition;expected=rc.reference()['editions'][edition]
    faces,_=rc.assembly()['geometry'](CORTADO_MOD/'common/media/models_X/vehicles'/(name+'.fbx'))
    owners=expected['models'][name]['owners']
    groups={}
    for model,r in expected['models'].items():
        part,_=rc.assembly()['geometry'](CORTADO_MOD/'common/media/models_X/vehicles'/(model+'.fbx'))
        for o in r['owners']:groups.setdefault(o['owner'],[]).extend(part[o['start']:o['start']+o['count']])
    assert mounts(groups)==16
    broken=copy.deepcopy(groups)
    key='Detail fix | Ladder outer upper fitted body shoe'
    for f in broken[key]:
        for c in f:c['p'][2]+=.15
    try:mounts(broken)
    except AssertionError:pass
    else:raise AssertionError('Accepted a 15 mm floating mount')
    path=CORTADO_MOD/'common/media/textures/Vehicles'/(name+'.png')
    _,_,rows=rgba8_png(path.read_bytes())
    tiles={m['alias']:m['tile'] for m in expected['materials']}
    roof=sample(rows,tiles['Nightcap | Lavender roof'])
    housing=sample(rows,tiles['Nightcap preview | charcoal roof vent'])
    ratio=luminance(housing)/max(luminance(roof),1)
    assert .80<ratio<.97, (edition,roof,housing,ratio)
    tile=tiles['Nightcap preview | charcoal roof vent']
    shroud=groups['Loadout study | Vintage A/C shroud']
    assert all((int(c['uv'][0][0]*8),int(c['uv'][0][1]*16))==(tile%8,tile//8) for f in shroud for c in f)
    old=rc.reference(rc.PREVIOUS_REVISION)['editions'][edition]
    # New armour roles may fill unused slots; all surviving original roles
    # retain the complete original material contract.
    original={m['alias']:m for m in rc.reference(appearance=False)['editions'][edition]['materials']}
    for material in expected['materials']:
        if material['alias'] in original:
            assert material==original[material['alias']], 'Original material changed'
    old_slots={m['alias']:m['tile'] for m in old['materials']}
    for alias in ('Nightcap | Aged ivory stripe','Nightcap | Bright worn metal','Nightcap | Rubber','Nightcap | Satin dark steel'):
        assert tiles[alias]==old_slots[alias], 'Shared wheel atlas slot moved'
print('Cortado details: 48 wall-contact rays, connected mounts, floating-mount negatives, three roof palettes and stable atlas/mask/light roles pass')
