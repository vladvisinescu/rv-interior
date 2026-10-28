"""Require complete warm/cold native Nomad room evidence; never drives the game.

Usage: THIS SESSION HELPER_USED WARM_CONSOLE COLD_CONSOLE OUTPUT_RECEIPT
Incomplete pilots, failed actions, duplicate owners, missing native roles and a
warm transcript substituted for cold evidence are rejected. This certifies only
the recorded disposable SP checks, not Sleep, MP, controller or performance.
"""
from pathlib import Path
import hashlib,json,math,re,sys

HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def require(condition,message):
    if not condition:raise ValueError(message)
def events(path):
    rows=[]
    for line in path.read_text().splitlines():
        if 'NWLIVING\t' in line:rows.append(line.split('NWLIVING\t',1)[1].split('\t'))
    return rows
def roles(family):
    # Native container roles are independent of the helper's discovery loop.
    # Wardrobe halves each have storage; the native fridge adds a freezer.
    if family=='compact':
        return {'0:0:carpentry_01_16:0','0:1:location_military_generic_01_23:0','0:2:carpentry_01_16:0',
            '2:1:carpentry_01_16:0','2:2:carpentry_01_16:0','2:3:furniture_storage_02_21:0','2:4:furniture_storage_02_20:0'}
    return {'0:0:carpentry_01_16:0','0:1:location_military_generic_01_23:0','0:2:appliances_cooking_01_12:0',
        '0:2:fixtures_counters_01_31:0','0:3:fixtures_counters_01_35:0','0:3:fixtures_counters_01_31:0',
        '0:4:appliances_refrigeration_01_13:0','0:4:appliances_refrigeration_01_13:1',
        '0:6:furniture_storage_01_37:0','0:7:furniture_storage_01_36:0'}|{f'2:{y}:carpentry_01_16:0' for y in range(6)}
def verify(path,world,cold):
    raw=path.read_text();rows=events(path)
    require(world in raw and 'GameThread exited.' in raw,'Owned world and normal save/quit required: '+str(path))
    require(rows and not any(r[0]=='FAIL' for r in rows),'Failed or empty native room trial: '+str(path))
    require(any(r[0]=='ALL_EIGHT_READY_FOR_COLD_RESTART' for r in rows),'All-eight save boundary missing')
    cold_indices={int(r[1]) for r in rows if r[0]=='COLD_EXTERIOR_PASS'}
    require(cold_indices==(set(range(1,9)) if cold else set()),'Cold exterior proof is absent or warm/cold transcripts are mixed')
    if cold:require(any(r[0]=='COLD_READY' for r in rows),'Native cold startup missing')
    owners={};result=[]
    for index in range(1,9):
        family='compact' if index<=4 else 'large';length=5 if index<=4 else 8
        expected=roles(family);subset=[r for r in rows if len(r)>1 and r[1]==str(index)]
        labels={r[2] for r in subset if r[0]=='PASS' and len(r)>2}
        needed={'NATIVE_REAR_TARGET','GUARDED_ENTRY','LOADED_NATIVE_POWER','FULL_CENTRAL_AISLE',
            'NATIVE_BED_REST','GET_UP_AND_RETURN_AISLE','NORMAL_LAMP_TOGGLE','NORMAL_LAMP_RESTORE','GUARDED_RETURN'}
        if family=='large':needed|={'NORMAL_OVEN_TOGGLE','NORMAL_OVEN_RESTORE'}
        require(needed<=labels,f'Missing native phase for fixture {index}: {sorted(needed-labels)}')
        for role in expected:
            require('CONTAINER_APPROACH_'+role in labels and 'NORMAL_WITHDRAW_'+role in labels,'Missing actual container access/withdraw: '+role)
            require('NORMAL_RETURN_'+role in labels or 'NORMAL_EMPTY_DEPOSIT_'+role in labels,'Missing actual container deposit: '+role)
        actual={label.removeprefix('CONTAINER_APPROACH_') for label in labels if label.startswith('CONTAINER_APPROACH_')}
        require(actual==expected,f'Unexpected/missing native container roles for fixture {index}')
        geometry=[r for r in subset if r[0]=='NATIVE_ROOM_GEOMETRY']
        require(geometry and all([int(r[2]),int(r[3]),int(r[4])]==[length,len(expected),2] for r in geometry),'Native geometry/bed/container count mismatch')
        owner=[r for r in subset if r[0]=='ROOM_OWNER']
        require(owner,'No actual room owner')
        canonical='Base.NWNomadCompactIvory' if family=='compact' else 'Base.NWNomadMotorhomeIvory'
        require(all(r[2]==canonical and r[3:5]==owner[0][3:5] for r in owner),'Room/key changed within one native run')
        instance,key=int(owner[0][3]),int(owner[0][4]);require(1<=instance<=25,'Invalid native room instance')
        require((canonical,instance) not in owners,'Two fixtures own the same room');owners[canonical,instance]=index
        require(all(int(r[5])==instance for r in geometry),'Geometry belongs to a different assigned room')
        lamps=[r for r in subset if r[0]=='RED_LAMP_OBSERVED'];require(lamps,'Native red lamp observation missing')
        for lamp in lamps:
            values=list(map(float,lamp[2:6]));require(abs(values[0]+2)<.01 and all(abs(a-b/255)<.0001 for a,b in zip(values[1:],[181,45,70])),'Wrong native lamp placement/emitted RGB')
            require(lamp[7]=='true','Native lamp cannot switch')
        modes=[r[2] for r in subset if r[0]=='REST_NATIVE_MODE']
        require(modes and all(v in ('ground_beside_selected_bed','furniture') for v in modes),'Native bed-bound Rest pose missing')
        complete=[r for r in subset if r[0]=='ROOM_ACTIONS_COMPLETE']
        require(complete and all(int(r[2])==len(expected) for r in complete),'Normal room actions did not finish')
        returns=[r for r in subset if r[0]=='RETURN_PARTS_CARGO_KEYS_POWER']
        require(returns and all(int(r[2])==instance and 0<float(r[3])<=1 for r in returns),'Native correct-vehicle return/snapshot proof missing')
        targets=[r for r in subset if r[0]=='RETURN_TARGET_CONFIRMED']
        require(targets and all(r[2]==canonical and int(r[3])==instance and int(r[4])>=0 and r[5] in ('rear','native_side_0','native_side_1') for r in targets),
            'Native completion event and exact owned exit-tile proof missing')
        positions=[r for r in subset if r[0]=='RETURN_NATIVE_EVENT_POSITION']
        require(len(positions)==len(targets) and positions,'Exact native completion position missing')
        for position,target in zip(positions,targets):
            start=list(map(float,position[2:5]));settled=list(map(float,target[6:8]))
            require(all(math.isfinite(v) for v in start+settled) and start[2]==0,'Invalid native exterior coordinates')
            require(sum((a-b)**2 for a,b in zip(start[:2],settled))<=1,
                'Settled position moved more than one tile after native completion')
        result.append(dict(fixture=index,family=family,instance=instance,key=key,containers=len(expected),rest_modes=sorted(set(modes)),return_locations=sorted({r[5] for r in targets})))
    return result,rows

