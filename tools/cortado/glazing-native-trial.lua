-- Development-only, appended to the ordinary guarded review helper.
-- Controlled native window damage, not a crash or fabrication acceptance.
if isClient() or isServer() then return end
local WORLD='RVInteriorRepair_CortadoGlazing_20261027_Run50'
local windows={'Windshield','WindshieldRear','WindowFrontLeft','WindowFrontRight','WindowRearLeft','WindowRearRight'}
CortadoGlazing={}
local G=CortadoGlazing
local function guard()
 assert(getWorld():getWorld()==WORLD,'Wrong glazing world')
 local p=assert(getPlayer());local v=assert(CortadoReview.vehicle)
 assert(not p:getVehicle() and v:getModData().cortadoGlazingFixture,'Not an owned parked fixture')
 return p,v
end
local function log(...) print('CORTADO_GLAZING',...) end
function G.set(index,condition)
 local p,v=guard();assert(index>=0 and index<=6 and condition>=0 and condition<=100)
 v:repair();v:setRust(0)
 for _,id in ipairs({'DoorFrontLeft','DoorFrontRight','DoorRear'}) do v:getPartById(id):getDoor():setOpen(false) end
 for n,id in ipairs(windows) do
  local part=assert(v:getPartById(id));local window=assert(part:getWindow());window:setOpen(false)
  assert(part:getInventoryItem() and part:getCondition()==100 and not window:isDestroyed(),'Repair did not restore '..id)
  if n==index and condition<100 then window:damage(100-condition) end
 end
 v:doDamageOverlay();v:setNeedPartsUpdate(true)
 for n,id in ipairs(windows) do
  local part=v:getPartById(id);local expected=n==index and condition or 100
  assert(part:getCondition()==expected,'Unexpected condition '..id)
  assert((part:getInventoryItem()==nil)==(expected==0),'Unexpected native pane presence '..id)
  log('STATE',v:getScriptName(),id,part:getCondition(),part:getWindow():isDestroyed())
 end
 p:teleportTo(v:getX()+2.4,v:getY()+1,0);getGameTime():setTimeOfDay(12)
 CortadoReview.expected=nil;CortadoReview.wait('GLAZING_'..index..'_'..condition,2)
 log('CASE',v:getScriptName(),index==0 and 'INTACT' or windows[index],condition,'other_panes=100')
end
function G.fixture(index)
 assert(getWorld():getWorld()==WORLD)
 CortadoReview.fixture(index);G.set(0,100)
end
function G.otherSide()
 guard();CortadoReview.otherSide();G.set(0,100)
end
log('CONTROLS','G=CortadoGlazing; G.fixture(1..6); G.set(0..6,0/50/100); G.otherSide()')
