-- Development-only. Exact owned disposable world; never ship this helper.
if isClient() or isServer() then return end
local WORLD='RVInteriorRepair_NomadBodywork_20261027_Run48'
if getWorld():getWorld()~=WORLD then return end
if NWNomadBodywork then return end
local B={vehicles={},index=1,removed={},replacements={}}
local windows={'WindowFrontLeft','WindowFrontRight','Windshield','WindowRearLeft','WindowRearRight','WindshieldRear'}
local doors={'DoorFrontLeft','DoorFrontRight','DoorRear'}
local names={'NWNomadCompactIvory','NWNomadCompactForest','NWNomadCompactIvoryArmored','NWNomadCompactForestArmored',
 'NWNomadMotorhomeIvory','NWNomadMotorhomeForest','NWNomadMotorhomeIvoryArmored','NWNomadMotorhomeForestArmored'}
local function log(...) local t={...};for i,v in ipairs(t) do t[i]=tostring(v) end;print('NWBODY\t'..table.concat(t,'\t')) end
local function guard()
 assert(not isClient() and not isServer() and getWorld():getWorld()==WORLD,'Wrong singleplayer world')
 return assert(getPlayer()),assert(B.vehicles[B.index],'Fixture unavailable')
end
local function hideConsole()
 local c=UIManager.getDebugConsole();if not c then return end
 for i=0,getNumClassFields(c)-1 do local f=getClassField(c,i)
  if f:getName()=='commandLine' then getClassFieldVal(c,f):unfocus();break end end
 c:setVisible(false)
end
local function atPart(v,part)
 local p=guard();assert(not p:getVehicle(),'Exit before mechanics')
 local area=assert(v:getScript():getAreaById(part:getArea()),'Missing native part area '..part:getId())
 local point=v:areaPositionWorld(area);p:teleportTo(point:getX(),point:getY(),0)
end
function B.view()
 local p,v=guard();assert(not B.running and not p:getVehicle());p:teleportTo(v:getX()+2.4,v:getY()+1,0)
 hideConsole();log('VIEW',B.index,v:getScriptName());setGameSpeed(0)
end
local function wait(label,limit,test,done,minimum)
 assert(not B.pending,'An owned native action is pending');local started=getTimestampMs()
 B.pending=function()
  local ok,ready=pcall(function()
   guard();return getTimestampMs()-started>=(minimum or .2)*1000 and not ISTimedActionQueue.isPlayerDoingAction(getPlayer()) and test()
  end)
  if not ok or getTimestampMs()-started>limit*1000 then
   Events.OnRenderTick.Remove(B.pending);B.pending=nil;B.running=false;log('FAIL',label,ok and 'timeout' or ready);hideConsole();setGameSpeed(0);return
  end
  if not ready then return end
  Events.OnRenderTick.Remove(B.pending);B.pending=nil;log('PASS',label)
  done()
 end
 Events.OnRenderTick.Add(B.pending);hideConsole();setGameSpeed(1)
end
local function addItem(p,kind) return assert(p:getInventory():AddItem(kind),'Unknown fixture item '..kind) end
function B.learn(index)
 local p=guard();index=index or 1;local recipes={'Basic Mechanics','Intermediate Mechanics'}
 local recipe=recipes[index]
 if not recipe then log('SETUP_READY','Mechanics 10; actual knowledge; unlimited fixture carry; mechanics/action/recipe cheats disabled');B.view();return end
 if p:isRecipeActuallyKnown(recipe) then log('SETUP_ALREADY_KNOWN',recipe);B.learn(index+1);return end
 require 'TimedActions/ISReadABook';local book=addItem(p,'Base.MechanicMag'..index);local action=ISReadABook:new(p,book)
 log('READ_BEGIN',recipe,action.maxTime);ISTimedActionQueue.add(action)
 wait('READ_'..recipe,75,function() return p:isRecipeActuallyKnown(recipe) end,function() B.learn(index+1) end)
