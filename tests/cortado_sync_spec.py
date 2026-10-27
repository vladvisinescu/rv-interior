"""Run the real grey sync script with isolated transports; never access a Deck."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parents[1]
EXPECTED=['common/media/models_X/vehicles/Cortado_Nightcap'+s+'.fbx' for s in ('','_DriverDoor')]
EXPECTED+=['common/media/textures/Vehicles/Cortado_Nightcap'+s+'.png' for s in ('','_Mask','_Lights','_Surface')]

with tempfile.TemporaryDirectory(prefix='cortado-sync-') as temp:
    root=Path(temp);(root/'scripts').mkdir();(root/'tools/cortado').mkdir(parents=True)
    (root/'common/media').mkdir(parents=True);(root/'42').mkdir();(root/'42/mod.info').write_text('id=RVInteriorRepair\n')
    shutil.copy2(ROOT/'scripts/sync-previews.sh',root/'scripts/sync-previews.sh')
    validate=root/'scripts/validate.sh';validate.write_text('#!/bin/sh\nexit 0\n');validate.chmod(0o755)
    files=[]
    for name in EXPECTED:
        p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(name)
        files.append(dict(path=name,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    # A concurrent vehicle payload must never enter the transfer allowlist.
    (root/'common/media/UnrelatedMotorhome.fbx').write_text('other chat')
    (root/'tools/cortado/native-assets.json').write_text(json.dumps(dict(appearance_revision='pewter-armour-v4-20261027',files=files)))
    fake=root/'bin';fake.mkdir();log=root/'transport.jsonl';sshlog=root/'ssh.log'
    ssh=fake/'ssh';ssh.write_text('#!/bin/sh\necho call >> "$TEST_SSH_LOG"\ncat >/dev/null\nexit 0\n');ssh.chmod(0o755)
    rsync=fake/'rsync';rsync.write_text('''#!/usr/bin/env python3
from pathlib import Path
import json,os,sys
args=sys.argv[1:];p=next(a.split('=',1)[1] for a in args if a.startswith('--files-from='))
with open(os.environ['TEST_TRANSPORT_LOG'],'a') as out:out.write(json.dumps(dict(args=args,files=Path(p).read_text().splitlines()))+'\\n')
''');rsync.chmod(0o755)
    env=dict(os.environ,PATH=str(fake)+os.pathsep+os.environ['PATH'],TEST_TRANSPORT_LOG=str(log),TEST_SSH_LOG=str(sshlog))
    def run():return subprocess.run(['bash',str(root/'scripts/sync-previews.sh'),'--deck-pewter'],env=env,input=b'',capture_output=True)
    result=run();assert result.returncode==0,result.stderr.decode()
    calls=[json.loads(s) for s in log.read_text().splitlines()]
    assert len(calls)==2 and all(c['files']==EXPECTED for c in calls)
    assert all('--delete' not in c['args'] for c in calls)
    assert all(c['args'][-1]=='steamdeck:/home/deck/.local/share/Steam/steamapps/compatdata/108600/pfx/drive_c/users/steamuser/Zomboid/mods/RVInteriorRepair/' for c in calls)
    assert len(sshlog.read_text().splitlines())==2, 'Missing process/path preflight'
    log.unlink();sshlog.unlink()
    (root/EXPECTED[0]).write_text('corrupted')
    assert run().returncode!=0 and not log.exists() and not sshlog.exists(), 'Corrupt source reached transport'
    (root/EXPECTED[0]).write_text(EXPECTED[0])
    ssh.write_text('#!/bin/sh\nexit 7\n')
    assert run().returncode==7 and not log.exists(), 'Failed Deck process guard reached rsync'
    sshlog.unlink(missing_ok=True)
    manifest=root/'tools/cortado/native-assets.json'
    current=json.loads(manifest.read_text());current['bodywork_revision']='removable-bodywork-v1-20261027'
    manifest.write_text(json.dumps(current))
    assert run().returncode!=0 and not log.exists() and not sshlog.exists(), 'Incomplete grey-only bodywork deployment reached a transport'
print('Grey sync: original six-file delivery protected; corrupt source, failed preflight and incomplete bodywork transfer rejected before transport')
