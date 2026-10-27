"""Check bounded native fixture evidence; never interprets a host check as game acceptance.

Usage: python3 tools/cortado/check-pewter-runtime-log.py CONSOLE OUTPUT_JSON [--cold]
"""
from pathlib import Path
import hashlib
import json
import re
import sys

CASES={'BOTH_ON':('true','true'),'SWITCH_OFF':('false','false'),
       'LEFT_BULB_REMOVED':('false','true'),'RIGHT_BULB_REMOVED':('true','false'),
       'BATTERY_EMPTY':('false','false'),'RESTORED':('true','true')}
STEPS=['OPEN','CLOSE','ENTER','EXIT','CLOSE_BEFORE_LOCK','LOCK_REJECTS_OPEN','UNLOCK_OPEN',
       'WINDOW_OPEN','WINDOW_CLOSE','REMOVE_DOOR','RESTORE_DOOR','CLOSE_FINAL','RETURN_NIGHTCAP','SAVE_OPEN']


def inspect(text):
    assert not re.search(r'CORTADO_ARMOUR\t(?:FAIL|ERROR)|CORTADO_REVIEW\t(?:ASSERT_FAIL|AUTO_ERROR|START_ERROR|LOAD_TIMEOUT)',text), 'Native fixture failure'
    assert 'CORTADO_ARMOUR\tFIXTURE\tBase.Cortado65Nightcap\tphysicsShapes=0\tchassisCollision=true' in text
    cases={name:(left,right) for name,left,right in re.findall(r'CORTADO_ARMOUR\tPASS\t(\w+)\tleft=(true|false)\tright=(true|false)',text)}
    assert cases==CASES, 'Missing or incorrect native power/bulb case'
    assert re.search(r'CORTADO_ARMOUR\tPASS\tBATTERY_EMPTY\tleft=false\tright=false\tcharge=0(?:\s|$)',text)
    steps=re.findall(r'CORTADO_REVIEW\tBEGIN\t(\d+)\t(\w+)',text)
    assert steps==[(str(i+1),name) for i,name in enumerate(STEPS)], 'Missing or repeated native action'
    assert 'CORTADO_REVIEW\tAUTO_COMPLETE' in text, 'Native action assertions did not finish'
    assert re.search(r'NATIVE_ENTRY\tBase.Cortado65Nightcap.*\tseated=true',text)
    assert re.search(r'NATIVE_EXIT\tBase.Cortado65Nightcap.*\tseated=false',text)
    return dict(native_light_cases=list(CASES),native_action_steps=STEPS,resolved_physics=dict(shape_count=0,chassis_collision=True))


def inspect_cold(text):
    assert not re.search(r'CORTADO_ARMOUR\t(?:FAIL|ERROR)|CORTADO_REVIEW\t(?:ASSERT_FAIL|START_ERROR|LOAD_TIMEOUT|PLACEMENT)',text), 'Cold fixture failed or was recreated'
    assert re.search(r'READY_Nightcap\tBase.Cortado65Nightcap\topen=true\tlocked=false\titem=true\tseated=false',text), 'Saved door/fixture state lost'
    on=re.search(r'CORTADO_ARMOUR\tPASS\tBOTH_ON\tleft=true\tright=true\tcharge=([0-9.]+)',text)
    assert on and 0<float(on.group(1))<1, 'Saved partial battery charge not preserved'
    assert 'CORTADO_ARMOUR\tPASS\tSWITCH_OFF\tleft=false\tright=false' in text
    return dict(cold_reload=True,existing_owned_fixture_reused=True,saved_open_door_preserved=True,
        partial_charge_after_reload=float(on.group(1)),roof_lamps_on_off=True)


def main():
    source=Path(sys.argv[1]);text=source.read_text();cold=len(sys.argv)>3 and sys.argv[3]=='--cold'
    check=inspect_cold if cold else inspect;result=check(text)
    missing='READY_Nightcap' if cold else 'PASS\tBATTERY_EMPTY'
    for changed in (text.replace(missing,'OMITTED'),text+'\nCORTADO_ARMOUR\tFAIL\tCONTROL\n'):
        try:check(changed)
        except AssertionError:pass
        else:raise AssertionError('Incomplete/failed native evidence accepted')
    result.update(passed=True,console_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        world='RVInteriorRepair_CortadoArmour_20261027_Grey01',singleplayer=True,
        negative_controls=['missing cold fixture state rejected' if cold else 'missing battery case rejected','native failure rejected'],
        scope=('Cold fixture/door/partial-charge/lamp checks only; driving, controller and MP acceptance remain separate' if cold else
               'Native lens/bulb/battery and driver actions only; driving/beam, cold reload, controller and MP evidence are separate'))
    Path(sys.argv[2]).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


if __name__=='__main__':main()
