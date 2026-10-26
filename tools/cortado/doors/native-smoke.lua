-- Disposable isolated Tour test only. Never package or run in another world.
if isClient() or isServer() then return end
local WORLD='RVInteriorRepair_CortadoDriver_20261026_Run35'
local AUTO_ON_START=true
local editions={'Nightcap','Sunbrew','CriticalBrew'}
CortadoDriver={edition=1,didAuto=not AUTO_ON_START}
local D=CortadoDriver
local pending
local function guard() assert(getWorld():getWorld()==WORLD,'wrong driver test world') end
local function log(...) print('CORTADO_DRIVER',...) end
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
  if e.locked~=nil then assert(part:getDoor():isLocked()==e.locked,label..': lock state') end
  if e.item~=nil then assert((part:getInventoryItem()~=nil)==e.item,label..': item state') end
  if e.window~=nil then assert(win:isOpen()==e.window,label..': window state') end
 end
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
  if D.automatic then D.advance() elseif label=='READY_Nightcap' and not D.didAuto then D.didAuto=true;D.runChecks() end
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
 D.wait(open and 'NATIVE_OPEN' or 'NATIVE_CLOSE',8)
end
function D.enter()
 guard();local p,v=outside();require 'Vehicles/ISUI/ISVehicleMenu';ISVehicleMenu.onEnter(p,v,0);D.wait('NATIVE_ENTRY',16)
end
function D.exit()
 guard();local p=getPlayer();assert(p:getVehicle()==D.vehicle,'not in fixture')
 require 'Vehicles/ISUI/ISVehicleMenu';ISVehicleMenu.onExit(p,0);D.wait('NATIVE_EXIT',16)
end
function D.fixture(index)
 guard();assert(not getPlayer():getVehicle(),'exit before changing fixture');D.edition=index
 local script='Base.Cortado65'..editions[index]
 for _,v in ipairs(RVInterior.getLoadedVehicles()) do if v:getModData().cortadoDriverFixture and v:getScriptName()==script then D.vehicle=v;break end end
 if not D.vehicle or D.vehicle:getScriptName()~=script then
  D.vehicle=assert(addVehicleDebug(script,IsoDirections.S,nil,assert(getSquare(10820,9953+(index-1)*9,0))))
  D.vehicle:getModData().cortadoDriverFixture=true;D.vehicle:repair();D.vehicle:setRust(0);D.vehicle:setTrunkLocked(false)
  local part=D.vehicle:getPartById('DoorFrontLeft');part:getDoor():setLocked(false);part:getDoor():setOpen(false)
 end
 outside();getGameTime():setTimeOfDay(12);D.wait('READY_'..editions[index])
end
D.keys=function(key)
 if getWorld():getWorld()~=WORLD then return end
 local ok,err=pcall(function()
  if key==62 then console(true)
  elseif key==63 then D.action(true)
  elseif key==64 then D.action(false)
  elseif key==65 then D.enter()
  elseif key==66 then D.exit()
  elseif key==67 then
   local v=assert(D.vehicle);local part=v:getPartById('WindowFrontLeft');local win=part:getWindow();win:setOpen(not win:isOpen());v:transmitPartWindow(part);D.wait('WINDOW')
  elseif key==68 then
   local part=assert(D.vehicle):getPartById('DoorFrontLeft')
   if part:getInventoryItem() then D.removedDoor=part:getInventoryItem();part:setInventoryItem(nil)
   else part:setInventoryItem(assert(D.removedDoor));D.removedDoor=nil end
   D.wait('DOOR_ITEM')
  elseif key==87 then
   local p,v=outside();local part=v:getPartById('DoorFrontLeft');assert(not part:getDoor():isOpen(),'close before lock test');part:getDoor():setLocked(true)
   require 'Vehicles/ISUI/ISVehicleMenu';ISTimedActionQueue.add(ISOpenVehicleDoor:new(p,v,part));D.wait('LOCKED_OPEN',8)
  elseif key==88 then D.fixture(D.edition%3+1) end
 end)
 if not ok then log('ERROR',tostring(err));setGameSpeed(0) end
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
function D.runChecks()
 D.automatic={};D.step=0
 local function add(name,expected,run) table.insert(D.automatic,{name=name,expected=expected,run=run}) end
 local function key(name,k,expect) add(name,expect,function() D.keys(k) end) end
 for index=1,3 do
  local fixtureIndex=index
  if index>1 then add('FIXTURE_'..editions[index],{open=false,seated=false},function() D.fixture(fixtureIndex) end) end
  key('OPEN',63,{open=true,seated=false,locked=false,item=true})
  key('CLOSE',64,{open=false,seated=false})
  key('ENTER',65,{open=false,seated=true})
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
 local p=getPlayer();p:setGodMod(true);p:teleportTo(10823,9955,0);setGameSpeed(1)
 local ticks=0;local tick
 tick=function()
  ticks=ticks+1
  if ticks>2700 then Events.OnTick.Remove(tick);setGameSpeed(0);log('LOAD_TIMEOUT');return end
  if ticks<120 or not getSquare(10820,9953,0) then return end
  Events.OnTick.Remove(tick)
  local ok,err=pcall(function() D.fixture(1) end)
  if not ok then log('START_ERROR',tostring(err));setGameSpeed(0) end
 end
 Events.OnTick.Add(tick)
end)
log('CONTROLS_REGISTERED')
