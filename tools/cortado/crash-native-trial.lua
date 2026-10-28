-- One disposable Mac SP study. Factory prep only; native driving/input/damage.
if isClient() or isServer() then return end
local WORLD='RVInteriorRepair_CortadoCrash_20261028_Run68'
local C={};CortadoCrash=C
local function log(...) print('CORTADO_CRASH',...) end
local function player()
 assert(getWorld():getWorld()==WORLD,'Wrong crash world')
 return assert(getPlayer())
end
local function console(focus)
 local c=UIManager.getDebugConsole();if not c then return end
 for i=0,getNumClassFields(c)-1 do
  local f=getClassField(c,i)
  if f:getName()=='commandLine' then
   local e=getClassFieldVal(c,f)
   if focus then e:focus() else e:unfocus() end
   break
  end
 end
 c:setVisible(focus)
end
local function clear(x,y,length)
 for d=-5,length+5 do for w=-4,4 do
  local q=getSquare(x+d,y+w,0)
  if not q or not q:isOutside() or not q:isFree(false) then return false end
  for _,off in ipairs({{1,0},{0,1}}) do
   local n=getSquare(x+d+off[1],y+w+off[2],0)
   if not n or q:isBlockedTo(n) or q:isWindowTo(n) then return false end
  end
 end end
 for _,v in ipairs(RVInterior.getLoadedVehicles()) do
  if v:getX()>x-12 and v:getX()<x+length+12 and math.abs(v:getY()-y)<10 then return false end
 end
 return true
end
local function snapshot(label)
 local v=assert(C.vehicle);local result={}
 for i=0,v:getPartCount()-1 do
  local part=v:getPartByIndex(i);local item=part:getInventoryItem();local window=part:getWindow()
  result[part:getId()]=part:getCondition()
  log('PART',label,part:getId(),part:getCondition(),item and item:getID() or 'missing',
   window and window:isDestroyed() or false)
 end
 log('STATE',label,v:getX(),v:getY(),v:getCurrentSpeedKmHour(),player():isGodMod(),
  v:getScriptName(),v:getId())
 return result
end
function C.prepare()
 local p=player();assert(not p:getVehicle() and not C.vehicle,'Fresh outside fixture required')
 local x,y,length
 for _,distance in ipairs({140,120,100,80}) do
  for _,yy in ipairs({9943,9940,9937,9946,9950,9933}) do
   for _,xx in ipairs(C.origins or {10630,10640,10650}) do
    if not x and clear(xx,yy,distance) then x,y,length=xx,yy,distance end
   end
  end
  if x then break end
 end
 assert(x,'No clear loaded longer approach; no fixture created')
 local v=assert(addVehicleDebug('Base.Cortado65Nightcap',IsoDirections.E,nil,getSquare(x,y,0)))
 C.vehicle=v;C.x=x;C.y=y;C.length=length
 v:getModData().cortadoCrashFixture=true;v:repair();v:setRust(0)
 v:getPartById('DoorFrontLeft'):getDoor():setLocked(false)
 assert(p:getInventory():AddItem(assert(v:createVehicleKey())))
 local ticks=0;local began=getTimestampMs();local align;local aligned=false
 local function endAlignment(reason)
  aligned=true
  Events.OnTick.Remove(align)
  if getWorld():getWorld()==WORLD and getPlayer()==p then
   v:setPhysicsActive(true,true);console(false);setGameSpeed(0)
  end
  if reason then log('SETUP_ERROR',reason) end
 end
 align=function()
  if aligned then return end
  if getWorld():getWorld()~=WORLD or getPlayer()~=p then
   endAlignment('Context changed during alignment');return
  end
  if getTimestampMs()-began>20000 then endAlignment('Alignment wall timeout');return end
  local ok,err=pcall(function()
   ticks=ticks+1
   if ticks<=90 then v:setPhysicsActive(false,false);v:setAngles(0,90,0);return end
   if ticks==91 then v:setPhysicsActive(true,true);return end
   if ticks<150 then return end
   aligned=true
   Events.OnTick.Remove(align)
   local f=v:getForwardVector(Vector3f.new())
   log('ALIGNED',f:x(),f:y(),f:z(),v:getAngleY())
   assert(f:x()>.999 and math.abs(f:z())<.015,'Cardinal alignment did not survive native settling')
   C.dx=f:x();C.dy=f:z()
   local target=assert(addVehicleDebug('Base.StepVan',IsoDirections.W,nil,getSquare(x+length,y,0)))
   target:getModData().cortadoCrashObstacle=true;target:repair();C.obstacle=target
   local at=v:areaPositionWorld(v:getScript():getAreaById('SeatFrontLeft'))
   p:teleportTo(at:getX(),at:getY(),0);p:setGodMod(false)
   getGameTime():setTimeOfDay(12)
   assert(v:getScript():getPhysicsShapeCount()==0 and v:getScript():useChassisPhysicsCollision())
   snapshot('FACTORY');log('READY',x,y,length,'target',target:getX(),target:getY(),'canonical_physics=true')
   console(false);setGameSpeed(0)
  end)
  if not ok then endAlignment(tostring(err)) end
 end
 Events.OnTick.Add(align);console(false);setGameSpeed(1)
