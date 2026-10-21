local function fixture()
    getWorld = function() return {getMap = function() return 'vehicle_interior;Muldraugh, KY' end} end
    local commandHandler
    Events = {
        OnClientCommand = {Add = function(fn) commandHandler = fn end},
        EveryHours = {Add = function() end},
    }
    local dedicated, debugMode = true, true
    isClient = function() return false end
    isServer = function() return dedicated end
    isDebugEnabled = function() return debugMode end
    local data, responses = {}, {}
    ModData = {
        exists = function(key) return data[key] ~= nil end,
        get = function(key) return data[key] end,
        add = function(key, value) data[key] = value end,
    }
    sendServerCommand = function(player, module, command, args)
        responses[#responses + 1] = {command = command, args = args}
    end
    triggerEvent = function(_, module, command, args)
        responses[#responses + 1] = {command = command, args = args}
    end
    ZombRand = function() return 0 end
    RVInterior = nil
    dofile('common/media/lua/shared/rvInteriorShared.lua')
    RVInterior.addInterior('Base.TestRV', {1000, 1000, 0})
    RVInterior.canEnterFromBack('Base.TestRV', true)
    RVInterior.isPlayerTrespassingInInterior = function(_, player) return player.trespassing end
    local script = {getFullName = function() return 'Base.TestRV' end}
    local vehicle = {data = {}, speed = 0, id = 123}
    function vehicle:getScript() return script end
    function vehicle:getModData() return self.data end
    function vehicle:isTrunkLocked() return self.locked end
    function vehicle:getUseablePart() return self.part end
    function vehicle:isDriver(player) return self.driver == player end
    function vehicle:getCurrentSpeedKmHour() return self.speed end
    function vehicle:getPartById() return nil end
    function vehicle:getVehicleTowedBy() return nil end
    function vehicle:getX() return 10 end
    function vehicle:getY() return 20 end
    function vehicle:getZ() return 0 end
    getVehicleById = function(id) if id == vehicle.id then return vehicle end end
    local player = {vehicle = vehicle}
    function player:getVehicle() return self.vehicle end
    function player:isAccessLevel(level) return self.admin and level == 'admin' end
    function player:getOnlineID() return 42 end
    function player:getFullName() return 'Test Player' end
    dofile('common/media/lua/server/rvInteriorServer.lua')
    local function request(module, command, args)
        commandHandler(module, command, player, args)
    end
    return player, vehicle, data, responses, request,
        function(value) dedicated = value end
end

-- Server debug does not grant normal clients permission to reset or reassign rooms.
local player, vehicle, data, responses, request = fixture()
vehicle.data.rvInterior = {interiorInstance = 1}
for _, command in ipairs({'clientGetAssignedNumber', 'clientPromptTeleport',
        'clientAdminTeleport', 'clientPromptAssignedNumber', 'clientSetAssignedNumber', 'clientResetVehicle'}) do
    request('RVInteriorAdmin', command, {vehicleId = 123, interiorInstance = 2})
end
assert(vehicle.data.rvInterior.interiorInstance == 1 and next(data) == nil and #responses == 0,
       'unprivileged client changed room ownership or invoked an admin action')

-- Authorized admin calls still work, but malformed/out-of-range assignments do not.
player.admin = true
for _, instance in ipairs({0, -1, 26, 1.5, '2', math.huge}) do
    request('RVInteriorAdmin', 'clientSetAssignedNumber', {vehicleId = 123, interiorInstance = instance})
end
request('RVInteriorAdmin', 'clientSetAssignedNumber', {vehicleId = 999, interiorInstance = 2})
request('RVInteriorAdmin', 'clientSetAssignedNumber', nil)
assert(vehicle.data.rvInterior.interiorInstance == 1 and #responses == 0)
request('RVInteriorAdmin', 'clientSetAssignedNumber', {vehicleId = 123, interiorInstance = 2})
assert(vehicle.data.rvInterior.interiorInstance == 2 and #responses == 1)

-- An occupant can enter through the normal authoritative path.
player, vehicle, data, responses, request = fixture()
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
assert(vehicle.data.rvInterior.interiorInstance == 1)
assert(data.rvInteriorMod.interiors['Base.TestRV'].interiorCount == 1)
assert(responses[1].command == 'serverEnterInterior')
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
assert(data.rvInteriorMod.interiors['Base.TestRV'].interiorCount == 1, 'repeated entry duplicated the room allocation')

local function rejectedEntry(configure)
    local p, v, d, r, send = fixture()
    configure(p, v)
    send('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
    assert(v.data.rvInterior == nil and next(d) == nil and #r == 0,
           'rejected entry mutated room allocation or sent a teleport')
end
rejectedEntry(function(p, v) v.driver = p; v.speed = 1 end)
rejectedEntry(function(p) p.vehicle = {} end)
rejectedEntry(function(p, v) p.vehicle = nil; v.locked = true end)
rejectedEntry(function(p) p.vehicle = nil end) -- No usable rear part, including out of range.
rejectedEntry(function(p, v) p.vehicle = nil; v.part = {getId = function() return 'EngineDoor' end} end)
rejectedEntry(function(p) p.trespassing = true end)

-- Nearby unlocked rear access remains available.
player, vehicle, data, responses, request = fixture()
player.vehicle = nil
vehicle.part = {getId = function() return 'DoorRear' end}
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
assert(vehicle.data.rvInterior and responses[1].command == 'serverEnterInterior')

-- Preserve the original rule allowing seated passengers to enter a moving vehicle's interior.
player, vehicle, data, responses, request = fixture()
vehicle.driver = {}; vehicle.speed = 10
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
assert(vehicle.data.rvInterior and responses[1].command == 'serverEnterInterior')
print('server access regressions passed')

-- Singleplayer debug tools remain usable, without relying on multiplayer privileges.
local setDedicated
player, vehicle, data, responses, request, setDedicated = fixture()
setDedicated(false)
request('RVInteriorAdmin', 'clientSetAssignedNumber', {vehicleId = 123, interiorInstance = 2})
assert(vehicle.data.rvInterior.interiorInstance == 2 and #responses == 1)
print('singleplayer admin and repeated allocation regressions passed')

-- B42 battery items expose getCurrentUsesFloat, not the removed getUsedDelta.
player, vehicle, data, responses, request = fixture()
local battery = {charge = 0.65}
function battery:getCurrentUsesFloat() return self.charge end
function battery:setUsedDelta(value) self.charge = value end
local part = {getCategory = function() return 'Battery' end, getInventoryItem = function() return battery end}
function vehicle:getPartById(id) if id == 'Battery' then return part end end
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
assert(responses[1].command == 'serverEnterInterior')
assert(data.rvInteriorMod.interiors['Base.TestRV'].interiorData[1].batteryCharge == 0.65)
assert(battery.charge == 0.65, 'entry changed the battery charge')
print('Build 42 battery entry regression passed')

-- Native B42 turns empty command tables into nil. Exit must still reach the return path;
-- payload-bearing entry/admin commands must continue rejecting missing data.
player, vehicle, data, responses, request = fixture()
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
RVInterior.calculatePlayerInteriorInstance = function()
    return {vehicleName = 'Base.TestRV', interiorInstance = 1}
end
getSquare = function() return nil end -- unloaded generator: use the persisted room state
request('RVInterior', 'clientStartExitInterior', nil)
assert(responses[2].command == 'serverLeaveInterior')
assert(responses[2].args.x == 10 and responses[2].args.y == 20)
local callbacks = {}
Events.OnTick = {Add = function(fn) callbacks[#callbacks + 1] = fn end, Remove = function() end}
request('RVInterior', 'clientFinishEnterInterior', nil)
assert(#callbacks == 1, 'empty finish-entry request never started generator loading')
local count = #responses
request('RVInterior', 'clientStartEnterInterior', nil)
request('RVInteriorAdmin', 'clientResetVehicle', nil)
assert(#responses == count and vehicle.data.rvInterior.interiorInstance == 1)
print('Build 42 empty command and return dispatch regressions passed')

-- Native B42 generators clamp fuel to ten litres. A full battery must not become
-- a phantom 90% loss when the next entry observes that clamp.
local function poweredRoom()
    local p, v, d, r, send = fixture()
    local b = {charge = 0.65}
    function b:getCurrentUsesFloat() return self.charge end
    function b:setUsedDelta(value) self.charge = value end
    function v:getPartById() return {getCategory = function() return 'Battery' end,
                                   getInventoryItem = function() return b end} end
    local g = {fuel = 0}
    function g:getFuel() return self.fuel end
    function g:setFuel(value) self.fuel = math.min(10, math.max(0, value)) end
    function g:setActivated(value) self.active = value end
    function g:setSurroundingElectricity() end
    function g:setConnected() end
    function g:setCondition() end
    instanceof = function(obj, name) return obj == g and name == 'IsoGenerator' end
    getSquare = function() return {getObjects = function() return {
        size = function() return 1 end, get = function() return g end,
    } end} end
    local pending
    Events.OnTick = {Add = function(fn) pending = fn end, Remove = function() pending = nil end}
    RVInterior.calculatePlayerInteriorInstance = function()
        return {vehicleName = 'Base.TestRV', interiorInstance = 1}
    end
    return v, b, g, d, send, function() assert(pending); pending(); assert(not pending) end
end
local bus, bat, gen, records, send, tick = poweredRoom()
send('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
send('RVInterior', 'clientFinishEnterInterior', nil); tick()
assert(gen.fuel == 6.5 and gen.active and bat.charge == 0.65)
gen.fuel = 6
send('RVInterior', 'clientStartExitInterior', nil)
send('RVInterior', 'clientFinishExitInterior', {vehicleId = 123})
assert(math.abs(bat.charge - 0.60) < 1e-9, 'half-litre consumption did not drain five percent')
send('RVInterior', 'clientFinishExitInterior', {vehicleId = 123})
assert(math.abs(bat.charge - 0.60) < 1e-9, 'repeated synchronization double-counted consumption')

-- Preserve a legacy baseline plus pending changes from both sides across migration.
bus, bat, gen, records, send, tick = poweredRoom()
bus.data.rvInterior = {interiorInstance = 1}
ModData.add('rvInteriorMod', {interiors = {['Base.TestRV'] = {interiorCount = 1, interiorData = {
    [1] = {batteryCharge = 0.8, batteryUsage = 0.2, fuelLevel = 60, fuelUsage = 10}
}}}})
bat.charge = 0.8; gen.fuel = 6
send('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
assert(math.abs(bat.charge - 0.7) < 1e-9, 'legacy pending fuel usage lost in migration')
send('RVInterior', 'clientFinishEnterInterior', nil); tick()
assert(math.abs(gen.fuel - 4) < 1e-9, 'legacy pending battery usage lost in migration')
send('RVInterior', 'clientStartExitInterior', nil)
send('RVInterior', 'clientFinishExitInterior', {vehicleId = 123})
local saved = records.rvInteriorMod.interiors['Base.TestRV'].interiorData[1]
assert(saved.powerVersion == 2 and math.abs(saved.fuelLevel - 4) < 1e-9)
assert(math.abs(bat.charge - 0.7) < 1e-9, 'legacy state converted more than once')
print('Build 42 litre accounting and legacy power migration regressions passed')

-- An existing save without the map must fail before allocation, battery work or teleport.
player, vehicle, data, responses, request = fixture()
getWorld = function() return {getMap = function() return 'Brandenburg, KY;Muldraugh, KY' end} end
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
assert(vehicle.data.rvInterior == nil and next(data) == nil)
assert(#responses == 1 and responses[1].command == 'serverInteriorMapMissing')
getWorld = function() return {getMap = function() return 'not_vehicle_interior;Muldraugh, KY' end} end
assert(not RVInterior.isInteriorMapSelected(), 'substring matched the wrong map')

-- Fresh native generators require a real item. Constructor exceptions must not leak tick callbacks,
-- and a broken generator must not prevent returning to persisted vehicle coordinates.
player, vehicle, data, responses, request = fixture()
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
RVInterior.calculatePlayerInteriorInstance = function() return {vehicleName = 'Base.TestRV', interiorInstance = 1} end
local pending = {}
Events.OnTick = {Add = function(fn) pending[fn] = true end, Remove = function(fn) pending[fn] = nil end}
getSquare = function() return {getCell = function() return {} end, getObjects = function() return {
    size = function() return 0 end,
} end} end
local nativeItem = {}
instanceItem = function(name) assert(name == 'Base.Generator'); return nativeItem end
local attempts = 0
IsoGenerator = {new = function(item)
    assert(item == nativeItem, 'native constructor received a nil/wrong item')
    attempts = attempts + 1
    error('simulated native constructor failure')
end}
request('RVInterior', 'clientFinishEnterInterior', nil)
local callback = next(pending)
assert(callback); callback()
assert(not next(pending) and attempts == 1, 'native exception leaked generator callback')
request('RVInterior', 'clientStartExitInterior', nil)
assert(responses[#responses].command == 'serverLeaveInterior' and responses[#responses].args.x == 10)

-- Missing item definitions use a bounded wait rather than passing nil to native code.
instanceItem = function() return nil end
request('RVInterior', 'clientFinishEnterInterior', nil)
callback = next(pending)
for _ = 1, 20 do callback() end
assert(not next(pending) and attempts == 2, 'missing item caused native calls or an unbounded wait')
print('existing-save admission and generator failure recovery regressions passed')

-- Recreating the hidden generator must preserve its recorded energy rather than reporting
-- an empty new object as a full battery's worth of consumption.
bus, bat, gen, records, send, tick = poweredRoom()
getSquare = function() return {getCell = function() return {} end, getObjects = function() return {
    size = function() return 0 end,
} end} end
instanceItem = function() return nativeItem end
IsoGenerator = {new = function(item) assert(item == nativeItem); gen.fuel = 0; return gen end}
send('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
send('RVInterior', 'clientFinishEnterInterior', nil); tick()
assert(gen.fuel == 6.5 and gen.active)
send('RVInterior', 'clientFinishEnterInterior', nil); tick()
assert(gen.fuel == 6.5 and gen.active, 'recreation lost the saved energy baseline')
send('RVInterior', 'clientFinishExitInterior', {vehicleId = 123})
assert(bat.charge == 0.65, 'generator recreation emptied the vehicle battery')
print('fresh generator creation and energy-preserving recreation regressions passed')

-- Campers! has a real, visible battery: power must come from it while hitched,
-- retaining the original tow-battery fallback only for hidden/absent batteries.
bus, bat, gen, records, send, tick = poweredRoom()
local towBattery = {charge = 0.9}
function towBattery:getCurrentUsesFloat() return self.charge end
function towBattery:setUsedDelta(value) self.charge = value end
local towPart = {getInventoryItem = function() return towBattery end}
function bus:getVehicleTowedBy() return {getPartById = function() return towPart end} end
send('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
send('RVInterior', 'clientFinishEnterInterior', nil); tick()
assert(gen.fuel == 6.5 and bat.charge == 0.65 and towBattery.charge == 0.9)
gen.fuel = 6
send('RVInterior', 'clientStartExitInterior', nil)
send('RVInterior', 'clientFinishExitInterior', {vehicleId = 123})
assert(math.abs(bat.charge - 0.6) < 1e-9 and towBattery.charge == 0.9,
       'hitched camper drained the tow vehicle instead of its own battery')

bus, bat, gen, records, send, tick = poweredRoom()
function bus:getPartById() return {getCategory = function() return 'nodisplay' end} end
function bus:getVehicleTowedBy() return {getPartById = function() return towPart end} end
send('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
send('RVInterior', 'clientFinishEnterInterior', nil); tick()
assert(gen.fuel == 9 and towBattery.charge == 0.9, 'hidden trailer battery lost its original tow-power fallback')
print('camper own-battery priority and existing tow-battery fallback regressions passed')
