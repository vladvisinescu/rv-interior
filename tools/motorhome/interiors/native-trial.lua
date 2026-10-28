-- Development-only; normal guarded entry/exit and native timed actions.
-- Never ships. All mutation is restricted to this owned disposable SP world.
if isClient() or isServer() then return end
local WORLD='RVInteriorRepair_NomadLiving_20261027_Run51'
if getWorld():getWorld()~=WORLD or NWNomadLiving then return end
require 'RVInterior_API'
require 'TimedActions/ISTimedActionQueue'
require 'TimedActions/WalkToTimedAction'
require 'ISUI/ISInventoryPaneContextMenu'
-- INSERT_LAYOUTS
-- INSERT_ITEM_IDENTITY
local N={index=1,vehicles={}}
local names={'NWNomadCompactIvory','NWNomadCompactForest','NWNomadCompactIvoryArmored','NWNomadCompactForestArmored',
 'NWNomadMotorhomeIvory','NWNomadMotorhomeForest','NWNomadMotorhomeIvoryArmored','NWNomadMotorhomeForestArmored'}
local function log(...) local t={...};for i,v in ipairs(t) do t[i]=tostring(v) end;print('NWLIVING\t'..table.concat(t,'\t')) end
local function guard()
 assert(not isClient() and not isServer() and getWorld():getWorld()==WORLD,'Wrong singleplayer world')
 return assert(getPlayer())
end
local function copy(value)
 if type(value)~='table' then assert(type(value)=='nil' or type(value)=='number' or type(value)=='string' or type(value)=='boolean','Nonplain fixture state');return value end
 local out={};for k,v in pairs(value) do out[k]=copy(v) end;return out
end
local function same(a,b,label)
 assert(type(a)==type(b),'Type changed '..label)
 if type(a)~='table' then assert(a==b,'Changed '..label);return end
 for k,v in pairs(a) do same(v,b[k],label..'/'..tostring(k)) end
 for k in pairs(b) do assert(a[k]~=nil,'Unexpected '..label..'/'..tostring(k)) end
end
local function state()return assert(guard():getModData().nwNomadLiving,'No fixture state')end
local function oldPools()
 local data=ModData.get('rvInteriorMod');local out={}
 for name,pool in pairs(data and data.interiors or {}) do
  if name~='Base.NWNomadCompactIvory' and name~='Base.NWNomadMotorhomeIvory' then out[name]=copy(pool) end
 end
 return out
end
local function hide()
 local c=UIManager.getDebugConsole();if not c then return end
 for i=0,getNumClassFields(c)-1 do local f=getClassField(c,i);if f:getName()=='commandLine' then getClassFieldVal(c,f):unfocus();break end end
 c:setVisible(false)
end
local function detachReturnListener()
 if N.returnListener then RVInteriorAPI.off('RVInterior.transition','nomad.living_return');N.returnListener=nil end
end
local function stop(reason)
 if N.pending then Events.OnTick.Remove(N.pending);N.pending=nil end
 detachReturnListener()
 if reason then log('FAIL',N.index,reason) end
 N.running=false;hide();setGameSpeed(0)
end
local function wait(label,limit,test,done)
 assert(not N.pending,'Another owned action is pending');local started=getTimestampMs()
 N.pending=function()
  local ok,ready=pcall(function()guard();return getTimestampMs()-started>600 and test()end)
  if not ok or getTimestampMs()-started>limit*1000 then stop(label..': '..tostring(ok and 'timeout' or ready));return end
  if not ready then return end
  Events.OnTick.Remove(N.pending);N.pending=nil;log('PASS',N.index,label)
  local success,why=pcall(done);if not success then stop(label..': '..tostring(why)) end
 end
 Events.OnTick.Add(N.pending);hide();setGameSpeed(1)
end
local function idle()return #ISTimedActionQueue.getTimedActionQueue(guard()).queue==0 end
local function findVehicles()
 local result={}
 for _,v in ipairs(RVInterior.getLoadedVehicles()) do
  local index=v:getModData().nwNomadDoorFixture
  if index then assert(index>=1 and index<=8 and not result[index],'Duplicate fixture');result[index]=v end
 end
 N.vehicles=result
end
local function currentVehicle()
 findVehicles();local v=assert(N.vehicles[N.index],'Owned exterior fixture not loaded')
 assert(v:getScriptName()=='Base.'..names[N.index]);return v
