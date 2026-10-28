-- Disposable Mac SP impact study. Factory prep repairs new owned fixtures;
-- monitored driving never injects condition, force or input.
-- Run66 used the pre-guard revision; its exact helper hash is in the receipt.
-- This hardened source is syntax/guard checked only, not a replayable trial.
if isClient() or isServer() then return end
local WORLD='RVInteriorRepair_CortadoImpact_20261028_Run66'
local S={};CortadoImpact=S
local function log(...) print('CORTADO_IMPACT',...) end
local function guard()
 assert(getWorld():getWorld()==WORLD,'Wrong impact world')
 return assert(getPlayer())
end
local function console(focus)
 local c=UIManager.getDebugConsole();if not c then return end
 for i=0,getNumClassFields(c)-1 do
  local f=getClassField(c,i)
  if f:getName()=='commandLine' then
   local entry=getClassFieldVal(c,f)
   if focus then entry:focus() else entry:unfocus() end
   break
  end
 end
 c:setVisible(focus)
end
local function clearStrip(x,y,dx,dy)
 -- Start and target footprints plus a bounded driving corridor, including
 -- fence/window edge checks. No existing vehicles or scenery are removed.
 for d=-5,29 do for w=-4,4 do
  local xx,yy=x+dx*d-dy*w,y+dy*d+dx*w
  local q=getSquare(xx,yy,0)
  if not q or not q:isOutside() or not q:isFree(false) then return false end
  for _,off in ipairs({{1,0},{0,1}}) do
   local n=getSquare(xx+off[1],yy+off[2],0)
   if not n or q:isBlockedTo(n) or q:isWindowTo(n) then return false end
  end
 end end
 for _,v in ipairs(RVInterior.getLoadedVehicles()) do
  local rx,ry=v:getX()-x,v:getY()-y
  local along=rx*dx+ry*dy;local across=-rx*dy+ry*dx
  if along>-11 and along<35 and math.abs(across)<10 then return false end
 end
 return true
end
local function partState(v,label)
 local result={}
 for i=0,v:getPartCount()-1 do
  local p=v:getPartByIndex(i);local item=p:getInventoryItem()
  result[p:getId()]={condition=p:getCondition(),item=item and item:getID() or false}
  log('PART',label,p:getId(),p:getCondition(),item and item:getID() or 'missing')
 end
 return result
end
function S.prepare()
 local p=guard();assert(not p:getVehicle() and not S.vehicle,'One owned fixture only')
 local directions={{1,0,IsoDirections.E},{0,1,IsoDirections.S},{-1,0,IsoDirections.W},{0,-1,IsoDirections.N}}
 for _,heading in ipairs(directions) do
  for y=9918,9968,5 do for x=10780,10830,5 do
   local dx,dy=heading[1],heading[2]
   if clearStrip(x,y,dx,dy) then
    local v=assert(addVehicleDebug('Base.Cortado65Nightcap',heading[3],nil,getSquare(x,y,0)))
    S.vehicle=v;S.x=x;S.y=y;S.dx=dx;S.dy=dy
    v:getModData().cortadoImpactFixture=true;v:repair();v:setRust(0)
    v:setTrunkLocked(false)
    for i=0,v:getPartCount()-1 do local d=v:getPartByIndex(i):getDoor();if d then d:setLocked(false) end end
    local obstacle=assert(addVehicleDebug('Base.StepVan',heading[3],nil,getSquare(x+dx*22,y+dy*22,0)))
    obstacle:getModData().cortadoImpactObstacle=true;obstacle:repair();S.obstacle=obstacle
    assert(p:getInventory():AddItem(assert(v:createVehicleKey())))
    assert(v:getScript():getPhysicsShapeCount()==0 and v:getScript():useChassisPhysicsCollision(),'Unexpected collider')
    local at=v:areaPositionWorld(v:getScript():getAreaById('SeatFrontLeft'))
    p:teleportTo(at:getX(),at:getY(),0)
    getGameTime():setTimeOfDay(12);partState(v,'FACTORY')
    log('READY',x,y,dx,dy,'target',obstacle:getX(),obstacle:getY(),'canonical_chassis=true')
    console(false);setGameSpeed(0);return
   end
  end end
 end
 error('No clear loaded impact corridor; no fixtures created')
