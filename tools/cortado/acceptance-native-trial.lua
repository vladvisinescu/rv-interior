-- One disposable SP acceptance session; never package this diagnostic.
if isClient() or isServer() then return end
local WORLD='RVInteriorRepair_CortadoAcceptance_20261028_Run69'
local TAG='CortadoAcceptance69'
local S={};CortadoAcceptance=S
local function log(...) print('CORTADO_ACCEPT',...) end
local function guard()
 assert(getWorld():getWorld()==WORLD,'Wrong acceptance world')
 return assert(getPlayer())
end
local function state()
 local md=guard():getModData();md[TAG]=md[TAG] or {};return md[TAG]
end
function S.resume()
 guard();local c=UIManager.getDebugConsole()
 if c then
  for i=0,getNumClassFields(c)-1 do local f=getClassField(c,i)
   if f:getName()=='commandLine' then getClassFieldVal(c,f):unfocus();break end
  end
  c:setVisible(false)
 end
 setGameSpeed(1)
end
local function wait(label,seconds,ready,done)
 assert(not S.pending,'A check is already pending')
 local p=guard();local began=getTimestampMs();local ended=false;local tick
 local function stop(reason)
  if ended then return end;ended=true;Events.OnTick.Remove(tick);S.pending=nil
  if S.returnListener then NomadWheelsAPI.off('NomadWheels.transition','cortado.acceptance69');S.returnListener=nil end
  if getWorld():getWorld()==WORLD and getPlayer()==p then setGameSpeed(0) end
  if reason then log('CHECK_FAILED',label,reason) end
 end
 tick=function()
  if ended then return end
  if getWorld():getWorld()~=WORLD or getPlayer()~=p then stop('context changed');return end
  if getTimestampMs()-began>seconds*1000 then stop('wall timeout');return end
  local ok,result=pcall(ready)
  if not ok then stop(tostring(result));return end
  if result then
   stop();local worked,err=pcall(done)
   if not worked then log('CHECK_FAILED',label,tostring(err));setGameSpeed(0) end
  end
 end
 S.pending=tick;Events.OnTick.Add(tick);S.resume()
end
local function items(container)
 local result={};local all=container:getItems()
 for i=0,all:size()-1 do local item=all:get(i)
  result[tostring(item:getID())]={kind=item:getFullType(),condition=item:getCondition()}
 end
 return result
end
local function equal(a,b)
 if type(a)~=type(b) then return false end
 if type(a)~='table' then return a==b end
 for k,v in pairs(a) do if not equal(v,b[k]) then return false end end
 for k in pairs(b) do if a[k]==nil then return false end end
 return true
end
local function findVehicle()
 for _,v in ipairs(RVInterior.getLoadedVehicles()) do
  if v:getModData().cortadoAcceptanceFixture==TAG then
   assert(v:getScriptName()=='Base.Cortado65Nightcap','Wrong marked vehicle')
   S.vehicle=v;return v
  end
 end
end
local function exterior(v)
 local result={key=v:getKeyId(),script=v:getScriptName(),battery=v:getBatteryCharge(),parts={},cargo={}}
 for i=0,v:getPartCount()-1 do local part=v:getPartByIndex(i);local item=part:getInventoryItem()
  result.parts[part:getId()]={item=item and item:getID() or false,kind=item and item:getFullType() or false,condition=part:getCondition()}
  local c=part:getItemContainer();if c then result.cargo[part:getId()]=items(c) end
 end
 return result
end
local function roomRecord()
 local s=state();return assert(ModData.get('rvInteriorMod').interiors[s.room.vehicleName].interiorData[s.room.interiorInstance])
end
local function roomContents()
 local s=state();local at=RVInterior.getInteriorCoordinates(s.room.vehicleName,s.room.interiorInstance)
 local result={};local fridge
 for x=at.x-2,at.x+2 do for y=at.y-4,at.y+5 do
  local square=getSquare(x,y,at.z)
  if square then for i=0,square:getObjects():size()-1 do local o=square:getObjects():get(i)
   for j=0,o:getContainerCount()-1 do local c=o:getContainerByIndex(j)
    local key=x..','..y..','..at.z..':'..tostring(o:getSpriteName())..':'..j
    assert(not result[key],'Duplicate room container identity');result[key]=items(c)
    if c:getType()=='fridge' then fridge=c end
   end
  end end
 end end
 return result,fridge
