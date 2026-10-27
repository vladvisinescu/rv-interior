"""Verify bounded Run45 action/persistence evidence; visual QA stays separate."""
from pathlib import Path
import json,sys


def verify(text,cold=False):
    events=[l.split('NWDOOR\t',1)[1].split('\t') for l in text.splitlines() if 'NWDOOR\t' in l]
    assert not any(e[0] in ('ERROR','ASSERT_FAIL','START_ERROR','LOAD_TIMEOUT') for e in events),'Failed native trial'
    complete='COLD_COMPLETE' if cold else 'AUTO_COMPLETE'
    end=next(i for i,e in enumerate(events) if e[0]==complete)
    main=events[:end];spawn={int(e[1]):e for e in main if e[0]==('RELOAD' if cold else 'SPAWN')}
    assert set(spawn)==set(range(1,9)) and all(e[3]=='35' for e in spawn.values())
    passed=[e for e in main if e[0]=='PASS'];assert [int(e[1]) for e in passed]==list(range(1,len(passed)+1))
    assert int(events[end][1])==len(passed)
    if cold:
        assert len(passed)==6
        assert {int(e[1]) for e in main if e[0]=='COLD_OPEN'}=={1,5}
        for index in (1,5):
            for action,opened in (('COLD_CLOSE','false'),('COLD_LOCK_REJECT','false'),('COLD_REOPEN','true')):
                assert any(e[2]==action and e[3]==str(index) and e[5]==opened for e in passed)
    else:
        assert len(passed)==56
        for index in range(1,9):
            for part in ('DoorFrontLeft','DoorFrontRight','DoorRear'):
                for action,opened in (('OPEN','true'),('CLOSE','false')):
                    assert any(e[2]==action and e[3]==str(index) and e[4]==part and e[5]==opened for e in passed)
        for index in (1,5):
            assert any(e[2]=='ENTRY' and e[3]==str(index) and e[6]=='true' for e in passed)
            assert any(e[2]=='EXIT' and e[3]==str(index) and e[6]=='false' for e in passed)
            assert any(e[2]=='SAVE_OPEN' and e[3]==str(index) and e[5]=='true' for e in passed)
    return dict(stage='cold' if cold else 'warm',fixtures=8,parts_per_fixture=35,passed_steps=len(passed),
        scope='native action/state assertions; ordinary screenshots document visual observations separately',
        pending='all-part window/damage/uninstall, broader driving/controller/performance/MP acceptance')


text=Path(sys.argv[1]).read_text();cold='--cold' in sys.argv;result=verify(text,cold)
for corrupt in (text.replace('NWDOOR\tPASS\t1\t','NWDOOR\tOMITTED\t1\t'),text+'\nNWDOOR\tASSERT_FAIL\tfault\n'):
    try:verify(corrupt,cold)
    except (AssertionError,StopIteration):pass
    else:raise AssertionError('Accepted failed/incomplete native evidence')
if len(sys.argv)>2 and not sys.argv[2].startswith('--'):Path(sys.argv[2]).write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
