"""Archive the exact Run47 native acceptance; never launches or changes the game.

Requires actual milestone logs and complete, failure-free accepted segments.
This is Mac SP feature acceptance, not a multiplayer/controller/protection claim.
"""
from pathlib import Path
import hashlib,json,re,shutil
import review_contract as rc
from bodywork_catalogue import PARTS

base=rc.ROOT/'.local/cortado-bodywork-20261027';work=base/'runtime-2'
record=json.loads((work/'session.json').read_text())
assert record['world']=='RVInteriorRepair_CortadoBodywork_20261027_Run47'
console=Path(record['helper']).parents[6]/'console.txt'
first=(work/'native-console-before-reload.txt').read_text();second=console.read_text()
assert 'CORTADO_BODYWORK\tREAD_PASS\trecipes=11\trepeat=false' in first
assert 'CORTADO_BODYWORK\tREAD_PASS\trecipes=11\trepeat=true' in second
for part in PARTS:
    assert '\tCRAFT_PASS\t'+part['recipe']+'\tBase.'+part['item']+'\texact_inputs=true\tcondition=100' in first
for negative in ('unknown','skill','tool','materials','fuel'):
    assert '\tCRAFT_NEGATIVE_PASS\tCortadoMakeFrontDoor\t'+negative+'\tnative_rejection=true' in first
slots={'DoorFrontLeft','DoorFrontRight','DoorRear','EngineDoor','Windshield','WindshieldRear',
       'WindowFrontLeft','WindowFrontRight','WindowRearLeft','WindowRearRight',
       'CortadoFrontAssembly','CortadoRearBumper','CortadoBodyArmour'}
actual=set(re.findall(r'CORTADO_BODYWORK\tINSTALL_PASS\tBase\.Cortado65Nightcap\t(\w+)\tBase\.Cortado\w+\tfabricated=true',first))
assert actual==slots,(actual,slots)
assert '\tREPAIR_PASS\tBase.Cortado65Nightcap\tDoorFrontLeft\tbefore=45\tafter=100\tsheet=1\ttorch_uses=4' in first
assert '\tSAVE_BASELINE\tBase.Cortado65Nightcap\tkey=10243979\tcargo_items=14\tbattery=1\troom=false' in first
assert second.count('CORTADO_BODYWORK\tRELOAD_PART_PASS\t')==13
assert '\tRELOAD_PASS\tBase.Cortado65Nightcap\tactual_recipe_knowledge=11\tkey_cargo_battery_and_recorded_room_preserved=true' in second
assert '\tINSTALL_PASS\tBase.Cortado65NightcapStock\tCortadoFrontAssembly\tBase.CortadoFrontBumper\tfabricated=true' in second
for edition in rc.EDITIONS:
    assert '\tREGISTRATION_PASS\tBase.Cortado65'+edition+'\tparts='+('12' if edition.endswith('Stock') else '13')+'\trecipes=11' in second
for edition in ('Nightcap','Sunbrew','CriticalBrew'):
    assert '\tLIGHT_PLAN_COMPLETE\tBase.Cortado65'+edition+'\tcases=6' in second
assert second.count('CORTADO_ARMOUR\tPASS\t')==18
assert 'CORTADO_ARMOUR\tFAIL' not in second
assert '\tDOOR_PLAN_PASS\tleaves=3' in second
assert '\tMANUAL_WORLD_ART\tnative world rendering only' in second
equipped=second[second.rindex('CORTADO_REVIEW\tBEGIN\t1\tOPEN'):]
equipped=equipped[:equipped.index('CORTADO_REVIEW\tBEGIN\t39\tFIXTURE_NightcapStock')]
stock=second[second.rindex('CORTADO_REVIEW\tBEGIN\t1\tFIXTURE_NightcapStock'):]
assert list(map(int,re.findall(r'CORTADO_REVIEW\tBEGIN\t(\d+)\t',equipped)))==list(range(1,39)), 'Incomplete strict equipped segment'
assert list(map(int,re.findall(r'CORTADO_REVIEW\tBEGIN\t(\d+)\t',stock)))==list(range(1,42)), 'Incomplete clear-placement stock segment'
assert 'CORTADO_REVIEW\tAUTO_COMPLETE' in stock
suffix=equipped+'\n'+stock
assert not any(marker in suffix for marker in ('ASSERT_FAIL','AUTO_ERROR','START_ERROR','LOAD_TIMEOUT'))
for edition in rc.EDITIONS:
    assert '\tDRIVER_SEAT_PASS\tBase.Cortado65'+edition+'\t0' in suffix
    for action in ('NATIVE_ENTRY','NATIVE_EXIT','LOCKED_OPEN','WINDOW','DOOR_ITEM'):
        assert '\t'+action+'\tBase.Cortado65'+edition+'\t' in suffix
native=work/'native-accepted-console.txt';shutil.copy2(console,native)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert all(sha(Path(p))==digest for p,digest in record['candidate_files'].items()), 'Candidate changed after native testing'
assert all(sha(Path(p))==digest for p,digest in record['mod_lists'].items()), 'Enabled lists changed'
proof=dict(world=record['world'],mac_singleplayer_passed=True,
    scope='11 native crafts and negative controls, 13 fabricated equipped slots plus stock bumper, repair, cold reload, six identities/79 actions, 18 electrical cases; visual evidence separate',
    native_console_sha256=sha(native),first_console_sha256=sha(work/'native-console-before-reload.txt'),
    candidate_files=record['candidate_files'],deck_deferred=True,multiplayer_claimed=False,
    occupied_room_tested=False,custom_protective_collider_claimed=False,
    accepted_action_segments=dict(equipped_steps=38,stock_and_return_steps=41,
        failed_fence_placements_excluded=True,exact_driver_seat_required=True),
    helpers={record['helper']:record['helper_sha256'],record['followup_helper']['path']:record['followup_helper']['sha256']})
(work/'acceptance.json').write_text(json.dumps(proof,indent=2)+'\n')
print('PASS Run47 native feature gates; archived exact candidate/log hashes; Deck deferred, multiplayer and occupied-room scope unclaimed')