end
function S.prepare()
 local p=guard();assert(not state().phase and not p:getVehicle() and not NomadWheelsAPI.getPlayerContext(p))
 for x=10625,10635 do for y=9939,9947 do
  local q=getSquare(x,y,0);assert(q and q:isOutside() and q:isFree(false),'Fixture pad not clear')
 end end
 for _,v in ipairs(RVInterior.getLoadedVehicles()) do
  assert(math.abs(v:getX()-10630)>10 or math.abs(v:getY()-9943)>10,'Existing vehicle near fixture pad')
 end
 local v=assert(addVehicleDebug('Base.Cortado65Nightcap',IsoDirections.E,nil,getSquare(10630,9943,0)))
 S.vehicle=v;v:getModData().cortadoAcceptanceFixture=TAG;v:repair();v:setRust(0);v:setTrunkLocked(false)
 for i=0,v:getPartCount()-1 do local part=v:getPartByIndex(i)
  if part:getDoor() then part:getDoor():setLocked(false) end
 end
 assert(p:getInventory():AddItem(v:createVehicleKey()))
 local cargo=assert(v:getPartById('TruckBed'):getItemContainer())
 assert(cargo:AddItem('Base.Bandage'));assert(cargo:AddItem('Base.Hammer'))
 local s=state();s.phase='fixture';s.before=exterior(v)
 log('FACTORY_READY',v:getScriptName(),s.before.key,v:getX(),v:getY(),'no_manual_injected=true')
 setGameSpeed(0)
end
function S.enter()
 local p=guard();local s=state();local v=assert(findVehicle(),'Owned exterior unloaded')
 assert(not S.pending and not p:getVehicle() and not NomadWheelsAPI.getPlayerContext(p))
 local point=v:areaPositionWorld(v:getScript():getAreaById('TruckBed'));local tries=0
 local function position()
  p:teleportTo(point:getX()+(tries%5-2)*.35,point:getY()+(math.floor(tries/5)-2)*.35,0)
  p:faceLocation(v:getX(),v:getY());tries=tries+1
 end
 position()
 wait('REAR_ELIGIBILITY',20,function()
  local target=NomadWheelsAPI.getEntryEligibility(p)
  if target and target.scriptName==v:getScriptName() then return true end
  if tries<25 then position() end;return false
 end,function()
  local target=assert(NomadWheelsAPI.getEntryEligibility(p));assert(ISVehicleMenu.getVehicleToInteractWith(p)==v)
  local accepted,why=NomadWheelsAPI.requestEnter(p,target);assert(accepted,why)
  wait('OWNED_ROOM_LOADED',45,function()
   local r=NomadWheelsAPI.getPlayerContext(p);if not r then return false end
   local power=NomadWheelsAPI.getPowerSnapshot(r)
   return power and power.freshness=='loaded' and power.reservePercent>0
  end,function()
   local r=assert(NomadWheelsAPI.getPlayerContext(p));assert(r.vehicleName=='Base.Trailercamperscamp')
   if s.room then assert(equal(s.room,{vehicleName=r.vehicleName,interiorInstance=r.interiorInstance}),'Room rerolled') end
   s.room={vehicleName=r.vehicleName,interiorInstance=r.interiorInstance}
   local _,fridge=roomContents();assert(fridge,'Cortado fridge not present')
   if not s.roomBefore then
    assert(fridge:AddItem('Base.Bandage'));assert(fridge:AddItem('Base.Hammer'))
    s.roomBefore=roomContents();s.roomPower=NomadWheelsAPI.getPowerSnapshot(r).reservePercent
    local record=roomRecord();s.roomScript=record.vehicleScript;s.roomFurniture=record.cortadoFurnitureVersion
    assert(s.roomScript==s.before.script and s.roomFurniture==1,'Room finishing/identity not committed')
    s.phase='inside_cold_ready'
   else assert(equal(s.roomBefore,roomContents()),'Room inventory changed on re-entry') end
   log('INSIDE_COLD_READY',s.room.vehicleName,s.room.interiorInstance,s.roomScript,s.roomFurniture,s.roomPower,p:getX(),p:getY())
   for place,contents in pairs(s.roomBefore) do for id,item in pairs(contents) do log('ROOM_ITEM_BEFORE',place,id,item.kind,item.condition) end end
   for id,part in pairs(s.before.parts) do log('PART_BEFORE',id,part.item,part.kind,part.condition) end
   for place,contents in pairs(s.before.cargo) do for id,item in pairs(contents) do log('CARGO_BEFORE',place,id,item.kind,item.condition) end end
   setGameSpeed(0)
  end)
 end)
