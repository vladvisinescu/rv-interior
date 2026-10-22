package.path = "common/media/lua/shared/?.lua;" .. package.path
local API = require "RVInterior_API"
local writes, requests = 0, 0
getWorld = function() return {getMap = function() return "vehicle_interior;Muldraugh, KY" end} end
RVInterior.addInterior("Base.Test", {1000, 1000, 0})
RVInterior.addVehicleInteriorInstanceAlias("Base.Test", "oldRoom")
RVInterior.shareInterior("Base.Alias", "Base.Test")
local data = {oldRoom = 3}
local vehicle = {getScript = function() return {getFullName = function() return "Base.Alias" end} end,
    getId = function() return 8 end, getModData = function() return data end,
    getSquare = function() return {} end}
RVInterior.getVehicleModData = function() error("reader migrated data") end
local snapshot = assert(API.getVehicleSnapshot(vehicle))
assert(snapshot.vehicleName == "Base.Test" and snapshot.interiorInstance == 3 and data.rvInterior == nil)
snapshot.interiorInstance = 22
assert(API.getVehicleSnapshot(vehicle).interiorInstance == 3)
local position = RVInterior.getGeneratorCoordinates("Base.Test", 25)
assert(API.identifyGenerator(position).interiorInstance == 25)
position.x = position.x + 1
assert(API.identifyGenerator(position) == nil, "ordinary nearby generators retain their identity")
getCell = function() return {getGridSquare = function() return nil end,
    getOrCreateGridSquare = function() error("reader loaded a remote square") end} end
assert(API.getPowerSnapshot({vehicleName="Base.Test", interiorInstance=3}).freshness == "unavailable")
local player = {getOnlineID = function() return 17 end, getPlayerNum = function() return 1 end,
    getVehicle = function() return nil end, getX = function() return 1000 end, getY = function() return 1000 end,
    isDead = function() return false end}
local room = API.getPlayerContext(player)
assert(room.interiorInstance == 1)
room.interiorInstance = 10
assert(API.getPlayerContext(player).interiorInstance == 1)
local target = {vehicleId=8, scriptName="Base.Alias", interiorInstance=3}
RVInterior.apiEntryEligibility = function() return target end
RVInterior.enterInterior = function() requests = requests + 1 end
assert(API.requestEnter(player, {vehicleId=9}) == false and requests == 0)
assert(API.requestEnter(player, target) and requests == 1)
RVInterior.apiEntryEligibility = function() return nil, "locked" end
assert(API.requestEnter(player, target) == false and requests == 1)
local calls = 0
assert(not API.on("RVInterior.transition", "bad", function() end))
assert(API.on("RVInterior.transition", "addon.broken", function(payload) payload.phase="wrong"; error("isolated") end))
assert(not API.on("RVInterior.transition", "addon.broken", function() end))
assert(API.on("RVInterior.transition", "addon.healthy", function(payload)
    assert(payload.phase == "entering" and payload.playerNum == 1 and payload.playerId == 17)
    calls = calls + 1
end))
API._transition("entering", player, {vehicleName="Base.Test", interiorInstance=3}, 8)
assert(calls == 1 and API.off("RVInterior.transition", "addon.broken"))
print("RV API copied reads, legacy aliases without migration, unavailable power, stale requests and isolated listeners passed")

Events = setmetatable({}, {__index=function(t,k)
    local event={Add=function() end, Remove=function() end}; rawset(t,k,event); return event end})
ISVehicleMenu = {showRadialMenu=function() end, showRadialMenuOutside=function() end,
    getVehicleToInteractWith=function() return vehicle end}
Keyboard = {KEY_NONE=0}
isServer = function() return false end
getText = function(key) return key end
getWorld = function() return {getMap=function() return "vehicle_interior" end,
    getGameMode=function() return "Multiplayer" end} end
SandboxVars = {RVInterior={NotWhenChased=false, SafeZombieDistance=0}}
getCell = function() return {getGridSquare=function() return nil end,
    getNearestVisibleZombie=function() return nil end,
    getOrCreateGridSquare=function() error("eligibility created a remote square") end} end
player.getX=function() return 10 end
player.getY=function() return 10 end
player.isAccessLevel=function() return false end
local locked, moving = false, false
vehicle.getUseablePart=function() return {getId=function() return "TrunkDoor" end} end
vehicle.isTrunkLocked=function() return locked end
vehicle.isDriver=function() return moving end
vehicle.getCurrentSpeedKmHour=function() return moving and 5 or 0 end
RVInterior.canEnterFromBack("Base.Alias", true)
dofile("common/media/lua/client/rvInteriorClient.lua")
local eligible = assert(API.getEntryEligibility(player))
assert(eligible.access == "unavailable" and data.rvInterior == nil,
    "advisory safehouse read never creates a square or migrates an alias")
locked = true
local target, reason = API.getEntryEligibility(player)
assert(not target and reason == "locked")
locked, moving = false, true
assert(API.getEntryEligibility(player) == nil)
print("RV client eligibility preserves rear locks/movement and defers unloaded access to authority")