end
local moveableCustomField
local function customMoveableItem(item)
 if not moveableCustomField then
  -- An unattached native prototype supplies the base class's field even for
  -- Radio subclasses. It enters no inventory/world and is never persisted.
  local prototype=assert(instanceItem('Moveables.Moveable'))
  for fieldIndex=0,getNumClassFields(prototype)-1 do local field=getClassField(prototype,fieldIndex)
   if field:getName()=='customItem' then moveableCustomField=field;break end
  end
  assert(moveableCustomField,'Cannot verify native Moveable.customItem load policy')
 end
 return getClassFieldVal(item,moveableCustomField)
end
local function itemSnapshot(container)
 local out={}
 for i=0,container:getItems():size()-1 do local item=container:getItems():get(i)
  local kind=item:getFullType();local moveable=instanceof(item,'Moveable')
  local sprite=moveable and item:getWorldSprite() or nil
  local customItem
  if moveable and sprite and sprite:find('%S') then customItem=customMoveableItem(item) end
  local stable,flag=stableItemKind(kind,sprite,moveable,customItem)
  local row={kind=stable,condition=item:getCondition()}
  if flag then row.world_sprite=sprite;log('NATIVE_MOVEABLE_TYPE_ALIAS',N.index,item:getID(),kind,stable,sprite) end
  if instanceof(item,'InventoryContainer') then row.contents=itemSnapshot(item:getInventory()) end
  local fluid=item:getFluidContainer();if fluid then row.fluid=fluid:getAmount() end
  out[tostring(item:getID())]=row
 end
 return out
end
local function vehicleSnapshot(v)
 local result={script=v:getScriptName(),key=v:getKeyId(),parts={},cargo={},battery=v:getBatteryCharge()}
 for i=0,v:getPartCount()-1 do local part=v:getPartByIndex(i);local item=part:getInventoryItem();local door=part:getDoor()
  result.parts[part:getId()]={item=item and item:getID() or false,kind=item and item:getFullType() or false,
   condition=part:getCondition(),open=door and door:isOpen() or false,locked=door and door:isLocked() or false}
  local c=part:getItemContainer();if c then result.cargo[part:getId()]=itemSnapshot(c) end
 end
 result.instance=v:getModData().rvInterior and v:getModData().rvInterior.interiorInstance or false
 assert(guard():getInventory():haveThisKeyId(result.key),'Fixture lost native key');return result
end
local function checkVehicle(before,after,allowPower)
 local a,b=copy(before),copy(after);a.battery=nil;b.battery=nil;a.instance=nil;b.instance=nil;same(a,b,'exterior')
 if allowPower then assert(after.battery>0 and after.battery<=before.battery+.0001,'Battery gained charge or lost all power')
 else assert(math.abs(before.battery-after.battery)<.0001,'Cold battery changed') end
end
local function room()
 local r=assert(RVInteriorAPI.getPlayerContext(guard()),'Enter through the actual rear first')
 local family=N.index<=4 and 'compact' or 'large';local name=N.index<=4 and 'Base.NWNomadCompactIvory' or 'Base.NWNomadMotorhomeIvory'
 assert(r.vehicleName==name and state().rooms[N.index]==r.interiorInstance,'Wrong assigned pool/instance')
 local at=RVInterior.getInteriorCoordinates(r.vehicleName,r.interiorInstance)
 return r,layouts[family],at.x-1,at.y
end
local function object(x,y,sprite)
 local objects=assert(getSquare(x,y,0),'Unloaded object square'):getObjects();local found
 for i=0,objects:size()-1 do local o=objects:get(i);if o:getSpriteName()==sprite then assert(not found,'Duplicate fixture '..sprite);found=o end end
 return assert(found,'Missing native object '..sprite)
end
local function walk(square,done,label)
 local p=guard();local action=ISWalkToTimedAction:new(p,square)
 if p:isSittingOnFurniture() or p:isSitOnGround() then ISTimedActionQueue.addGetUpAndThen(p,action) else ISTimedActionQueue.add(action) end
 wait(label or 'WALK',35,function()return idle()end,function()
  assert(math.abs(p:getX()-square:getX()-.5)<.8 and math.abs(p:getY()-square:getY()-.5)<.8,'Native walk did not arrive')
  done()
 end)
end
function N.view()
 guard();assert(not N.pending);hide();setGameSpeed(0);log('REVIEW',N.index,room())
