-- Disposable single-player fixture. The builder prepends the slot coordinates.
local worldName = "RVBasementVehicleProbe"
local tag = "RV_BASEMENT_VEHICLE"
local markerName = "Basement round-trip hammer"
local slot = slots[1]
local exteriorX, exteriorY = 10630, 9943
local vehicle, job, deadline

local function log(...)
    print(tag, ...)
end

local function waitFor(name, condition, done)
    deadline = getTimestampMs() + 30000
    job = function()
        if getTimestampMs() > deadline then error(name .. " timed out") end
        if condition() then
            job = nil
            done()
        end
    end
end

local function objectAt(x, y, class, sprite)
    local square = getSquare(x, y, -1)
    local objects = square and square:getObjects()
    if not objects then return end
    for i = 0, objects:size() - 1 do
        local object = objects:get(i)
        if (class and instanceof(object, class)) or (sprite and object:getSpriteName() == sprite) then
            return object
        end
    end
end

local function roomReady(player)
    local square = player:getCurrentSquare()
    local room = square and square:getRoom()
    return square and square:getZ() == -1 and room and room:getName() == "rvi_probe_stepvan"
        and square:getX() >= slot.x and square:getX() < slot.x + 2
        and square:getY() >= slot.y and square:getY() < slot.y + 3
end

local function cabinet()
    local object = assert(objectAt(slot.x + 1, slot.y + 2, nil, "furniture_storage_01_9"), "cabinet missing")
    return assert(object:getContainer(), "cabinet has no container")
end

local function hasMarker(container)
    local items = container:getItems()
    for i = 0, items:size() - 1 do
        if items:get(i):getName() == markerName then return true end
    end
    return false
end

local function enter(player, done)
    local target = assert(RVInteriorAPI.getEntryEligibility(player))
    assert(target.scriptName == "Base.StepVan" and target.vehicleId == vehicle:getId())
    local accepted, reason = RVInteriorAPI.requestEnter(player, target)
    assert(accepted, reason)
    waitFor("vehicle entry", function() return roomReady(player) end, done)
end

local function exit(player, done)
    local room = assert(RVInteriorAPI.getExitEligibility(player))
    local accepted, reason = RVInteriorAPI.requestExit(player, room)
    assert(accepted, reason)
    waitFor("vehicle return", function()
        if player:getZ() ~= 0 or math.abs(player:getX() - exteriorX) > 12
                or math.abs(player:getY() - exteriorY) > 12 then return false end
        for _, loaded in ipairs(RVInterior.getLoadedVehicles()) do
            if loaded:getModData().rvBasementVehicleProbe
                    and (player:getVehicle() == loaded or player:DistTo(loaded:getX(), loaded:getY()) <= 5) then
                vehicle = loaded
                return true
            end
        end
        return false
    end, function()
        local assigned = assert(RVInteriorAPI.getVehicleSnapshot(vehicle))
        assert(assigned.interiorInstance == 1 and assigned.scriptName == "Base.StepVan")
        assert(not RVInteriorAPI.getPlayerContext(player))
        local power = RVInteriorAPI.getConnectedPowerSnapshot(vehicle)
        assert(power.batteryPercent and math.abs(power.batteryPercent - 65) <= 2, "vehicle battery did not retain its charge")
        log("RETURN", assigned.interiorInstance, power.batteryPercent, "seat", vehicle:getSeat(player))
        done()
    end)
end

local function checkPower(player, done)
    local room = assert(RVInteriorAPI.getPlayerContext(player))
    assert(room.vehicleName == "Base.StepVan" and room.interiorInstance == 1)
    waitFor("battery-powered basement generator", function()
        local power = RVInteriorAPI.getPowerSnapshot(room)
        return power and power.freshness == "loaded" and math.abs(power.reservePercent - 65) <= 2
    end, function()
        local generator = assert(objectAt(slot.x + 3, slot.y + 1, "IsoGenerator"))
        local light = assert(objectAt(slot.x, slot.y, "IsoLightSwitch"))
        assert(not getWorld():isHydroPowerOn(), "mains electricity is on")
        assert(generator:isActivated(), "generator did not start")
        log("POWER", generator:getFuel(), "generator", generator:isActivated(),
            "square_electricity", light:getSquare():haveElectricity())
        assert(light:getSquare():haveElectricity(), "basement light square lacks electricity")
        if not light:isActivated() then
            ISTimedActionQueue.add(ISToggleLightAction:new(player, light))
        end
        waitFor("light switch", function() return light:isActivated() end, function()
            log("LIGHT", light:isActivated(), light:getSquare():haveElectricity())
            done()
        end)
    end)
