-- Manual, read-only diagnostic for the disposable compact-camper world.
-- Load this file only when native testing is authorized, then call:
--   NWCompactDriveProbe.snapshot()
--   NWCompactDriveProbe.start(10) -- 0 < seconds <= 20; samples at most 4 Hz
--   NWCompactDriveProbe.stop()
-- Nothing starts on load. No player, vehicle, input, UI or save state is changed.
-- B42 GameWindow.onRender triggers OnRenderTick independently of simulation
-- ticks, so the wall-clock timeout works while paused. If unavailable, OnTick
-- is the fallback: its expiry is checked on the first tick after resuming.
-- Native facts checked against isolated B42.21 bytecode and vanilla Lua:
-- BaseVehicle/CarController/ClientControls getters and fields; UIManager speed
-- controls; IsoGameCharacter.GetVariable; LuaManager reflection field readers.

local WORLD = 'RVInteriorRepair_CompactCamper_20261025_Run26'
local PREFIX = 'Base.NWBlockCamper'
local INTERVAL_MS, MAX_SAMPLES = 250, 81

-- Reloading this development file removes only its own previous monitor.
if NWCompactDriveProbe and NWCompactDriveProbe.stop then
    pcall(NWCompactDriveProbe.stop, 'probe reloaded')
end

local probe = { samples = {}, running = false }
NWCompactDriveProbe = probe
local callback, attachedEvent, expectedPlayer, expectedVehicle
local startedAt, deadline, lastSampleAt

local function short(value)
    local text = tostring(value)
    text = string.gsub(text, '[\r\n]', ' ')
    return string.sub(text, 1, 180)
end

