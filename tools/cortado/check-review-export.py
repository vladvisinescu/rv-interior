"""Independently inspect staged approved-review FBXs, partitions and textures.

Usage: python3 tools/cortado/check-review-export.py STAGE_ROOT [--negative-controls]
Reads exported binary files, never imports Blender or installs a payload.
"""
from collections import Counter, defaultdict
from pathlib import Path
import argparse
import copy
import hashlib
import json
import math
import runpy
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'))
from png_rgba import rgba8_png
geometry=runpy.run_path(str(ROOT/'tools/cortado/doors/check-assembly.py'))['geometry']
SOURCE_SHA='5eb88ee3d0e5480172595b5123e5fbe68fe4741e98a01d7c9e4f3a275c4cb460'
CONCEALED_SHA='9bffede191f7347453862ba6315e1a19e6f33751e57e3fe3ac339e40483a0d37'
CLEAN_SHA='a187a54fda2d942b3b2c69751663b25476c5d86ce19ffb7e8433f2f3b428c812'
DETAIL_V1_SHA='327531f3b7ab1187ee8f19820eb0b8a45deddf1c86ace559f8ade5e11c0d2973'
DETAIL_SHA='446f40c922af69c175e533aa027c6eaceb644ca64616a4419f62545a73f59d74'
EDITIONS=('Nightcap','Sunbrew','CriticalBrew')
from six_variants import EDITIONS as SIX_EDITIONS, REVISION as SIX_REVISION, MASTER_SHA, semantic
PINS=json.loads((ROOT/'tools/cortado/six-source-manifest.json').read_text())['editions']


def partition_check(p,edition):
    prefix='Cortado_'+edition;components=p['components'];parts=p['parts'];n=len(components)
    assert set(components)=={'Fixed','Driver','Passenger','Rear'}, 'Missing assembly component'
    for name,ids in parts.items():
        assert len(ids)==len(set(ids)) and all(0<=i<n for i in ids), 'Repeated/invalid source polygon'
    expected={prefix:[i for i,c in enumerate(components) if c!='Driver'],
              prefix+'_FixedShell':[i for i,c in enumerate(components) if c=='Fixed']}
    expected.update({prefix+'_'+side+'Door':[i for i,c in enumerate(components) if c==side]
                     for side in ('Driver','Passenger','Rear')})
    assert parts==expected, 'Missing, duplicate or misplaced door surface'
    assert Counter(parts[prefix]+parts[prefix+'_DriverDoor'])==Counter(range(n)), 'Closed body coverage'


def corresponding(actual,expected):
    assert len(actual)==len(expected), 'Changed polygon count'
    worst=0
    for a,b in zip(actual,expected):
        assert len(a)==len(b), 'Changed corner count'
        shift=min(range(len(a)),key=lambda j:sum((a[j]['p'][i]-b[0]['p'][i])**2 for i in range(3)))
        a=a[shift:]+a[:shift]
        for x,y in zip(a,b):
            assert len(x['uv'])==len(y['uv'])==2, 'Missing atlas/contact UV'
            for field,tolerance in (('p',.00002),('n',.0002)):
                error=max(abs(u-v) for u,v in zip(x[field],y[field]));worst=max(worst,error)
                assert error<tolerance, 'Changed '+field+' on derived assembly'
            assert max(abs(u-v) for u,v in zip(sum(x['uv'],[]),sum(y['uv'],[])))<.000001, 'Changed UV on derived assembly'
    return worst


def fingerprint(poly):
    values=[tuple(round(v,4) for v in c['p']) for c in poly]
    return min(tuple(values[i:]+values[:i]) for i in range(len(values)))


