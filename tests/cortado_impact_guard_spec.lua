-- A diagnostic must reject settings that silently suppress crash damage.
local world='RVInteriorRepair_CortadoImpact_20261028_Run66'
local seated,seat,god,moving=true,0,true,0
local attached,mutations,speed=0,0,nil
local start
local v={}
local p={getVehicle=function() return seated and v or nil end,
 isGodMod=function() return god end,
 setGodMod=function() mutations=mutations+1 end,
 teleportTo=function() mutations=mutations+1 end}
function v:getSeat() return seat end
function v:getCurrentSpeedKmHour() return moving end
function isClient() return false end
function isServer() return false end
function getPlayer() return p end
function getWorld() return {getWorld=function() return world end} end
function setGameSpeed(value) speed=value end
Events={OnKeyPressed={Add=function() end},OnGameStart={Add=function(fn) start=fn end},
 OnRenderTick={Add=function() attached=attached+1 end}}
dofile('tools/cortado/impact-native-trial.lua')
CortadoImpact.vehicle=v
local function rejects(fragment)
 local ok,err=pcall(CortadoImpact.arm)
 assert(not ok and string.find(tostring(err),fragment,1,true),tostring(err))
 assert(attached==0 and mutations==0,'Rejected diagnostic changed state')
end
rejects('god mode suppresses')
world='UnrelatedWorld';rejects('Wrong impact world');world='RVInteriorRepair_CortadoImpact_20261028_Run66'
seat=1;rejects('Enter driver seat');seat=0
god=false;moving=5;rejects('Parked fixture required');moving=0
assert(pcall(start),'Copied seated player should leave setup pending, not throw')
assert(speed==0 and mutations==0 and attached==0,'Pending setup touched the copied driver')
print('Cortado impact diagnostic rejects god mode, wrong world/seat and movement; seated-copy setup is inert')
