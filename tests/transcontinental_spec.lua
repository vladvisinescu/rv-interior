package.path = "common/media/lua/shared/?.lua;" .. package.path
-- Exercise the real exterior radial and guarded request for the enclosed trailer.
Events = setmetatable({}, {__index = function() return {Add = function() end} end})
RVInterior = nil
dofile('common/media/lua/shared/rvInteriorShared.lua')
dofile('common/media/lua/server/TrailerSemiServerDeal.lua')
local name = 'Base.FordTranscontinentalTrailer'
assert(RVInterior.hasInteriorParameters(name), 'Ford enclosed trailer has no interior registration')
assert(RVInterior.getVehicleName(name) == name)
local params = RVInterior.getInteriorParameters(name)
assert(params ~= RVInterior.getInteriorParameters('Base.Trailersemi'), 'Ford still uses random cargo layouts')
assert(params.entryPoint[1] == 25606 and params.entryPoint[2] == 13825)
local data = {rvInterior = {interiorInstance = 7}, transcontinental = {kept = true}}
assert(RVInterior.getVehicleModData({getModData = function() return data end}, params) == data.rvInterior)
assert(data.rvInterior.interiorInstance == 7 and data.transcontinental.kept)
for _, unsupported in ipairs({'Base.FordTranscontinentalTrailer_biggastank',
        'Base.FordTranscontinentalTrailer_smallgastank', 'Base.FordTranscontinental6x2_army'}) do
    assert(not RVInterior.hasInteriorParameters(unsupported), 'unverified vehicle gained entry')
end

local locked, partId, currentName = true, 'TrunkDoor', name
local vehicle = {
    getScript = function() return {getFullName = function() return currentName end} end,
    getUseablePart = function() if partId then return {getId = function() return partId end} end end,
    isTrunkLocked = function() return locked end,
    getCurrentSpeedKmHour = function() return 0 end,
    isDriver = function() return false end,
    getId = function() return 23 end,
    playPartSound = function() end,
}
local player = {
    getVehicle = function() return nil end,
    getPlayerNum = function() return 0 end,
    isSeatedInVehicle = function() return false end,
}
local slices, oldCalls, requests = {}, 0, {}
ISVehicleMenu = {
    showRadialMenu = function() end,
    showRadialMenuOutside = function() oldCalls = oldCalls + 1 end,
    getVehicleToInteractWith = function() return vehicle end,
}
getPlayerRadialMenu = function() return {addSlice = function(_, label, _, callback, actor)
    slices[#slices+1] = {label, callback, actor}
end} end
getWorld = function() return {
    getMap = function() return 'vehicle_interior;Muldraugh, KY' end,
    getGameMode = function() return 'Sandbox' end,
} end
SandboxVars = {RVInterior = {SafeZombieDistance = 0, NotWhenChased = false}}
isServer = function() return false end
getTimestampMs = function() return 0 end
getCell = function() return {getNearestVisibleZombie = function() return nil end} end
getText = function(key) return key end
getTexture = function() return {} end
Keyboard = {KEY_NONE = 0}
sendClientCommand = function(actor, module, command, args)
    requests[#requests+1] = {actor, module, command, args}
end
dofile('common/media/lua/client/rvInteriorClient.lua')
ISVehicleMenu.showRadialMenuOutside(player)
assert(#slices == 0, 'locked trailer exposes entry')
locked = false; partId = nil
ISVehicleMenu.showRadialMenuOutside(player)
assert(#slices == 0, 'out-of-range trailer exposes entry')
partId = 'TranscontinentalTrailerToolboxdoor'
ISVehicleMenu.showRadialMenuOutside(player)
assert(#slices == 0, 'side toolbox grants rear entry')
partId = 'TrunkDoor'
ISVehicleMenu.showRadialMenuOutside(player)
assert(oldCalls == 4 and #slices == 1 and slices[1][1] == 'UI_enterrvinterior',
       'rear radial lost existing entries or omitted RV entry')
local entry = slices[1]
locked = true; entry[2](entry[3])
assert(#requests == 0, 'stale radial bypasses a newly locked trailer')
locked = false; partId = nil; entry[2](entry[3])
assert(#requests == 0, 'stale radial bypasses rear proximity')
partId = 'TrunkDoor'; entry[2](entry[3])
assert(#requests == 1 and requests[1][2] == 'RVInterior' and
       requests[1][3] == 'clientStartEnterInterior' and requests[1][4].vehicleId == 23)
currentName = 'Base.FordTranscontinentalTrailer_biggastank'
ISVehicleMenu.showRadialMenuOutside(player)
assert(#slices == 1 and oldCalls == 5, 'tanker receives an enclosed cargo interior')
print('Transcontinental rear entry, locks, proximity and canonical ownership regressions passed')
