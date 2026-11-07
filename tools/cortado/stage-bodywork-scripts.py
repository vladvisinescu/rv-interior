"""Reproduce the historical bodywork-v1 scripts, including the former plough.

Usage: python3 tools/cortado/stage-bodywork-scripts.py PART_STAGE FRESH_DIRECTORY
The current scripts in common/ supersede this frozen Run47 input.
Does not install, alter saved parts or change existing maintenance prerequisites.
"""
from pathlib import Path
import json,re,sys
import review_contract as rc
from bodywork_catalogue import PARTS,bindings
from bodywork_source import source_file

parts=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();assert not out.exists()
scripts=out/'scripts/vehicles';scripts.mkdir(parents=True)
def accepted(p):
    old=p.get('legacy',[])
    if isinstance(old,str):old=[old]
    return ';'.join('Base.'+name for name in [p['item']]+old)
def block(kind,name,fields):return '    '+kind+' '+name+'\n    {\n'+''.join('        '+k+' = '+str(v)+',\n' for k,v in fields.items())+'    }\n'
items='module Base\n{\n'
items+=block('item','CortadoBodyworkManual',dict(DisplayName='1965 Cortado Bodywork and Armour Manual',DisplayCategory='SkillBook',ItemType='base:literature',Weight=.5,Icon='CortadoBodyworkManual',BoredomChange=-15,StressChange=-10,LearnedRecipes=';'.join(p['recipe'] for p in PARTS),StaticModel='Magazine',WorldStaticModel='CortadoManualWorld',Tags='base:magazine'))
for p in PARTS:
    items+=block('item',p['item'],dict(DisplayName=p['label'],DisplayCategory='VehicleMaintenance',ItemType='base:normal',Weight=p['weight'],Icon=p['icon'],VehicleType=2,ConditionMax=100,MechanicsItem='true',WorldStaticModel=p['world'],Tags='base:glass' if p.get('glass') else 'base:hasmetal'))
items+='}\n';(scripts/'CortadoBodyworkItems.txt').write_text(items)
recipes='module Base\n{\n';names={}
for p in PARTS:
    welded=not p.get('glass');skill='MetalWelding' if welded else 'Mechanics'
    recipes+='    craftRecipe '+p['recipe']+'\n    {\n'
    fields=dict(timedAction='Welding' if welded else 'Making',time=240 if welded else 180,Tags='InHandCraft;Welding' if welded else 'InHandCraft',category='Mechanical',xpAward=skill+':'+('20' if welded else '4'),SkillRequired=skill+':'+str(p['skill']),NeedToBeLearn='True')
    recipes+=''.join('        '+k+' = '+str(v)+',\n' for k,v in fields.items())+'        inputs\n        {\n'
    for key,item in (('metal','SheetMetal'),('small','SmallSheetMetal'),('screws','Screws'),('hinges','Hinge'),('fuel','BlowTorch'),('glass','GlassPanel'),('tape','DuctTape')):
        if p.get(key):recipes+='            item '+str(p[key])+' [Base.'+item+'],\n'
    recipes+='            item 1 tags[base:'+('weldingmask' if welded else 'screwdriver')+'] mode:keep flags[NoBrokenItems],\n'
    recipes+='        }\n        outputs\n        {\n            item 1 Base.'+p['item']+',\n        }\n    }\n'
    names['Recipe_'+p['recipe']]='Make '+p['label']
recipes+='}\n';(scripts/'CortadoBodyworkRecipes.txt').write_text(recipes)
fixing='module Base\n{\n'
for p in PARTS:
    if p.get('glass'):continue # Replace broken glazing; preserve native repair rules.
    fixing+='    fixing Weld '+p['label']+'\n    {\n        Require = Base.'+p['item']+',\n        GlobalItem = Base.BlowTorch=4,\n        ConditionModifier = 1.2,\n        Fixer = Base.SheetMetal; MetalWelding=3; Mechanics=2,\n        Fixer = Base.SmallSheetMetal=2; MetalWelding=3; Mechanics=2,\n    }\n'
