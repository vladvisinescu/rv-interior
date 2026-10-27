"""Independently check the first grey armour delivery against its predecessor.

Usage: python3 tools/cortado/check-pewter-armour.py STAGE_ROOT
The predecessor export remains frozen; no installed files are changed.
"""
from pathlib import Path
import copy
import importlib.util
import json
import sys

import review_contract as rc

ROOT=rc.ROOT
sys.path.insert(0,str(ROOT/'tests'))
from png_rgba import rgba8_png
PIN=ROOT/'tools/cortado/pewter-armour-delivery-source.json'
PREDECESSOR=ROOT/'.local/cortado-six-20261026/export'
EVIDENCE=ROOT/'docs/evidence/cortado-pewter-armour-20261027'

spec=importlib.util.spec_from_file_location('export_check',Path(__file__).with_name('check-review-export.py'))
checks=importlib.util.module_from_spec(spec);spec.loader.exec_module(checks)


def retained(before,after,uv0=True):
    """Compare geometry/UV0 with exporter tolerance; UV1 is deliberately rebaked."""
    assert len(before)==len(after), 'Retained polygon count changed'
    worst=0
    for old,new in zip(before,after):
        assert len(old)==len(new), 'Retained polygon corners changed'
        shift=min(range(len(new)),key=lambda i:sum((new[i]['p'][j]-old[0]['p'][j])**2 for j in range(3)))
        new=new[shift:]+new[:shift]
        for a,b in zip(old,new):
            for key,tolerance in (('p',.00002),('n',.0002)):
                error=max(abs(x-y) for x,y in zip(a[key],b[key]));worst=max(worst,error)
                assert error<tolerance, 'Unrelated '+key+' changed'
            if uv0:assert max(abs(x-y) for x,y in zip(a['uv'][0],b['uv'][0]))<.000001, 'Retained UV0 changed'
    return worst


def owner_faces(out,edition='Nightcap'):
    faces,_=rc.assembly()['geometry'](out/'reference'/('Cortado_'+edition+'_CompleteBody.fbx'))
    names=json.loads((out/'reference/face-owners.json').read_text());groups={}
    for n,f in zip(names,faces):groups.setdefault(n,[]).append(f)
    return groups


def lamp_check(groups,manifest,mask,lights):
    bank_by_index={i:bank for bank,indices in manifest['roof_lamp_banks'].items() for i in indices}
    assert bank_by_index=={0:'headRight',1:'headRight',2:'headLeft',3:'headLeft',4:'headLeft'}
    mats={t['tile']:t for t in manifest['materials']}
    lenses={n:f for n,f in groups.items() if n.startswith('Roof lamps v4 | Lamp lens ')}
    assert len(lenses)==5
    zones={'headRight':(64,0,0),'headLeft':(191,0,0)}
    for n,faces in lenses.items():
        index=int(n.rsplit(' ',1)[1]);bank=bank_by_index[index]
        tiles={int(c['uv'][0][1]*16)*8+int(c['uv'][0][0]*8) for f in faces for c in f}
        assert len(tiles)==1
        tile=tiles.pop();mat=mats[tile]
        assert mat['lamp']==bank and mat['alias'].endswith('['+bank+']')
        x,y=tile%8*128+64,tile//8*64+32
        assert tuple(mask[y][x*4:x*4+3])==zones[bank], 'Roof lens uses wrong native lamp bank'
        assert lights[y][x*4]>240 and lights[y][x*4+3]==255, 'Roof emission missing'
    return 5