def inspect(stage,edition,appearance_pin=None):
    out=stage/edition;prefix='Cortado_'+edition
    m=json.loads((out/'manifest.json').read_text());p=json.loads((out/'partitions.json').read_text())
    six=m['revision']==SIX_REVISION
    if appearance_pin:
        assert edition==appearance_pin['edition'] and m['appearance_revision']==appearance_pin['appearance_revision']
        assert m['source_sha256']==appearance_pin['source_sha256'] and m['source_visibility_filtered']
    else:
        assert m['source_sha256'] == PINS[edition]['source_sha256'] if six else m['source_sha256'] in (SOURCE_SHA,CONCEALED_SHA,CLEAN_SHA,DETAIL_V1_SHA,DETAIL_SHA)
    assert m['edition']==edition and not m['installed']
    assert not m['game_runtime_verified'] and len(m['assets'])==5
    for f in m['files']:
        assert hashlib.sha256((out/f['path']).read_bytes()).hexdigest()==f['sha256'], 'Export file hash mismatch'
    partition_check(p,edition)
    full,_=geometry(out/'reference'/(prefix+'_CompleteBody.fbx'))
    owners=json.loads((out/'reference/face-owners.json').read_text())
    assert len(full)==len(owners)==len(p['components'])
    groups=defaultdict(Counter)
    for owner,poly in zip(owners,full):groups[owner][fingerprint(poly)]+=1
    assert all(n not in groups for n in runpy.run_path(str(ROOT/'tools/cortado/doors/cab_contents.py'))['CAB_CONTENT_OWNERS'])
    hinge_owner=('Cab revision | central floor pan' if six or m['source_sha256'] in (CONCEALED_SHA,CLEAN_SHA,DETAIL_V1_SHA,DETAIL_SHA)
                 else 'Audit fix | Driver hinge 1 formed mounting plinth')
    required=['Crowned roof and rounded shoulders',hinge_owner,'Audit fix | Passenger mirror mounting boss']
    if not edition.endswith('Stock'):required+=['Audit fix | Rear spare central carrier post','Audit fix | Rack longitudinal bearer 1','Audit fix | Output loom sealed gland neck']
    for owner in required:
        assert owner in groups, 'Corrected assembly missing: '+owner
    assert any(n.startswith('Audit fix | ') for n in groups), 'Audit corrections missing'
    crown=[c['p'][1]/10+.365 for owner,poly in zip(owners,full)
           if owner=='Crowned roof and rounded shoulders' for c in poly]
    assert abs(max(crown)-2.220)<.00001 and len({round(v,4) for v in crown})>=4, 'Approved roof crown lost'
    records=[]
    for asset in m['assets']:
        name=asset['name'];faces,_=geometry(out/'models'/(name+'.fbx'))
        error=corresponding(faces,[full[i] for i in p['parts'][name]])
        unique=set();receivers=0
        for face in faces:
            for c in face:
                assert abs(sum(v*v for v in c['n'])-1)<.002, 'Non-unit exported normal'
                u,v=c['uv'][1]
                assert (u==v==-1) or (0<=u<=1 and 0<=v<=.5), 'Invalid contact chart'
                receivers+=u>=0
                unique.add(tuple(round(v,6) for v in c['p']+c['n']+sum(c['uv'],[])))
        assert len(unique)<65000 and receivers>0, 'Native vertex/contact limit'
        triangles=sum(len(face)-2 for face in faces)
        assert triangles<100000, 'Staging triangle budget'
        records.append(dict(model=name,split_corner_values=len(unique),triangles=triangles,max_corner_error=error))
    colors={}
    for kind in ('','_Mask','_Lights','_Surface'):
        w,h,rows=rgba8_png((out/'textures'/(prefix+kind+'.png')).read_bytes(),max_size=2048)
        assert rows==list(reversed(rows)), 'Texture lost mirrored V compatibility'
        if kind=='':colors=(w,h,rows)
    w,h,rows=colors
    if not edition.endswith('Stock'):
        tile=next(t['tile'] for t in m['materials'] if 'PZ generator native texture' in t['alias'])
        x,y=tile%8*128,tile//8*64
        assert len({rows[yy][xx*4:xx*4+3] for yy in range(y+3,y+61) for xx in range(x+3,x+125)})>64, 'Generator artwork flattened'
    for side in ('Driver','Passenger'):
        filename='Cortado_Wheel'+side+'.fbx'
        assert (out/'models'/filename).read_bytes()==((ROOT/'packages/Cortado')/'common/media/models_X/vehicles'/filename).read_bytes(), 'Shared road wheel changed'
    paint_tile=next(t['tile'] for t in m['materials'] if t['alias']=='Nightcap | Faded plum paint')
    paint=rows[paint_tile//8*64+32][(paint_tile%8*128+64)*4:][:3].hex()
    return dict(edition=edition,models=records,paint_sample=paint),groups,p,full


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',type=Path);parser.add_argument('--negative-controls',action='store_true')
    parser.add_argument('--predecessor',type=Path,help='Verify all unaffected owner geometry against the frozen prior export')
    args=parser.parse_args();reports=[];baseline={};negative=[];colored={}
    six=json.loads((args.stage/'Nightcap/manifest.json').read_text())['revision']==SIX_REVISION
    editions=SIX_EDITIONS if six else EDITIONS
    for edition in editions:
        report,groups,p,full=inspect(args.stage,edition);reports.append(report)
        if six:
            assert not any('fairlead roller' in n for n in groups)
            if edition.endswith('Stock'):
                base=colored[edition.removesuffix('Stock')]
                removed={semantic(n) for n in PINS[edition]['removed_stock_owners']}
                assert set(groups)==set(base)-removed, 'Stock removed unrelated bodywork or retained accessories'
                assert all(groups[n]==base[n] for n in groups), 'Stock body geometry changed'
                report['preserved_equipped_owners']=len(groups)
            else:
                colored[edition]=groups
                if args.predecessor:
                    _,old,_,_=inspect(args.predecessor,edition)
                    removed=set(old)-set(groups);added=set(groups)-set(old)
                    assert all('fairlead roller' in n or edition=='Nightcap' and 'Tapered side paint ribbon' in n for n in removed)
                    assert all(edition=='Nightcap' and n.startswith('Pewter paint | ') for n in added)
                    assert len(removed)==(12 if edition=='Nightcap' else 4)
                    assert len(added)==(14 if edition=='Nightcap' else 0)
                    assert all(old[n]==groups[n] for n in set(old)&set(groups)), 'Unrelated previous geometry changed'
                    report['unaffected_predecessor_owners']=len(set(old)&set(groups))
        elif args.predecessor:
            _,old,_,_=inspect(args.predecessor,edition)
            removed=set(old)-set(groups);added=set(groups)-set(old)
            detail=json.loads((args.stage/edition/'manifest.json').read_text())['source_sha256'] in (DETAIL_V1_SHA,DETAIL_SHA)
            if detail:
                assert removed=={'Ladder offset mounting bracket','Ladder offset mounting bracket.001'}, 'Unrelated owner removed'
                assert len(added)==12 and all(n.startswith('Detail fix | Ladder ') for n in added), 'Unrelated owner added'
            else:
                assert all(n.startswith(('Door concept | Driver hinge ','Door concept | Passenger hinge ',
                    'Audit fix | Driver hinge ','Audit fix | Passenger hinge ')) for n in removed), 'Unrelated owner removed'
                assert all(n.startswith('Cab revision | ') for n in added), 'Unrelated owner added'
            changed={'Driver separate cab door','Passenger separate cab door',
                     'Door concept | Driver front return','Door concept | Passenger front return'}
            if json.loads((args.stage/edition/'manifest.json').read_text())['source_sha256']==CLEAN_SHA:
                changed=set()
            if detail:
                changed={n for n in old if n.startswith(('Rear ladder rail','Ladder rung'))}
                assert len(changed)==11
            assert all(old[n]==groups[n] for n in set(old)&set(groups)-changed), 'Unrelated original geometry changed'
            report['unaffected_predecessor_owners']=len(set(old)&set(groups)-changed)
        trim='Stock' if edition.endswith('Stock') else 'Equipped'
        if trim not in baseline:baseline[trim]=groups
        else:
            shared=set(baseline[trim])&set(groups)
            assert len(shared)>(200 if trim=='Stock' else 1000), 'Edition lost shared bodywork'
            assert all(baseline[trim][name]==groups[name] for name in shared), 'Common geometry differs between colors'
        if args.negative_controls and edition=='Nightcap':
            bad=copy.deepcopy(p);bad['parts']['Cortado_Nightcap'].append(bad['parts']['Cortado_Nightcap'][0])
            try:partition_check(bad,edition)
            except AssertionError:negative.append('duplicate fixed-body polygon rejected')
            else:raise AssertionError('Negative partition control accepted')
            for field in ('p','uv'):
                expected=[full[0]];bad=copy.deepcopy(expected)
                if field=='p':bad[0][0]['p'][0]+=.1
                else:bad[0][0]['uv'].pop()
                try:corresponding(bad,expected)
                except AssertionError:negative.append('altered '+field+' rejected')
                else:raise AssertionError('Negative geometry control accepted')
    assert len({r['paint_sample'] for r in reports})==3, 'Edition palettes collapsed'
    result=dict(passed=True,source_sha256=MASTER_SHA if six else json.loads((args.stage/'Nightcap/manifest.json').read_text())['source_sha256'],editions=reports,negative_controls=negative,
                installed=False,game_runtime_verified=False)
    (args.stage/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
