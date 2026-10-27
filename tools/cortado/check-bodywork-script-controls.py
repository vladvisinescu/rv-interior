"""Exercise the real native graph checker against corrupted trial scripts.

Usage: python3 tools/cortado/check-bodywork-script-controls.py SCRIPT_STAGE
Requires the checked dev classes under .local/cortado-bodywork-20261027/native.
"""
from pathlib import Path
import json,shutil,subprocess,sys,tempfile
import review_contract as rc

stage=Path(sys.argv[1]).resolve();base=rc.ROOT/'.local/cortado-bodywork-20261027'
game=Path('/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents')
command=[str(game/'PlugIns/jre-aarch64/Contents/Home/bin/java'),'-cp',str(base/'native')+':'+str(game/'Java/projectzomboid.jar'),'CheckBodyworkScripts']
positive=subprocess.run(command+[str(stage)],capture_output=True,text=True)
assert positive.returncode==0,positive.stdout+positive.stderr
controls=[
 ('orphan output','CortadoBodyworkRecipes.txt','item 1 Base.CortadoFrontDoor,','item 1 Base.CortadoNotRegistered,','Unknown output'),
 ('unlearnable recipe','CortadoBodyworkItems.txt','CortadoMakeFrontDoor;','','Unlearnable/orphan recipe'),
 ('unknown model','Cortado65Nightcap.txt','file = Cortado_Nightcap_FrontAssembly,','file = CortadoUnknown,','Unregistered part model'),
 ('rejected old rear door','Cortado65Nightcap.txt',';Base.RearCarDoorDouble2','','Existing heavy rear item rejected'),
 ('free recipe','CortadoBodyworkRecipes.txt','NeedToBeLearn = True,','NeedToBeLearn = False,','Unlearned fabrication'),
 ('renamed saved vehicle','Cortado65Nightcap.txt','vehicle Cortado65Nightcap','vehicle Cortado65NotTheSameCar','Durable vehicle identities changed'),
 ('legacy repair colon','CortadoBodyworkFixing.txt','Require = Base.CortadoFrontDoor,','Require : Base.CortadoFrontDoor,','Invalid native repair target'),
 ('unqualified repair target','CortadoBodyworkFixing.txt','Require = Base.CortadoFrontDoor,','Require = CortadoFrontDoor,','Invalid native repair target'),
 ('unqualified repair fuel','CortadoBodyworkFixing.txt','GlobalItem = Base.BlowTorch=4,','GlobalItem = BlowTorch=4,','Invalid native repair fuel'),
]
passed=[]
for label,filename,old,new,message in controls:
    with tempfile.TemporaryDirectory() as directory:
        candidate=Path(directory)/'scripts';shutil.copytree(stage,candidate)
        path=candidate/filename;text=path.read_text();assert old in text
        path.write_text(text.replace(old,new,1))
        result=subprocess.run(command+[str(candidate)],capture_output=True,text=True)
        assert result.returncode!=0 and message in result.stderr,(label,result.stdout,result.stderr)
        passed.append(label)
report=dict(native_parser_pass=True,rejected_controls=passed,native_game_acceptance=False)
(base/'script-controls.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