local function context()
    local ok, player, vehicle = pcall(function()
        assert(not isClient() and not isServer(), 'single-player diagnostic only')
        assert(getWorld() and getWorld():getWorld() == WORLD, 'wrong world')
        local p = assert(getPlayer(), 'no local player')
        local v = assert(p:getVehicle(), 'player is not seated in a vehicle')
        local name = v:getScriptName()
        assert(type(name) == 'string' and string.sub(name, 1, #PREFIX) == PREFIX,
            'current vehicle is not a compact-camper prototype')
        return p, v
    end)
    if not ok then return nil, nil, short(player) end
    return player, vehicle
end

-- These are the same native reflection readers used successfully for the Mac
-- shader investigation. Reading declared fields also handles Kahlua classes
-- whose public Java fields are not exposed as ordinary Lua properties.
local function field(object, name)
    assert(object, 'missing object for '..name)
    for index = 0, getNumClassFields(object)-1 do
        local member = getClassField(object, index)
        if member:getName() == name then
            local value = getClassFieldVal(object, member)
            assert(value ~= '<private>', 'field access unavailable: '..name)
            return value
        end
    end
    error('field not found: '..name)
end

local order = { 'wallMs', 'script', 'vehicleId', 'gameSpeed', 'paused', 'textEntry',
    'seat', 'driverIsPlayer', 'blockMovement', 'playerState', 'entering',
    'enterAnimationFinished', 'engineState', 'operational', 'keyboard',
    'joypad', 'transmission', 'speedKmHour', 'worldX', 'worldY', 'fuelPercent', 'liveBattery',
    'invalidChunkAhead', 'invalidChunkBehind', 'throttle', 'isPhysicsActive',
    'isActive', 'isStatic', 'disableSimulationDueToLackOfSurroundingChunks',
    'desirePhysicsActive', 'isEnable', 'wheel0SuspensionLength', 'wheel1SuspensionLength',
    'wheel2SuspensionLength', 'wheel3SuspensionLength',
    'engineForce', 'brakingForce', 'acceleratorOn', 'brakeOn', 'isGas', 'isGasR', 'isBreak',
    'forward', 'backward', 'brake', 'shift', 'steering', 'forceBrake' }

local function capture(player, vehicle)
    local snapshot = { errors = {} }
    local function read(name, getter)
        local ok, value = pcall(getter)
        if ok then
            if type(value) ~= 'number' and type(value) ~= 'boolean' then
                value = value == nil and 'nil' or short(value)
            end
            snapshot[name] = value
        else
            snapshot[name] = 'unavailable'
            snapshot.errors[name] = short(value)
        end
    end
    local controller, controls
    local controllerOK, result = pcall(function() return vehicle:getController() end)
    if controllerOK then controller = result end
    local controlsOK, controlsResult = pcall(function() return field(controller, 'clientControls') end)
    if controlsOK then controls = controlsResult end
    read('wallMs', function() return getTimestampMs() end)
    read('script', function() return vehicle:getScriptName() end)
    read('vehicleId', function() return vehicle:getId() end)
    read('gameSpeed', function()
        return assert(UIManager.getSpeedControls(), 'no speed controls'):getCurrentGameSpeed()
    end)
    read('paused', function()
        assert(type(snapshot.gameSpeed) == 'number', 'game speed unavailable')
        return snapshot.gameSpeed == 0
    end)
    read('textEntry', function() return getCore():isDoingTextEntry() end)
    read('seat', function() return vehicle:getSeat(player) end)
    read('driverIsPlayer', function() return vehicle:getCharacter(0) == player end)
    read('blockMovement', function() return player:isBlockMovement() end)
    read('playerState', function() return player:getCurrentStateName() end)
    read('entering', function() return player:GetVariable('bEnteringVehicle') end)
    read('enterAnimationFinished', function() return player:GetVariable('EnterAnimationFinished') end)
    read('engineState', function() return tostring(vehicle:getEngineState()) end)
    read('operational', function() return vehicle:isOperational() end)
    read('keyboard', function() return vehicle:isKeyboardControlled() end)
    read('joypad', function() return vehicle:getJoypad() end)
    read('transmission', function() return tostring(vehicle:getTransmissionNumberEnum()) end)
    read('speedKmHour', function() return vehicle:getCurrentSpeedKmHour() end)
    read('worldX', function() return vehicle:getX() end)
    read('worldY', function() return vehicle:getY() end)
    read('fuelPercent', function() return vehicle:getRemainingFuelPercentage() end)
    read('liveBattery', function() return vehicle:hasLiveBattery() end)
    read('invalidChunkAhead', function() return vehicle:isInvalidChunkAhead() end)
    read('invalidChunkBehind', function() return vehicle:isInvalidChunkBehind() end)
    read('throttle', function() return vehicle:getThrottle() end)
    read('isPhysicsActive', function() return vehicle:isPhysicsActive() end)
    for _, name in ipairs({ 'isActive', 'isStatic',
        'disableSimulationDueToLackOfSurroundingChunks', 'desirePhysicsActive' }) do
        read(name, function() return field(vehicle, name) end)
    end
    read('isEnable', function() return field(controller, 'isEnable') end)
    -- Native KahluaArrayConverter maps Java arrays to one-based Lua tables.
    -- Observe only the four prototype wheels; missing exposure stays local.
    for index = 0, 3 do
        read('wheel'..index..'SuspensionLength', function()
            return field(assert(field(vehicle, 'wheelInfo')[index+1], 'missing wheel'),
                'suspensionLength')
        end)
    end
    for _, name in ipairs({ 'engineForce', 'brakingForce', 'acceleratorOn', 'brakeOn',
        'isGas', 'isGasR', 'isBreak' }) do
        read(name, function() return field(controller, name) end)
    end
    for _, name in ipairs({ 'forward', 'backward', 'brake', 'shift', 'steering', 'forceBrake' }) do
        read(name, function() return field(controls, name) end)
    end
    local output = {}
    for _, name in ipairs(order) do
        output[#output+1] = name..'='..short(snapshot[name])
    end
    print('NWCOMPACT DRIVE '..table.concat(output, ' '))
    for _, name in ipairs(order) do
        if snapshot.errors[name] then
            print('NWCOMPACT DRIVE_UNAVAILABLE '..name..' '..snapshot.errors[name])
        end
    end
    probe.lastSnapshot = snapshot
    return snapshot
end

function probe.snapshot()
    local player, vehicle, reason = context()
    if not player then return nil, reason end
    local ok, result = pcall(capture, player, vehicle)
    if not ok then return nil, short(result) end
    return result
end

function probe.stop(reason)
    local wasRunning = probe.running
    probe.running = false
    if callback and attachedEvent then pcall(attachedEvent.Remove, callback) end
    callback, attachedEvent, expectedPlayer, expectedVehicle = nil, nil, nil, nil
    startedAt, deadline, lastSampleAt = nil, nil, nil
    if wasRunning then
        probe.stopReason = short(reason or 'manual stop')
        print('NWCOMPACT DRIVE_STOP '..probe.stopReason)
    end
    return wasRunning
end

function probe.start(seconds)
    seconds = seconds == nil and 10 or tonumber(seconds)
    if not seconds or seconds ~= seconds or seconds <= 0 or seconds > 20 then
        return false, 'seconds must be greater than zero and at most 20'
    end
    local player, vehicle, reason = context()
    if not player then return false, reason end
    probe.stop('monitor replaced')
    attachedEvent = Events.OnRenderTick or Events.OnTick
    if not attachedEvent then return false, 'no supported monitor event' end
    expectedPlayer, expectedVehicle = player, vehicle
    startedAt = getTimestampMs()
    deadline, lastSampleAt = startedAt+seconds*1000, startedAt-INTERVAL_MS
    probe.samples, probe.stopReason = {}, nil
    probe.event = Events.OnRenderTick and 'OnRenderTick' or 'OnTick (expiry waits while paused)'
    callback = function()
        if not probe.running then return end
        local ok, err = pcall(function()
            local now = getTimestampMs()
            if now < startedAt or now >= deadline then probe.stop('wall-clock expiry'); return end
            local currentPlayer, currentVehicle, why = context()
            if currentPlayer ~= expectedPlayer or currentVehicle ~= expectedVehicle then
                probe.stop(why or 'player or vehicle changed'); return
            end
            if now-lastSampleAt < INTERVAL_MS then return end
            lastSampleAt = now
            if #probe.samples >= MAX_SAMPLES then probe.stop('sample limit'); return end
            probe.samples[#probe.samples+1] = capture(currentPlayer, currentVehicle)
        end)
        if not ok then probe.stop('monitor error: '..short(err)) end
    end
    local attached, err = pcall(attachedEvent.Add, callback)
    if not attached then probe.stop('event unavailable'); return false, short(err) end
    probe.running = true
    print('NWCOMPACT DRIVE_START '..seconds..' seconds via '..probe.event)
    return true
end