end
function S.enter()
 local p=guard();local v=assert(S.vehicle)
 assert(not p:getVehicle(),'Already seated')
 require 'Vehicles/ISUI/ISVehicleMenu'
 console(false);setGameSpeed(1);ISVehicleMenu.onEnter(p,v,0)
end
function S.arm()
 local p=guard();local v=assert(S.vehicle)
 assert(p:getVehicle()==v and v:getSeat(p)==0,'Enter driver seat normally first')
 assert(not p:isGodMod(),'Driver god mode suppresses native crash damage')
 assert(not S.tick and math.abs(v:getCurrentSpeedKmHour())<.1,'Parked fixture required')
 S.before=partState(v,'BEFORE');S.maxSpeed=0;S.started=getTimestampMs();S.last=0;S.samples=0
 local changedAt
 local function stop(reason)
  Events.OnRenderTick.Remove(S.tick);S.tick=nil;setGameSpeed(0)
  partState(v,'AFTER');log('STOP',reason,'max_speed',S.maxSpeed,'samples',S.samples,'changed',changedAt~=nil)
  S.reason=reason
 end
 S.tick=function()
  local ok,err=pcall(function()
   local now=getTimestampMs()
   if p~=getPlayer() or p:getVehicle()~=v or getWorld():getWorld()~=WORLD then stop('CONTEXT_CHANGED');return end
   if now-S.started>20000 then stop('TIMEOUT');return end
   local rx,ry=v:getX()-S.x,v:getY()-S.y
   if math.abs(-rx*S.dy+ry*S.dx)>4 or rx*S.dx+ry*S.dy>28 or rx*S.dx+ry*S.dy< -4 then stop('CORRIDOR_LIMIT');return end
   local speed=math.abs(v:getCurrentSpeedKmHour());S.maxSpeed=math.max(S.maxSpeed,speed)
   for i=0,v:getPartCount()-1 do
    local part=v:getPartByIndex(i);local before=S.before[part:getId()]
    if before and part:getCondition()<before.condition then changedAt=changedAt or now end
   end
   if now-S.last>=250 then
    S.last=now;S.samples=S.samples+1
    log('SAMPLE',now-S.started,v:getX(),v:getY(),v:getCurrentSpeedKmHour(),v:getCurrentSteering(),tostring(v:getEngineState()),p:isBlockMovement(),getCore():isDoingTextEntry())
   end
   if changedAt and now-changedAt>=500 then stop('NATIVE_CONDITION_LOSS') end
  end)
  if not ok then stop('ERROR '..tostring(err)) end
 end
 Events.OnRenderTick.Add(S.tick);console(false);setGameSpeed(1);log('ARMED','manual_input_only','wall_timeout_ms=20000')
end
Events.OnKeyPressed.Add(function(key)
 if key==62 and getWorld():getWorld()==WORLD then console(true) end
end)
Events.OnGameStart.Add(function()
 if getWorld():getWorld()~=WORLD then return end
 local p=guard()
 if p:getVehicle() then setGameSpeed(0);log('SETUP_WAIT','Exit the copied seat before explicit preparation');return end
 p:setGodMod(true);p:teleportTo(10805,9943,0)
 local start=getTimestampMs();local tick
 tick=function()
  if getTimestampMs()-start<5000 then return end
  Events.OnTick.Remove(tick)
  local ok,err=pcall(S.prepare)
  if not ok then setGameSpeed(0);log('PREPARE_ERROR',tostring(err)) end
 end
 Events.OnTick.Add(tick);setGameSpeed(1)
end)
log('CONTROLS','F4=console; I=CortadoImpact; I.enter(); I.arm()')
