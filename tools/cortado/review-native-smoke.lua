-- Disposable isolated Tour test only. Never package or run in another world.
if isClient() or isServer() then return end
local WORLD='RVInteriorRepair_CortadoAudit_20261026_Run36'
local AUTO_ON_START=false
local FIRST_EDITION=1
local editions={'Nightcap','Sunbrew','CriticalBrew'}
CortadoReview={edition=1,didAuto=not AUTO_ON_START}
local D=CortadoReview
local pending
local function guard() assert(getWorld():getWorld()==WORLD,'wrong driver test world') end
local function log(...) print('CORTADO_REVIEW',...) end
local function console(focus)
 local c=UIManager.getDebugConsole();if not c then return end
 c:setVisible(focus)
 for i=0,getNumClassFields(c)-1 do
  local f=getClassField(c,i)
  if f:getName()=='commandLine' then
   local field=getClassFieldVal(c,f)
   if focus then field:focus() else field:unfocus() end
   break
  end
 end
end
function D.report(label)
 local v=assert(D.vehicle);local part=assert(v:getPartById('DoorFrontLeft'));local win=v:getPartById('WindowFrontLeft'):getWindow();local p=getPlayer()
 if D.expected then
  local e=D.expected
  if e.open~=nil then assert(part:getDoor():isOpen()==e.open,label..': open state') end
  if e.seated~=nil then assert((p:getVehicle()==v)==e.seated,label..': seat state') end
  if e.seat~=nil then assert(v:getSeat(p)==e.seat,label..': exact seat') end
  if e.locked~=nil then assert(part:getDoor():isLocked()==e.locked,label..': lock state') end
  if e.item~=nil then assert((part:getInventoryItem()~=nil)==e.item,label..': item state') end
  if e.window~=nil then assert(win:isOpen()==e.window,label..': window state') end
 end
 if label=='NATIVE_ENTRY' and D.expected and D.expected.seat==0 then log('DRIVER_SEAT_PASS',v:getScriptName(),v:getSeat(p)) end
 log(label,v:getScriptName(),'open='..tostring(part:getDoor():isOpen()),'locked='..tostring(part:getDoor():isLocked()),'item='..tostring(part:getInventoryItem()~=nil),'seated='..tostring(p:getVehicle()==v),'window='..tostring(win:isOpen()),'at='..p:getX()..','..p:getY())
end
function D.wait(label,seconds)
 guard();if pending then Events.OnTick.Remove(pending);pending=nil end
 console(false);setGameSpeed(1)
 local start
 pending=function()
  start=start or getTimestampMs()
  if getTimestampMs()-start<(seconds or 6)*1000 then return end
  Events.OnTick.Remove(pending);pending=nil;setGameSpeed(0)
  local ok,err=pcall(D.report,label)
  if not ok then D.automatic=nil;log('ASSERT_FAIL',tostring(err));return end
  if D.automatic then D.advance() elseif label=='READY_'..editions[D.edition] and not D.didAuto then D.didAuto=true;D.runChecks() end
 end
 Events.OnTick.Add(pending)
end
local function outside()
 local p=getPlayer();local v=assert(D.vehicle)
 assert(not p:getVehicle(),'exit normally first')
 local at=v:areaPositionWorld(v:getScript():getAreaById('SeatFrontLeft'));p:teleportTo(at:getX(),at:getY(),0)
 return p,v
end
function D.action(open)
 guard();local p,v=outside();local part=assert(v:getPartById('DoorFrontLeft'))
 require 'Vehicles/ISUI/ISVehicleMenu'
 if open then part:getDoor():setLocked(false);ISVehicleMenu.onOpenDoor(p,part) else ISVehicleMenu.onCloseDoor(p,part) end
 D.wait(open and 'NATIVE_OPEN' or 'NATIVE_CLOSE',4)
end
function D.enter()
 guard();local p,v=outside();require 'Vehicles/ISUI/ISVehicleMenu';ISVehicleMenu.onEnter(p,v,0);D.wait('NATIVE_ENTRY',10)
end
function D.exit()
 guard();local p=getPlayer();assert(p:getVehicle()==D.vehicle,'not in fixture')
 require 'Vehicles/ISUI/ISVehicleMenu';ISVehicleMenu.onExit(p,D.vehicle:getSeat(p));D.wait('NATIVE_EXIT',10)
