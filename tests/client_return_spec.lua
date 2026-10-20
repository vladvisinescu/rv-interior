-- Exercise registered command/event behavior, rather than private source helpers.
local function event()
    local callbacks = {}
    return {
        Add = function(fn) callbacks[fn] = true end,
        Remove = function(fn) callbacks[fn] = nil end,
        fire = function(...)
            local snapshot = {}
            for fn in pairs(callbacks) do snapshot[#snapshot + 1] = fn end
            for _, fn in ipairs(snapshot) do fn(...) end
        end,
        count = function()
            local n = 0
            for _ in pairs(callbacks) do n = n + 1 end
            return n
        end,
    }
end

local function fixture()
    getWorld = function() return {getMap = function() return 'vehicle_interior;Muldraugh, KY' end} end
    Events = setmetatable({}, { __index = function(t, key)
        local value = event(); rawset(t, key, value); return value
    end })
    RVInterior = nil
    dofile("common/media/lua/shared/rvInteriorShared.lua")
    RVInterior.vehicleHasInteriorParameters = function(v) return v ~= nil end
    ISVehicleMenu = {
        showRadialMenu = function() end,
        showRadialMenuOutside = function() end,
        getVehicleToInteractWith = function() return nil end,
    }
    Keyboard = { KEY_NONE = 0 }
    TickControl = nil
    ModOptions = nil
    isServer = function() return false end
    getText = function(key) return key end
    local players = {}
    for slot, id in ipairs({6, 11}) do
        local player = { slot = slot - 1, id = id, moves = 0, messages = {} }
        player.getOnlineID = function(self) return self.id end
        player.getPlayerNum = function(self) return self.slot end
        player.Say = function(self, message) self.messages[#self.messages + 1] = message end
        player.getCurrentSquare = function(self) return self.square end
        function player:teleportTo(x, y, z)
            self.X, self.Y, self.Z = x, y, z
            self.moves = self.moves + 1
        end
        players[slot - 1] = player
    end
    getNumActivePlayers = function() return 2 end
    getSpecificPlayer = function(slot) return players[slot] end
    local vehicleLookups = 0
    getCell = function()
        vehicleLookups = vehicleLookups + 1
        return { getVehicles = function() return { iterator = function()
            return {hasNext = function() return false end}
        end } end }
    end
    local acknowledgements = 0
    sendClientCommand = function() acknowledgements = acknowledgements + 1 end
    dofile('common/media/lua/client/rvInteriorClient.lua')
    local function leave(id, boat)
        Events.OnServerCommand.fire('RVInterior', 'serverLeaveInterior', {
            playerId = id, x = 100, y = 200, z = 0, isBoat = boat,
            vehicleName = 'Base.TestRV', interiorInstance = 1,
        })
    end
    return players, leave, function() return vehicleLookups, acknowledgements end
end

-- Online IDs with a different remainder must still reach the correct local slot.
local players, leave = fixture()
leave(6)
assert(players[0].moves == 1 and players[1].moves == 0, 'command targeted wrong split-screen player')
leave(11)
assert(players[1].moves == 1 and Events.OnPlayerUpdate.count() == 2)
leave(999)
assert(players[0].moves == 1 and players[1].moves == 1, 'unknown online ID moved a local player')
Events.OnServerCommand.fire('RVInterior', 'serverLeaveInterior', nil)

-- Missing map squares must time out; another local player's updates must not consume the budget.
local inspect
players, leave, inspect = fixture()
leave(6, true) -- Boat compatibility must work without the optional boat mod loaded.
for _ = 1, 600 do Events.OnPlayerUpdate.fire(players[1]) end
assert(Events.OnPlayerUpdate.count() == 1 and #players[0].messages == 0)
for _ = 1, 500 do Events.OnPlayerUpdate.fire(players[0]) end
assert(Events.OnPlayerUpdate.count() == 0, 'missing square leaked return callback')
assert(players[0].messages[1] == 'UI_rvInteriorReturnFailed', 'timeout was silent')
local lookups, acknowledgements = inspect()
assert(lookups == 0 and acknowledgements == 0, 'timeout continued into vehicle work')

-- Loaded squares with no vehicle must also stop, including no work after the final attempt.
players, leave, inspect = fixture()
players[0].square = {}
leave(6)
for _ = 1, 500 do Events.OnPlayerUpdate.fire(players[0]) end
lookups, acknowledgements = inspect()
assert(lookups == 499 and acknowledgements == 0)
assert(Events.OnPlayerUpdate.count() == 0)

-- A duplicate response replaces the previous wait, restoring optional boat callbacks once.
players, leave = fixture()
TickControl = { main = function() end }
Events.OnTick.Add(TickControl.main)
leave(6, true)
leave(6, true)
assert(Events.OnPlayerUpdate.count() == 1, 'duplicate response accumulated callbacks')
assert(Events.OnTick.count() == 0, 'boat updates resumed during an active transition')
for _ = 1, 500 do Events.OnPlayerUpdate.fire(players[0]) end
assert(Events.OnTick.count() == 1 and Events.OnPlayerUpdate.count() == 0)

-- A vehicle removed between request and response must fail before changing seats/coordinates.
players = fixture()
Events.OnServerCommand.fire('RVInterior', 'serverEnterInterior', {playerId = 6, interiorInstance = 1})
assert(players[0].moves == 0 and players[0].messages[1] == 'UI_cantEnter')
print('client return regressions passed')

-- Busy loaded areas must not add a frame of return delay for every unrelated vehicle.
-- The vehicle arriving in a later snapshot must still be found, using canonical room identity.
players, leave, inspect = fixture()
players[0].square = {}
RVInterior.addInterior('Base.TestRV', {1000, 1000, 0})
RVInterior.shareInterior('Base.TestVariant', 'Base.TestRV')
local loaded, checked, entered = {}, 0, 0
for i = 1, 160 do
    loaded[i] = {getScript = function()
        checked = checked + 1
        return {getFullName = function() return 'Base.Unsupported' end}
    end}
end
local target = {
    getScript = function() return {
        getFullName = function() return 'Base.TestVariant' end,
        getPassengerCount = function() return 1 end,
    } end,
    getModData = function() return {rvInterior = {interiorInstance = 1}} end,
    isSeatInstalled = function() return true end,
    isSeatOccupied = function() return false end,
    getPassengerPosition = function() return {getOffset = function() return {} end} end,
    enter = function() entered = entered + 1 end,
    getId = function() return 42 end,
}
RVInterior.getLoadedVehicles = function()
    local snapshot = {}
    for i, vehicle in ipairs(loaded) do snapshot[i] = vehicle end
    return snapshot
end
triggerEvent = function() end
getTimestampMs = function() return 0 end
leave(6)
Events.OnPlayerUpdate.fire(players[1])
assert(checked == 0, 'another local player performed return-search work')
Events.OnPlayerUpdate.fire(players[0])
assert(checked <= 8 and entered == 0, 'return scan exceeded its per-update budget')
loaded[#loaded + 1] = target -- Already-taken snapshots must not hide newly streamed vehicles forever.
local updates = 1
while Events.OnPlayerUpdate.count() > 0 and updates < 60 do
    local checkedBefore = checked
    Events.OnPlayerUpdate.fire(players[0])
    assert(checked - checkedBefore <= 8, 'return scan exceeded its per-update budget')
    updates = updates + 1
end
assert(entered == 1 and updates <= 45 and Events.OnPlayerUpdate.count() == 0,
       'busy-area return delayed completion or lost a vehicle streamed during the search')
local _, finished = inspect()
assert(finished == 1 and #players[0].messages == 0, 'successful return did not finish exactly once')
print('bounded busy-area return search regressions passed (' .. updates .. ' player updates)')

-- Radial wrappers preserve the original menu and perform RV eligibility work once.
players = fixture()
local eligibilityChecks, slices = 0, 0
RVInterior.addRadialMenu = function()
    eligibilityChecks = eligibilityChecks + 1
    return {}, 'Base.TestRV', {addSlice = function() slices = slices + 1 end}, {}
end
RVInterior.canEnterFromBackList = {}
players[0].isSeatedInVehicle = function() return true end
ISVehicleMenu.showRadialMenu(players[0])
assert(eligibilityChecks == 1 and slices == 1, 'inside radial repeated eligibility work')
ISVehicleMenu.showRadialMenuOutside(players[0])
assert(eligibilityChecks == 2, 'outside radial repeated eligibility work')
print('radial eligibility regressions passed')

-- Repeated driver/seat events must not create overlapping background movement watchers.
players = fixture()
local driving, loaded = true, true
local drivenVehicle = {
    isDriver = function() return driving end,
    getSquare = function() if loaded then return {} end end,
    getCurrentSpeedKmHour = function() return 0 end,
}
players[0].getVehicle = function() return drivenVehicle end
Events.OnEnterVehicle.fire(players[0])
Events.OnSwitchVehicleSeat.fire(players[0])
Events.OnEnterVehicle.fire(players[0])
assert(Events.OnPlayerUpdate.count() == 1, 'driver events accumulated background callbacks')
driving = false
Events.OnPlayerUpdate.fire(players[0])
assert(Events.OnPlayerUpdate.count() == 0, 'parked vehicle watcher survived after its driver left')
driving = true
Events.OnEnterVehicle.fire(players[0])
assert(Events.OnPlayerUpdate.count() == 1, 'driver watcher could not restart')
loaded = false
Events.OnPlayerUpdate.fire(players[0])
assert(Events.OnPlayerUpdate.count() == 0, 'unloaded vehicle retained its watcher')
players[0].getVehicle = function() return nil end
Events.OnEnterVehicle.fire(players[0])
print('movement watcher regressions passed')

-- Administrative responses must use the same actual local-player routing.
players = fixture()
dofile('common/media/lua/client/rvInteriorClientAdminMenu.lua')
Events.OnServerCommand.fire('RVInteriorAdmin', 'serverResetVehicle', {playerId = 6})
assert(players[0].messages[1] == 'UI_rvdebug_isreset' and #players[1].messages == 0)
Events.OnServerCommand.fire('RVInteriorAdmin', 'serverResetVehicle', {playerId = 999})
Events.OnServerCommand.fire('RVInteriorAdmin', 'serverResetVehicle', nil)
assert(#players[0].messages == 1 and #players[1].messages == 0)
print('admin reply routing regressions passed')

-- A dead character stops producing update events: clear its waits without touching another local player.
players, leave = fixture()
local vehicleForDeath = {
    isDriver = function() return true end,
    getSquare = function() return {} end,
    getCurrentSpeedKmHour = function() return 0 end,
}
players[0].getVehicle = function() return vehicleForDeath end
Events.OnEnterVehicle.fire(players[0])
leave(6)
leave(11)
assert(Events.OnPlayerUpdate.count() == 3)
Events.OnPlayerDeath.fire(players[0])
assert(Events.OnPlayerUpdate.count() == 1, 'dead character retained its wait or driving callback')
for _ = 1, 500 do Events.OnPlayerUpdate.fire(players[1]) end
assert(Events.OnPlayerUpdate.count() == 0 and #players[1].messages == 1)
print('character lifecycle cleanup regressions passed')

-- Build 42 players no longer expose the old isNPC method.
players = fixture()
assert(RVInterior.addRadialMenu(players[0]) == nil)
print('Build 42 player compatibility regression passed')

-- An enabled mod alone is insufficient: reject stale server entry before moving or exiting a seat.
players = fixture()
getWorld = function() return {getMap = function() return 'Muldraugh, KY' end} end
Events.OnServerCommand.fire('RVInterior', 'serverEnterInterior', {playerId = 6, interiorInstance = 1})
assert(players[0].moves == 0 and players[0].messages[1] == 'UI_rvInteriorMapNotSelected')
assert(Events.OnPlayerUpdate.count() == 0)

-- A procedural floor, stale square, nil square, or wrong local player's updates must not finish entry.
local function entering()
    local ps, _, counts = fixture()
    RVInterior.addInterior('Base.TestRV', {1000, 1000, 0})
    local vehicle = {getScript = function() return {getFullName = function() return 'Base.TestRV' end} end,
                     getSeat = function() return -1 end, exit = function() end}
    ISVehicleMenu.getVehicleToInteractWith = function() return vehicle end
    getPlayerVehicleDashboard = function() return {setVehicle = function() end} end
    ps[0].faceLocation = function() end
    ps[0].isSitOnGround = function() return false end
    local function enter()
        Events.OnServerCommand.fire('RVInterior', 'serverEnterInterior', {playerId = 6, interiorInstance = 1})
    end
    enter()
    return ps, counts, enter
end
players, inspect = entering()
players[0].square = {getX = function() return 1000 end, getY = function() return 1000 end,
                     getZ = function() return 0 end, getFloor = function() return {} end,
                     getRoom = function() return nil end}
for _ = 1, 600 do Events.OnPlayerUpdate.fire(players[1]) end
local _, acknowledgementsBefore = inspect()
assert(Events.OnPlayerUpdate.count() == 1 and acknowledgementsBefore == 0)
for _ = 1, 500 do Events.OnPlayerUpdate.fire(players[0]) end
local _, commands = inspect()
assert(commands == 1 and Events.OnPlayerUpdate.count() == 0, 'failed entry did not request one automatic return')
assert(players[0].messages[1] == 'UI_rvInteriorEntryFailed')

players, inspect = entering()
players[0].square = {getX = function() return 1000 end, getY = function() return 1000 end,
                     getZ = function() return 0 end, getFloor = function() return {} end,
                     getRoom = function() return {} end}
getTimestampMs = function() return 0 end
Events.OnPlayerUpdate.fire(players[0])
_, commands = inspect()
assert(commands == 1 and Events.OnPlayerUpdate.count() == 0, 'valid interior did not finish entry')
local enterAgain
players, inspect, enterAgain = entering()
enterAgain()
assert(Events.OnPlayerUpdate.count() == 1, 'repeated entry leaked callbacks')
Events.OnPlayerDeath.fire(players[0])
assert(Events.OnPlayerUpdate.count() == 0, 'death leaked entry callback')
print('existing-save and missing-room entry recovery regressions passed')

-- Optional UIs reuse the native guarded requests, including map checks and standing up on exit.
players, _, inspect = fixture()
getWorld = function() return {getMap = function() return 'Muldraugh, KY' end} end
RVInterior.enterInterior(players[0])
local _, sent = inspect()
assert(sent == 0 and players[0].moves == 0 and players[0].messages[1] == 'UI_rvInteriorMapNotSelected',
       'optional entry bypassed the native missing-map guard')
local seatedOnGround = true
players[0].isSitOnGround = function() return seatedOnGround end
players[0].setSitOnGround = function(_, value) seatedOnGround = value end
RVInterior.exitInterior(players[0])
_, sent = inspect()
assert(sent == 1 and not seatedOnGround and players[0].moves == 0,
       'optional exit must stand up and request the normal authoritative return')
print('optional UI guarded entry/exit request regressions passed')
