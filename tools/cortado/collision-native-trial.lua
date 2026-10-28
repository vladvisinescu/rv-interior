-- Single disposable world only. Static-box research, never a shipped mechanic.
if isClient() or isServer() then return end
local WORLD='RVInteriorRepair_CortadoCollision_20261028_Run65'
local C={};CortadoCollision=C
local function guard()
 assert(getWorld():getWorld()==WORLD,'Wrong collision world')
 local v=assert(CortadoReview.vehicle)
 assert(v:getScriptName()=='Base.Cortado65Nightcap' and v:getModData().cortadoCollisionFixture,'Wrong owned fixture')
 assert(not getPlayer():getVehicle() and math.abs(v:getCurrentSpeedKmHour())<.1,'Fixture must be parked and empty')
 return v
end
function C.audit(label)
 local v=guard();local s=v:getScript();local p=assert(v:getPartById('CortadoFrontAssembly'))
 assert(s:getPhysicsShapeCount()==2 and s:useChassisPhysicsCollision(),'Static candidate not loaded')
 for i=0,1 do
  local shape=s:getPhysicsShape(i)
  print('CORTADO_COLLISION','SHAPE',label,i,shape:getOffset():x(),shape:getOffset():y(),shape:getOffset():z(),
   shape:getExtents():x(),shape:getExtents():y(),shape:getExtents():z())
 end
 print('CORTADO_COLLISION','STATE',label,v:getScriptName(),p:getInventoryItem()~=nil,p:getCondition(),s:getPhysicsShapeCount())
end
function C.remove()
 local v=guard();local p=v:getPartById('CortadoFrontAssembly')
 C.item=assert(p:getInventoryItem());C.itemId=C.item:getID()
 p:setInventoryItem(nil);v:setNeedPartsUpdate(true)
 assert(not p:getInventoryItem());C.audit('CONTROLLED_REMOVED')
 CortadoReview.expected=nil;CortadoReview.wait('COLLISION_REMOVED',2)
end
function C.restore()
 local v=guard();local p=v:getPartById('CortadoFrontAssembly')
 assert(not p:getInventoryItem() and C.item and C.item:getID()==C.itemId)
 p:setInventoryItem(C.item);C.item=nil;v:setNeedPartsUpdate(true)
 assert(p:getInventoryItem():getID()==C.itemId);C.audit('SAME_ITEM_RESTORED')
 CortadoReview.expected=nil;CortadoReview.wait('COLLISION_RESTORED',2)
end
print('CORTADO_COLLISION','CONTROLS','C=CortadoCollision; CortadoReview.fixture(1); C.audit("FITTED"); C.remove(); C.restore()')