end

local function seat(player)
    if player:getVehicle() == vehicle then return end
    assert(not player:getVehicle(), "player entered a different vehicle")
    local position = assert(vehicle:getPassengerPosition(0, "inside"))
    vehicle:enter(0, player, position:getOffset())
    assert(player:getVehicle() == vehicle, "could not seat the fixture player")
end

local function fresh(player, state)
    waitFor("outdoor vehicle pad", function() return getSquare(exteriorX, exteriorY, 0) ~= nil end, function()
        local pad = assert(getSquare(exteriorX, exteriorY, 0))
        vehicle = assert(addVehicleDebug("Base.StepVan", IsoDirections.E, nil, pad))
        vehicle:repair()
        vehicle:getModData().rvBasementVehicleProbe = true
        local battery = assert(vehicle:getPartById("Battery"):getInventoryItem())
        battery:setCurrentUses(math.floor(battery:getMaxUses() * 0.65 + 0.5))
        log("VEHICLE", vehicle:getScriptName(), battery:getCurrentUsesFloat())
        seat(player)
        enter(player, function()
            state.room = player:getCurrentSquare():getRoomIDString()
            assert(cabinet():AddItem("Base.Hammer")):setName(markerName)
            log("ENTER", state.room, player:getX(), player:getY(), player:getZ())
            checkPower(player, function()
                local captureAt = getTimestampMs() + 750
                waitFor("lit room render", function() return getTimestampMs() >= captureAt end, function()
                    getCore():TakeFullScreenshot("rv-basement-room.png")
                    exit(player, function()
                        assert(player:getVehicle() == vehicle and vehicle:getSeat(player) == 0, "driver seat was not restored")
                        enter(player, function()
                            assert(player:getCurrentSquare():getRoomIDString() == state.room and hasMarker(cabinet()))
                            checkPower(player, function()
                                state.coldReady = true
                                save(true)
                                log("COLD_READY", state.room)
                                MainScreen.instance:quitToDesktop()
                            end)
                        end)
                    end)
                end)
            end)
        end)
    end)
end

local function update()
    if not job then return end
    local ok, err = pcall(job)
    if not ok then
        log("FAIL", tostring(err))
        job = nil
    end
end

Events.OnGameStart.Add(function()
    if getWorld():getWorld() ~= worldName then return end
    local player = assert(getPlayer())
    player:setGodMod(true)
    local state = player:getModData().rvBasementVehicleState or {}
    player:getModData().rvBasementVehicleState = state
    Events.OnTick.Add(update)
    if state.complete then return end
    if state.coldReady then
        waitFor("cold room load", function() return roomReady(player) end, function()
            assert(player:getCurrentSquare():getRoomIDString() == state.room and hasMarker(cabinet()), "saved room or cargo changed")
            log("COLD_CARGO", state.room)
            checkPower(player, function()
                exit(player, function()
                    state.complete = true
                    save(true)
                    log("PASS")
                    MainScreen.instance:quitToDesktop()
                end)
            end)
        end)
    else
        fresh(player, state)
    end
end)

Events.OnMainMenuEnter.Add(function()
    if not getDebug() or not MainScreen.instance then return end
    if MainScreen.latestSaveWorld == worldName then
        log("BOOT", "reload")
        MainScreen.continueLatestSave("Sandbox", worldName)
        return
    end
    if MainScreen.instance.hasSaveFiles then return end
    log("BOOT", "fresh")
    MainScreen.instance:setDefaultSandboxVars()
    getSandboxOptions():set("Zombies", 6)
    getSandboxOptions():set("ElecShutModifier", 0)
    local world = getWorld()
    world:setGameMode("Sandbox")
    world:setMap("vehicle_interior;Muldraugh, KY")
    world:setWorld(worldName)
    selectedDebugScenario = { startLoc = {x=exteriorX, y=exteriorY + 3, z=0} }
    createWorld(worldName)
    GameWindow.doRenderEvent(false)
    forceChangeState(LoadingQueueState.new())
end)
