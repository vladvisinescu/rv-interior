"""Require actual combined-build native door/guard mechanics evidence."""
from pathlib import Path
import hashlib,json,sys
session_path,helper,console,out=map(Path,sys.argv[1:]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
session=json.loads(session_path.read_text());world=session['world'];text=console.read_text()
assert world in text and 'GameThread exited.' in text and sha(helper)==session['helper_sha256']
assert 'INTEGRATED_ALL_DOORS' in helper.read_text()
rows=[line.split('NWBODY\t',1)[1].split('\t') for line in text.splitlines() if 'NWBODY\t' in line]
assert not any(r[0]=='FAIL' for r in rows),'An interrupted or failed pilot is not acceptance'
assert len([r for r in rows if r[0]=='INTEGRATED_READY'])==1
for i in range(1,9):
    family='Compact' if i<=4 else 'Motorhome';suffix=['Ivory','Forest','IvoryArmored','ForestArmored'][(i-1)%4]
    assert ['INTEGRATED_LOADED',str(i),'Base.NWNomad'+family+suffix,'37'] in rows
def plan(label,expected,carried):
    starts=[n for n,r in enumerate(rows) if r[:2]==['BEGIN',label]]
    assert [rows[n] for n in starts]==[['BEGIN',label,str(n),str(i),a,p] for n,(i,a,p) in enumerate(expected,1)]
    finish=[n for n,r in enumerate(rows) if r[:2]==['PLAN_COMPLETE',label]]
    assert len(finish)==1 and rows[finish[0]][2]==str(len(expected))
    for n,(i,action,part) in enumerate(expected):
        segment=rows[starts[n]:starts[n+1] if n+1<len(starts) else finish[0]]
        assert ['PASS',str(i)+':'+action+':'+part] in segment
        if action in ('remove','install'):
            key=(i,part);event='ITEM_RETURNED' if action=='remove' else 'ITEM_CONSUMED'
            items=[r for r in segment if r[:3]==[event,str(i),part]];assert len(items)==1
            identity=tuple(items[0][3:5]);assert int(identity[0])!=0
            if action=='remove':carried[key]=identity
            else:assert carried.pop(key)==identity,'Guard inspection refit changed item identity'
    return len(expected)
carried={};door_count=plan('INTEGRATED_ALL_DOORS',[(i,a,p) for i in range(1,9) for p in ('DoorFrontLeft','DoorFrontRight','DoorRear') for a in ('open','close')],carried)
guard_count=0
for i in (3,4,7,8):
    guard_count+=plan('INTEGRATED_GUARD_REMOVE_'+str(i),[(i,'remove',p) for p in ('WindowFrontLeft','WindowFrontRight','Windshield')],carried)
    guard_count+=plan('INTEGRATED_GUARD_REFIT_'+str(i),[(i,'install',p) for p in ('Windshield','WindowFrontLeft','WindowFrontRight')],carried)
assert not carried
out.write_text(json.dumps(dict(world=world,native_door_actions=door_count,native_glass_remove_refit_actions=guard_count,
    original_item_identity_preserved=True,source_stages=session['stages'],
    evidence={str(p):sha(p) for p in (session_path,helper,console)},
    scope='Ordinary actions on the combined build; rendered guard/glass appearance is separately observed, not inferred from these events'),indent=2)+'\n')
print('PASS eight variants,48 native door actions,24 guard/glass removal-refit actions with original item identity')
