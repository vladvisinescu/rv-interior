"""Installed usable catalogue, removable graph and unchanged mechanical base."""
from pathlib import Path
import hashlib,json,re,sys
ROOT=Path(__file__).resolve().parents[1]
CORTADO_MOD = ROOT / 'packages/Cortado'
sys.path.insert(0,str(ROOT/'tools/cortado'))
import review_contract as rc
from bodywork_source import source_file

def block(text,kind,name):
    matches=list(re.finditer(r'\b'+kind+r'\s*'+re.escape(name)+r'\s*\{',text))
    assert len(matches)==1,(kind,name)
    start=pos=matches[0].end();depth=1
    while depth:
        assert pos<len(text)
        depth+=(text[pos]=='{')-(text[pos]=='}');pos+=1
    return text[start:pos-1]

scripts=CORTADO_MOD/'common/media/scripts/vehicles'
labels=json.loads((CORTADO_MOD/'common/media/lua/shared/Translate/EN/IG_UI.json').read_text())
assert not {'IGUI_VehiclePartWindowRearLeft','IGUI_VehiclePartWindowRearRight'} & labels.keys(), 'Cortado renamed shared vanilla window IDs for unrelated vehicles'
items=(scripts/'CortadoBodyworkItems.txt').read_text()
recipes=(scripts/'CortadoBodyworkRecipes.txt').read_text()
expected={'FrontDoor','RearDoor','ServicePanels','Windshield','RearWindshield','CabWindow',
          'LivingWindow','FrontBumper','RearBumper','BodyArmour'}
manual=block(items,'item','CortadoBodyworkManual')
learned=set(re.search(r'LearnedRecipes\s*=\s*([^,]+),',manual)[1].split(';'))
assert learned=={'CortadoMake'+name for name in expected}
assert 'CortadoMakePlough' not in recipes
assert 'ConditionMax = 100,' in block(items,'item','CortadoPlough'), 'Retired item must still load from saves'
assert labels['IGUI_VehiclePartCortadoFrontAssembly']=='Front bumper'
for name in expected:
    recipe=block(recipes,'craftRecipe','CortadoMake'+name)
    assert re.search(r'NeedToBeLearn\s*=\s*True,',recipe)
    assert re.search(r'SkillRequired\s*=\s*(Mechanics|MetalWelding):[3-6],',recipe)
    assert re.search(r'item\s+[1-9]\d*\s+\[Base\.',block(recipe,'inputs',''))
    assert re.search(r'mode:keep flags\[NoBrokenItems\]',recipe)
    assert re.search(r'item 1 Base\.Cortado'+name+r'\s*,',block(recipe,'outputs',''))
    item=block(items,'item','Cortado'+name)
    assert re.search(r'ConditionMax\s*=\s*100,',item)
fixing=(scripts/'CortadoBodyworkFixing.txt').read_text()
assert len(re.findall(r'\bRequire\s*=\s*Base\.Cortado\w+,',fixing))==7
assert len(re.findall(r'GlobalItem\s*=\s*Base\.BlowTorch=4,',fixing))==7
assert not re.search(r'\b(Require|GlobalItem|Fixer)\s*:',fixing),'B41 fields break the native B42 loader'
mechanical_reference=ROOT/'tools/cortado/bodywork-mechanics-reference.json'
assert hashlib.sha256(mechanical_reference.read_bytes()).hexdigest()=='b0a38a9e4204510eced19c968c5d83d965746a6897fc0391b881b81e5e221e05'
mechanics=json.loads(mechanical_reference.read_text())
for edition in rc.EDITIONS:
    old=source_file('scripts/Cortado65'+edition+'.txt').read_text()
    old=block(old,'vehicle','Cortado65'+edition)
    assert hashlib.sha256(re.sub(r'\s+','',old).encode()).hexdigest()==mechanics[edition]
    text=(scripts/('Cortado65'+edition+'.txt')).read_text()
    vehicle=block(text,'vehicle','Cortado65'+edition)
    prefix=vehicle.split('/* Cortado bodywork bindings v1:')[0]
    prefix=re.sub(r'\s*specificItem = false,\s*itemType = Base.CortadoFrontDoor;Base.FrontCarDoor2,','',prefix,count=1)
    # Whitespace-only normalization permits source formatting, not a mass,
    # suspension, wheel, seat, entry-area or existing driver animation change.
    digest=hashlib.sha256(re.sub(r'\s+','',prefix).encode()).hexdigest()
    assert digest==mechanics[edition],'Unrelated native mechanics changed'
    part=block(vehicle,'part','CortadoFrontAssembly')
    assert 'itemType = Base.CortadoFrontBumper,' in part
    assert 'Base.CortadoPlough' not in vehicle
    assert 'UninstallComplete.Default' in part, 'Previously fitted item needs its removal action'
    assert not re.search(r'\bphysics\s*\{',vehicle), 'Retired plough collision boxes shipped'
    assert ('part CortadoBodyArmour' in vehicle)==(not edition.endswith('Stock'))
    for side in ('Left','Right'):
        window=block(vehicle,'part','WindowRear'+side)
        assert 'Vehicles.Create.Window' in window and 'Vehicles.Init.Window' in window
        assert 'openable = false' in window
    actual=json.loads((ROOT/'tools/cortado'/('native-assets.json' if edition=='Nightcap' else 'assets-'+edition.lower()+'.json')).read_text())
    assert len(actual['bodywork_assets'])==(7 if edition.endswith('Stock') else 8)
    assert all(v['split_vertices']<65000 for v in actual['bodywork_assets'].values())
assert not list((CORTADO_MOD/'common').rglob('CortadoBodyworkTrial.lua'))
assert not list((CORTADO_MOD/'common').rglob('CortadoBodyworkFollowup.lua'))
print('Cortado bodywork: 10 usable recipes, legacy plough item, six bumper bindings, native repair syntax and preserved chassis pass')