end
function S.checkInside()
 local p=guard();local s=state();assert(s.phase=='inside_cold_ready','No saved occupied baseline')
 local r=assert(NomadWheelsAPI.getPlayerContext(p),'Player did not reload inside')
 assert(r.vehicleName==s.room.vehicleName and r.interiorInstance==s.room.interiorInstance,'Occupied room changed')
 assert(equal(s.roomBefore,roomContents()),'Room container items changed across cold restart')
 local record=roomRecord();assert(record.vehicleScript==s.roomScript and record.cortadoFurnitureVersion==s.roomFurniture)
 local power=NomadWheelsAPI.getPowerSnapshot(r);assert(power.freshness=='loaded' and power.reservePercent>0 and power.reservePercent<=s.roomPower+1)
 s.coldInsidePassed=true;log('OCCUPIED_COLD_PASS',r.vehicleName,r.interiorInstance,p:getX(),p:getY(),power.reservePercent)
 for place,contents in pairs(roomContents()) do for id,item in pairs(contents) do log('ROOM_ITEM_AFTER',place,id,item.kind,item.condition) end end
 setGameSpeed(0)
end
function S.leave()
 local p=guard();local s=state();assert(s.coldInsidePassed and not S.pending)
 S.returned=nil
 assert(NomadWheelsAPI.on('NomadWheels.transition','cortado.acceptance69',function(e)
  if e.playerId==p:getOnlineID() and e.vehicleName==s.room.vehicleName and e.interiorInstance==s.room.interiorInstance then
   if e.phase=='exited' or e.phase=='exit_recovered' then S.returned=e.phase;log('RETURN_EVENT',e.phase,e.vehicleId,p:getX(),p:getY()) end
  end
 end))
 S.returnListener=true
 local accepted,why=NomadWheelsAPI.requestExit(p,s.room);assert(accepted,why)
 wait('OWNED_RETURN',50,function()
  return S.returned and not NomadWheelsAPI.getPlayerContext(p) and findVehicle()~=nil
 end,function()
  NomadWheelsAPI.off('NomadWheels.transition','cortado.acceptance69')
  assert(S.returned=='exited','Return recovered instead of exiting')
  local v=assert(findVehicle());local now=exterior(v)
  assert(now.key==s.before.key and now.script==s.before.script and equal(now.parts,s.before.parts) and equal(now.cargo,s.before.cargo),'Exterior state changed')
  assert(v:getModData().rvInterior.interiorInstance==s.room.interiorInstance,'Exterior assignment changed')
  assert(p:getInventory():haveThisKeyId(now.key),'Native key missing')
  assert(now.battery>0 and now.battery<=s.before.battery+.0001,'Invalid battery continuity')
  local q=p:getCurrentSquare();assert(q and q:getFloor() and q:isFree(false),'Unsafe exterior return')
  s.phase='returned';log('OWNED_PERSISTENCE_PASS',s.room.vehicleName,s.room.interiorInstance,now.key,now.battery,'parts_cargo_key_preserved=true')
  for id,part in pairs(now.parts) do log('PART_AFTER',id,part.item,part.kind,part.condition) end
  for place,contents in pairs(now.cargo) do for id,item in pairs(contents) do log('CARGO_AFTER',place,id,item.kind,item.condition) end end
  setGameSpeed(0)
 end)
