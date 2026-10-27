-- Bounded, development-only extension. Never ships; no production-world use.
if isClient() or isServer() then return end
local WORLD='RVInteriorRepair_CortadoReadability_20261027_Run56'
local function guard()
 assert(getWorld():getWorld()==WORLD,'Wrong readability world')
 return assert(CortadoReview.vehicle)
end
local function log(...) print('CORTADO_READABILITY',...) end
function CortadoGlazing.clearBothLiving()
 local v=guard()
 CortadoGlazing.set(5,0)
 v:getPartById('WindowRearRight'):getWindow():damage(100)
 v:doDamageOverlay();v:setNeedPartsUpdate(true)
 assert(not v:getPartById('WindowRearLeft'):getInventoryItem())
 assert(not v:getPartById('WindowRearRight'):getInventoryItem())
 log('BOTH_LIVING_REMOVED',v:getScriptName())
end
function CortadoGlazing.collisionAudit()
 guard()
 for _,edition in ipairs({'Nightcap','Sunbrew','CriticalBrew','NightcapStock','SunbrewStock','CriticalBrewStock'}) do
  local s=assert(getScriptManager():getVehicle('Base.Cortado65'..edition))
  -- This is the resolved native script, after template expansion/Loaded().
  assert(s:getPhysicsShapeCount()==0 and s:useChassisPhysicsCollision(),
   'Unexpected resolved collision contract for '..edition)
  local e=s:getExtents();local c=s:getPhysicsChassisShape();local o=s:getCenterOfMassOffset()
  log('COLLISION',edition,s:getPhysicsShapeCount(),s:useChassisPhysicsCollision(),
   e:x(),e:y(),e:z(),c:x(),c:y(),c:z(),o:x(),o:y(),o:z())
 end
end
log('CONTROLS','G.clearBothLiving(); G.collisionAudit(); existing G.set/fixture controls retained')
