-- Append to the exact-world-guarded review controller in a disposable sandbox.
-- Development source only; never package in common/ or 42/.
local D=assert(CortadoReview)
local WORLD='RVInteriorRepair_CortadoArmour_20261027_Grey01'
local function log(...) print('CORTADO_ARMOUR',...) end
local function guard()
 assert(not isClient() and not isServer(),'singleplayer fixture only')
 assert(getWorld():getWorld()==WORLD,'wrong armour test world')
 local v=assert(D.vehicle)
 assert(v:getModData().cortadoArmourFixture,'not an owned armour fixture')
 return v
end
local cases={'BOTH_ON','SWITCH_OFF','LEFT_BULB_REMOVED','RIGHT_BULB_REMOVED','BATTERY_EMPTY','RESTORED'}
local originalFixture=D.fixture
D.fixture=function(index)
 originalFixture(index)
 local v=guard()
 if not v:getModData().cortadoArmourKeyGiven then
  getPlayer():getInventory():AddItem(assert(v:createVehicleKey()))
  v:getModData().cortadoArmourKeyGiven=true
 end
 log('FIXTURE',v:getScriptName(),'physicsShapes='..v:getScript():getPhysicsShapeCount(),
  'chassisCollision='..tostring(v:getScript():useChassisPhysicsCollision()))
end
function D.armourLights()
 local v=guard();assert(not D.armourSettler,'wait for current light check')
 assert(not getPlayer():getVehicle(),'exit before lighting review')
 getPlayer():teleportTo(v:getX()+2.4,v:getY()+1,0)
 local left=v:getPartById('HeadlightLeft');local right=v:getPartById('HeadlightRight')
 local battery=assert(v:getBattery():getInventoryItem())
 if not D.armourOriginal then
  D.armourOriginal={left=assert(left:getInventoryItem()),right=assert(right:getInventoryItem()),charge=v:getBatteryCharge()}
 end
 local original=D.armourOriginal
 D.armourCase=(D.armourCase or 0)%#cases+1
 local index=D.armourCase;local label=cases[index]
 left:setInventoryItem(original.left);right:setInventoryItem(original.right);battery:setUsedDelta(original.charge)
 if index==3 then left:setInventoryItem(nil) elseif index==4 then right:setInventoryItem(nil)
 elseif index==5 then battery:setUsedDelta(0) end
 v:setHeadlightsOn(index~=2);v:setNeedPartsUpdate(true)
 local expectedLeft=index~=2 and index~=3 and index~=5
 local expectedRight=index~=2 and index~=4 and index~=5
 getGameTime():setTimeOfDay(0);setGameSpeed(1)
 local start=getTimestampMs();local stable
 D.armourSettler=function()
  local c=getClimateManager();local now=getTimestampMs()
  local ready=c:getNightStrength()>.8 and c:getDayLightStrength()<.2
  if not ready then stable=nil elseif not stable then stable=now end
  if (stable and now-stable>3500) or now-start>35000 then
   Events.OnRenderTick.Remove(D.armourSettler);D.armourSettler=nil;setGameSpeed(0)
   local ok,err=pcall(function()
    assert(ready,'night climate did not settle')
    assert(left:getLight():getActive()==expectedLeft,'left native light state')
    assert(right:getLight():getActive()==expectedRight,'right native light state')
    assert(not v:isEngineRunning(),'light checks require stopped engine')
   end)
   if ok then log('PASS',label,'left='..tostring(expectedLeft),'right='..tostring(expectedRight),'charge='..v:getBatteryCharge())
   else log('FAIL',label,tostring(err)) end
  end
 end
 Events.OnRenderTick.Add(D.armourSettler)
end
Events.OnKeyPressed.Add(function(key)
 if key~=59 or getWorld():getWorld()~=WORLD then return end
 local ok,err=pcall(D.armourLights);if not ok then log('ERROR',tostring(err)) end
end)
log('REGISTERED','F1 cycles six native bulb/switch/battery cases')
