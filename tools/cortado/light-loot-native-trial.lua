-- Historical one-shot Run70 follow-up. Never package or hot-reload this helper.
if isClient() or isServer() then return end
local WORLD='RVInteriorRepair_CortadoLightLoot_20261028_Run70'
local TAG='CortadoLightLoot70'
local S={};CortadoLightLoot=S
local function log(...) print('CORTADO_FOLLOW',...) end
local function guard()
 assert(getWorld():getWorld()==WORLD,'Wrong follow-up world');return assert(getPlayer())
end
local function state()local md=guard():getModData();md[TAG]=md[TAG] or {};return md[TAG] end
function S.resume()
 guard();local c=UIManager.getDebugConsole()
 if c then for i=0,getNumClassFields(c)-1 do local f=getClassField(c,i)
  if f:getName()=='commandLine' then getClassFieldVal(c,f):unfocus();break end
 end;c:setVisible(false) end
 setGameSpeed(1)
end
local function wait(label,seconds,ready,done)
 assert(not S.pending,'Another check is pending');local p=guard();local began=getTimestampMs();local ended=false;local tick
 local function stop(reason)
  if ended then return end;ended=true;Events.OnTick.Remove(tick);S.pending=nil
  if getWorld():getWorld()==WORLD and getPlayer()==p then setGameSpeed(0) end
  if reason then log('CHECK_FAILED',label,reason) end
 end
 tick=function()
  if ended then return end
  if getWorld():getWorld()~=WORLD or getPlayer()~=p then stop('context changed');return end
  if getTimestampMs()-began>seconds*1000 then stop('wall timeout');return end
  local ok,result=pcall(ready);if not ok then stop(tostring(result));return end
  if result then stop();local worked,err=pcall(done);if not worked then log('CHECK_FAILED',label,tostring(err)) end end
 end
 S.pending=tick;Events.OnTick.Add(tick);S.resume()
end
local function equal(a,b)
 if type(a)~=type(b) then return false end;if type(a)~='table' then return a==b end
 for k,v in pairs(a) do if not equal(v,b[k]) then return false end end
 for k in pairs(b) do if a[k]==nil then return false end end;return true
end
local function items(c)
 local out={};local a=c:getItems();for i=0,a:size()-1 do local b=a:get(i)
  out[tostring(b:getID())]={kind=b:getFullType(),condition=b:getCondition()}
 end;return out
end
local function vehicle()
 for _,v in ipairs(RVInterior.getLoadedVehicles()) do
  if v:getModData().cortadoAcceptanceFixture=='CortadoAcceptance69' then
   assert(v:getScriptName()=='Base.Cortado65Nightcap' and v:getKeyId()==30332772,'Wrong marked Cortado');S.vehicle=v;return v
  end
 end
end
local function exterior(v)
 local out={parts={},cargo={}}
 for i=0,v:getPartCount()-1 do local a=v:getPartByIndex(i);local b=a:getInventoryItem()
  out.parts[a:getId()]={id=b and b:getID() or false,kind=b and b:getFullType() or false,condition=a:getCondition()}
  if a:getItemContainer() then out.cargo[a:getId()]=items(a:getItemContainer()) end
 end;return out
end
local function roomScan(fn)
 local p=guard();local r=assert(NomadWheelsAPI.getPlayerContext(p));local at=RVInterior.getInteriorCoordinates(r.vehicleName,r.interiorInstance)
 for x=at.x-2,at.x+2 do for y=at.y-4,at.y+5 do local q=getSquare(x,y,at.z)
  if q then local a=q:getObjects();for i=0,a:size()-1 do fn(a:get(i),q,i) end end
 end end;return r
end
local function roomItems()
 local out={};roomScan(function(o,q)
  for j=0,o:getContainerCount()-1 do out[q:getX()..','..q:getY()..':'..tostring(o:getSpriteName())..':'..j]=items(o:getContainerByIndex(j)) end
 end);return out
