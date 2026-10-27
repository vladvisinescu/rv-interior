-- Development-only, appended to the exact-world controller. Never package.
local D=assert(CortadoReview)
local WORLD='RVInteriorRepair_CortadoBodywork_20261027_Run46'
local catalogue=__CORTADO_CATALOGUE__
local B={};D.bodywork=B
local function log(...) print('CORTADO_BODYWORK',...) end
local function guard()
 assert(not isClient() and not isServer(),'singleplayer fixture only')
 assert(getWorld():getWorld()==WORLD,'wrong bodywork world')
 local v=assert(D.vehicle);assert(v:getModData().cortadoBodyworkFixture,'not an owned fixture')
 assert(not getPlayer():getVehicle(),'exit before bodywork tests')
 return getPlayer(),v
end
local function items(fullType)
 local all=getPlayer():getInventory():getItems();local found={}
 for i=0,all:size()-1 do local item=all:get(i);if item:getFullType()==fullType then found[#found+1]=item end end
 return found
end
local function amount(fullType)
 local n=0
 for _,item in ipairs(items(fullType)) do n=n+item:getCurrentUsesFloat() end
 return n
end
local function add(fullType)
 local item=assert(getPlayer():getInventory():AddItem(fullType),'unknown fixture input '..fullType)
 item:getModData().cortadoBodyworkInput=true;item:setCondition(item:getConditionMax())
 if item:IsDrainable() then item:setCurrentUses(item:getMaxUses()) end
 return item
end
local function logicFor(recipe)
 local p=guard();local containers=ArrayList.new();containers:add(p:getInventory())
 local logic=HandcraftLogic.new(p,nil,nil);logic:setContainers(containers);logic:setRecipe(recipe)
 return logic,containers
end
local oldReport=D.report
D.report=function(label)
 oldReport(label)
 if B.pending and B.pending.label==label then
  local job=B.pending;B.pending=nil;job.check()
 end
end
local function wait(label,seconds,check)
 assert(not B.pending,'bodywork check already pending')
 B.pending={label=label,check=check};D.wait(label,seconds)
end
local originalFixture=D.fixture
D.fixture=function(index)
 originalFixture(index)
 local p,v=guard();local equipped=not v:getScriptName():find('Stock',1,true)
 local ids={'DoorFrontLeft','DoorFrontRight','DoorRear','EngineDoor','Windshield','WindshieldRear',
  'WindowFrontLeft','WindowFrontRight','WindowRearLeft','WindowRearRight','CortadoFrontAssembly','CortadoRearBumper'}
 if equipped then ids[#ids+1]='CortadoBodyArmour' end
 for _,id in ipairs(ids) do
  local part=assert(v:getPartById(id),'missing resolved part '..id)
  local item=part:getInventoryItem()
  local expectedMissing=v:getModData().cortadoBodyworkExpectedMissing
  if expectedMissing and expectedMissing[id] then
   assert(not item,'removed/destroyed part respawned on reload '..id)
   log('PART_MISSING_PERSIST',v:getScriptName(),id)
  else
   assert(item,'factory item missing '..id)
   assert(part:getItemType():contains(item:getFullType()),'factory type not accepted '..id..' '..item:getFullType())
   log('PART',v:getScriptName(),id,item:getFullType(),item:getCondition())
  end
  if id:find('Window',1,true) or id:find('Windshield',1,true) then assert(part:getWindow(),'not a native window '..id) end
 end
 assert(equipped or not v:getPartById('CortadoBodyArmour'),'stock gained fixed armour')
 for _,entry in ipairs(catalogue) do
  local recipe=assert(getScriptManager():getCraftRecipe('Base.'..entry.recipe),'missing recipe '..entry.recipe)
  assert(recipe:getTimedActionScript(),'missing timed action '..entry.recipe)
  assert(getScriptManager():getItem(entry.item),'missing fabricated item '..entry.item)
 end
 log('REGISTRATION_PASS',v:getScriptName(),'parts='..#ids,'recipes='..#catalogue)
end
function B.inspect()
 guard();local p=getPlayer()
 p:setKnowAllRecipes(false);p:setMechanicsCheat(false);p:setTimedActionInstantCheat(false)
 ISVehicleMechanics.cheat=false
 for _,entry in ipairs(catalogue) do
  local recipe=assert(getScriptManager():getCraftRecipe('Base.'..entry.recipe))
  log('LEARNING',entry.recipe,'actual='..tostring(p:isRecipeActuallyKnown(recipe)),'available='..tostring(recipe:hasPlayerLearned(p)))
 end
 log('INSPECT_PASS','world guarded; cheats disabled; native registration checked')
 D.wait('BODYWORK_INSPECT',1)
end
function B.readManual(repeatRead)
 local p=guard();require 'TimedActions/ISReadABook'
 local manual=items('Base.CortadoBodyworkManual')[1] or add('Base.CortadoBodyworkManual')
 local before={};for _,entry in ipairs(catalogue) do before[entry.recipe]=p:isRecipeActuallyKnown(entry.recipe) end
 if not repeatRead then for recipe,known in pairs(before) do assert(not known,'fixture already knows '..recipe) end end
 local action=ISReadABook:new(p,manual)
 -- Keep the first native reading duration; repeat read shortens duration only.
 if repeatRead then action.maxTime=30 end
 ISTimedActionQueue.add(action)
 log('READ_BEGIN','repeat='..tostring(repeatRead==true),'duration='..action.maxTime)
 wait('MANUAL_READ',repeatRead and 5 or 50,function()
  for _,entry in ipairs(catalogue) do assert(p:isRecipeActuallyKnown(entry.recipe),'manual did not teach '..entry.recipe) end
  p:getModData().cortadoBodyworkManualLearned=true
  log('READ_PASS','recipes='..#catalogue,'repeat='..tostring(repeatRead==true))
 end)
end
function B.prepareCraft(index)
 local p=guard();local entry=assert(catalogue[index])
 p:setKnowAllRecipes(false);p:setMechanicsCheat(false);p:setTimedActionInstantCheat(false)
 p:setPerkLevelDebug(Perks.Mechanics,10);p:setPerkLevelDebug(Perks.MetalWelding,10)
 for _,fullType in ipairs({'Base.Wrench','Base.Screwdriver','Base.WeldingMask'}) do if #items(fullType)==0 then add(fullType) end end
 for fullType,needed in pairs(entry.inputs) do
  local attempts=0
  while amount(fullType)+.001<needed do add(fullType);attempts=attempts+1;assert(attempts<100,'input amount did not increase') end
 end
 local recipe=assert(getScriptManager():getCraftRecipe('Base.'..entry.recipe))
 local logic=logicFor(recipe)
 log('CRAFT_READY',entry.recipe,'known='..tostring(recipe:hasPlayerLearned(p)),
  'skills='..tostring(recipe:characterHasRequiredSkills(p)),'possible='..tostring(logic:canPerformCurrentRecipe()))
 return entry,recipe,logic
end
function B.craft(index,fast,thenNext)
 local p=guard();require 'Entity/TimedActions/ISHandcraftAction'
 local entry,recipe,logic=B.prepareCraft(index);assert(logic:canPerformCurrentRecipe(),'native crafting unavailable '..entry.recipe)
 local before={};for fullType in pairs(entry.inputs) do before[fullType]=amount(fullType) end
 local outputBefore=#items(entry.item);local _,containers=logicFor(recipe)
 local action=ISHandcraftAction:new(p,recipe,containers,nil,nil,nil,nil,nil,1,0)
 if fast then action.maxTime=30 end
 ISTimedActionQueue.add(action);log('CRAFT_BEGIN',entry.recipe,'duration='..action.maxTime,'duration_shortened='..tostring(fast==true))
 wait('CRAFT_'..entry.recipe,fast and 5 or 50,function()
  assert(#items(entry.item)==outputBefore+1,'native output missing '..entry.item)
  for fullType,needed in pairs(entry.inputs) do
   local spent=before[fullType]-amount(fullType)
   assert(math.abs(spent-needed)<.02,'wrong native consumption '..fullType..' expected '..needed..' got '..spent)
  end
  local made=items(entry.item)[#items(entry.item)];assert(made:getCondition()==made:getConditionMax(),'fabricated condition')
  B.outputs=B.outputs or {};B.outputs[entry.item]=made
  made:getModData().cortadoBodyworkFabricated=true
  -- Fixture bookkeeping only: keep outputs in this owned vehicle's cargo so
  -- later native crafts do not drop heavy parts when the player exceeds 50kg.
  local cargo=assert(D.vehicle:getPartById('TruckBed'):getItemContainer())
  p:getInventory():Remove(made);cargo:AddItem(made)
  log('CRAFT_PASS',entry.recipe,entry.item,'exact_inputs=true','condition='..made:getCondition())
  if thenNext and index<#catalogue then B.craft(index+1,true,true) end
 end)
end
function B.negativeCraft(index,mode)
 local p=guard();local entry,recipe=B.prepareCraft(index)
 local removed={};local charges={};local skill=entry.inputs['Base.BlowTorch'] and Perks.MetalWelding or Perks.Mechanics
 local oldSkill=p:getPerkLevel(skill)
 local function removeType(fullType)
  for _,item in ipairs(items(fullType)) do p:getInventory():Remove(item);removed[#removed+1]=item end
 end
 local ok,err=pcall(function()
  if mode=='unknown' then
   assert(not p:isRecipeActuallyKnown(recipe),'run unknown-recipe control before reading')
   removeType('Base.CortadoBodyworkManual') -- Native B42 recipe-at-hand stays a separate feature.
  elseif mode=='skill' then p:setPerkLevelDebug(skill,0)
  elseif mode=='tool' then removeType(entry.inputs['Base.BlowTorch'] and 'Base.WeldingMask' or 'Base.Screwdriver')
  elseif mode=='materials' then removeType(entry.inputs['Base.SheetMetal'] and 'Base.SheetMetal' or 'Base.GlassPanel')
  elseif mode=='fuel' then
   assert(entry.inputs['Base.BlowTorch'],'choose a welding recipe')
   for _,item in ipairs(items('Base.BlowTorch')) do charges[item]=item:getCurrentUsesFloat();item:setCurrentUses(0) end
  else error('unknown negative control') end
  local logic=logicFor(recipe);assert(not logic:canPerformCurrentRecipe(),'native crafting accepted missing prerequisite: '..mode)
 end)
 p:setPerkLevelDebug(skill,oldSkill)
 for item,uses in pairs(charges) do item:setCurrentUsesFloat(uses) end
 for _,item in ipairs(removed) do p:getInventory():AddItem(item) end
 assert(ok,err);log('CRAFT_NEGATIVE_PASS',entry.recipe,mode,'native_rejection=true')
 D.wait('CRAFT_NEGATIVE_'..mode,1)
end
function B.damage(level)
 local p,v=guard();assert(level>=0 and level<=100)
 for _,id in ipairs({'EngineDoor','TruckBed','DoorFrontLeft','DoorFrontRight','DoorRear'}) do
  local part=assert(v:getPartById(id));local item=assert(part:getInventoryItem());item:setCondition(level);part:setCondition(level);v:transmitPartCondition(part)
 end
 for _,id in ipairs({'Windshield','WindshieldRear','WindowFrontLeft','WindowFrontRight','WindowRearLeft','WindowRearRight'}) do
  local part=assert(v:getPartById(id));assert(part:getInventoryItem(),'restore glazing before next damage case')
  part:getWindow():damage(math.max(0,part:getCondition()-level))
  if not part:getInventoryItem() then
   local data=v:getModData();data.cortadoBodyworkExpectedMissing=data.cortadoBodyworkExpectedMissing or {};data.cortadoBodyworkExpectedMissing[id]=true
  end
 end
 v:doDamageOverlay();wait('BODYWORK_DAMAGE_'..level,3,function() log('DAMAGE_STATE_PASS',v:getScriptName(),level) end)
end
function B.restore()
 local p,v=guard();v:repair();v:getModData().cortadoBodyworkExpectedMissing=nil;v:setNeedPartsUpdate(true);v:doDamageOverlay()
 wait('BODYWORK_RESTORED',3,function() log('RESTORE_PASS',v:getScriptName()) end)
end
function B.openDoor(id,open)
 local p,v=guard();local part=assert(v:getPartById(id));assert(part:getDoor())
 require 'Vehicles/ISUI/ISVehicleMenu'
 local at=v:areaPositionWorld(v:getScript():getAreaById(part:getArea()));p:teleportTo(at:getX(),at:getY(),0)
 part:getDoor():setLocked(false)
 if open then ISVehicleMenu.onOpenDoor(p,part) else ISVehicleMenu.onCloseDoor(p,part) end
 wait('BODYWORK_DOOR_'..id,8,function()
  assert(part:getDoor():isOpen()==open,'normal native door action failed')
  log('DOOR_PASS',v:getScriptName(),id,tostring(open))
 end)
end
local function atPart(p,v,part)
 local area=assert(v:getScript():getAreaById(part:getArea()),'missing interaction area '..part:getArea())
 local point=v:areaPositionWorld(area);p:teleportTo(point:getX(),point:getY(),0)
end
function B.uninstall(id,thenRun)
 local p,v=guard();require 'Vehicles/ISUI/ISVehiclePartMenu'
 assert(not p:isMechanicsCheat() and not ISVehicleMechanics.cheat,'mechanics cheat enabled')
 local part=assert(v:getPartById(id));local original=assert(part:getInventoryItem(),'part already absent')
 atPart(p,v,part)
 assert(v:canUninstallPart(p,part),'native uninstall prerequisites not satisfied '..id)
 B.removed=B.removed or {};B.removed[id]=original
 ISVehiclePartMenu.onUninstallPart(p,part)
 wait('BODYWORK_UNINSTALL_'..id,16,function()
  assert(not part:getInventoryItem(),'native uninstall did not remove '..id)
  assert(original:getContainer()==p:getInventory(),'native uninstall item not returned')
  local data=v:getModData();data.cortadoBodyworkExpectedMissing=data.cortadoBodyworkExpectedMissing or {};data.cortadoBodyworkExpectedMissing[id]=true
  log('UNINSTALL_PASS',v:getScriptName(),id,original:getFullType(),'item_id='..original:getID())
  if thenRun then thenRun() end
 end)
end
function B.install(id,fullType,thenRun)
 local p,v=guard();require 'Vehicles/ISUI/ISVehiclePartMenu'
 assert(not p:isMechanicsCheat() and not ISVehicleMechanics.cheat,'mechanics cheat enabled')
 local part=assert(v:getPartById(id));assert(not part:getInventoryItem(),'part already installed')
 local item
 if fullType then
  item=assert(B.outputs and B.outputs[fullType],'fabricate output before installing '..fullType)
  assert(item:getModData().cortadoBodyworkFabricated,'not a native fabricated output')
 else item=assert(B.removed and B.removed[id],'no removed item') end
 if item:getContainer()~=p:getInventory() then
  local container=assert(item:getContainer(),'orphan fixture item');container:Remove(item);p:getInventory():AddItem(item)
 end
 atPart(p,v,part)
 assert(part:getItemType():contains(item:getFullType()),'fabricated type rejected '..id)
 assert(v:canInstallPart(p,part),'native install prerequisites not satisfied '..id)
 ISVehiclePartMenu.onInstallPart(p,part,item)
 wait('BODYWORK_INSTALL_'..id,16,function()
  assert(part:getInventoryItem() and part:getInventoryItem():getID()==item:getID(),'native install did not consume the selected item')
  assert(item:getContainer()~=p:getInventory(),'native fitted item duplicated in inventory')
  local missing=v:getModData().cortadoBodyworkExpectedMissing;if missing then missing[id]=nil end
  log('INSTALL_PASS',v:getScriptName(),id,item:getFullType(),'fabricated='..tostring(fullType~=nil),'item_id='..item:getID())
  if thenRun then thenRun() end
 end)
end
function B.cycle(id,fullType)
 B.uninstall(id,function() B.install(id,fullType) end)
end
Events.OnGameStart.Add(function()
 if getWorld():getWorld()~=WORLD then return end
 local p=getPlayer();p:setKnowAllRecipes(false);p:setMechanicsCheat(false);p:setTimedActionInstantCheat(false)
 log('REGISTERED','development-only bodywork fixture; no forced craft or learned recipes')
end)
