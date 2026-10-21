-- Disposable server fixture only. No change to the repair's shipping Lua.
if not isServer() then return end
assert(type(rvInteriorPrototypePrepareTeleport)=='function','prototype agent missing')
assert(rvInteriorPrototypePrepareTeleport(nil)==false,'bridge accepted a missing player')
local original=sendServerCommand
sendServerCommand=function(player,module,command,args)
 if module=='RVInterior' and (command=='serverEnterInterior' or command=='serverLeaveInterior') then
  assert(rvInteriorPrototypePrepareTeleport(player),'native preparation refused')
  print('RV_BRIDGE_VALIDATED_TRANSITION',player:getUsername(),player:getAccessLevel(),command)
 end
 return original(player,module,command,args)
end
print('RV_BRIDGE_FIXTURE_READY')
