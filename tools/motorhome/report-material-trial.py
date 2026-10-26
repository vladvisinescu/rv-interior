"""Check bounded Run42 evidence without conflating state and visual acceptance."""
import json
from pathlib import Path
import sys


def verify(text):
    events = [line.split('NWMATERIAL\t', 1)[1].split('\t')
              for line in text.splitlines() if 'NWMATERIAL\t' in line]
    assert not any(e[0] in ('ERROR', 'TIMEOUT') for e in events), 'Trial failed or timed out'
    spawned = {int(e[1]): e for e in events if e[0] == 'SPAWN'}
    assert set(spawned) == set(range(1, 11)), 'Incomplete candidate/control fixture set'
    assert all(e[3] == '35' for e in spawned.values()), 'Native part inventory changed'
    scenes = [e for e in events if e[0] == 'SCENE']
    assert all(len(e) == 7 and e[3] == 'true' for e in scenes), 'Unsettled climate observation'
    day = {int(e[1]) for e in scenes if float(e[4]) > .7 and float(e[5]) < .2}
    assert day == set(range(1, 11)), 'Missing candidate/control daylight observation'
    for index in (1, 5):
        for lamp in ('false', 'true'):
            assert any(int(e[1]) == index and float(e[4]) < .2 and float(e[5]) > .8
                       and e[6] == lamp for e in scenes), 'Missing verified night/lamp state'
    return dict(candidate_daytime_ids=[spawned[i][2] for i in range(1, 9)],
                reference_daytime_ids=[spawned[i][2] for i in (9, 10)],
                native_night_headlamp_off_on_ids=[spawned[i][2] for i in (1, 5)],
                settled_scenes=len(scenes), scope='native spawn/climate/lamp-state assertions; images record visual observations separately',
                performance='not measured; no FPS or GPU cost acceptance')


path = Path(sys.argv[1])
text = path.read_text()
report = verify(text)
for corrupted in (text.replace('NWMATERIAL\tSPAWN\t8\t', 'NWMATERIAL\tOMITTED\t8\t'),
                  '\n'.join(line for line in text.splitlines() if not ('NWMATERIAL\tSCENE\t5\t' in line and line.endswith('\ttrue'))),
                  text + '\nNWMATERIAL\tTIMEOUT\n'):
    try:
        verify(corrupted)
    except AssertionError:
        pass
    else:
        raise AssertionError('Incomplete/failed native evidence accepted')
print(json.dumps(report, indent=2))
if len(sys.argv) == 3:
    Path(sys.argv[2]).write_text(json.dumps(report, indent=2) + '\n')
