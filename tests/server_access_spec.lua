local function fixture()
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
