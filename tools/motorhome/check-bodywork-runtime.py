"""Check complete warm/cold Nomad trials; partial logs cannot pass.

Usage: python3 THIS PAYLOAD WARM_CONSOLE COLD_CONSOLE SESSION HELPER OUTPUT_JSON
This checks native action/item/persistence evidence. Render, road, interior,
controller and independent multiplayer acceptance remain separate.
"""
from pathlib import Path
import hashlib,json,sys

payload,warm_path,cold_path,session_path,helper_path,out=map(Path,sys.argv[1:])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
world='RVInteriorRepair_NomadBodywork_20261027_Run48'
session=json.loads(session_path.read_text())
assert session['world']==world and session['candidate_manifest_sha256']==sha(payload/'manifest.json')
assert session['candidate_inventory']['common']['media/lua/client/NWNomadBodyworkTrial.lua']==sha(helper_path),'Wrong native helper'
def events(path):
    source=path.read_text()
    assert world in source and 'GameThread exited.' in source,'Need exact-world normal quit'
    result=[line.split('NWBODY\t',1)[1].split('\t') for line in source.splitlines() if 'NWBODY\t' in line]
    assert not any(e[0]=='FAIL' for e in result),'Rejected native attempt is not acceptance'
    return result
warm,cold=events(warm_path),events(cold_path)
doors=['DoorFrontLeft','DoorFrontRight','DoorRear']
windows=['WindowFrontLeft','WindowFrontRight','Windshield','WindowRearLeft','WindowRearRight','WindshieldRear']
cycle=[s for door in doors for s in [('open',door),('close',door)]]+[
    ('remove','WindowFrontLeft'),('remove','WindowFrontRight'),('remove','Windshield'),
    ('install','Windshield'),('install','WindowFrontLeft'),('install','WindowFrontRight'),
    ('remove','WindshieldRear'),('remove','DoorRear'),('install','DoorRear'),('install','WindshieldRear'),
    ('remove','DoorFrontLeft'),('install','DoorFrontLeft'),('remove','DoorFrontRight'),('install','DoorFrontRight'),
    ('remove','WindowRearLeft'),('install','WindowRearLeft'),('remove','WindowRearRight'),('install','WindowRearRight')]
def plan(label,expected,rows=warm,carried=None):
    carried={} if carried is None else carried
    begins=[e for e in rows if e[:2]==['BEGIN',label]]
    assert begins==[['BEGIN',label,str(step),str(index),action,part] for step,(index,action,part) in enumerate(expected,1)],label+' incomplete or reordered'
    starts=[i for i,e in enumerate(rows) if e[:2]==['BEGIN',label]]
    finishes=[i for i,e in enumerate(rows) if e[:2]==['PLAN_COMPLETE',label]]
    assert len(finishes)==1 and rows[finishes[0]][2]==str(len(expected))
    for n,(index,action,part) in enumerate(expected):
        stop=starts[n+1] if n+1<len(starts) else finishes[0]
        segment=rows[starts[n]:stop]
        assert ['PASS',str(index)+':'+action+':'+part] in segment,'Native completion missing'
        if action in ('remove','install','replace'):
            event='ITEM_RETURNED' if action=='remove' else 'ITEM_CONSUMED'
            items=[e for e in segment if e[:3]==[event,str(index),part]]
            assert len(items)==1 and int(items[0][3])!=0,'Missing real native item identity'
            identity=tuple(items[0][3:5]);key=(index,part)
            if action=='remove':carried[key]=identity
            elif action=='install':assert carried.pop(key)==identity,'Native refit changed item identity/type'
    return len(expected)
cycles=plan('ALL_PART_CYCLES',[(i,a,p) for i in range(1,9) for a,p in cycle])
locks=plan('ALL_NATIVE_LOCKS_KEYS',[(i,a,p) for i in range(1,9) for p in doors for a in ['close','locked_reject','key_open','close']])
replacements=plan('ALL_GLAZING_REPLACEMENTS',[(i,'replace',p) for i in range(1,9) for p in ['Windshield','WindowFrontLeft','WindowFrontRight','WindowRearLeft','WindowRearRight','WindshieldRear']])
missing=[(1,'remove','DoorFrontLeft'),(2,'remove','DoorFrontRight'),(3,'remove','WindshieldRear'),
    (3,'remove','DoorRear'),(4,'remove','WindowRearLeft'),(5,'remove','WindowFrontLeft'),
    (6,'remove','WindowRearRight'),(7,'remove','WindowFrontRight'),(8,'open','DoorRear')]
carried={};save_actions=plan('MISSING_PART_SAVE',missing,carried=carried)
refit=[(i,'install' if action=='remove' else 'close',p) for i,action,p in missing]
refit[2:4]=[(3,'install','DoorRear'),(3,'install','WindshieldRear')]
cold_actions=plan('COLD_NORMAL_REFIT',refit,cold,carried)
assert not carried,'Saved removed items were not all normally refitted'
smashes=[(int(e[1]),e[2]) for e in warm if e[0]=='SMASH_PASS']
assert sorted(smashes)==sorted((i,p) for i in range(1,9) for p in windows),'48 native breakage checks required'
for index in range(1,9):
    prefix='NWNomadCompact' if index<=4 else 'NWNomadMotorhome'
    suffix=['Ivory','Forest','IvoryArmored','ForestArmored'][(index-1)%4]
    name='Base.'+prefix+suffix
    assert ['LOADED',str(index),name,'37'] in warm and ['LOADED',str(index),name,'37'] in cold
    assert any(e[:3]==['SAVE_BASELINE',str(index),name] for e in warm)
    assert any(e[:3]==['COLD_PASS',str(index),name] for e in cold)
manifest=json.loads((payload/'manifest.json').read_text())
for rel,digest in manifest['files'].items():assert sha(payload/rel)==digest,'Changed checked payload'
result=dict(world=world,source_commit=manifest['source_commit'],payload_manifest_sha256=sha(payload/'manifest.json'),
    helper_sha256=sha(helper_path),session_sha256=sha(session_path),
    consoles={str(p):sha(p) for p in (warm_path,cold_path)},variants=8,parts_per_vehicle=37,
    ordinary_door_and_mechanics_actions=cycles,ordinary_lock_key_actions=locks,native_window_breakage=48,
    ordinary_real_replacements=replacements,cold_vehicle_snapshots=8,
    missing_part_save_actions=save_actions,cold_normal_refit_actions=cold_actions,
    limits=['Fixture damage is not a collision or weapon test.','Room was unassigned; no interior ownership acceptance.',
        'Visual damage/removal, road behavior, controller, frame cost and independent multiplayer need separate evidence.'])
out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
