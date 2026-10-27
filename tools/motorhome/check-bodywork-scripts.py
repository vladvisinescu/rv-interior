"""Native parser/identity checks and deliberately corrupted script controls."""
from pathlib import Path
import hashlib,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[2];payload=Path(sys.argv[1]).resolve();work=payload/'native-script-checks';work.mkdir(exist_ok=True)
GAME=Path('/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents');java=GAME/'PlugIns/jre-aarch64/Contents/Home/bin/java';jar=GAME/'Java/projectzomboid.jar'
compiler=ROOT/'.local/bridge-prototype/ecj-3.44.0.jar'
assert hashlib.sha256(compiler.read_bytes()).hexdigest()=='14c46ddc2e511c46c998da728f6a80f13a689c920f3832402f7ad150f6a6188d'
baseline=work/'baseline.txt';baseline.write_bytes(subprocess.check_output(['git','show','7f1816e:common/media/scripts/vehicles/NW_FinishedMotorhomes.txt'],cwd=ROOT))
subprocess.run([str(java),'-jar',str(compiler),'-17','-cp',str(jar),'-d',str(work),str(ROOT/'tools/motorhome/CheckNomadBodyworkScripts.java')],check=True)
path=payload/'common/media/scripts/vehicles/NW_FinishedMotorhomes.txt';source=path.read_text()
def run(p):return subprocess.run([str(java),'-cp',str(work)+':'+str(jar),'CheckNomadBodyworkScripts',str(p),str(baseline)],capture_output=True,text=True)
r=run(path);assert r.returncode==0,r.stdout+r.stderr
reports=[]
for fault,old,new,reason in [('wrong physics','radius = 0.365','radius = 0.5','Physics/template changed'),
    ('wrong family clip','NWNomadCompactDriverClosing','NWNomadMotorhomeDriverClosing','Wrong family clip'),
    ('wrong per-part shader','shader = NW_MotorhomeDriverDoor','shader = NW_MotorhomePassengerDoor','Wrong per-part shader'),
    ('detached rear pane','parent = DoorRear','parent = Windshield','Rear pane detached'),
    ('fixed wing parent','parent = Windshield','parent = DoorFrontLeft','Fixed cab-side pane parent'),
    ('opaque door glass dependency','requireUninstalled = ,','requireUninstalled = WindowFrontLeft,','Opaque entry door still depends'),
    ('free glazing fit','skills = Mechanics:3','skills = Mechanics:0','Changed native maintenance prerequisites')]:
    assert old in source;broken=work/'fault.txt';broken.write_text(source.replace(old,new,1));result=run(broken)
    assert result.returncode!=0 and reason in result.stderr,result.stdout+result.stderr
    reports.append(dict(fault=fault,rejected=True,reason=reason))
result=dict(parser=r.stdout.strip(),negative_controls=reports,scope='native parser, unchanged templates/identities and bindings; runtime/37-part resolution separate')
(payload/'script-checks.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