fixing+='}\n';(scripts/'CortadoBodyworkFixing.txt').write_text(fixing)

def work_table(action,tool,complete):
    return ('            table '+action+'\n            {\n                items\n                {\n                    1 { tags = base:'+tool+', count = 1, keep = true, equip = primary, }\n                }\n                time = 300,\n                skills = Mechanics:3,\n                recipes = Basic Mechanics,\n                test = Vehicles.'+('InstallTest' if action=='install' else 'UninstallTest')+'.Default,\n                complete = Vehicles.'+complete+',\n            }\n')

for edition in rc.EDITIONS:
    equipped=not edition.endswith('Stock');prefix='Cortado_'+edition
    m=json.loads((parts/edition/'manifest.json').read_text());b=bindings(equipped)
    original=source_file('scripts/Cortado65'+edition+'.txt').read_text()
    assert 'Cortado bodywork bindings v1' not in original
    definitions=''
    for name in m['models']:
        if name in (prefix,prefix+'_DriverDoor'):continue
        moving=name.endswith('Door')
        shader={'PassengerDoor':'CortadoPassengerDoor','RearDoor':'CortadoRearDoor',
            'FrontAssembly':'CortadoFrontAssembly','RearBumper':'CortadoRearBumper',
            'ServicePanels':'CortadoServicePanels','BodyArmour':'CortadoBodyArmour'}[name[len(prefix)+1:]]
        definitions+=block('model',name,dict(mesh='vehicles/'+name+'|'+name,texture='Vehicles/'+prefix,shader=shader,static='false' if moving else 'true',scale=.1))
    original=original.replace('    vehicle Cortado65'+edition,definitions+'    vehicle Cortado65'+edition,1)
    door=b['DoorFrontLeft']
    original=original.replace('        part DoorFrontLeft\n        {','        part DoorFrontLeft\n        {\n            specificItem = false,\n            itemType = '+accepted(door)+',',1)
    extra='\n        /* Cortado bodywork bindings v1: native authority/lifecycle. */\n'
    for side,slot in (('Passenger','DoorFrontRight'),('Rear','DoorRear')):
        p=b[slot]
        extra+='        part '+slot+'\n        {\n            specificItem = false,\n            itemType = '+accepted(p)+',\n            setAllModelsVisible = true,\n            model Default { file = '+prefix+'_'+side+'Door, }\n'
        for state,reverse,animate,rate in (('Close',False,True,2.5),('Open',True,True,2),('Closed',True,False,None),('Opened',False,False,None)):
            extra+='            anim '+state+' { anim = Cortado'+side+'Closing,'+(' reverse = true,' if reverse else '')+(' animate = false,' if not animate else '')+(' rate = '+str(rate)+',' if rate else '')+' }\n'
        extra+='        }\n'
    for slot in ('EngineDoor','Windshield','WindshieldRear','WindowFrontLeft','WindowFrontRight'):
        p=b[slot];extra+='        part '+slot+'\n        {\n            specificItem = false,\n            itemType = '+accepted(p)+',\n'
        if slot=='EngineDoor':extra+='            setAllModelsVisible = true,\n            model Default { file = '+prefix+'_ServicePanels, }\n'
        if slot=='WindshieldRear':extra+='            parent = DoorRear,\n'
        extra+='        }\n'
    for slot,area,side in (('WindowRearLeft','CortadoLivingLeft','Left'),('WindowRearRight','CortadoLivingRight','Right')):
        p=b[slot]
        extra+='        part '+slot+'\n        {\n            specificItem = false,\n            itemType = '+accepted(p)+',\n            area = '+area+',\n            mechanicArea = '+side+',\n            category = bodywork,\n            mechanicRequireKey = true,\n            durability = 2,\n            window { openable = false, }\n'
        extra+=work_table('install','screwdriver','InstallComplete.Window')+work_table('uninstall','screwdriver','UninstallComplete.Default')
        extra+='            lua { create = Vehicles.Create.Window, init = Vehicles.Init.Window, }\n        }\n'
    for slot,model,area in (('CortadoFrontAssembly','FrontAssembly','CortadoFrontAssembly'),('CortadoRearBumper','RearBumper','TruckBed'),('CortadoBodyArmour','BodyArmour','CortadoLivingRight')):
        if slot not in b:continue
        p=b[slot]
        extra+='        part '+slot+'\n        {\n            specificItem = false,\n            itemType = Base.'+p['item']+',\n            area = '+area+',\n            mechanicArea = '+('Engine' if model=='FrontAssembly' else 'Back' if model=='RearBumper' else 'Right')+',\n            category = bodywork,\n            mechanicRequireKey = true,\n            repairMechanic = true,\n            durability = 5,\n            setAllModelsVisible = true,\n            model Default { file = '+prefix+'_'+model+', }\n'
        extra+=work_table('install','wrench','InstallComplete.Default')+work_table('uninstall','wrench','UninstallComplete.Default')
        extra+='            lua { create = Vehicles.Create.Default, }\n        }\n'
    extra+='        area CortadoLivingLeft { xywh = 1.65 0.0 0.70 1.20, }\n        area CortadoLivingRight { xywh = -1.65 0.0 0.70 1.20, }\n        area CortadoFrontAssembly { xywh = 0.0 3.90 2.00 0.80, }\n'
    at=original.rfind('    }');assert at>0
    original=original[:at]+extra+original[at:]
    (scripts/('Cortado65'+edition+'.txt')).write_text(original)
    assert all('file = '+name+',' in original or name==prefix for name in m['models']), 'Unbound fabricated part model'