end
function N.preview(index,degrees)
 local p=guard();assert(not N.pending and not p:getVehicle() and not RVInteriorAPI.getPlayerContext(p))
 assert(degrees==0 or degrees==180,'Parked flat-pad fixture headings only');N.index=index or N.index
 local v=currentVehicle();assert(not v:isEngineRunning())
 v:setPhysicsActive(false,false);v:setAngles(0,degrees,0);v:setPhysicsActive(true,true)
 p:teleportTo(v:getX()+2.4,v:getY()+1,0)
 wait('PARKED_PREVIEW_SETTLED',10,function()return true end,function()hide();setGameSpeed(0);log('OBSERVE_FACING',N.index,degrees)end)
end
function N.enter(index,done)
 local p=guard();assert(not N.pending and not RVInteriorAPI.getPlayerContext(p) and not p:getVehicle())
 N.index=index or N.index;local v=currentVehicle();local s=state()
 local point=v:areaPositionWorld(assert(v:getScript():getAreaById('TruckBed')))
 local tries=0;local function position()
  local dx=(tries%5-2)*.35;local dy=(math.floor(tries/5)-2)*.35
  p:teleportTo(point:getX()+dx,point:getY()+dy,0);p:faceLocation(v:getX(),v:getY());tries=tries+1
 end
 position()
 wait('NATIVE_REAR_TARGET',25,function()
  local target=RVInteriorAPI.getEntryEligibility(p)
  if target and target.scriptName==v:getScriptName() then return true end
  if tries<25 then position() end;return false
 end,function()
  local target=assert(RVInteriorAPI.getEntryEligibility(p));assert(ISVehicleMenu.getVehicleToInteractWith(p)==v)
  if not s.before[N.index] then s.before[N.index]=vehicleSnapshot(v) end
  local accepted,why=RVInteriorAPI.requestEnter(p,target);assert(accepted,why)
  wait('GUARDED_ENTRY',45,function()return RVInteriorAPI.getPlayerContext(p)~=nil end,function()
   local r=assert(RVInteriorAPI.getPlayerContext(p));local canonical=N.index<=4 and 'Base.NWNomadCompactIvory' or 'Base.NWNomadMotorhomeIvory'
   assert(r.vehicleName==canonical)
   if s.rooms[N.index] then assert(s.rooms[N.index]==r.interiorInstance,'Room rerolled') else
    for other,instance in pairs(s.rooms) do if (other<=4)==(N.index<=4) then assert(instance~=r.interiorInstance,'Two vehicles share a room') end end
    s.rooms[N.index]=r.interiorInstance
   end
   log('ROOM_OWNER',N.index,canonical,r.interiorInstance,v:getKeyId())
   wait('LOADED_NATIVE_POWER',35,function()
    local power=RVInteriorAPI.getPowerSnapshot(r);return power and power.freshness=='loaded' and power.reservePercent>0
   end,function()if done then done()else N.view()end end)
  end)
 end)