end
function S.lights()
 S.switches={};local r=roomScan(function(o,q,i)
  if instanceof(o,'IsoLightSwitch') then
   S.switches[#S.switches+1]=o;log('ROOM_SWITCH',#S.switches,q:getX(),q:getY(),i,o:isActivated(),q:haveElectricity())
  end
 end)
 local power=NomadWheelsAPI.getPowerSnapshot(r);log('ROOM_LIGHT_SURVEY',#S.switches,power.freshness,power.reservePercent)
 setGameSpeed(0)
end
function S.toggle(index)
 local p=guard();local o=assert(S.switches and S.switches[index]);local before=o:isActivated()
 ISWorldObjectContextMenu.onToggleLight({},o,p:getPlayerNum())
 wait('ORDINARY_SWITCH_ACTION',25,function()return o:isActivated()~=before end,function()
  log('ORDINARY_SWITCH_PASS',index,before,o:isActivated(),o:getSquare():haveElectricity());state().lightActionPassed=true
 end)
end
function S.enter()
 local p=guard();local s=state();local v=assert(vehicle(),'Owned Cortado not streamed')
 assert(not p:getVehicle() and not NomadWheelsAPI.getPlayerContext(p));s.exteriorBefore=exterior(v);s.batteryBefore=v:getBatteryCharge()
 local at=v:areaPositionWorld(v:getScript():getAreaById('TruckBed'));local tries=0
 wait('REAR_ELIGIBILITY',20,function()
  local target=NomadWheelsAPI.getEntryEligibility(p);if target and target.scriptName==v:getScriptName() then return true end
  if tries<25 then p:teleportTo(at:getX()+(tries%5-2)*.35,at:getY()+(math.floor(tries/5)-2)*.35,0);p:faceLocation(v:getX(),v:getY());tries=tries+1 end
  return false
 end,function()
  local target=assert(NomadWheelsAPI.getEntryEligibility(p));assert(ISVehicleMenu.getVehicleToInteractWith(p)==v)
  local ok,why=NomadWheelsAPI.requestEnter(p,target);assert(ok,why);local began=getTimestampMs()
  wait('OWNED_ROOM_SETTLED',45,function()
   local r=NomadWheelsAPI.getPlayerContext(p);if not r or getTimestampMs()-began<8000 then return false end
   local power=NomadWheelsAPI.getPowerSnapshot(r);return power and power.freshness=='loaded' and power.reservePercent>0
  end,function()
   local r=assert(NomadWheelsAPI.getPlayerContext(p));assert(r.vehicleName=='Base.Trailercamperscamp' and r.interiorInstance==1)
   s.phase='inside';log('EXISTING_ROOM_ENTERED',r.vehicleName,r.interiorInstance,p:getX(),p:getY());S.lights()
  end)
 end)
end
function S.baseline()
 local s=state();assert(s.lightActionPassed,'Ordinary switch action not passed');s.roomBefore=roomItems();s.switchBefore={}
 roomScan(function(o,q)if instanceof(o,'IsoLightSwitch') then s.switchBefore[q:getX()..','..q:getY()]=o:isActivated() end end)
 s.phase='cold_ready';log('COLD_READY','initialized room/vehicle containers; no injected items');setGameSpeed(0)
end
function S.checkCold()
 local s=state();assert(s.phase=='cold_ready');local r=assert(NomadWheelsAPI.getPlayerContext(guard()))
 assert(r.vehicleName=='Base.Trailercamperscamp' and r.interiorInstance==1);assert(equal(s.roomBefore,roomItems()),'Room contents changed')
 local switches={};roomScan(function(o,q)if instanceof(o,'IsoLightSwitch') then switches[q:getX()..','..q:getY()]=o:isActivated() end end)
 assert(equal(s.switchBefore,switches),'Switch state changed');local power=NomadWheelsAPI.getPowerSnapshot(r)
 assert(power.freshness=='loaded' and power.reservePercent>0);s.coldPassed=true
 log('OCCUPIED_COLD_PASS','exact initialized room contents and switch state',power.reservePercent);setGameSpeed(0)
end
function S.leave()
 local p=guard();local s=state();assert(s.coldPassed);local r=assert(NomadWheelsAPI.getPlayerContext(p))
 local ok,why=NomadWheelsAPI.requestExit(p,r);assert(ok,why);local began=getTimestampMs()
 wait('RETURN_SETTLED',50,function()return getTimestampMs()-began>8000 and not NomadWheelsAPI.getPlayerContext(p) and vehicle()~=nil end,function()
  local v=assert(vehicle());assert(equal(s.exteriorBefore,exterior(v)),'Initialized vehicle inventory/parts changed')
  assert(v:getModData().rvInterior.interiorInstance==1 and p:getInventory():haveThisKeyId(v:getKeyId()))
  assert(v:getBatteryCharge()>0 and v:getBatteryCharge()<=s.batteryBefore+.0001)
  s.phase='returned';log('EXACT_RETURN_PASS',v:getKeyId(),v:getBatteryCharge(),p:getVehicle()==v)
 end)
end
function S.locations()
 local p=guard();assert(state().phase=='returned' and not p:getVehicle());local a=getWorld():getMetaGrid():getBuildings();assert(a:size()<100000)
 local out={};for i=0,a:size()-1 do local rooms=a:get(i):getRooms();for j=0,rooms:size()-1 do local r=rooms:get(j)
  if r:getZ()==0 and r:getName()=='bookstore' then out[#out+1]={x=r:getX(),y=r:getY(),w=r:getW(),h=r:getH(),name=r:getName(),distance=(r:getX()-10670)^2+(r:getY()-9943)^2} end
 end end
 table.sort(out,function(a,b)return a.distance<b.distance end);S.rooms=out
 for i=1,math.min(#out,12) do local r=out[i];log('BOOKSTORE_LOCATION',i,r.x,r.y,r.w,r.h) end;setGameSpeed(0)
end
function S.travel(index)
 local p=guard();assert(state().phase=='returned' and not p:getVehicle() and not NomadWheelsAPI.getPlayerContext(p));assert(index<=12)
 local r=assert(S.rooms and S.rooms[index]);S.lootRoom=r;p:teleportTo(r.x+math.floor(r.w/2),r.y+math.floor(r.h/2),0);local began=getTimestampMs()
 wait('SHOP_STREAMING',25,function()return getTimestampMs()-began>8000 and getSquare(r.x,r.y,0)~=nil end,function()log('SHOP_READY',index,r.x,r.y) end)
end
function S.scan()
 local p=guard();local r=assert(S.lootRoom);assert(r.w*r.h<=10000 and math.abs(p:getX()-r.x)<r.w+5 and math.abs(p:getY()-r.y)<r.h+5)
 local s=state();s.reads=s.reads or {};local containers,itemsRead=0,0
 for x=r.x,r.x+r.w-1 do for y=r.y,r.y+r.h-1 do local q=getSquare(x,y,0)
  if q and q:getRoom() and q:getRoom():getName()==r.name then for i=0,q:getObjects():size()-1 do local o=q:getObjects():get(i)
   for j=0,o:getContainerCount()-1 do local c=o:getContainerByIndex(j);local key=x..','..y..':'..tostring(o:getSpriteName())..':'..j
    if not s.reads[key] then
     local count=0;for _ in pairs(s.reads) do count=count+1 end;assert(count<1200,'Read-only survey bound reached')
     s.reads[key]=true;containers=containers+1;local all=c:getItems();itemsRead=itemsRead+all:size()
     for k=0,all:size()-1 do local b=all:get(k);if b:getFullType()=='Base.CortadoBodyworkManual' then
      s.found={x=x,y=y,id=b:getID(),place=key};S.foundContainer=c;S.foundItem=b;log('NATURAL_MANUAL_FOUND',key,b:getID(),c:isExplored())
     end end
    end
   end
  end end
 end end
 log('READ_ONLY_SURVEY',r.x,r.y,containers,itemsRead,s.found and 'FOUND' or 'NOT_OBSERVED');setGameSpeed(0)
end
local initialized=false
Events.OnGameStart.Add(function()
 if getWorld():getWorld()~=WORLD or initialized then return end;initialized=true;local p=guard();p:setGodMod(true)
 if state().phase then log('RELOADED_PHASE',state().phase,p:getX(),p:getY());setGameSpeed(0);return end
 if p:getVehicle() then p:getVehicle():exit(p) end;p:teleportTo(10640,9943,0);local began=getTimestampMs()
 wait('OWNED_CORTADO_STREAMING',25,function()return getTimestampMs()-began>8000 and vehicle()~=nil end,function()
  state().phase='ready';log('OWNED_CORTADO_READY',S.vehicle:getKeyId(),'no inventory injection; source Run69 copied')
 end)
end)