if __name__=='__main__':
    session_path,helper,warm,cold,out=map(Path,sys.argv[1:]);session=json.loads(session_path.read_text());world=session['world']
    require(re.fullmatch(r'RVInteriorRepair_NomadLiving_20261027_Run\d+',world),'Wrong disposable world family')
    require(sha(helper)==session['helper_sha256'],'Exact installed helper differs from the session record')
    require(world in helper.read_text() and 'ground_beside_selected_bed' in helper.read_text(),'Corrected guarded native helper required')
    require(sha(warm)!=sha(cold),'Same transcript supplied as warm and cold')
    a,rows=verify(warm,world,False);b,cold_rows=verify(cold,world,True)
    for warm_row,cold_row in zip(a,b):
        require({k:v for k,v in warm_row.items() if k not in ('rest_modes','return_locations')}=={k:v for k,v in cold_row.items() if k not in ('rest_modes','return_locations')},
            'Assigned rooms, keys or native roles changed across cold restart')
    baselines=[r for r in rows if r[0]=='UNRELATED_ALLOCATION_BASELINE'];require(len(baselines)==1,'Unrelated-allocation baseline missing/ambiguous')
    receipt=dict(scope='complete recorded disposable Mac SP native room workflows; Sleep/MP/controller/performance remain separate',
        world=world,fixtures=a,cold_rest_modes={r['fixture']:r['rest_modes'] for r in b},cold_return_locations={r['fixture']:r['return_locations'] for r in b},container_round_trips_per_phase=sum(r['containers'] for r in a),
        unrelated_pools=int(baselines[0][1]),unrelated_records=int(baselines[0][2]),
        native_moveable_alias_observations={phase:sorted({tuple(r[1:]) for r in records if r[0]=='NATIVE_MOVEABLE_TYPE_ALIAS'}) for phase,records in [('warm',rows),('cold',cold_rows)]},
        evidence={str(p):sha(p) for p in (session_path,helper,warm,cold)})
    out.write_text(json.dumps(receipt,indent=2)+'\n');print('PASS eight native room owners, normal actions/returns and cold identity/cargo preservation')