end
function D.fixture(index)
 guard();assert(not getPlayer():getVehicle(),'exit before changing fixture');D.edition=index
 local script='Base.Cortado65'..editions[index]
 for _,v in ipairs(RVInterior.getLoadedVehicles()) do if v:getModData().cortadoReviewFixture and v:getScriptName()==script then D.vehicle=v;break end end
 if not D.vehicle or D.vehicle:getScriptName()~=script then
  local x,y=D.findSlot(index)
  D.vehicle=assert(addVehicleDebug(script,IsoDirections.S,nil,assert(getSquare(x,y,0))))
  D.vehicle:getModData().cortadoReviewFixture=true;D.vehicle:repair();D.vehicle:setRust(0);D.vehicle:setTrunkLocked(false)
  local part=D.vehicle:getPartById('DoorFrontLeft');part:getDoor():setLocked(false);part:getDoor():setOpen(false)
 end
 -- A fence can block a door even when every occupied floor square is free.
 -- Rotate only this owned diagnostic fixture, preserving its fitted items.
 if D.vehicle:isEnterBlocked(getPlayer(),0) then
  local v=D.vehicle;v:setPhysicsActive(false,false);v:setAngles(v:getAngleX(),v:getAngleY()+180,v:getAngleZ());v:setPhysicsActive(true,true)
  log('CLEAR_DRIVER_HEADING',script)
 end
 outside();getGameTime():setTimeOfDay(12);D.wait('READY_'..editions[index])
end
function D.placementProblem(x,y)
 for dx=-3,3 do for dy=-4,4 do
  local sq=getSquare(x+dx,y+dy,0)
  if not sq or not sq:isOutside() or not sq:isFree(false) then return 'footprint blocked at '..(x+dx)..','..(y+dy) end
  for _,offset in ipairs({{1,0},{0,1}}) do
   local adjacent=getSquare(x+dx+offset[1],y+dy+offset[2],0)
   if not adjacent or sq:isBlockedTo(adjacent) or sq:isWindowTo(adjacent) then return 'door clearance crosses a blocked edge' end
  end
 end end
 for _,v in ipairs(RVInterior.getLoadedVehicles()) do
  if not v:getModData().cortadoReviewRetired and (v:getX()-x)^2+(v:getY()-y)^2<=100 then
   return 'vehicle inside fixture guard: '..v:getScriptName()..' at '..v:getX()..','..v:getY()
  end
 end
end
function D.assertPlacement(x,y)
 local problem=D.placementProblem(x,y);assert(not problem,problem)
end
function D.findSlot(index)
 -- A six-edition family can extend beyond loaded squares. Keep the original
 -- preferred row, then try bounded nearby rows; every complete footprint and
 -- vehicle clearance still has to pass the same native checks.
 local rows={9940+(index-1)*13,9940,9953,9966,9979,9992,10005}
 for _,y in ipairs(rows) do for _,x in ipairs({10870,10885,10855,10840,10825,10810}) do
  if not D.placementProblem(x,y) then log('PLACEMENT',index,x,y);return x,y end
 end end
 error('No clear loaded fixture slot')
