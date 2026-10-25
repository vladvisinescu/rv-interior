local function fixture()
    getTimestampMs = function() return 1000 end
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
    function vehicle:getId() return self.id end
    function vehicle:getSquare() return {} end
    function vehicle:getDriver() return self.driver end
    function vehicle:getVehicleTowing() return self.towing end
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
    function player:getX() return self.x or 10 end
    function player:getY() return self.y or 20 end
    function player:getZ() return 0 end
    function player:getVehicle() return self.vehicle end
    function player:isAccessLevel(level) return self.admin and level == 'admin' end
    function player:getOnlineID() return 42 end
    function player:getFullName() return 'Test Player' end
    dofile('common/media/lua/server/rvInteriorServer.lua')
    local function request(module, command, args, actor)
        -- Baseline scenarios speak the current wire protocol. Rejection cases below
        -- call the public event directly to exercise missing/forged values.
        if command == 'clientStartEnterInterior' and args and args.requestToken == nil then args.requestToken = 1 end
        if command == 'clientFinishExitInterior' and args and args.returnToken == nil then
            for i = #responses, 1, -1 do
                if responses[i].command == 'serverLeaveInterior' then args.returnToken = responses[i].args.returnToken; break end
            end
        end
        commandHandler(module, command, actor or player, args)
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

-- Numbered paints share the furnished pool, not one vehicle's room ownership.
player, vehicle, data, responses, request = fixture()
dofile('common/media/lua/server/VanChevyServerDeal.lua')
local nomadNames={'Base.ANomadStepVan','Base.ANomadStepVan2','Base.ANomadStepVan3'}
local nomadOwners, nomadRooms = {}, {}
for i, name in ipairs(nomadNames) do
    -- The deployed baseline retries random slots; current main samples a free
    -- list. Give both a valid sequence rather than an always-colliding stub.
    ZombRand=function() return i-1 end
    vehicle.id=123+i
    vehicle.data={cargo='kept-'..i}
    vehicle:getScript().getFullName=function() return name end
    request('RVInterior','clientStartEnterInterior',{vehicleId=vehicle.id})
    assert(vehicle.data.rvInterior and vehicle.data.cargo=='kept-'..i)
    local room=vehicle.data.rvInterior.interiorInstance
    assert(not nomadRooms[room], 'two numbered vans allocated the same owned room')
    nomadRooms[room]=true
    nomadOwners[i]=vehicle.data
end
local nomadPool='Base.85chevyStepVanTheCompleteRepair'
assert(data.rvInteriorMod.interiors[nomadPool].interiorCount==3)
vehicle.id=124;vehicle.data=nomadOwners[1]
vehicle:getScript().getFullName=function() return nomadNames[1] end
request('RVInterior','clientStartEnterInterior',{vehicleId=vehicle.id})
assert(vehicle.data==nomadOwners[1] and vehicle.data.cargo=='kept-1')
assert(data.rvInteriorMod.interiors[nomadPool].interiorCount==3, 're-entry allocated another numbered van room')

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

-- Every Ford uses the dedicated furnished pool, without sharing an allocation.
player, vehicle, data, responses, request = fixture()
dofile('common/media/lua/server/TrailerSemiServerDeal.lua')
vehicle:getScript().getFullName = function() return 'Base.FordTranscontinentalTrailer' end
player.vehicle = nil
vehicle.part = {getId = function() return 'TrunkDoor' end}
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
assert(vehicle.data.rvInterior and responses[1].args.vehicleName == 'Base.FordTranscontinentalTrailer')
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
assert(data.rvInteriorMod.interiors['Base.FordTranscontinentalTrailer'].interiorCount == 1)
assert(not data.rvInteriorMod.interiors['Base.Trailersemi'], 'Ford allocated a random cargo room')
local first = vehicle.data.rvInterior.interiorInstance
vehicle.data = {}
ZombRand = function() return 1 end
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
assert(vehicle.data.rvInterior.interiorInstance ~= first, 'two trailers share the same furnished room')
assert(data.rvInteriorMod.interiors['Base.FordTranscontinentalTrailer'].interiorCount == 2)
player, vehicle, data, responses, request = fixture()
dofile('common/media/lua/server/TrailerSemiServerDeal.lua')
vehicle:getScript().getFullName = function() return 'Base.FordTranscontinentalTrailer_biggastank' end
player.vehicle = nil
vehicle.part = {getId = function() return 'TrunkDoor' end}
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
assert(not vehicle.data.rvInterior and next(data) == nil and #responses == 0,
       'unregistered tanker reached authoritative allocation')
