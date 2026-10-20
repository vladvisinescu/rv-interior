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