end
function D.useActionPad(x,y)
 guard();assert(not getPlayer():getVehicle() and not D.actionPad,'action pad already active or player seated')
 local function retireFactory(v)
  assert(v:getModData().cortadoReviewFixture,'only an owned diagnostic fixture may be retired')
  for n=0,v:getPartCount()-1 do
   local part=v:getPartByIndex(n);local item=part:getInventoryItem()
   assert(not item or not item:getModData().cortadoBodyworkFabricated,'never retire a fitted crafted item')
   local cargo=part:getItemContainer();local list=cargo and cargo:getItems()
   if list then for i=0,list:size()-1 do assert(not list:get(i):getModData().cortadoBodyworkFabricated,'never retire crafted cargo') end end
  end
  v:getModData().cortadoReviewRetired=true;v:getModData().cortadoReviewFixture=false;v:permanentlyRemove()
 end
 if D.vehicle and math.floor(D.vehicle:getX())==x and math.floor(D.vehicle:getY())==y then
  retireFactory(D.vehicle);D.vehicle=nil
 end
 D.assertPlacement(x,y);D.actionPad={x=x,y=y}
 local previousFixture,previousFindSlot=D.fixture,D.findSlot
 D.findSlot=function(index)
  if not D.automatic then return previousFindSlot(index) end
  D.assertPlacement(x,y);return x,y
 end
 D.fixture=function(index)
  if D.automatic then
   assert(not getPlayer():getVehicle(),'exit before replacing a diagnostic factory vehicle')
   local old=D.vehicle
   if old and old:getModData().cortadoReviewActionPadOwned then
    retireFactory(old)
   end
   -- Keep prior fitting/persistence fixtures in the disposable world. They
   -- must not be silently reused beside a fence for this access-only trial.
   local script='Base.Cortado65'..editions[index]
   for _,v in ipairs(RVInterior.getLoadedVehicles()) do
    if v:getModData().cortadoReviewFixture and v:getScriptName()==script then
     v:getModData().cortadoReviewFixture=false
    end
   end
   D.vehicle=nil
  end
  previousFixture(index)
  if D.automatic then D.vehicle:getModData().cortadoReviewActionPadOwned=true end
 end
 log('ACTION_PAD',x,y,'only new factory access fixtures are replaced; prior fitted vehicles retained')
end
D.keys=function(key)
 if getWorld():getWorld()~=WORLD then return end
 if D.perfSteps then log('PERF_BUSY');return end
 local ok,err=pcall(function()
  if key==207 then D.handoff()
  elseif key==60 then D.performance()
  elseif key==200 then D.otherSide()
  elseif key==208 then D.night=not D.night;D.scene(D.night and 0 or 12,D.night)
  elseif key==61 then D.runChecks()
  elseif key==62 then console(true)
  elseif key==63 then D.action(true)
  elseif key==64 then D.action(false)
  elseif key==65 then D.enter()
  elseif key==66 then D.exit()
  elseif key==67 then
   local v=assert(D.vehicle);local part=v:getPartById('WindowFrontLeft');local win=part:getWindow();win:setOpen(not win:isOpen());v:transmitPartWindow(part);D.wait('WINDOW',2)
  elseif key==68 then
   local part=assert(D.vehicle):getPartById('DoorFrontLeft')
   if part:getInventoryItem() then D.removedDoor=part:getInventoryItem();part:setInventoryItem(nil)
   else part:setInventoryItem(assert(D.removedDoor));D.removedDoor=nil end
   D.wait('DOOR_ITEM',2)
  elseif key==87 then
   local p,v=outside();local part=v:getPartById('DoorFrontLeft');assert(not part:getDoor():isOpen(),'close before lock test');part:getDoor():setLocked(true)
   require 'Vehicles/ISUI/ISVehicleMenu';ISTimedActionQueue.add(ISOpenVehicleDoor:new(p,v,part));D.wait('LOCKED_OPEN',4)
  elseif key==88 then D.fixture(D.edition%3+1) end
 end)
 if not ok then log('ERROR',tostring(err));setGameSpeed(0) end
end
function D.handoff()
 guard();assert(not pending and not D.automatic,'finish native checks before handing over')
 local p=getPlayer();local v=assert(D.vehicle)
 assert(v:getModData().cortadoReviewFixture,'only review-owned fixtures may be handed over')
 if not v:getModData().cortadoDemoKeyGiven then
  p:getInventory():AddItem(assert(v:createVehicleKey()))
  v:getModData().cortadoDemoKeyGiven=true
 end
 Events.OnKeyPressed.Remove(D.keys);console(false);setGameSpeed(0)
 log('DEMO_HANDOFF',v:getScriptName(),'controller_detached=true','key_given=true')
end
-- A bounded native-action sequence avoids depending on Mac mouse routing.
-- Every step verifies native state before advancing; the final open leaf is saved.
function D.advance()
 local sequence=D.automatic
 if not sequence then return end
 D.step=(D.step or 0)+1
 local step=sequence[D.step]
 if not step then D.automatic=nil;D.expected=nil;log('AUTO_COMPLETE');return end
 D.expected=step.expected
 log('BEGIN',D.step,step.name)
 local ok,err=pcall(step.run)
 if not ok then D.automatic=nil;log('AUTO_ERROR',tostring(err));setGameSpeed(0) end