print('Transcontinental canonical server allocation and tanker rejection regressions passed')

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

-- Ancient solo counts do not identify which slots still belong to unloaded
-- vehicles. Hold new allocation until those old assignments are accounted for.
player, vehicle, data, responses, request, setDedicated = fixture()
setDedicated(false)
RVInterior.migrateSinglePlayer('Base.TestRV', 3, {false, {99, 88, 0}, 0, 0})
RVInterior.addVehicleInteriorInstanceAlias('Base.TestRV', 'carishousenum')
local legacyPool = data.rvInteriorMod.interiors['Base.TestRV']
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
assert(vehicle.data.rvInterior == nil and next(legacyPool.interiorData) == nil,
    'new vehicle claimed an unresolved legacy room')
assert(responses[#responses].command == 'serverLegacyRoomsPending')
local claims = {}
for _, instance in ipairs({7, 12, 25}) do
    vehicle.data = {carishousenum = instance, cargoMarker = instance}
    request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
    assert(vehicle.data.rvInterior.interiorInstance == instance and vehicle.data.cargoMarker == instance)
    assert(legacyPool.interiorData[instance].vehicleX == 10)
    assert(legacyPool.interiorCount == 3, 'discovering a legacy owner duplicated the allocation count')
    claims[instance] = vehicle.data
end
legacyPool.interiorData[7].fuelUsage = 1.25
local originalRecord = legacyPool.interiorData[7]
RVInterior.migrateSinglePlayer('Base.TestRV', 3, {true, {900, 800, 0}, 1, 1})
assert(legacyPool.interiorData[7] == originalRecord and originalRecord.fuelUsage == 1.25
    and originalRecord.vehicleX == 10, 'repeat migration replaced current room state')
vehicle.data = {}
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
assert(vehicle.data.rvInterior.interiorInstance == 1 and legacyPool.interiorCount == 4,
    'new allocation did not resume after old room ownership became known')
for instance, claim in pairs(claims) do assert(claim.rvInterior.interiorInstance == instance) end

-- A previously partial migration must acquire the same protection without
-- replacing its current-format coordinates, energy or room identity.
player, vehicle, data, responses, request = fixture()
ModData.add('rvInteriorMod', {interiors = {['Base.TestRV'] = {interiorCount = 3, interiorData = {
    [17] = {vehicleX = 40, vehicleY = 50, vehicleZ = 0, fuelUsage = 0.75}
}}}})
legacyPool = data.rvInteriorMod.interiors['Base.TestRV']
originalRecord = legacyPool.interiorData[17]
RVInterior.migrateSinglePlayer('Base.TestRV', 3, {false})
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
assert(vehicle.data.rvInterior == nil and legacyPool.interiorCount == 3)
assert(legacyPool.interiorData[17] == originalRecord and originalRecord.fuelUsage == 0.75)

-- A partial migration may include a newer room allocated by an older buggy
-- version. Resetting it cannot reduce the number of unresolved old owners.
RVInterior.addVehicleInteriorInstanceAlias('Base.TestRV', 'carishousenum')
vehicle.data = {rvInterior = {interiorInstance = 17}, carishousenum = 99}
player.admin = true
request('RVInteriorAdmin', 'clientResetVehicle', {vehicleId = 123})
assert(legacyPool.legacyInteriorCount == 3 and not legacyPool.interiorData[17])
vehicle.data = {}
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
assert(not vehicle.data.rvInterior, 'reset of a newer claim released an unknown legacy owner')

-- Migration while inside retains the only known return point. An explicit
-- reset releases that claim once and cannot resurrect it from a legacy alias.
player, vehicle, data, responses, request = fixture()
RVInterior.migrateSinglePlayer('Base.TestRV', 2, {true, {32, 44, 1}, 1, 3})
legacyPool = data.rvInteriorMod.interiors['Base.TestRV']
assert(legacyPool.interiorData[17].vehicleX == 32 and legacyPool.interiorData[17].vehicleZ == 1)
RVInterior.addVehicleInteriorInstanceAlias('Base.TestRV', 'carishousenum')
vehicle.data = {carishousenum = 17, untouchedCargo = 'keep'}
player.admin = true
request('RVInteriorAdmin', 'clientResetVehicle', {vehicleId = 123})
assert(not vehicle.data.rvInterior and not vehicle.data.carishousenum and vehicle.data.untouchedCargo == 'keep')
assert(not RVInterior.getVehicleModData(vehicle) and not legacyPool.interiorData[17],
    'explicit reset resurrected a legacy claim')
assert(legacyPool.interiorCount == 1)
request('RVInteriorAdmin', 'clientResetVehicle', {vehicleId = 123})
assert(legacyPool.interiorCount == 1, 'repeat reset released a second claim')
vehicle.data = {}
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
assert(not vehicle.data.rvInterior, 'reset freed an unrelated unknown legacy room')
vehicle.data = {carishousenum = 23}
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
vehicle.data = {}
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
assert(vehicle.data.rvInterior.interiorInstance == 1 and legacyPool.interiorData[23])
-- A save/reload after releasing the last old room must not rerun stale legacy
-- player coordinates or re-inflate the lower bound from the old world counter.
player, vehicle, data, responses, request = fixture()
RVInterior.migrateSinglePlayer('Base.TestRV', 1, {true, {32, 44, 1}, 1, 3})
legacyPool = data.rvInteriorMod.interiors['Base.TestRV']
RVInterior.addVehicleInteriorInstanceAlias('Base.TestRV', 'carishousenum')
vehicle.data = {carishousenum = 17};player.admin = true
request('RVInteriorAdmin', 'clientResetVehicle', {vehicleId = 123})
RVInterior.migrateSinglePlayer('Base.TestRV', 1, {true, {32, 44, 1}, 1, 3})
assert(legacyPool.interiorCount == 0 and next(legacyPool.interiorData) == nil,
    'repeat migration resurrected the final explicitly released room')
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
assert(vehicle.data.rvInterior.interiorInstance == 1)
-- A fully discovered old pool still obeys normal capacity limits.
player, vehicle, data, responses, request = fixture()
local fullPool = {interiorCount = 25, interiorData = {}}
for instance = 1,25 do fullPool.interiorData[instance] = {vehicleX = 10, vehicleY = 20, vehicleZ = 0} end
ModData.add('rvInteriorMod', {interiors = {['Base.TestRV'] = fullPool}})
RVInterior.migrateSinglePlayer('Base.TestRV', 25, {false})
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
assert(not vehicle.data.rvInterior and fullPool.interiorCount == 25)
assert(responses[#responses].command == 'serverNoFreeInteriors', 'known full pool bypassed capacity limit')
print('ancient solo ownership, partial migration and migration-aware reset regressions passed')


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
    local p, v, d, r, send, mode = fixture()
    local b = {charge = 0.65}
    function b:getCurrentUsesFloat() return self.charge end
    function b:setUsedDelta(value) self.charge = value end
    function v:getPartById() return {getCategory = function() return 'Battery' end,
                                   getInventoryItem = function() return b end} end
    local g = {fuel = 0, rendered = true, redraws = 0}
    FBORenderChunk = {DIRTY_REDRAW = 64}
    function g:getDoRender() return self.rendered end
    function g:setDoRender(value) self.rendered = value end
    function g:invalidateRenderChunkLevel(flag)
        assert(flag == FBORenderChunk.DIRTY_REDRAW)
        self.redraws = self.redraws + 1
    end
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
    return v, b, g, d, send, function() assert(pending); pending(); assert(not pending) end, mode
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

-- A native power failure must not strand a solo player. Exercise every native
-- generator operation on exit, retaining the stored destination and later usage.
for _, method in ipairs({'getFuel', 'setFuel', 'setActivated', 'setSurroundingElectricity'}) do
    local p, v, d, replies, request, solo = fixture()
    solo(false)
    request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
    local savedRoom = d.rvInteriorMod.interiors['Base.TestRV'].interiorData[1]
    savedRoom.powerVersion = 2
    savedRoom.batteryCharge = 0.65
    savedRoom.fuelLevel = 6.5
    savedRoom.batteryUsage = 0
    savedRoom.fuelUsage = 0
    local g = {setConnected = function() end, setCondition = function() end,
        getDoRender = function() return false end,
        getFuel = function() return 6 end, setFuel = function() end,
        setActivated = function() end, setSurroundingElectricity = function() end}
    g[method] = function() error('injected exit ' .. method .. ' failure') end
    instanceof = function(obj, name) return obj == g and name == 'IsoGenerator' end
    getSquare = function() return {getObjects = function() return {
        size = function() return 1 end, get = function() return g end,
    } end} end
    RVInterior.calculatePlayerInteriorInstance = function()
        return {vehicleName = 'Base.TestRV', interiorInstance = 1}
    end
    request('RVInterior', 'clientStartExitInterior', nil)
    local reply = replies[#replies]
    assert(reply.command == 'serverLeaveInterior', method .. ' prevented solo exit')
    assert(reply.args.x == 10 and reply.args.y == 20 and reply.args.z == 0,
        'power failure lost persisted return coordinates')
    assert(reply.args.returnToken > 0 and v.data.rvInterior.interiorInstance == 1)
    -- Recover the failing source and observe the same consumption once.
    g[method] = ({getFuel = function() return 6 end, setFuel = function() end,
        setActivated = function() end, setSurroundingElectricity = function() end})[method]
    request('RVInterior', 'clientStartExitInterior', nil)
    assert(savedRoom.fuelLevel == 6 and math.abs(savedRoom.fuelUsage - 0.5) < 1e-9,
        'power retry lost or double-counted consumption')
end
print('solo exit survives generator read/write failures and preserves pending energy')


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

-- The solo creation/reuse path hides its native object once, retaining power.
local soloMode
bus, bat, gen, records, send, tick, soloMode = poweredRoom()
soloMode(false)
send('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
send('RVInterior', 'clientFinishEnterInterior', nil); tick()
assert(not gen.rendered and gen.redraws == 1 and gen.fuel == 6.5 and gen.active)
send('RVInterior', 'clientFinishEnterInterior', nil); tick()
assert(gen.redraws == 1 and gen.fuel == 6.5 and bat.charge == 0.65,
       'hiding repeated cache work or changed battery accounting')
print('solo generator hiding retains native power and avoids repeated render invalidation')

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

-- Follow-up acknowledgements require an authorized return, matching durable room,
-- finite session ID, and actual proximity/occupancy. Rejections preserve pending energy.
player, vehicle, data, responses, request = fixture()
local energy = {charge = 0.8}
function energy:getCurrentUsesFloat() return self.charge end
function energy:setUsedDelta(value) self.charge = value end
function vehicle:getPartById() return {getCategory = function() return 'Battery' end,
    getInventoryItem = function() return energy end} end
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
local room = data.rvInteriorMod.interiors['Base.TestRV'].interiorData[1]
room.fuelUsage = 1
request('RVInterior', 'clientFinishExitInterior', {vehicleId = 123, returnToken = 1})
assert(energy.charge == 0.8 and room.fuelUsage == 1, 'unsolicited finish applied room usage')
RVInterior.calculatePlayerInteriorInstance = function() return {vehicleName = 'Base.TestRV', interiorInstance = 1} end
getSquare = function() return nil end
request('RVInterior', 'clientStartExitInterior', nil)
local capability = responses[#responses].args.returnToken
for _, id in ipairs({999, 123.5, math.huge, -math.huge, 0/0, '123'}) do
    request('RVInterior', 'clientFinishExitInterior', {vehicleId = id, returnToken = capability})
end
request('RVInterior', 'clientFinishExitInterior', {vehicleId = 123, returnToken = capability + 1})
vehicle.data.rvInterior = nil
request('RVInterior', 'clientFinishExitInterior', {vehicleId = 123, returnToken = capability})
vehicle.data.rvInterior = {interiorInstance = 2}
request('RVInterior', 'clientFinishExitInterior', {vehicleId = 123, returnToken = capability})
vehicle.data.rvInterior.interiorInstance = 1
player.vehicle = nil; player.x = 1000
request('RVInterior', 'clientFinishExitInterior', {vehicleId = 123, returnToken = capability})
player.x = 10; player.vehicle = {}
request('RVInterior', 'clientFinishExitInterior', {vehicleId = 123, returnToken = capability})
assert(energy.charge == 0.8 and room.fuelUsage == 1, 'forged/mismatched return mutated power')
player.vehicle = nil
request('RVInterior', 'clientFinishExitInterior', {vehicleId = 123, returnToken = capability})
assert(math.abs(energy.charge - 0.7) < 1e-9 and room.fuelUsage == 0)
room.fuelUsage = 1
request('RVInterior', 'clientFinishExitInterior', {vehicleId = 123, returnToken = capability})
assert(math.abs(energy.charge - 0.7) < 1e-9 and room.fuelUsage == 1, 'duplicate return retained its capability')
request('RVInterior', 'clientStartExitInterior', nil)
getTimestampMs = function() return 122000 end
request('RVInterior', 'clientFinishExitInterior', {vehicleId = 123})
assert(room.fuelUsage == 1, 'expired return remained authorized')

-- Position messages use the requesting driver (including a tow source), with only
-- a short verified lease for the same empty rolling vehicle after the driver leaves.
player, vehicle, data, responses, request = fixture()
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
room = data.rvInteriorMod.interiors['Base.TestRV'].interiorData[1]
room.vehicleX = -1
request('RVInterior', 'updateVehiclePosition', {vehicleId = 123})
assert(room.vehicleX == -1, 'non-driver changed the position record')
vehicle.driver = player
request('RVInterior', 'updateVehiclePosition', {vehicleId = 123})
assert(room.vehicleX == 10)
room.vehicleX = -1; player.vehicle = nil; vehicle.driver = nil
request('RVInterior', 'updateVehiclePosition', {vehicleId = 123})
assert(room.vehicleX == 10, 'verified empty rolling vehicle lost its final update')
room.vehicleX = -1; vehicle.driver = {}
request('RVInterior', 'updateVehiclePosition', {vehicleId = 123})
assert(room.vehicleX == -1, 'former driver controlled a different driver\'s vehicle')
vehicle.driver = nil; getTimestampMs = function() return 32000 end
request('RVInterior', 'updateVehiclePosition', {vehicleId = 123})
assert(room.vehicleX == -1, 'rolling lease never expired')
local tow = {isDriver = function(_, p) return p == player end,
    getVehicleTowing = function() return vehicle end}
player.vehicle = tow
request('RVInterior', 'updateVehiclePosition', {vehicleId = 123})
assert(room.vehicleX == 10, 'towing driver could not update the assigned trailer')

-- A separate vanilla event listener grants no permission to this mod's power work.
player, vehicle, data, responses, request = fixture()
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
player.vehicle = nil
local areaAllowed, locked, probes = true, false, 0
local mechanicPart = {getArea = function() return 'Engine' end,
    getDoor = function() return {isLocked = function() return locked end} end}
function vehicle:getPartById() return mechanicPart end
function vehicle:isInArea() return areaAllowed end
getSquare = function() probes = probes + 1 end
for _, cmd in ipairs({'setDoorOpen', 'uninstallPart', 'installPart'}) do
    local args = {vehicle = 999, part = cmd == 'setDoorOpen' and 'EngineDoor' or 'Battery', open = true}
    request('vehicle', cmd, args)
    args.vehicle = 123; player.x = 1000; request('vehicle', cmd, args)
    player.x = 10; areaAllowed = false; request('vehicle', cmd, args)
    areaAllowed = true; locked = true; request('vehicle', cmd, args)
    assert(probes == 0, 'untrusted battery/door hook reached power work')
    locked = false; request('vehicle', cmd, args)
    assert(probes > 0, 'legitimate mechanic hook was blocked')
    probes = 0
end
for _, instance in ipairs({0, math.huge, '1', 0/0}) do
    vehicle.data.rvInterior = {interiorInstance = instance}
    request('vehicle', 'installPart', {vehicle = 123, part = 'Battery'})
end
vehicle.data.rvInterior = nil
request('vehicle', 'installPart', {vehicle = 123, part = 'Battery'})
assert(probes == 0, 'invalid/unassigned room reached generator work')
request('vehicle', 'detachTrailer', {vehicle = 999})
request('vehicle', 'detachTrailer', {vehicle = math.huge})
request('vehicle', 'attachTrailer', {vehicleA = 123, vehicleB = 999})
assert(probes == 0, 'missing trailer reached power work')
print('return capability, driver/towing lease and independent vehicle-hook authority regressions passed')

-- Two characters may return from one shared room concurrently. A capability from
-- another local player is never sufficient, even when the vehicle/room is identical.
player, vehicle, data, responses, request = fixture()
local second = setmetatable({vehicle = vehicle}, {__index = player})
function second:getOnlineID() return 43 end
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
getSquare = function() return nil end
RVInterior.calculatePlayerInteriorInstance = function() return {vehicleName = 'Base.TestRV', interiorInstance = 1} end
request('RVInterior', 'clientStartExitInterior', nil)
local firstToken = responses[#responses].args.returnToken
request('RVInterior', 'clientStartExitInterior', nil, second)
local secondToken = responses[#responses].args.returnToken
assert(firstToken ~= secondToken)
local observed = 0
function vehicle:getPartById() observed = observed + 1 end
request('RVInterior', 'clientFinishExitInterior', {vehicleId = 123, returnToken = secondToken})
request('RVInterior', 'clientFinishExitInterior', {vehicleId = 123, returnToken = firstToken}, second)
assert(observed == 0, "another character's capability reached battery work")
request('RVInterior', 'clientFinishExitInterior', {vehicleId = 123, returnToken = firstToken})
assert(observed > 0)
observed = 0
request('RVInterior', 'clientFinishExitInterior', {vehicleId = 123, returnToken = secondToken}, second)
assert(observed > 0, "first character consumed the second character's return")
print('concurrent local-player return ownership regressions passed')

-- Repeated finish-entry requests must not accumulate generator-loading jobs.
player, vehicle, data, responses, request = fixture()
request('RVInterior', 'clientStartEnterInterior', {vehicleId = 123})
RVInterior.calculatePlayerInteriorInstance = function() return {vehicleName = 'Base.TestRV', interiorInstance = 1} end
local active = {}
Events.OnTick = {Add = function(fn) active[fn] = true end, Remove = function(fn) active[fn] = nil end}
getSquare = function() return nil end
request('RVInterior', 'clientFinishEnterInterior', nil)
request('RVInterior', 'clientFinishEnterInterior', nil)
local count = 0
for _ in pairs(active) do count = count + 1 end
assert(count == 1, 'duplicate finish-entry accumulated generator jobs')
local only = next(active)
for _ = 1,20 do only() end
assert(not next(active))
print('per-player generator job replacement regressions passed')
