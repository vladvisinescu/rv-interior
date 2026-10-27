-- Exact disposable Mac world only. Development helper; never ship.
if isClient() or isServer() then return end
local WORLD='RVInteriorRepair_NomadDoors_20261027_Run45'
if getWorld():getWorld()~=WORLD then return end
local D={vehicles={},steps={},index=1,step=0}
local names={'NWNomadCompactIvory','NWNomadCompactForest','NWNomadCompactIvoryArmored','NWNomadCompactForestArmored',
 'NWNomadMotorhomeIvory','NWNomadMotorhomeForest','NWNomadMotorhomeIvoryArmored','NWNomadMotorhomeForestArmored'}
local positions={{10809,9923},{10813,9923},{10812,9933},{10816,9933},{10815,9943},{10819,9943},{10818,9953},{10822,9953}}
local parts={'DoorFrontLeft','DoorFrontRight','DoorRear'}
local pending
local function log(...) print('NWDOOR\t'..table.concat({...},'\t')) end
local function guard() assert(getWorld():getWorld()==WORLD,'Wrong disposable world') end
local function hideConsole()
 local c=UIManager.getDebugConsole();if not c then return end
 for i=0,getNumClassFields(c)-1 do local f=getClassField(c,i)
  if f:getName()=='commandLine' then getClassFieldVal(c,f):unfocus();break end end
 c:setVisible(false)
end
local function outside(v,part)
 local p=getPlayer();assert(not p:getVehicle(),'Exit normally first')
 local area=assert(v:getScript():getAreaById(part:getArea()),'Missing native part area')
 local at=v:areaPositionWorld(area);p:teleportTo(at:getX(),at:getY(),0)
 return p