end
function S.locations()
 local p=guard();assert(state().phase=='returned' and not p:getVehicle())
 local buildings=getWorld():getMetaGrid():getBuildings();local result={}
 assert(buildings:size()<100000,'Unexpected meta-grid size')
 for i=0,buildings:size()-1 do local rooms=buildings:get(i):getRooms()
  for j=0,rooms:size()-1 do local r=rooms:get(j);local name=r:getName()
   if r:getZ()==0 and (name=='bookstore' or name=='mechanic' or name=='post' or name=='postoffice') then
    result[#result+1]={name=name,x=r:getX(),y=r:getY(),w=r:getW(),h=r:getH(),distance=(r:getX()-10670)^2+(r:getY()-9943)^2}
   end
  end
 end
 table.sort(result,function(a,b)return a.distance<b.distance end);S.rooms=result
 for i=1,math.min(12,#result) do local r=result[i];log('LOOT_LOCATION',i,r.name,r.x,r.y,r.w,r.h) end
 setGameSpeed(0)
end
function S.travel(index)
 local p=guard();assert(state().phase=='returned' and not p:getVehicle() and not NomadWheelsAPI.getPlayerContext(p))
 local r=assert(S.rooms and S.rooms[index]);assert(index<=12,'Bounded nearest-room survey')
 S.lootRoom=r;p:teleportTo(r.x+math.floor(r.w/2),r.y+math.floor(r.h/2),0)
 local began=getTimestampMs()
 wait('LOOT_ROOM_STREAMING',20,function()return getTimestampMs()-began>=8000 and getSquare(r.x,r.y,0)~=nil end,function()
  log('LOOT_ROOM_READY',index,r.name,r.x,r.y);setGameSpeed(0)
 end)
end
function S.fillLoot()
 local p=guard();local s=state();local r=assert(S.lootRoom);assert(not S.pending)
 assert(math.abs(p:getX()-r.x)<=r.w+5 and math.abs(p:getY()-r.y)<=r.h+5,'Player outside surveyed room')
 assert(r.w*r.h<=10000,'Room scan too large');s.lootFilled=s.lootFilled or 0
 for x=r.x,r.x+r.w-1 do for y=r.y,r.y+r.h-1 do
  local q=getSquare(x,y,0);local room=q and q:getRoom()
  if room and room:getName()==r.name then for i=0,q:getObjects():size()-1 do local o=q:getObjects():get(i)
   for j=0,o:getContainerCount()-1 do local c=o:getContainerByIndex(j)
    if not s.lootFound and s.lootFilled<120 and not c:isExplored() and c:getItems():size()==0 then
     s.lootFilled=s.lootFilled+1;log('NATIVE_FIRST_FILL',s.lootFilled,r.name,x,y,c:getType(),o:getSpriteName())
     -- Exactly the vanilla SP inventory-page first-open path; actual untouched
     -- world container, no reset/reroll, table/weight/RNG or item injection.
     ItemPicker.fillContainer(c,p);c:setExplored(true)
     local all=c:getItems()
     for k=0,all:size()-1 do local item=all:get(k)
      if item:getFullType()=='Base.CortadoBodyworkManual' then
       s.lootFound={x=x,y=y,kind=item:getFullType(),id=item:getID(),container=c:getType(),room=r.name,filled=s.lootFilled}
       log('NATURAL_MANUAL_FOUND',x,y,item:getID(),c:getType(),r.name,s.lootFilled);S.foundContainer=c
      end
     end
    end
   end
  end end
 end end
 log('LOOT_SURVEY',s.lootFilled,s.lootFound and 'FOUND' or 'NOT_OBSERVED');setGameSpeed(0)
end
local initialized=false
Events.OnGameStart.Add(function()
 if getWorld():getWorld()~=WORLD or initialized then return end;initialized=true
 local p=guard();p:setGodMod(true)
 if state().phase then log('RELOADED_PHASE',state().phase,p:getX(),p:getY());setGameSpeed(0);return end
 if p:getVehicle() then p:getVehicle():exit(p) end
 p:teleportTo(10670,9943,0);local began=getTimestampMs()
 wait('FRESH_PAD_STREAMING',20,function()return getTimestampMs()-began>=8000 end,S.prepare)
end)
log('CONTROLS','native grave console; T=CortadoAcceptance; T.enter(); restart inside; T.checkInside(); T.leave(); T.locations(); T.travel(n); T.fillLoot(); never hot-reload')
