-- Disposable single-player fixture. The builder prepends the layout and slots.
local worldName = fixture.world
local tag = "RV_BASEMENT_VEHICLE"
local markerName = "Basement round-trip hammer"
local slot = slots[1]
local exteriorX, exteriorY = 10630, 9943
local vehicle, job

local function log(...)
    print(tag, ...)
end

local function waitFor(name, condition, done)
    local deadline
    job = function()
        local now = getTimestampMs()
        -- The survival guide can pause the game before its first tick.
        deadline = deadline or now + 30000
        if condition() then
            job = nil
            done()
        elseif now > deadline then
            log("FAIL", name .. " timed out")
            job = nil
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
    return square and square:getZ() == -1 and room and room:getName() == fixture.room
        and square:getX() >= slot.x and square:getX() < slot.x + fixture.width
        and square:getY() >= slot.y and square:getY() < slot.y + fixture.height
end

local function cabinet()
    local object = assert(objectAt(slot.x + fixture.cabinetX, slot.y + fixture.cabinetY,
        nil, fixture.cabinetSprite), "cabinet missing")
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
    if player:getVehicle() == vehicle then vehicle:exit(player) end
    assert(not player:getVehicle(), "player is in a different vehicle")
    vehicle:setTrunkLocked(false)
    local door = assert(vehicle:getPartById("TrunkDoor") or vehicle:getPartById("DoorRear"))
    local area = assert(vehicle:getScript():getAreaById(door:getArea()))
    local rear = assert(vehicle:areaPositionWorld4PlayerInteract(area))
    local attempts, repositionAt, target = 0, 0
    waitFor("Step Van rear access", function()
        target = NomadWheelsAPI.getEntryEligibility(player)
        if target and target.vehicleId == vehicle:getId() then return true end
        local now = getTimestampMs()
        if now >= repositionAt and attempts < 25 then
            local x = rear:getX() + (attempts % 5 - 2) * 0.15
            local y = rear:getY() + (math.floor(attempts / 5) - 2) * 0.15
            -- B42 teleportTo snaps to integer coordinates, outside narrow vehicle use areas.
            player:teleportTo(x, y, 0)
            player:setX(x)
            player:setY(y)
            player:setLastX(x)
            player:setLastY(y)
            player:faceLocation(vehicle:getX(), vehicle:getY())
            attempts = attempts + 1
            repositionAt = now + 150
        end
        return false
    end, function()
        assert(target.scriptName == "Base.StepVan")
        local accepted, reason = NomadWheelsAPI.requestEnter(player, target)
        assert(accepted, reason)
        log("REAR_ENTRY_REQUEST", target.vehicleId)
        waitFor("vehicle entry", function() return roomReady(player) end, done)
    end)
end

local function exit(player, done)
    local room = assert(NomadWheelsAPI.getExitEligibility(player))
    local accepted, reason = NomadWheelsAPI.requestExit(player, room)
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
        local assigned = assert(NomadWheelsAPI.getVehicleSnapshot(vehicle))
        assert(assigned.interiorInstance == 1 and assigned.scriptName == "Base.StepVan")
        assert(not NomadWheelsAPI.getPlayerContext(player))
        local power = NomadWheelsAPI.getConnectedPowerSnapshot(vehicle)
        assert(power.batteryPercent and math.abs(power.batteryPercent - 65) <= 2, "vehicle battery did not retain its charge")
        log("RETURN", assigned.interiorInstance, power.batteryPercent, "seat", vehicle:getSeat(player))
        done()
    end)
end