end
local function execute(step,nextStep)
 local p=guard();B.index=step[1];local v=B.vehicles[B.index];local id=step[3];local part=assert(v:getPartById(id));local action=step[2]
 local label=B.index..':'..action..':'..id;atPart(v,part)
 assert(not p:isMechanicsCheat() and not p:isTimedActionInstant() and not ISVehicleMechanics.cheat,'Fixture cheats enabled')
 if action=='remove' then
  local original=assert(part:getInventoryItem(),'Already absent '..id);B.removed[B.index..':'..id]=original;original:getModData().nwNomadRemoved=B.index..':'..id
  assert(v:canUninstallPart(p,part),'Native uninstall rejection '..id)
  ISVehiclePartMenu.onUninstallPart(p,part)
  wait(label,30,function() return part:getInventoryItem()==nil end,function()
   assert(original:getContainer()==p:getInventory(),'Removed item not returned intact')
   log('ITEM_RETURNED',B.index,id,original:getID(),original:getFullType(),original:getCondition());nextStep()
  end)
 elseif action=='install' or action=='replace' then
  assert(not part:getInventoryItem(),'Already installed '..id)
  local item=action=='replace' and B.replacements[B.index..':'..id] or B.removed[B.index..':'..id]
  assert(item and item:getContainer()==p:getInventory(),'Missing real replacement/removed item')
  assert(part:getItemType():contains(item:getFullType()),'Native item type rejected '..id)
  assert(v:canInstallPart(p,part),'Native install rejection '..id)
  ISVehiclePartMenu.onInstallPart(p,part,item)
  wait(label,30,function() return part:getInventoryItem()==item end,function()
   assert(item:getContainer()~=p:getInventory(),'Installed item duplicated in inventory')
   log('ITEM_CONSUMED',B.index,id,item:getID(),item:getFullType(),part:getCondition());nextStep()
  end)
 elseif action=='locked_reject' then
  part:getDoor():setLocked(true);B.parkedKeys={}
  while p:getInventory():haveThisKeyId(v:getKeyId()) do
   local key=p:getInventory():haveThisKeyId(v:getKeyId());local container=assert(key:getContainer())
   B.parkedKeys[#B.parkedKeys+1]={key,container};container:Remove(key);v:getPartById('TruckBed'):getItemContainer():AddItem(key)
  end
  ISTimedActionQueue.add(ISOpenVehicleDoor:new(p,v,part))
  wait(label,10,function() return not part:getDoor():isOpen() and part:getDoor():isLocked() end,function()
   for _,row in ipairs(B.parkedKeys) do row[1]:getContainer():Remove(row[1]);row[2]:AddItem(row[1]) end
   B.parkedKeys=nil;assert(p:getInventory():haveThisKeyId(v:getKeyId()),'Key recovery failed');nextStep()
  end,2)
 elseif action=='key_open' then
  assert(part:getDoor():isLocked() and p:getInventory():haveThisKeyId(v:getKeyId()))
  ISVehicleMenu.onOpenDoor(p,part)
  wait(label,15,function() return part:getDoor():isOpen() end,nextStep,2)
 elseif action=='open' or action=='close' then
  local opened=action=='open';part:getDoor():setLocked(false)
  if opened then ISVehicleMenu.onOpenDoor(p,part) else ISVehicleMenu.onCloseDoor(p,part) end
  wait(label,15,function() return part:getDoor():isOpen()==opened end,nextStep,2)
 else error('Unknown test action '..action) end
end
function B.run(plan,label,complete)
 guard();assert(not B.pending and not B.running);B.running=true;B.plan=plan;B.step=0
 local function nextStep()
  B.step=B.step+1;local step=plan[B.step]
  if not step then B.running=false;log('PLAN_COMPLETE',label,#plan);if complete then complete() else B.view() end;return end
  log('BEGIN',label,B.step,step[1],step[2],step[3])
  local ok,err=pcall(execute,step,nextStep)
  if not ok then B.running=false;log('FAIL',label,B.step,err);hideConsole();setGameSpeed(0) end
 end
 nextStep()
end
function B.cycles()
 local plan={}
 for index=1,8 do
  for _,id in ipairs(doors) do plan[#plan+1]={index,'open',id};plan[#plan+1]={index,'close',id} end
  for _,s in ipairs({{'remove','WindowFrontLeft'},{'remove','WindowFrontRight'},{'remove','Windshield'},
    {'install','Windshield'},{'install','WindowFrontLeft'},{'install','WindowFrontRight'},
    {'remove','WindshieldRear'},{'remove','DoorRear'},{'install','DoorRear'},{'install','WindshieldRear'},
    {'remove','DoorFrontLeft'},{'install','DoorFrontLeft'},{'remove','DoorFrontRight'},{'install','DoorFrontRight'},
    {'remove','WindowRearLeft'},{'install','WindowRearLeft'},{'remove','WindowRearRight'},{'install','WindowRearRight'}}) do
   plan[#plan+1]={index,s[1],s[2]}
  end
 end
 B.run(plan,'ALL_PART_CYCLES')
end
function B.locks()
 local plan={}
 for index=1,8 do for _,id in ipairs(doors) do
  plan[#plan+1]={index,'close',id};plan[#plan+1]={index,'locked_reject',id};plan[#plan+1]={index,'key_open',id};plan[#plan+1]={index,'close',id}
 end end
 B.run(plan,'ALL_NATIVE_LOCKS_KEYS')
end
function B.smash()
 local p,v=guard();assert(not B.pending and not B.running)
 if v:getPartById('DoorRear'):getDoor():isOpen() then
  B.run({{B.index,'close','DoorRear'}},'CLOSE_BEFORE_IMPACT',B.smash);return
 end
 for _,id in ipairs(windows) do
  local part=assert(v:getPartById(id));local item=assert(part:getInventoryItem(),'Pane already absent '..id)
  local kind=item:getFullType();assert(part:getWindow() and not part:getWindow():isOpen())
  part:getWindow():damage(1000);assert(part:getWindow():isDestroyed() and not part:getInventoryItem(),'Native breakage failed '..id)
  B.replacements[B.index..':'..id]=addItem(p,kind);B.replacements[B.index..':'..id]:getModData().nwNomadReplacement=B.index..':'..id;log('SMASH_PASS',B.index,id,kind)
 end
 v:doDamageOverlay();B.view()
end
function B.replace()
 local plan={};for _,id in ipairs({'Windshield','WindowFrontLeft','WindowFrontRight','WindowRearLeft','WindowRearRight','WindshieldRear'}) do
  plan[#plan+1]={B.index,'replace',id}
 end
 B.run(plan,'REPLACE_GLAZING')
end
function B.shatterAll()
 guard();assert(not B.pending and not B.running)
 for index=1,8 do B.index=index;B.smash() end
 log('ALL_GLAZING_BROKEN',48);B.index=1;B.view()
end
function B.replaceAll()
 local plan={}
 for index=1,8 do for _,id in ipairs({'Windshield','WindowFrontLeft','WindowFrontRight','WindowRearLeft','WindowRearRight','WindshieldRear'}) do
  plan[#plan+1]={index,'replace',id}
 end end
 B.run(plan,'ALL_GLAZING_REPLACEMENTS')
end
function B.wear(condition)
 local p,v=guard();assert(not B.pending and not B.running and (condition==45 or condition==12 or condition==100))
 for _,id in ipairs({'DoorFrontLeft','DoorFrontRight','DoorRear','TruckBed'}) do
  local part=assert(v:getPartById(id));local item=part:getInventoryItem()
  part:setCondition(condition);if item then item:setCondition(condition) end
  log('CONDITION_STIMULUS',B.index,id,part:getCondition())
 end
 v:doDamageOverlay();B.view()
end
function B.damage(condition)
 local p,v=guard();assert(not B.pending and not B.running and (condition==45 or condition==12))
 for _,id in ipairs(windows) do
  local part=assert(v:getPartById(id));assert(part:getInventoryItem() and part:getCondition()>=condition,'Normally replace glazing before a new damage dose')
  part:getWindow():damage(part:getCondition()-condition)
  assert(part:getInventoryItem() and not part:getWindow():isDestroyed() and part:getCondition()==condition,'Native window condition mismatch')
  log('WINDOW_CONDITION_STIMULUS',B.index,id,condition)
 end
 B.wear(condition)
 wait('DAMAGE_RENDER_'..B.index..'_'..condition,8,function() return true end,B.view,3)
end
function B.heading(degrees)
 local p,v=guard();assert(not B.pending and not B.running and not p:getVehicle() and not v:isEngineRunning())
 assert(degrees==0 or degrees==180,'Only parked front/opposite review headings')
 -- Euler getters may represent a 180-degree yaw as flipped X/Z. Reusing
 -- those values can preserve the old facing when requesting zero yaw.
 -- These are owned, parked flat-pad fixtures; reset pitch/roll explicitly.
 v:setPhysicsActive(false,false);v:setAngles(0,degrees,0);v:setPhysicsActive(true,true)
 log('REVIEW_HEADING',B.index,degrees)
 wait('HEADING_SETTLED',8,function() return true end,B.view,3)
end
function B.missingProof()
 local plan={{1,'remove','DoorFrontLeft'},{2,'remove','DoorFrontRight'},
  {3,'remove','WindshieldRear'},{3,'remove','DoorRear'},{4,'remove','WindowRearLeft'},
  {5,'remove','WindowFrontLeft'},{6,'remove','WindowRearRight'},
  {7,'remove','WindowFrontRight'},{8,'open','DoorRear'}}
 B.run(plan,'MISSING_PART_SAVE',B.saveProof)
end
function B.restoreMissing()
 B.run({{1,'install','DoorFrontLeft'},{2,'install','DoorFrontRight'},
  {3,'install','DoorRear'},{3,'install','WindshieldRear'},{4,'install','WindowRearLeft'},
  {5,'install','WindowFrontLeft'},{6,'install','WindowRearRight'},
  {7,'install','WindowFrontRight'},{8,'close','DoorRear'}},'COLD_NORMAL_REFIT')
end
local function snapshot(v)
 local p=guard();local s={script=v:getScriptName(),key=v:getKeyId(),battery=v:getBatteryCharge(),parts={},cargo={}}
 for i=0,v:getPartCount()-1 do local part=v:getPartByIndex(i);local item=part:getInventoryItem();local door=part:getDoor()
  s.parts[part:getId()]={item=item and item:getID() or false,kind=item and item:getFullType() or false,condition=part:getCondition(),
    open=door and door:isOpen() or false,locked=door and door:isLocked() or false}
 end
 local cargo=v:getPartById('TruckBed'):getItemContainer():getItems()
 for i=0,cargo:size()-1 do local item=cargo:get(i);s.cargo[#s.cargo+1]=item:getID()..':'..item:getFullType()..':'..item:getCondition() end
 table.sort(s.cargo);s.room=v:getModData().rvInterior and v:getModData().rvInterior.interiorInstance or false
 assert(p:getInventory():haveThisKeyId(s.key),'Fixture lost native key');return s
end
function B.saveProof()
 guard();assert(not B.pending and not B.running)
 for index,v in ipairs(B.vehicles) do v:getModData().nwNomadBodyworkSave=snapshot(v);log('SAVE_BASELINE',index,v:getScriptName()) end
 B.view()
end
function B.checkProof()
 for index,v in ipairs(B.vehicles) do
  local before=assert(v:getModData().nwNomadBodyworkSave,'No saved baseline');local after=snapshot(v)
  assert(after.script==before.script and after.key==before.key and after.room==before.room,'Saved identity/key/room changed')
  assert(math.abs(after.battery-before.battery)<.0001,'Battery changed during restart')
  assert(#after.cargo==#before.cargo,'Cargo count changed');for i,value in ipairs(before.cargo) do assert(after.cargo[i]==value,'Cargo item changed') end
  for id,data in pairs(before.parts) do for key,value in pairs(data) do assert(after.parts[id] and after.parts[id][key]==value,'Saved part changed '..id..':'..key) end end
  log('COLD_PASS',index,v:getScriptName(),#after.cargo,after.battery)
 end
 B.view()
end
Events.OnKeyPressed.Add(function(key)
 if B.pending or B.running or not B.vehicles[1] then return end
 if key==88 then B.index=B.index%8+1;B.view()
 elseif key==63 then local plan={};for _,id in ipairs(doors) do plan[#plan+1]={B.index,'open',id} end;B.run(plan,'OPEN_VIEW')
 elseif key==64 then B.cycles()
 elseif key==65 then B.smash()
 elseif key==66 then B.replace()
 elseif key==67 then B.saveProof() end
end)
Events.OnGameStart.Add(function()
 require 'Vehicles/ISUI/ISVehiclePartMenu';require 'Vehicles/ISUI/ISVehicleMenu'
 local p=getPlayer();p:setGodMod(true);p:setUnlimitedCarry(true);p:setMechanicsCheat(false);p:setTimedActionInstantCheat(false);p:setKnowAllRecipes(false);ISVehicleMechanics.cheat=false
 p:setPerkLevelDebug(Perks.Mechanics,10);p:teleportTo(10820.5,9947.5,0)
 local started=getTimestampMs();local tick
 tick=function()
  if getTimestampMs()-started>45000 then Events.OnTick.Remove(tick);log('FAIL','World load timeout');return end
  if getTimestampMs()-started<3000 then return end
  if not getSquare(10809,9923,0) or not getSquare(10822,9953,0) then return end
  Events.OnTick.Remove(tick)
  local ok,err=pcall(function()
   for _,v in ipairs(RVInterior.getLoadedVehicles()) do local index=v:getModData().nwNomadDoorFixture
    if index then assert(index>=1 and index<=8 and not B.vehicles[index]);B.vehicles[index]=v end end
   for index,name in ipairs(names) do
    local v=assert(B.vehicles[index],'Saved fixture not loaded '..index);assert(v:getScriptName()=='Base.'..name and v:getPartCount()==37,'Script/part count changed')
    log('LOADED',index,v:getScriptName(),v:getPartCount())
   end
   local carried=p:getInventory():getItems()
   for i=0,carried:size()-1 do local item=carried:get(i);local md=item:getModData()
    if md.nwNomadRemoved then B.removed[md.nwNomadRemoved]=item end
    if md.nwNomadReplacement then B.replacements[md.nwNomadReplacement]=item end
   end
   if B.vehicles[1]:getModData().nwNomadBodyworkSave then B.checkProof();return end
   for _,kind in ipairs({'Base.Wrench','Base.Screwdriver','Base.Jack','Base.Hammer'}) do addItem(p,kind) end
   for index,v in ipairs(B.vehicles) do
    -- Deliberate first-run fixture normalization, never a saved-world migration.
    v:repair();v:setHeadlightsOn(false);p:getInventory():AddItem(assert(v:createVehicleKey()))
    for _,id in ipairs(doors) do local d=v:getPartById(id):getDoor();d:setOpen(false);d:setLocked(false) end
    for _,id in ipairs(windows) do assert(v:getPartById(id):getInventoryItem(),'Missing created window '..id) end
    local cargo=v:getPartById('TruckBed'):getItemContainer();cargo:AddItem('Base.Pencil');cargo:AddItem('Base.Eraser')
    log('FIXTURE_READY',index,v:getScriptName(),v:getBatteryCharge())
   end
   getGameTime():setTimeOfDay(12);B.learn()
  end)
  if not ok then log('FAIL','startup',err);setGameSpeed(0) end
 end
 Events.OnTick.Add(tick)
end)
NWNomadBodywork=B
log('CONTROLS','F12 next; F5 open view; F6 all native cycles; F7 smash; F8 normal glazing replacements; F9 save proof')