end
function N.geometry()
 local r,layout,x,y=room();local rows={};local beds=0;local light
 for dx=0,2 do for dy=0,layout.length-1 do
  local square=assert(getSquare(x+dx,y+dy,0));assert(square:getFloor() and square:getRoom() and not square:isOutside(),'Missing native enclosure')
  assert(getSquare(x+dx,y+dy,1):getFloor(),'Missing native roof')
  assert(square:getRoom():getName()==layout.room,'Wrong native room name')
  local objects=square:getObjects()
  for oi=0,objects:size()-1 do local o=objects:get(oi);local sprite=o:getSpriteName() or ''
   assert(not string.find(sprite,'television') and not string.find(sprite,'seating'),'Unexpected TV/chair')
   if o:getProperties():has(IsoFlagType.bed) then beds=beds+1 end
   if o:getProperties():get('container') then assert(o:getContainerCount()>0,'Declared storage has no native container '..sprite)end
   for ci=0,o:getContainerCount()-1 do local c=o:getContainerByIndex(ci)
    assert(c:getContentsWeight()<=c:getCapacity()+.0001,'Overfull native container')
    rows[#rows+1]={container=c,key=dx..':'..dy..':'..sprite..':'..ci}
    if c:getType()=='fridge' or c:getType()=='freezer' then assert(c:isPowered(),'Cold store unpowered') end
   end
  end
 end end
 assert(beds==2,'Incomplete native two-tile bed')
 for _,row in ipairs(layout.objects) do object(x+row[1],y+row[2],row[3]) end
 light=object(x,y,'lighting_indoor_01_10');assert(instanceof(light,'IsoLightSwitch'),'Red lamp is not a native light')
 log('RED_LAMP_OBSERVED',N.index,light:getRenderYOffset(),light:getPrimaryR(),light:getPrimaryG(),light:getPrimaryB(),light:isActivated(),light:canSwitchLight())
 assert(light:getPrimaryR()>light:getPrimaryG()*2 and light:getPrimaryR()>light:getPrimaryB()*2,'Lamp does not emit red light')
 assert(math.abs(light:getRenderYOffset()+2)<.01,'Lamp does not sit at the native crate height')
 assert(light:canSwitchLight(),'Lamp has no usable native power/bulb')
 local saved=state().stock[N.index];local snap={}
 for _,row in ipairs(rows) do snap[row.key]=itemSnapshot(row.container) end
 if saved then same(saved,snap,'room cargo')end
 log('NATIVE_ROOM_GEOMETRY',N.index,layout.length,#rows,beds,r.interiorInstance)
 return rows,light,x,y,layout
end
function N.runRoom(done)
 assert(not N.pending);local p=guard();local rows,light,x,y,layout=N.geometry();local index=0;local containerBaselines={}
 local function finish()
  local saved=state().stock[N.index];local snap={};for _,row in ipairs(rows) do snap[row.key]=itemSnapshot(row.container)end
  same(containerBaselines,snap,'native container contents after actions')
  if saved then same(saved,snap,'cold room cargo after actions')else state().stock[N.index]=snap end
  state().checked[N.index]=true;log('ROOM_ACTIONS_COMPLETE',N.index,#rows)
  if done then done()else N.view()end
 end
 local function lamp()
  local activated=light:isActivated();ISWorldObjectContextMenu.onToggleLight(nil,light,p:getPlayerNum())
  wait('NORMAL_LAMP_TOGGLE',30,function()return idle() and light:isActivated()~=activated end,function()
   ISWorldObjectContextMenu.onToggleLight(nil,light,p:getPlayerNum())
   wait('NORMAL_LAMP_RESTORE',30,function()return idle() and light:isActivated()==activated end,finish)
  end)
 end
 local function appliances()
  if N.index<=4 then lamp();return end
  local stove=object(x,y+2,'appliances_cooking_01_12');assert(instanceof(stove,'IsoStove') and stove:getContainer():isPowered(),'Native electric oven has no power')
  local activated=stove:Activated();ISWorldObjectContextMenu.onToggleStove(nil,stove,p:getPlayerNum())
  wait('NORMAL_OVEN_TOGGLE',30,function()return idle() and stove:Activated()~=activated end,function()
   ISWorldObjectContextMenu.onToggleStove(nil,stove,p:getPlayerNum())
   wait('NORMAL_OVEN_RESTORE',30,function()return idle() and stove:Activated()==activated end,lamp)
  end)
 end
 local function rest()
  local sprite=N.index<=4 and 'carpentry_02_78' or 'furniture_bedding_01_76';local bx=N.index<=4 and x or x+2
  ISWorldObjectContextMenu.onRest(object(bx,y+layout.length-1,sprite),p:getPlayerNum())
  wait('NATIVE_BED_REST',40,function()
   -- Native onRestPathFailed deliberately uses ISSitOnGround with this bed
   -- when the mattress has no furniture seat data. Do not require a chair pose.
   local bed=p:isSittingOnFurniture() and p:getSitOnFurnitureObject() or p:isSitOnGround() and p:getBed()
   if not bed or not bed:getProperties():has(IsoFlagType.bed) then return false end
   local square=bed:getSquare()
   if not square or square:getX()~=bx or square:getY()<y+layout.length-2 or square:getY()>y+layout.length-1 or square:getZ()~=0 then return false end
   local name=bed:getSpriteName()
   return N.index<=4 and (name=='carpentry_02_78' or name=='carpentry_02_79')
    or N.index>4 and (name=='furniture_bedding_01_76' or name=='furniture_bedding_01_77')
  end,function()
   log('REST_NATIVE_MODE',N.index,p:isSitOnGround() and 'ground_beside_selected_bed' or 'furniture')
   walk(getSquare(x+1,y,0),appliances,'GET_UP_AND_RETURN_AISLE')
  end)
 end
 local function nextRow()
  index=index+1;if index>#rows then rest();return end
  local row=rows[index];local c=row.container;assert(luautils.walkToContainer(c,p:getPlayerNum()),'Native container path rejected '..row.key)
  wait('CONTAINER_APPROACH_'..row.key,30,idle,function()
   local loot=getPlayerLoot(p:getPlayerNum());loot:refreshBackpacks();local shown=false
   for _,button in ipairs(loot.backpacks)do if button.inventory==c then shown=true end end
   assert(shown and p:getCurrentSquare():canReachTo(c:getParent():getSquare()),'Normal loot UI cannot reach '..row.key)
   containerBaselines[row.key]=itemSnapshot(c)
   local item=c:getItems():size()>0 and c:getItems():get(0) or nil;local temporary=not item
   local function withdraw()
    ISInventoryPaneContextMenu.onGrabItems({item},p:getPlayerNum())
    wait('NORMAL_WITHDRAW_'..row.key,30,function()return idle() and p:getInventory():contains(item)end,function()
     if temporary then p:getInventory():Remove(item);nextRow();return end
     ISInventoryPaneContextMenu.onMoveItemsTo({item},c,p:getPlayerNum())
     wait('NORMAL_RETURN_'..row.key,30,function()return idle() and c:contains(item)end,nextRow)
    end)
   end
   if temporary then
    item=assert(p:getInventory():AddItem('Base.Pencil'));log('TEMPORARY_FIXTURE_ITEM',N.index,row.key,item:getID())
    ISInventoryPaneContextMenu.onMoveItemsTo({item},c,p:getPlayerNum())
    wait('NORMAL_EMPTY_DEPOSIT_'..row.key,30,function()return idle() and c:contains(item)end,withdraw)
   else withdraw()end
  end)
 end
 walk(getSquare(x+1,y+layout.length-1,0),nextRow,'FULL_CENTRAL_AISLE')
end
local function returnLocation(v,returnX,returnY)
 local function matches(x,y)
  -- Native teleportTo may truncate fractional world coordinates. Match the
  -- actual safe exit tile, rather than demanding a floating-point centre.
  return math.floor(returnX)==math.floor(x) and math.floor(returnY)==math.floor(y)
 end
 local rear=v:getScript():getAreaById('TruckBed')
 if rear then local point=v:areaPositionWorld(rear);if matches(point:getX(),point:getY()) then return 'rear' end end
 -- The existing RV return intentionally permits an ordinary native side exit
 -- when rear placement is unavailable. Verify an exact native exit tile.
 for seat=0,v:getScript():getPassengerCount()-1 do
  local outside=v:getPassengerPosition(seat,'outside')
  if outside and not v:isExitBlocked(seat) then
   local areaId=outside:getArea();local x,y
   if areaId then
    local area=v:getScript():getAreaById(areaId)
    if area then local point=v:areaPositionWorld4PlayerInteract(area,Vector2.new());if point then x,y=point:getX(),point:getY() end end
   else
    local position=v:getPassengerPositionWorldPos(outside,Vector3f.new())
    x,y=position:x(),position:y()
   end
   if x and matches(x,y) then return 'native_side_'..seat end
  end
 end
 return nil
end
function N.exit(done)
 local p=guard();assert(not N.pending);local r=room();local s=state()
 local returned,recovered
 assert(RVInteriorAPI.on('RVInterior.transition','nomad.living_return',function(event)
  if event.playerId~=p:getOnlineID() or event.vehicleName~=r.vehicleName or event.interiorInstance~=r.interiorInstance then return end
  if event.phase=='exited' then
   findVehicles();local v=N.vehicles[N.index]
   returned={event=event,x=p:getX(),y=p:getY(),z=p:getZ()}
   if v and v:getId()==event.vehicleId then returned.location=returnLocation(v,returned.x,returned.y) end
   log('RETURN_NATIVE_EVENT_POSITION',N.index,returned.x,returned.y,returned.z)
  elseif event.phase=='exit_recovered' then recovered=true end
 end),'Return listener already owned');N.returnListener=true
 local ok,why=RVInteriorAPI.requestExit(p,r)
 if not ok then detachReturnListener();error(why) end
 wait('GUARDED_RETURN',50,function()
  assert(not recovered,'Native return recovered inside instead of completing')
  if not returned or RVInteriorAPI.getPlayerContext(p) or p:getVehicle() then return false end
  findVehicles();return N.vehicles[N.index]~=nil
 end,function()
  detachReturnListener()
  local v=currentVehicle();local now=vehicleSnapshot(v);assert(now.instance==s.rooms[N.index],'Exterior assignment changed')
  assert(returned.event.vehicleId==v:getId(),'Native completion belongs to another loaded vehicle')
  checkVehicle(s.before[N.index],now,true);same(s.oldPools,oldPools(),'unrelated allocations')
  assert(returned.location,'Native completion position does not match an actual owned exit tile')
  local square=p:getCurrentSquare()
  assert(square and square:getFloor() and square:isFree(false) and math.floor(p:getZ())==math.floor(v:getZ()),'Native return is not a safe exterior floor')
  -- Certify the exact native tile at the event. Subsequent collision settling
  -- can cross its edge (Run54: Y 9941.994141 beside side-exit tile 9942).
  -- Independently bound settlement to one tile and require a safe floor above;
  -- nearby placement alone never substitutes for the exact native event proof.
  local dx,dy=p:getX()-returned.x,p:getY()-returned.y
  assert(dx*dx+dy*dy<=1 and math.floor(returned.z)==math.floor(p:getZ()),'Player moved more than one tile after native completion')
  log('RETURN_TARGET_CONFIRMED',N.index,r.vehicleName,r.interiorInstance,returned.event.vehicleId,returned.location,p:getX(),p:getY())
  s.saved[N.index]=now;log('RETURN_PARTS_CARGO_KEYS_POWER',N.index,now.instance,now.battery)
  if done then done()else hide();setGameSpeed(0)end
 end)
end
function N.all()
 guard();assert(not N.pending and not N.running);N.running=true
 local function nextVehicle()
  local index=N.index+1
  if index>8 then
   local s=state();for i=1,8 do assert(s.checked[i] and s.saved[i])end
   s.coldReady=true;N.running=false;log('ALL_EIGHT_READY_FOR_COLD_RESTART');hide();setGameSpeed(0);return
  end
  N.enter(index,function()N.runRoom(function()N.exit(nextVehicle)end)end)
 end
 N.enter(1,function()N.runRoom(function()N.exit(nextVehicle)end)end)
end
Events.OnGameStart.Add(function()
 local p=guard();p:setGodMod(true);p:setUnlimitedCarry(true);p:setTimedActionInstantCheat(false)
 assert(not p:getVehicle() and not RVInteriorAPI.getPlayerContext(p),'Start outside in the disposable clone')
 p:teleportTo(10820.5,9947.5,0)
 wait('LOAD_OWNED_FIXTURES',45,function()
  findVehicles();for i=1,8 do if not N.vehicles[i]then return false end end;return true
 end,function()
  local s=p:getModData().nwNomadLiving
  if not s then
   s={rooms={},before={},saved={},stock={},checked={},oldPools=oldPools()};p:getModData().nwNomadLiving=s
   local pools,records=0,0
   for _,pool in pairs(s.oldPools)do pools=pools+1;for _ in pairs(pool.interiorData or {})do records=records+1 end end
   log('UNRELATED_ALLOCATION_BASELINE',pools,records)
   for i,v in ipairs(N.vehicles) do
    assert(v:getScriptName()=='Base.'..names[i] and v:getPartCount()==37,'Wrong fixture/part count')
    assert(not v:getModData().rvInterior or not v:getModData().rvInterior.interiorInstance,'Source has allocated Nomad rooms')
    local door=v:getPartById('DoorRear'):getDoor();door:setOpen(false);door:setLocked(false)
    log('FIXTURE_SETUP',i,v:getScriptName(),v:getBatteryCharge())
   end
   log('READY','Normal rear entry/actions only; fixture positioning and temporary pencils are explicit setup')
  else
   assert(s.coldReady,'Warm trial did not reach its save boundary')
   same(s.oldPools,oldPools(),'cold unrelated allocations')
   for i=1,8 do N.index=i;local now=vehicleSnapshot(currentVehicle());checkVehicle(assert(s.saved[i]),now,false);assert(now.instance==s.rooms[i]);log('COLD_EXTERIOR_PASS',i,now.instance,now.battery)end
   s.checked={};s.coldReady=false;log('COLD_READY','Repeat all rooms and normal return')
  end
  N.index=1;hide();setGameSpeed(0)
 end)
end)
NWNomadLiving=N