end
local function add(label,index,id,open,action,seconds,seated)
 local s={label=label,index=index,id=id,open=open,action=action,seconds=seconds or 3,seated=seated}
 D.steps[#D.steps+1]=s;return s
end
function D.advance()
 guard();D.step=D.step+1;local s=D.steps[D.step]
 if not s then
  if D.demo then
   D.demo=false;D.running=false;local v=D.vehicles[D.index];getPlayer():teleportTo(v:getX()+2.4,v:getY()+1,0)
   log('DEMO_COMPLETE',D.index);setGameSpeed(0);return
  end
  for _,v in ipairs(D.vehicles) do v:getModData().nwDoorAcceptanceSaved=true end
  D.running=false;D.index=5;local v=D.vehicles[5];getPlayer():teleportTo(v:getX()+2.4,v:getY()+1,0)
  log(D.cold and 'COLD_COMPLETE' or 'AUTO_COMPLETE',D.step-1);setGameSpeed(0);return
 end
 D.index=s.index;local v=assert(D.vehicles[s.index]);local part=assert(v:getPartById(s.id))
 log('BEGIN',D.step,s.label,s.index,s.id)
 local ok,err=pcall(s.action,v,part)
 if not ok then D.running=false;log('ERROR',tostring(err));setGameSpeed(0);return end
 local started=getTimestampMs();hideConsole();setGameSpeed(1)
 pending=function()
  if getTimestampMs()-started<s.seconds*1000 then return end
  Events.OnTick.Remove(pending);pending=nil
  local ok,err=pcall(function()
   assert(v:getScriptName()=='Base.'..names[s.index] and v:getPartCount()==35,'Identity/part inventory changed')
   if s.open~=nil then assert(part:getDoor():isOpen()==s.open,s.label..': wrong door state') end
   if s.seated~=nil then assert((getPlayer():getVehicle()==v)==s.seated,s.label..': wrong seat state') end
   if s.locked~=nil then assert(part:getDoor():isLocked()==s.locked,s.label..': wrong lock state') end
   log('PASS',D.step,s.label,s.index,s.id,tostring(part:getDoor():isOpen()),tostring(getPlayer():getVehicle()==v))
  end)
  if not ok then D.running=false;log('ASSERT_FAIL',tostring(err));setGameSpeed(0);return end
  D.advance()
 end
 Events.OnTick.Add(pending)
end
local function action(open)
 return function(v,part)
  local p=outside(v,part)
  if open then ISVehicleMenu.onOpenDoor(p,part) else ISVehicleMenu.onCloseDoor(p,part) end
 end
end
function D.build()
 D.steps={};D.step=0
 if D.cold then
  for _,index in ipairs({1,5}) do
   local v=D.vehicles[index];assert(v:getPartById('DoorFrontLeft'):getDoor():isOpen(),'Saved open state lost')
   log('COLD_OPEN',index,v:getScriptName())
   add('COLD_CLOSE',index,'DoorFrontLeft',false,action(false))
   local locked=add('COLD_LOCK_REJECT',index,'DoorFrontLeft',false,function(v,part)
    local p=outside(v,part);part:getDoor():setLocked(true);ISTimedActionQueue.add(ISOpenVehicleDoor:new(p,v,part))
   end,4);locked.locked=true
   local reopened=add('COLD_REOPEN',index,'DoorFrontLeft',true,function(v,part)
    local p=outside(v,part);part:getDoor():setLocked(false);ISVehicleMenu.onOpenDoor(p,part)
   end);reopened.locked=false
  end
 else
  for index=1,8 do
   for _,id in ipairs(parts) do
    add('OPEN',index,id,true,action(true));add('CLOSE',index,id,false,action(false))
   end
   if index==1 or index==5 then
    add('ENTRY',index,'DoorFrontLeft',nil,function(v,part) local p=outside(v,part);ISVehicleMenu.onEnter(p,v,0) end,16,true)
    add('EXIT',index,'DoorFrontLeft',nil,function(v) ISVehicleMenu.onExit(getPlayer(),0) end,16,false)
    add('CLOSE_AFTER_EXIT',index,'DoorFrontLeft',false,action(false))
   end
  end
  for _,index in ipairs({1,5}) do add('SAVE_OPEN',index,'DoorFrontLeft',true,action(true)) end
 end
 D.running=true;D.advance()
end
Events.OnKeyPressed.Add(function(key)
 if D.running or not D.vehicles[1] then return end
 if key==88 then
  D.index=D.index%8+1;local v=D.vehicles[D.index];getPlayer():teleportTo(v:getX()+2.4,v:getY()+1,0)
 elseif key==63 then
  D.steps={};D.step=0;D.demo=true
  for _,id in ipairs(parts) do add('DEMO_OPEN',D.index,id,true,action(true)) end
  D.running=true;D.advance()
 elseif key==60 then
  local examples={1,3,5,7};D.rearExample=(D.rearExample or 0)%4+1;local index=examples[D.rearExample]
  if D.vehicles[9] then assert(not getPlayer():getVehicle());D.vehicles[9]:permanentlyRemove() end
  names[9]=names[index]
  local square=getSquare(10830,9954,0);assert(square,'Rear inspection square not loaded')
  local v=assert(addVehicleDebug('Base.'..names[index],IsoDirections.N,nil,square));v:repair();v:setRust(0);v:setTrunkLocked(false)
  v:getModData().nwNomadRearInspection=true;D.vehicles[9]=v;D.index=9
  for _,id in ipairs(parts) do v:getPartById(id):getDoor():setLocked(false) end
  D.steps={};D.step=0;D.demo=true;add('REAR_DEMO_OPEN',9,'DoorRear',true,action(true));D.running=true;D.advance()
 end
end)
Events.OnGameStart.Add(function()
 require 'Vehicles/ISUI/ISVehicleMenu'
 local p=getPlayer();p:setGodMod(true);if p:getVehicle() then p:getVehicle():exit(p) end
 p:teleportTo(10820.5,9947.5,0);hideConsole();setGameSpeed(1)
 local ticks=0;local startup
 startup=function()
  ticks=ticks+1;if ticks>2700 then Events.OnTick.Remove(startup);log('LOAD_TIMEOUT');setGameSpeed(0);return end
  if ticks<120 then return end
  for _,pos in ipairs(positions) do if not getSquare(pos[1],pos[2],0) then return end end
  Events.OnTick.Remove(startup)
  local ok,err=pcall(function()
   for _,v in ipairs(RVInterior.getLoadedVehicles()) do
    local index=v:getModData().nwNomadDoorFixture
    if index then D.vehicles[index]=v
    elseif v:getModData().nwFinishedFixture then v:permanentlyRemove() end
   end
   D.cold=D.vehicles[1] and D.vehicles[1]:getModData().nwDoorAcceptanceSaved or false
   for index,name in ipairs(names) do
    local v=D.vehicles[index]
    if not v then
     local pos=positions[index];v=assert(addVehicleDebug('Base.'..name,IsoDirections.S,nil,getSquare(pos[1],pos[2],0)))
     v:repair();v:setRust(0);v:setTrunkLocked(false);v:getModData().nwNomadDoorFixture=index;D.vehicles[index]=v
     for _,id in ipairs(parts) do local door=assert(v:getPartById(id)):getDoor();door:setLocked(false);door:setOpen(false) end
    end
    assert(v:getPartCount()==35);log(D.cold and 'RELOAD' or 'SPAWN',index,v:getScriptName(),v:getPartCount())
   end
   getGameTime():setTimeOfDay(12);D.build()
  end)
  if not ok then log('START_ERROR',tostring(err));setGameSpeed(0) end
 end
 Events.OnTick.Add(startup)
end)
NWNomadDoorTrial=D
log('CONTROLS',WORLD,'Automatic normal actions; F12 next; F5 demo open all; F2 rear inspection examples')