end
function D.runChecks(first)
 D.automatic={};D.step=0
 local function add(name,expected,run) table.insert(D.automatic,{name=name,expected=expected,run=run}) end
 local function key(name,k,expect) add(name,expect,function() D.keys(k) end) end
 for index=(first or D.edition),3 do
  local fixtureIndex=index
  if index>1 then add('FIXTURE_'..editions[index],{open=false,seated=false},function() D.fixture(fixtureIndex) end) end
  key('OPEN',63,{open=true,seated=false,locked=false,item=true})
  key('CLOSE',64,{open=false,seated=false})
  key('ENTER',65,{open=false,seated=true,seat=0})
  key('EXIT',66,{seated=false})
  key('CLOSE_BEFORE_LOCK',64,{open=false,seated=false})
  key('LOCK_REJECTS_OPEN',87,{open=false,seated=false,locked=true})
  key('UNLOCK_OPEN',63,{open=true,seated=false,locked=false})
  key('WINDOW_OPEN',67,{window=true,item=true})
  key('WINDOW_CLOSE',67,{window=false,item=true})
  key('REMOVE_DOOR',68,{item=false})
  key('RESTORE_DOOR',68,{item=true})
  key('CLOSE_FINAL',64,{open=false})
 end
 add('RETURN_NIGHTCAP',{seated=false},function() D.fixture(1) end)
 key('SAVE_OPEN',63,{open=true,seated=false,item=true})
 D.advance()
end

Events.OnKeyPressed.Add(D.keys)
Events.OnGameStart.Add(function()
 if getWorld():getWorld()~=WORLD then return end
 local p=getPlayer();p:setGodMod(true);p:teleportTo(10843,9953,0);setGameSpeed(1)
 local ticks=0;local tick
 tick=function()
  ticks=ticks+1
  if ticks>2700 then Events.OnTick.Remove(tick);setGameSpeed(0);log('LOAD_TIMEOUT');return end
  if ticks<120 or not getSquare(10840,9953,0) then return end
  Events.OnTick.Remove(tick)
  local ok,err=pcall(function() D.fixture(FIRST_EDITION) end)
  if not ok then log('START_ERROR',tostring(err));setGameSpeed(0) end
 end
 Events.OnTick.Add(tick)
end)
log('CONTROLS_REGISTERED','F2=performance Up=other-side Down=day/night F3=checks F4=console F5=open F6=close F7=enter F8=exit F9=window F10=item F12=edition')

function D.scene(hour,lights)
 guard();local v=assert(D.vehicle);local p=getPlayer()
 assert(not p:getVehicle(),'exit before camera review')
 p:teleportTo(v:getX()+2.4,v:getY()+1,0)
 getGameTime():setTimeOfDay(hour);v:setHeadlightsOn(lights==true)
 setGameSpeed(1)
 local start=getTimestampMs();local stable;local tick
 tick=function()
  local c=getClimateManager();local now=getTimestampMs()
  local ready=(hour==0 and c:getNightStrength()>.8 and c:getDayLightStrength()<.2) or (hour==12 and c:getDayLightStrength()>.7)
  if not ready then stable=nil elseif not stable then stable=now end
  if (stable and now-stable>3500) or now-start>30000 then
   Events.OnRenderTick.Remove(tick);setGameSpeed(0)
   log('SCENE',v:getScriptName(),hour,ready,c:getDayLightStrength(),c:getNightStrength(),v:getHeadlightsOn())
  end
 end
 Events.OnRenderTick.Add(tick)
end
function D.otherSide()
 guard();local v=assert(D.vehicle);local p=getPlayer();assert(not p:getVehicle())
 assert(v:getModData().cortadoReviewFixture,'only review-owned fixtures may be replaced')
 local script=v:getScriptName();local x,y=math.floor(v:getX()),math.floor(v:getY())
 v:getModData().cortadoReviewRetired=true;v:permanentlyRemove();D.vehicle=nil
 D.assertPlacement(x,y);D.rearView=not D.rearView
 v=assert(addVehicleDebug(script,D.rearView and IsoDirections.N or IsoDirections.S,nil,assert(getSquare(x,y,0))))
 v:getModData().cortadoReviewFixture=true;v:repair();v:setRust(0);D.vehicle=v
 p:teleportTo(x+2.4,y+1,0);getGameTime():setTimeOfDay(12);D.wait('HEADING_VIEW',6)
 log('VIEW_HEADING',script,D.rearView and 'N' or 'S')