translations=out/'lua/shared/Translate/EN';translations.mkdir(parents=True)
(translations/'Recipes.json').write_text(json.dumps(names,indent=2)+'\n')
ui=json.loads((rc.ROOT/'common/media/lua/shared/Translate/EN/IG_UI.json').read_text())
# WindowRearLeft/Right are shared vanilla IDs. Do not rename every sedan's
# rear windows to living-area windows. Remove only our earlier staged wording.
for key,owned in (('IGUI_VehiclePartWindowRearLeft','Living-area window (left)'),('IGUI_VehiclePartWindowRearRight','Living-area window (right)')):
    if ui.get(key)==owned:ui.pop(key)
ui.update(IGUI_VehiclePartCortadoFrontAssembly='Front bumper / plough',IGUI_VehiclePartCortadoRearBumper='Rear bumper',IGUI_VehiclePartCortadoBodyArmour='Body armour and guards')
(translations/'IG_UI.json').write_text(json.dumps(ui,indent=2,ensure_ascii=False)+'\n')
loot=out/'lua/server/Items';loot.mkdir(parents=True)
(loot/'CortadoBodyworkManualLoot.lua').write_text('''-- Original Cortado manual: future procedural loot only, using vanilla tables.
require "Items/ProceduralDistributions"
local manual = "Base.CortadoBodyworkManual"
local shelves = { BookstoreMisc = 0.3, CrateMagazines = 0.3,
    MagazineRackMixed = 0.3, MechanicShelfBooks = 0.5, PostOfficeMagazines = 0.2 }
for name, weight in pairs(shelves) do
    local distribution = ProceduralDistributions.list[name]
    if distribution and distribution.items then
        local found = false
        for index = 1, #distribution.items, 2 do
            if distribution.items[index] == manual then found = true; break end
        end
        if not found then
            table.insert(distribution.items, manual)
            table.insert(distribution.items, weight)
        end
    end
end
''')
(scripts/'CortadoManualWorld.txt').write_text('''module Base
{
    model CortadoManualWorld
    {
        mesh = WorldItems/CortadoManual|CortadoManual,
        texture = WorldItems/CortadoManual,
        static = true,
        scale = 0.01,
    }
}
''')
(out/'catalogue.json').write_text(json.dumps(PARTS,indent=2)+'\n')
print('Staged one manual, 11 learned fabrication recipes/items, native metal repair definitions and six complete vehicle bindings; world cover/art and runtime acceptance pending')