local function checkPower(player, done)
    local room = assert(NomadWheelsAPI.getPlayerContext(player))
    assert(room.vehicleName == "Base.StepVan" and room.interiorInstance == 1)
    waitFor("battery-powered basement generator", function()
        local power = NomadWheelsAPI.getPowerSnapshot(room)
        return power and power.freshness == "loaded" and math.abs(power.reservePercent - 65) <= 2
    end, function()
        local generator = assert(objectAt(slot.x + fixture.genX, slot.y + fixture.genY, "IsoGenerator"))
        local light = assert(objectAt(slot.x + fixture.entryX, slot.y + fixture.entryY, "IsoLightSwitch"))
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

local function captureView(player, label, zoom, done)
    local core = getCore()
    local captureAt
    waitFor(label .. " view", function()
        if math.abs(core:getZoom(0) - zoom) > 0.01 then return false end
        captureAt = captureAt or getTimestampMs() + 500
        return getTimestampMs() >= captureAt
    end, function()
        core:TakeFullScreenshot("rv-basement-" .. label .. ".png")
        log("VIEW", label, core:getZoom(0), player:getX(), player:getY(), player:getZ())
        done()
    end)
end

local function recordViews(player, done)
    local core = getCore()
    if fixture.irregular then
        local id = player:getCurrentSquare():getRoomIDString()
        local wing, far
        waitFor("both L-shaped room legs to stream", function()
            wing = getSquare(slot.x + 4, slot.y + 2, -1)
            far = getSquare(slot.x + 1, slot.y + 11, -1)
            return wing and far
        end, function()
            local cutout = getSquare(slot.x + 4, slot.y + 8, -1)
            assert(wing:getRoomIDString() == id and far:getRoomIDString() == id, "legs have different room IDs")
            assert(not cutout or cutout:getRoomIDString() == "-1", "cutout assigned to a room")
            log("IRREGULAR_FOOTPRINT", id, "both legs inside, cutout outside")
            ISTimedActionQueue.add(ISWalkToTimedAction:new(player, wing))
            waitFor("walk into the wing", function() return player:getCurrentSquare() == wing end, function()
                ISTimedActionQueue.add(ISWalkToTimedAction:new(player, far))
                waitFor("walk around the inside corner", function() return player:getCurrentSquare() == far end, function()
                    log("IRREGULAR_WALK", id, far:getX(), far:getY(), far:getZ())
                    core:setAutoZoom(0, false)
                    for _ = 1, 12 do core:doZoomScroll(0, 1) end
                    captureView(player, "irregular", core:getMaxZoom(), done)
                end)
            end)
        end)
        return
    end
    captureView(player, fixture.zoomTour and "workshop-default" or "room", core:getZoom(0), function()
        if not fixture.zoomTour then done(); return end
        core:setAutoZoom(0, false)
        local close, wide = core:getMinZoom(), core:getMaxZoom()
        assert(wide > close, "workshop zoom levels unavailable")
        for _ = 1, 12 do core:doZoomScroll(0, -1) end
        captureView(player, "workshop-close", close, function()
            local far = assert(getSquare(slot.x + 1, slot.y + 11, -1), "far aisle missing")
            assert(objectAt(slot.x, slot.y + 12, nil, "furniture_bedding_01_76"), "far bed missing")
            ISTimedActionQueue.add(ISWalkToTimedAction:new(player, far))
            waitFor("walk across the basement chunk boundary", function()
                return player:getCurrentSquare() == far
            end, function()
                assert(roomReady(player), "far aisle has different room metadata")
                log("WALK", far:getRoomIDString(), far:getX(), far:getY(), far:getZ())
                for _ = 1, 12 do core:doZoomScroll(0, 1) end
                captureView(player, "workshop-wide", wide, done)
            end)
        end)
    end)
end

local function fresh(player, state)
    waitFor("outdoor vehicle pad", function() return getSquare(exteriorX, exteriorY, 0) ~= nil end, function()
        local pad = assert(getSquare(exteriorX, exteriorY, 0))
        for _, loaded in ipairs(RVInterior.getLoadedVehicles()) do
            if loaded:getModData().rvBasementVehicleProbe then vehicle = loaded end
        end
        if not vehicle then
            vehicle = assert(addVehicleDebug("Base.StepVan", IsoDirections.E, nil, pad))
            vehicle:repair()
            vehicle:getModData().rvBasementVehicleProbe = true
        end
        assert(vehicle:getScriptName() == "Base.StepVan")
        local battery = assert(vehicle:getPartById("Battery"):getInventoryItem())
        battery:setCurrentUses(math.floor(battery:getMaxUses() * 0.65 + 0.5))
        log("VEHICLE", vehicle:getScriptName(), battery:getCurrentUsesFloat())
        enter(player, function()
            state.room = player:getCurrentSquare():getRoomIDString()
            assert(cabinet():AddItem("Base.Hammer")):setName(markerName)
            log("ENTER", state.room, player:getX(), player:getY(), player:getZ())
            checkPower(player, function()
                recordViews(player, function()
                    exit(player, function()
                        assert(not player:getVehicle(), "rear access returned the player to a seat")
                        if fixture.irregular then
                            state.complete = true
                            save(true)
                            log("IRREGULAR_PASS")
                            MainScreen.instance:quitToDesktop()
                            return
                        end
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

local function run()
    if getWorld():getWorld() ~= worldName then return end
    local player = assert(getPlayer())
    local console = UIManager.getDebugConsole()
    if console then console:setVisible(false) end
    player:setGodMod(true)
    -- Set the outage in the loaded fixture; fresh-world defaults can reroll it.
    getSandboxOptions():set("ElecShutModifier", 0)
    getWorld():setHydroPowerOn(false)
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
end

Events.OnGameStart.Add(run)

Events.OnMainMenuEnter.Add(function()
    if not getDebug() or not MainScreen.instance then return end
    if MainScreen.latestSaveWorld == worldName then
        log("BOOT", "reload")
        MainScreen.continueLatestSave("Sandbox", worldName)
        return
    end
    if MainScreen.instance.hasSaveFiles and not ((fixture.zoomTour or fixture.irregular)
            and MainScreen.latestSaveWorld == "RVBasementVehicleProbe") then return end
    log("BOOT", "fresh")
    -- The normal Solo flow copies the defaults before writing the save's mods.txt.
    ActiveMods.getById("currentGame"):copyFrom(ActiveMods.getById("default"))
    getCore():setOptionShowSurvivalGuide(false)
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