end
function D.performance()
 guard();assert(not getPlayer():getVehicle(),'exit before benchmark')
 assert(not D.automatic,'finish action sequence first')
 assert(not D.perfSteps,'benchmark already active')
 for _,v in ipairs(RVInterior.getLoadedVehicles()) do
  if v:getModData().cortadoReviewFixture then v:getModData().cortadoReviewRetired=true;v:permanentlyRemove() end
 end
 local layoutX,layoutY
 for _,x in ipairs({10840,10855,10825,10870,10810}) do
  for _,y in ipairs({9940,9927,9953}) do
   if not layoutX and not D.placementProblem(x,y) and not D.placementProblem(x,y+13) and not D.placementProblem(x,y+26) then layoutX=x;layoutY=y end
  end
 end
 assert(layoutX,'No clear loaded three-vehicle benchmark layout')
 log('PERF_LAYOUT',layoutX,layoutY)
 for i=1,8 do getCore():doZoomScroll(0,1) end
 D.perfSteps={};D.perfStep=0
 -- Alternate the order to expose warm-up/drift; compare both one and three vehicles.
 for _,count in ipairs({1,3}) do for rep=1,3 do
  local order=rep%2==1 and {'Reference','Candidate'} or {'Candidate','Reference'}
  for _,mode in ipairs(order) do table.insert(D.perfSteps,{count=count,rep=rep,mode=mode}) end
 end end
 local function advance()
  D.perfStep=D.perfStep+1;local step=D.perfSteps[D.perfStep]
  if not step then D.perfSteps=nil;setGameSpeed(0);log('PERF_COMPLETE');return end
  for _,v in ipairs(RVInterior.getLoadedVehicles()) do
   if v:getModData().cortadoReviewFixture then v:getModData().cortadoReviewRetired=true;v:permanentlyRemove() end
  end
  D.vehicle=nil
  local p=getPlayer();p:teleportTo(layoutX+3,layoutY+13,0)
  for i=1,step.count do
   local y=layoutY+(step.count==1 and 13 or (i-1)*13)
   D.assertPlacement(layoutX,y)
   local script='Base.Cortado65'..(step.mode=='Reference' and 'ReviewRef' or '')..editions[i]
   local v=assert(addVehicleDebug(script,IsoDirections.S,nil,assert(getSquare(layoutX,y,0))))
   v:getModData().cortadoReviewFixture=true;v:repair();v:setRust(0)
   if i==1 then D.vehicle=v end
  end
  getGameTime():setTimeOfDay(12);setGameSpeed(1)
  local begin=getTimestampMs();local last;local samples={};local duplicates=0;local configured=false;local hook
  log('PERF_BEGIN',step.count,step.rep,step.mode)
  hook=function()
   local now=getTimestampMs();local elapsed=now-begin
   if elapsed<10000 then last=now;return end
   if not configured then
    configured=true
    assert(getCore():getZoom(0)>=1.75,'zoom must show the three-vehicle layout')
    log('PERF_CONFIG',getCore():getScreenWidth(),getCore():getScreenHeight(),'zoom='..getCore():getZoom(0),'warmup_ms=10000','sample_ms=20000','speed=1')
   end
   if last then
    local dt=now-last
    if dt>1000 then Events.OnRenderTick.Remove(hook);D.perfSteps=nil;setGameSpeed(0);log('PERF_INTERRUPTED','render interval='..dt);return end
    if dt>0 then table.insert(samples,dt) else duplicates=duplicates+1 end
   end
   last=now
   if elapsed<30000 then return end
   Events.OnRenderTick.Remove(hook)
   table.sort(samples);local sum=0;for _,v in ipairs(samples) do sum=sum+v end
   assert(#samples>50,'insufficient render samples')
   local function q(f) return samples[math.max(1,math.ceil(#samples*f))] end
   log('PERF_RESULT',step.count,step.rep,step.mode,'n='..#samples,'mean_ms='..sum/#samples,'p50='..q(.5),'p95='..q(.95),'p99='..q(.99),'max='..samples[#samples],'duplicates='..duplicates)
   advance()
  end
  Events.OnRenderTick.Add(hook)
 end
 advance()
end
