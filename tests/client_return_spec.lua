package.path = "common/media/lua/shared/?.lua;" .. package.path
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
    getPlayerLoot = nil
    ISInventoryPage = nil
    getTimestampMs = function() return 0 end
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
    RVInterior.addInterior('Base.TestRV', {1000, 1000, 0})
    local players = {}
    for slot, id in ipairs({6, 11}) do
        local player = { slot = slot - 1, id = id, moves = 0, messages = {} }
        player.getVehicle = function(self) return self.vehicle end
        player.faceLocation = function() end
        player.getOnlineID = function(self) return self.id end
        player.getPlayerNum = function(self) return self.slot end
        player.Say = function(self, message) self.messages[#self.messages + 1] = message end
        player.getCurrentSquare = function(self) return self.square end
        player.getX = function(self) return self.X end
        player.getY = function(self) return self.Y end
        function player:teleportTo(x, y, z)
            -- Native B42 float overload floors x/y before its integer teleport.
            self.X, self.Y, self.Z = math.floor(x), math.floor(y), z
            self.lastX, self.lastY = self.X, self.Y
            self.moves = self.moves + 1
        end
        function player:setX(x) self.X = x end
        function player:setY(y) self.Y = y end
        function player:setLastX(x) self.lastX = x end
        function player:setLastY(y) self.lastY = y end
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
    local returnToken = 0
    local function leave(id, boat)
        returnToken = returnToken + 1
        Events.OnServerCommand.fire('RVInterior', 'serverLeaveInterior', {
            returnToken = returnToken, playerId = id, x = 100, y = 200, z = 0, isBoat = boat,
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
assert(players[1].moves == 1 and Events.OnTick.count() == 2)
leave(999)
assert(players[0].moves == 1 and players[1].moves == 1, 'unknown online ID moved a local player')
Events.OnServerCommand.fire('RVInterior', 'serverLeaveInterior', nil)

-- Missing map squares must time out; another local player's updates must not consume the budget.
local inspect
players, leave, inspect = fixture()
leave(6, true) -- Boat compatibility must work without the optional boat mod loaded.
for _ = 1, 600 do Events.OnPlayerUpdate.fire(players[1]) end
assert(Events.OnTick.count() == 1 and #players[0].messages == 0)
for _ = 1, 500 do Events.OnTick.fire() end
assert(Events.OnTick.count() == 0, 'missing square leaked return callback')
assert(players[0].messages[1] == 'UI_rvInteriorReturnRecovered', 'timeout was silent')
local lookups, acknowledgements = inspect()
assert(lookups == 0 and acknowledgements == 0, 'timeout continued into vehicle work')

-- Loaded squares with no vehicle must also stop, including no work after the final attempt.
players, leave, inspect = fixture()
players[0].square = {}
leave(6)
for _ = 1, 500 do Events.OnTick.fire() end
lookups, acknowledgements = inspect()
assert(lookups == 499 and acknowledgements == 0)
assert(Events.OnTick.count() == 0)

-- A newer response replaces the previous wait, restoring optional boat callbacks once.
players, leave = fixture()
TickControl = { main = function() end }
Events.OnTick.Add(TickControl.main)
leave(6, true)
leave(6, true)
assert(Events.OnTick.count() == 1, 'duplicate response accumulated callbacks')
assert(Events.OnTick.count() == 1, 'boat updates resumed during an active transition')
for _ = 1, 500 do Events.OnTick.fire() end
assert(Events.OnTick.count() == 1)

-- An unsolicited reply is ignored before changing seats/coordinates.
players = fixture()
Events.OnServerCommand.fire('RVInterior', 'serverEnterInterior', {playerId = 6, interiorInstance = 1})
assert(players[0].moves == 0 and #players[0].messages == 0)
print('client return regressions passed')

-- Busy loaded areas must not add a frame of return delay for every unrelated vehicle.
-- The vehicle arriving in a later snapshot must still be found, using canonical room identity.
players, leave, inspect = fixture()
players[0].square = {}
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
        getPassenger = function() return {getId = function() return 'Driver' end} end,
    } end,
    getModData = function() return {rvInterior = {interiorInstance = 1}} end,
    isSeatInstalled = function() return true end,
    isSeatOccupied = function() return false end,
    getPassengerPosition = function() return {getOffset = function() return {} end} end,
    enter = function(self, _, p) entered = entered + 1; p.vehicle = self end,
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
Events.OnTick.fire()
assert(checked <= 8 and entered == 0, 'return scan exceeded its per-update budget')
loaded[#loaded + 1] = target -- Already-taken snapshots must not hide newly streamed vehicles forever.
local updates = 1
while select(2, inspect()) == 0 and updates < 60 do
    local checkedBefore = checked
    Events.OnTick.fire()
    assert(checked - checkedBefore <= 8, 'return scan exceeded its per-update budget')
    updates = updates + 1
end
assert(entered == 1 and updates <= 45 and Events.OnTick.count() == 1,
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
assert(Events.OnPlayerUpdate.count() == 1 and Events.OnTick.count() == 2)
Events.OnPlayerDeath.fire(players[0])
assert(Events.OnPlayerUpdate.count() == 0 and Events.OnTick.count() == 1, 'dead character retained its wait or driving callback')
for _ = 1, 500 do Events.OnTick.fire() end
assert(Events.OnTick.count() == 0 and #players[1].messages == 1)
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
local function entering(deferReply)
    local ps, _, counts = fixture()
    local vehicle = {getScript = function() return {getFullName = function() return 'Base.TestRV' end} end,
                     getSeat = function() return -1 end, exit = function() end,
                     getId = function() return 123 end, getModData = function() return {} end,
                     isDriver = function() return false end,
                     getCurrentSpeedKmHour = function() return 0 end}
    ISVehicleMenu.getVehicleToInteractWith = function() return vehicle end
    getPlayerVehicleDashboard = function() return {setVehicle = function() end} end
    ps[0].faceLocation = function() end
    ps[0].isSitOnGround = function() return false end
    -- Capture the request actually issued by the guarded entry callback.
    ps[0].vehicle = vehicle
    SandboxVars = {RVInterior = {NotWhenChased = false, SafeZombieDistance = 0}}
    getCell = function() return {getNearestVisibleZombie = function() end} end
    RVInterior.isPlayerTrespassingInInterior = function() return false end
    local token, sent = nil, 0
    sendClientCommand = function(_, _, command, args)
        if command == 'clientStartEnterInterior' then token = args.requestToken
        else sent = sent + 1 end
    end
    counts = function() return 0, sent end
    local function reply(overrides)
        local args = {playerId = 6, interiorInstance = 1, vehicleId = 123,
            vehicleName = 'Base.TestRV', requestToken = token}
        for k, v in pairs(overrides or {}) do args[k] = v end
        Events.OnServerCommand.fire('RVInterior', 'serverEnterInterior', args)
    end
    local function enter()
        RVInterior.enterInterior(ps[0])
        if not deferReply then reply() end
    end
    enter()
    return ps, counts, enter, vehicle, reply, function() return token end
end
players, inspect = entering()
assert(players[0].X == 1000.5 and players[0].Y == 1000.5 and players[0].Z == 0,
       'native teleport truncation left entry on a wall corner')
assert(players[0].lastX == players[0].X and players[0].lastY == players[0].Y,
       'entry left previous position on the wall corner')
assert(players[1].moves == 0 and players[1].X == nil, 'centering moved another local player')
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

-- Centre the allocated slot, preserving canonical/generator coordinates. The
-- safehouse new-character path must use the same placement without a callback.
local entryPlayers, _, _, _, slotReply = entering(true)
RVInterior.shareInterior('Base.TestAlias', 'Base.TestRV')
slotReply({interiorInstance = 25})
local p = entryPlayers[0]
assert(p.X == 1240.5 and p.Y == 1240.5 and p.lastX == p.X and p.lastY == p.Y)
local anchor = RVInterior.getInteriorCoordinates('Base.TestAlias', 25)
local generator = RVInterior.getGeneratorCoordinates('Base.TestAlias', 25)
assert(anchor.x == 1240 and anchor.y == 1240 and generator.x == 1240 and generator.y == 1249,
       'centering shifted durable room or generator coordinates')
Events.OnPlayerDeath.fire(p) -- End the entry wait before exercising OnNewGame.
p.X, p.Y = 1241.2, 1242.8
Events.OnNewGame.fire(p)
assert(p.X == 1240.5 and p.Y == 1240.5 and p.lastX == p.X and p.lastY == p.Y)
assert(Events.OnPlayerUpdate.count() == 0, 'new-character placement leaked an entry wait')
print('centred entry and interior respawn preserve allocation anchors and local-player routing')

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

-- Replies are capabilities for one concrete request/vehicle, not whichever van
-- happens to be nearby when the network responds. Two local players stay isolated.
local enterRequest, requested, reply
players, inspect, enterRequest, requested, reply = entering(true)
ISVehicleMenu.getVehicleToInteractWith = function() return {} end
reply()
assert(players[0].moves == 0 and #players[0].messages == 1)
ISVehicleMenu.getVehicleToInteractWith = function() return requested end
reply()
assert(players[0].moves == 0, 'rejected reply could be replayed')
players, inspect, enterRequest, requested, reply = entering(true)
reply({requestToken = 999})
reply({vehicleId = 999})
assert(players[0].moves == 0, 'wrong request or vehicle changed coordinates')
enterRequest()
reply({vehicleName = 'Base.OtherPool'})
assert(players[0].moves == 0, 'reply switched the canonical room pool')
enterRequest()
getTimestampMs = function() return 31000 end
reply()
assert(players[0].moves == 0, 'expired entry moved the player')
players, inspect, enterRequest, requested, reply = entering(true)
local reusedId = {getId = function() return 123 end}
ISVehicleMenu.getVehicleToInteractWith = function() return reusedId end
reply()
assert(players[0].moves == 0, 'streamed numeric ID reuse replaced the requested vehicle')
players, inspect, enterRequest, requested, reply = entering(true)
reply({playerId = 11})
assert(players[0].moves == 0 and players[1].moves == 0, 'entry reply crossed player ownership')
reply()
reply()
assert(players[0].moves == 1 and Events.OnPlayerUpdate.count() == 1, 'duplicate entry moved or registered twice')
print('delayed/replayed/replaced entry identity regressions passed')

-- A missing offset must not hide a later usable seat. All-full/removed seats
-- must either use a checked exterior route or explicitly recover inside.
local function noSeatReturn(mode)
    local ps, leaveRoom, counts = fixture()
    local p = ps[0]
    p.square = {}
    local fakeUsed, exitChecks, seats = false, 0, {}
    local position = {getOffset = function() return {} end, getArea = function() return nil end}
    local script = {getFullName = function() return 'Base.TestRV' end,
        getPassengerCount = function() return 3 end,
        getPassenger = function(_, seat) return {getId = function() return seat == 0 and 'DAMNFakeSeat' or 'Seat' end} end}
    local v = {getScript = function() return script end,
        getModData = function() return {rvInterior = {interiorInstance = 1}} end,
        getId = function() return 42 end, getZ = function() return 0 end,
        getCurrentSpeedKmHour = function() return mode == 'moving' and 10 or 0 end,
        isSeatInstalled = function(_, seat) return mode == 'alternate' or seat == 0 end,
        isSeatOccupied = function() return false end,
        getPassengerPosition = function(_, seat, id)
            if id == 'inside' and seat == 2 then return nil end
            return position
        end,
        enter = function(self, seat, player) seats[#seats + 1] = seat; fakeUsed = fakeUsed or seat == 0; player.vehicle = self end,
        isExitBlocked = function(_, seat)
            exitChecks = exitChecks + 1
            if mode == 'exception' then error('native exit placement failed') end
            return mode == 'blocked'
        end,
        getPassengerPositionWorldPos = function() return {x = function() return 102 end, y = function() return 201 end} end,
    }
    Vector3f = {new = function() return {} end}
    getSquare = function() if mode ~= 'unloaded' then return {getFloor = function() return {} end,
        isFree = function() return true end} end end
    RVInterior.getLoadedVehicles = function() return {v} end
    triggerEvent = function() end
    leaveRoom(6, mode == 'boat')
    -- Native movement may overwrite teleports issued inside this character event.
    -- Placement must remain deferred until the frame-level tick.
    Events.OnPlayerUpdate.fire(p)
    assert(p.moves == 1 and p.X == 100, 'return placement ran inside native character movement')
    Events.OnTick.fire()
    local _, ack = counts()
    assert(not fakeUsed and Events.OnTick.count() == (ack == 1 and 1 or 0), 'placeholder used or return callback retained')
    if mode == 'alternate' then
        assert(#seats == 1 and seats[1] == 1 and ack == 1 and p.vehicle == v, 'missing offset concealed a valid seat')
    elseif mode == 'outside' then
        assert(ack == 1 and p.X == 102 and p.Y == 201 and p.messages[1] == 'UI_rvInteriorNoSeatOutside')
    else
        assert(ack == 0 and p.X == 1000.5 and p.Y == 1000.5 and p.messages[1] == 'UI_rvInteriorReturnRecovered',
            'unsafe return acknowledged success or left player at the vehicle origin: '..mode)
    end
    if mode == 'moving' or mode == 'boat' then assert(exitChecks == 0, 'unsafe exterior work ran for boat/traffic') end
end
for _, mode in ipairs({'alternate', 'outside', 'blocked', 'unloaded', 'moving', 'boat', 'exception'}) do noSeatReturn(mode) end
print('real-seat fallback, native exterior eligibility and explicit interior recovery regressions passed')

-- The Transcontinental trailer has no seats. Its rear tile can be obstructed
-- or still streaming when the trailer itself becomes available.
local function trailerReturn(mode)
    local ps, leaveRoom, counts = fixture()
    local player = ps[0]
    player.square = {}
    RVInterior.canEnterFromBack('Base.TestRV', true)
    local rear = {}
    local position = {getX = function() return 106 end, getY = function() return 200 end}
    local script = {
        getFullName = function() return 'Base.TestRV' end,
        getPassengerCount = function() return 0 end,
        getAreaById = function(_, id) assert(id == 'TruckBed'); return rear end,
    }
    local vehicle = {
        getScript = function() return script end,
        getModData = function() return {rvInterior = {interiorInstance = 1}} end,
        getId = function() return 42 end,
        getZ = function() return 0 end,
        getCurrentSpeedKmHour = function() return mode == 'moving' and 10 or 0 end,
        areaPositionWorld = function(_, area) assert(area == rear); return position end,
        areaPositionWorld4PlayerInteract = function(_, area) assert(area == rear); return position end,
    }
    local landing = {
        getFloor = function() return {} end,
        isFree = function() return true end,
        has = function() return false end,
        isVehicleIntersecting = function() return false end,
    }
    local blocked = {
        getFloor = function() return {} end,
        isFree = function() return false end,
        has = function() return false end,
        isVehicleIntersecting = function() return true end,
        isBlockedTo = function(_, tile) return tile ~= landing or mode == 'wall' end,
    }
    IsoFlagType = {water = {}}
    local streamed, probes = mode ~= 'streaming', 0
    getSquare = function(x, y, z)
        assert(z == 0)
        probes = probes + 1
        if x == 106 and y == 201 then return streamed and landing or nil end
        return blocked
    end
    RVInterior.getLoadedVehicles = function() return {vehicle} end
    leaveRoom(6)
    Events.OnTick.fire()
    if mode == 'streaming' then
        assert(select(2, counts()) == 0 and Events.OnTick.count() == 1, 'return gave up before the exterior streamed')
        streamed = true
        Events.OnTick.fire()
    end
    if mode == 'blocked rear' or mode == 'streaming' then
        assert(select(2, counts()) == 1 and player.X == 106 and player.Y == 201,
            'seatless trailer failed to use a clear tile beside the blocked rear exit')
    else
        assert(select(2, counts()) == 0 and player.X == 1000.5 and player.Y == 1000.5,
            'seatless trailer bypassed a wall or returned a player into traffic')
        if mode == 'moving' then assert(probes == 0, 'searched for a landing while the trailer was moving') end
    end
end
for _, mode in ipairs({'blocked rear', 'streaming', 'wall', 'moving'}) do trailerReturn(mode) end
print('seatless trailer return, streaming and obstruction regressions passed')

players = fixture()
Events.OnServerCommand.fire('RVInterior', 'serverLeaveInterior', {
    playerId = 6, returnToken = 1, vehicleName = 'Base.TestRV', interiorInstance = 1,
})
assert(players[0].moves == 0 and Events.OnTick.count() == 0
    and players[0].messages[1] == 'UI_rvInteriorReturnPositionMissing',
    'missing return position reached native teleport or failed silently')
print('missing return position is rejected before teleport')

local tokenNow
players, inspect, enterRequest, requested, reply, tokenNow = entering(true)
local superseded = tokenNow()
enterRequest()
reply({requestToken = superseded})
assert(players[0].moves == 0)
reply()
assert(players[0].moves == 1, 'superseded entry consumed the replacement request')

-- Background updates must use the actual second local player, never the implicit
-- player-zero overload of sendClientCommand.
players = fixture()
local driven = {isDriver = function() return true end,
    getSquare = function() return {DistTo = function() return 0 end} end,
    getCurrentSpeedKmHour = function() return 10 end,
    getId = function() return 81 end, getVehicleTowing = function() end}
players[1].vehicle = driven
local sender
sendClientCommand = function(p, module, command) sender = p; assert(module == 'RVInterior' and command == 'updateVehiclePosition') end
Events.OnEnterVehicle.fire(players[1])
Events.OnPlayerUpdate.fire(players[1])
assert(sender == players[1], 'movement update used the wrong local player')
print('replacement request and explicit split-screen movement routing regressions passed')

players, leave = fixture()
leave(6)
Events.OnServerCommand.fire('RVInterior', 'serverLeaveInterior', {playerId = 6,
    returnToken = 1, x = 999, y = 999, z = 0, vehicleName = 'Base.TestRV', interiorInstance = 1})
assert(players[0].moves == 1 and players[0].X == 100 and Events.OnTick.count() == 1,
    'duplicate return reply moved a player or accumulated callbacks')
print('duplicate return reply regression passed')

-- A selected seat may lose its native vehicle as a transition unloads the exterior.
-- The UI must drop it before teleporting, without changing either player's cargo.
players, leave = fixture()
local cargo = { 'keepsake' }
local staleSeat = { items = cargo }
local floor = {}
local otherSelection = {}
local loot = {
    inventoryPane = {inventory = staleSeat, lastinventory = staleSeat, selected = {'item'}},
    forceSelectedContainer = staleSeat,
    setNewContainer = function(self, container)
        self.inventoryPane.inventory = container
        self.inventory = container
    end,
}
local otherLoot = {inventoryPane = {inventory = otherSelection}}
getPlayerLoot = function(slot) return slot == 0 and loot or otherLoot end
ISInventoryPage = {GetFloorContainer = function(slot)
    assert(slot == 0, 'looked up another local player floor')
    return floor
end}
players[0].setInvPageDirty = function(self, dirty) self.inventoryDirty = dirty end
local teleport = players[0].teleportTo
players[0].teleportTo = function(self, ...)
    assert(loot.inventoryPane.inventory == floor, 'teleport retained stale seat selection')
    assert(loot.inventoryPane.lastinventory == floor, 'refresh could restore stale seat')
    assert(loot.forceSelectedContainer == nil, 'transfer could restore stale seat')
    return teleport(self, ...)
end
leave(6)
assert(loot.inventory == floor and #loot.inventoryPane.selected == 0)
assert(players[0].inventoryDirty and loot.title == 'IGUI_ContainerTitle_floor')
assert(otherLoot.inventoryPane.inventory == otherSelection, 'disturbed another local player UI')
assert(staleSeat.items == cargo and cargo[1] == 'keepsake', 'changed vehicle cargo')
print('transition loot selection regressions passed')

-- An unresolved ancient ownership reply explains the hold to the correct local
-- player and does not start a teleport or loading callback.
players, leave = fixture()
Events.OnServerCommand.fire('RVInterior', 'serverLegacyRoomsPending', {playerId = 11})
assert(players[1].messages[1] == 'UI_rvInteriorLegacyRoomsPending' and #players[0].messages == 0)
assert(players[0].moves == 0 and players[1].moves == 0 and Events.OnTick.count() == 0)
print('legacy ownership hold explains the allocation refusal without moving players')