end
function C.enter()
 local p=player();assert(C.obstacle and not p:getVehicle(),'Ready outside fixture required')
 require 'Vehicles/ISUI/ISVehicleMenu'
 console(false);setGameSpeed(1);ISVehicleMenu.onEnter(p,C.vehicle,0)
end
function C.arm()
 local p=player();local v=assert(C.vehicle)
 assert(p:getVehicle()==v and v:getSeat(p)==0 and not p:isGodMod(),'Native driver with god mode off required')
 assert(not C.tick and math.abs(v:getCurrentSpeedKmHour())<.1,'Park first')
 local before=snapshot('BEFORE');local start=getTimestampMs();local last=0;local count=0;local maxSpeed=0;local changed
 local stopped=false
 local function stop(reason)
  if stopped then return end
  stopped=true;Events.OnRenderTick.Remove(C.tick);C.tick=nil
  -- A new world/player must never be paused or read as this fixture's result.
  if getWorld():getWorld()==WORLD and getPlayer()==p then
   setGameSpeed(0)
   local ok,err=pcall(snapshot,'AFTER')
   if not ok then log('SNAPSHOT_ERROR',tostring(err)) end
  end
  log('STOP',reason,'max_speed',maxSpeed,'samples',count,'changed',changed~=nil)
 end
 C.tick=function()
  local ok,err=pcall(function()
   local now=getTimestampMs()
   if p~=getPlayer() or p:getVehicle()~=v or getWorld():getWorld()~=WORLD then stop('CONTEXT_CHANGED');return end
   if p:isGodMod() then stop('GOD_MODE_ENABLED');return end
   if now-start>40000 or count>=161 then stop('TIMEOUT');return end
   if v:getX()<C.x-6 or v:getX()>C.x+C.length+12 or math.abs(v:getY()-C.y)>4 then stop('LANE_LIMIT');return end
   local speed=math.abs(v:getCurrentSpeedKmHour());maxSpeed=math.max(maxSpeed,speed)
   for i=0,v:getPartCount()-1 do local part=v:getPartByIndex(i)
    if part:getCondition()<before[part:getId()] then changed=changed or now end
   end
   if now-last>=250 then
    last=now;count=count+1
    log('SAMPLE',now-start,v:getX(),v:getY(),v:getCurrentSpeedKmHour(),v:getCurrentSteering(),
     tostring(v:getEngineState()),p:isGodMod(),getCore():isDoingTextEntry())
   end
   if changed and now-changed>=750 then stop('NATIVE_CONDITION_LOSS') end
  end)
  if not ok then stop('ERROR '..tostring(err)) end
 end
 Events.OnRenderTick.Add(C.tick);console(false);setGameSpeed(1);log('ARMED','manual_input_only','wall_timeout_ms=40000')
end
local initialized=false
Events.OnGameStart.Add(function()
 if getWorld():getWorld()~=WORLD or initialized then return end
 initialized=true
 local p=player()
 if p:getVehicle() then log('COPIED_SEAT_EXIT',p:getVehicle():getScriptName());p:getVehicle():exit(p) end
 p:teleportTo(10670,9943,0);p:setGodMod(false);setGameSpeed(1)
 local started=getTimestampMs();local wait;local finished=false
 wait=function()
  if finished then return end
  if getWorld():getWorld()~=WORLD or getPlayer()~=p then finished=true;Events.OnTick.Remove(wait);return end
  if getTimestampMs()-started<8000 then return end
  finished=true
  Events.OnTick.Remove(wait)
  local ok,err=pcall(C.prepare)
  if not ok then setGameSpeed(0);log('PREPARE_ERROR',tostring(err)) end
 end
 Events.OnTick.Add(wait)
end)
log('CONTROLS','native grave-key console; C=CortadoCrash; C.enter(); C.arm(); never hot-reload this diagnostic')