def main():
    stage=Path(sys.argv[1]).resolve();edition=sys.argv[2] if len(sys.argv)>2 else 'Nightcap'
    out=stage/edition;prefix='Cortado_'+edition
    pin=json.loads(PIN.read_text()) if edition=='Nightcap' else json.loads((ROOT/'tools/cortado/armour-family-sources.json').read_text())['editions'][edition]
    assert rc.sha(ROOT/pin['source_path'])==pin['source_sha256']
    report,_,_,_=checks.inspect(stage,edition,pin)
    m=json.loads((out/'manifest.json').read_text())
    groups=owner_faces(out,edition);old=owner_faces(PREDECESSOR/edition,edition)
    hidden=EVIDENCE/'source-hidden-owners.json'
    original_pin=json.loads(PIN.read_text())
    assert rc.sha(hidden)==original_pin['hidden_owners_sha256']
    if edition!='Nightcap':assert json.loads(hidden.read_text())==pin['hidden_owners']
    assert set(old)-set(groups)==set(json.loads(hidden.read_text()))&set(old), 'Unexpected omitted owner'
    authored=json.loads((ROOT/'docs/evidence/cortado-roof-lights-v4-20261027/assembly-manifest.json').read_text())['owners']
    ladder={'Ladder top fix | '+str(i)+' '+part for i in range(2) for part in ('roof return','fitted roof foot')}
    native_omitted={'Roof lamps v4 | Reflector bowl '+str(i) for i in range(5)} if edition=='CriticalBrew' else set()
    assert set(groups)-set(old)==(set(authored)|ladder)-native_omitted, 'Missing or unexpected new fitting'
    error=max(retained(old[n],groups[n]) for n in set(old)&set(groups))
    if edition!='Nightcap':
        grey=owner_faces(ROOT/'.local/pewter-armour-delivery-20261027/stage/Nightcap')
        assert pin['approved_armour_sha256']==original_pin['source_sha256']
        for n in set(groups)-set(old):retained(grey[n],groups[n],uv0=False)
    partitions=json.loads((out/'partitions.json').read_text())
    names=json.loads((out/'reference/face-owners.json').read_text())
    for n,record in authored.items():
        if n in native_omitted:continue
        expected='Driver' if record['parent']=='Door concept | Driver pivot' else 'Passenger' if record['parent']=='Door concept | Passenger pivot' else 'Rear' if record['parent']=='Door concept | Rear pivot' else 'Fixed'
        assert {c for c,name in zip(partitions['components'],names) if name==n}=={expected}, 'Armour owner moved to wrong leaf'
    images={}
    for suffix in ('','_Mask','_Lights'):
        _,_,images[suffix]=rgba8_png((out/'textures'/(prefix+suffix+'.png')).read_bytes())
    lamps=lamp_check(groups,m,images['_Mask'],images['_Lights'])
    # Check every texel of the tiles actually sampled by both unchanged wheels.
    used=set()
    for side in ('Driver','Passenger'):
        nodes=rc.assembly()['geometry'](out/'models'/('Cortado_Wheel'+side+'.fbx'),_raw_names={'Geometry'})
        layer=next(c for n,p,c in nodes[0][2] if n=='LayerElementUV' and p[0]==0)
        uv=next(p[0] for n,p,c in layer if n=='UV')
        used.update(int(min(v,1-.000001)*16)*8+int(min(u,1-.000001)*8) for u,v in zip(uv[::2],uv[1::2]))
    assert not used&{7,18}, 'Reused atlas hole is sampled by a road wheel'
    for suffix,rows in images.items():
        _,_,prior=rgba8_png((PREDECESSOR/edition/'textures'/(prefix+suffix+'.png')).read_bytes())
        for tile in used:
            x,y=tile%8*128,tile//8*64
            for yy in (*range(y,y+64),*range(1024-y-64,1024-y)):
                assert rows[yy][x*4:(x+128)*4]==prior[yy][x*4:(x+128)*4], 'Shared-wheel sampled texels changed'
    # Genuine corruption controls exercise retained bodywork and lamp binding.
    damaged=copy.deepcopy(next(iter(old.values())));damaged[0][0]['p'][0]+=.1
    try:retained(next(iter(old.values())),damaged)
    except AssertionError:pass
    else:raise AssertionError('Moved unrelated bodywork accepted')
    damaged=copy.deepcopy(m);damaged['roof_lamp_banks']['headLeft']=[0,1,2,3,4]
    try:lamp_check(groups,damaged,images['_Mask'],images['_Lights'])
    except AssertionError:pass
    else:raise AssertionError('Wrong lamp bank accepted')
    result=dict(passed=True,edition=edition,source_sha256=pin['source_sha256'],appearance_revision=pin['appearance_revision'],
        export=report,retained_owners=len(set(old)&set(groups)),replaced_owners=len(set(old)-set(groups)),
        new_owners=len(set(groups)-set(old)),maximum_retained_corner_error=error,
        roof_lamps=lamps,shared_wheel_tiles=sorted(used),negative_controls=['moved retained bodywork rejected','wrong roof lamp bank rejected'],
        native_game_acceptance=False)
    result['opaque_lens_internals_omitted']=sorted(native_omitted)
    (stage/(edition+'-armour-verification.json' if edition!='Nightcap' else 'pewter-verification.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
