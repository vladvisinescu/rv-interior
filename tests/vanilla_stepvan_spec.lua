-- Reported Deck vehicle: Base.StepVan. Exercise the real radial/API request path.
package.path = 'common/media/lua/shared/?.lua;' .. package.path
Events = setmetatable({}, {__index = function() return {Add = function() end} end})
isServer = function() return false end
getWorld = function() return {
    getMap = function() return 'vehicle_interior;Muldraugh, KY' end,
    getGameMode = function() return 'Sandbox' end,
} end
getTimestampMs = function() return 1000 end
getText = function(key) return key end
getTexture = function(path) return path end
Keyboard = {KEY_NONE = 0}
SandboxVars = {RVInterior = {NotWhenChased = false, SafeZombieDistance = 0}}
getCell = function() return {getNearestVisibleZombie = function() return nil end} end

local API = require 'NomadWheels_API'
dofile('common/media/lua/server/VanChevyServerDeal.lua')
dofile('common/media/lua/server/VanStepServerDeal.lua')
local params = RVInterior.getInteriorParameters('Base.StepVan')
assert(params.entryPoint[1] == 24300 and params.entryPoint[2] == 13200)
assert(RVInterior.getVehicleName('Base.StepVanMail') == 'Base.StepVan')
assert(RVInterior.getVehicleName('Base.StepVan_Heralds') == 'Base.StepVan')
assert(RVInterior.getVehicleName('Base.StepVan_MobileLibrary') == 'Base.StepVan')
assert(RVInterior.getVehicleName('Base.85chevyStepVan') == 'Base.chevystepvan')
for _, name in ipairs({'Base.StepVanSmashedFront', 'Base.StepVanMailSmashedRear',
        'Base.StepVanUnknown', 'Base.Van', 'Base.Trailermovingmedium'}) do
    assert(not RVInterior.hasInteriorParameters(name), 'unverified vehicle gained support')
end
for slot = 1, 25 do
    local coords = RVInterior.getInteriorCoordinates('Base.StepVan', slot)
    local owner = RVInterior.calculatePlayerInteriorInstance({
        getX = function() return coords.x + 0.5 end,
        getY = function() return coords.y + 0.5 end,
    })
    assert(owner.vehicleName == 'Base.StepVan' and owner.interiorInstance == slot)
    assert(RVInterior.getGeneratorCoordinates('Base.StepVan', slot).y == coords.y + 13)
end

local name, part, locked = 'Base.StepVan', 'DoorRear', false
local data, slices, commands, vanillaCalls = {}, {}, {}, 0
local vehicle = {
    getScript = function() return {getFullName = function() return name end} end,
    getId = function() return 123 end,
    getSquare = function() return {} end,
    getModData = function() return data end,
    getCurrentSpeedKmHour = function() return 0 end,
    isDriver = function() return false end,
    getUseablePart = function() return {getId = function() return part end} end,
    isTrunkLocked = function() return locked end,
}
local player = {
    getPlayerNum = function() return 0 end,
    getOnlineID = function() return 42 end,
    getVehicle = function() return nil end,
    getX = function() return 10 end, getY = function() return 20 end,
    isDead = function() return false end,
    isSeatedInVehicle = function() return false end,
}
ISVehicleMenu = {
    showRadialMenu = function() end,
    showRadialMenuOutside = function() vanillaCalls = vanillaCalls + 1 end,
    getVehicleToInteractWith = function() return vehicle end,
}
getPlayerRadialMenu = function() return {addSlice = function(_, ...)
    slices[#slices + 1] = {...}
end} end
sendClientCommand = function(_, module, command, args)
    commands[#commands + 1] = {module = module, command = command, args = args}
end
dofile('common/media/lua/client/rvInteriorClient.lua')
ISVehicleMenu.showRadialMenuOutside(player)
assert(vanillaCalls == 1 and #slices == 1 and slices[1][1] == 'UI_enterrvinterior',
    'Chevalier rear radial omitted entry or replaced native actions')
local target = assert(API.getEntryEligibility(player))
assert(target.vehicleName == 'Base.StepVan' and data.rvInterior == nil)
assert(API.requestEnter(player, target))
assert(#commands == 1 and commands[1].command == 'clientStartEnterInterior'
    and commands[1].args.vehicleId == 123 and commands[1].args.requestToken,
    'Chevalier entry did not use the guarded vehicle identity request')
locked = true
slices = {}
ISVehicleMenu.showRadialMenuOutside(player)
assert(#slices == 0 and not API.requestEnter(player, target) and #commands == 1,
    'locked rear door allowed entry')
locked, part = false, 'DoorFrontLeft'
ISVehicleMenu.showRadialMenuOutside(player)
assert(#slices == 0 and not API.requestEnter(player, target), 'front door allowed rear-only entry')
part, name = 'DoorRear', 'Base.StepVan_Heralds'
ISVehicleMenu.showRadialMenuOutside(player)
assert(#slices == 1 and API.getEntryEligibility(player).vehicleName == 'Base.StepVan')
assert(vanillaCalls == 4 and data.rvInterior == nil, 'menu browsing mutated ownership')
print('Vanilla Chevalier radial, guarded request, rear locks and independent room slots passed')
