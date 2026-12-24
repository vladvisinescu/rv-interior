-- Do nothing in multiplayer on the server (isServer always returns false in single player)
if isServer() then return end
require "NomadWheels_API"

-- The speed returned for a parked vehicle can sometimes end up non-zero, so set a threshold for "stationary"
local stationaryThreshold = 0.2
-- Client-only references prevent streamed ID reuse from changing an in-flight request.
local pendingEntries = {}
local entrySequence = 0

------------------------------------------------------------------------------------------------------------------------
-- Entering vehicles
------------------------------------------------------------------------------------------------------------------------

-- Only a still-loaded zombie within the configured 3D radius blocks entry.
local function blocksEntry(zombie, player, limitSq)
    if not zombie or zombie:isDead() then return false end
    local square = zombie:getSquare()
    if not square or square:getMovingObjects():indexOf(zombie) < 0 then return false end
    if zombie.isReanimatedForGrappleOnly and zombie:isReanimatedForGrappleOnly() then return false end
    -- Living World uses IsoZombie bodies for its human survivors.
    if zombie:hasModData() and zombie:getModData().LWPersonId then return false end
    return IsoUtils.DistanceToSquared(zombie:getX(), zombie:getY(), zombie:getZ(),
        player:getX(), player:getY(), player:getZ()) < limitSq
end

local function visibleZombieNearby(player, radius)
    if radius <= 0 then return false end
    local limitSq = radius * radius
    local cell = getCell()
    if cell.getNearestVisibleZombie then
        return blocksEntry(cell:getNearestVisibleZombie(player:getPlayerNum()), player, limitSq)
    end
    -- 42.23 removed the cell lookup. updateLOS refreshes this player's
    -- spotted list, which also includes the player and other moving objects.
    local spotted = player:getSpottedList()
    for i = 0, spotted:size() - 1 do
        local object = spotted:get(i)
        if instanceof(object, "IsoZombie") and blocksEntry(object, player, limitSq) then return true end
    end
    return false
end

local function getPlayerHassledByZombiesReason(vehicle, player)
    if math.abs(vehicle:getCurrentSpeedKmHour()) >= stationaryThreshold then
        -- Zombies nearby shouldn't stop someone entering if the vehicle is on the move.
        return nil
    end
    if SandboxVars.RVInterior.NotWhenChased and player:getStats():getNumChasingZombies() > 0 then
        return getText("UI_zombiesChasing")
    end
    if visibleZombieNearby(player, SandboxVars.RVInterior.SafeZombieDistance) then
        return getText("UI_zombiesNearby")
    end
    return nil
end

-- Callback to signal the server that a player is trying to enter a vehicle interior
local function onPlayerEnterInterior(player)
    if not RVInterior.isInteriorMapSelected() then
        player:Say(getText(RVInteriorBasementMap and "UI_rvInteriorBasementMapMissing" or "UI_rvInteriorMapNotSelected"))
        return
    end
    -- Turns out you can exit a vehicle while still interacting with the radial menu, so re-check validity.
    local vehicle = ISVehicleMenu.getVehicleToInteractWith(player)
    if not RVInterior.vehicleHasInteriorParameters(vehicle) then
        return
    end
    if not player:getVehicle() then
        local vehicleName = vehicle:getScript():getFullName()
        -- Do additional checks if they're entering from outside the vehicle.
        if not RVInterior.canEnterFromBackList[vehicleName] then
            return
        end
        local part = vehicle:getUseablePart(player)
        if not part then
            return
        end
        if part:getId() ~= "TrunkDoor" and part:getId() ~= "DoorRear" and
                part:getId() ~= "DoorRearLeft" and part:getId() ~= "DoorRearRight" then
            return
        end
        if vehicle:isTrunkLocked() then
            vehicle:playPartSound(part, player, "IsLocked")
            return
        end
    end
    local hassled = getPlayerHassledByZombiesReason(vehicle, player)
    if hassled then
        player:Say(getText("UI_cantEnter"))
        player:Say(hassled)
    elseif RVInterior.isPlayerTrespassingInInterior(vehicle, player) then
        player:Say(getText("UI_cantEnter"))
        player:Say(getText("UI_noEnterInteriorSafehouse"))
    elseif vehicle:isDriver(player) and math.abs(vehicle:getCurrentSpeedKmHour()) >= stationaryThreshold then
        player:Say(getText("UI_cantEnter"))
        player:Say(getText("UI_vehicleMoving"))
    else
        entrySequence = entrySequence + 1
        pendingEntries[player] = {vehicle = vehicle, token = entrySequence,
            vehicleName = RVInterior.getVehicleName(vehicle:getScript():getFullName()),
            expires = getTimestampMs() + 30000}
        sendClientCommand(player, "RVInterior", "clientStartEnterInterior",
            {vehicleId = vehicle:getId(), requestToken = entrySequence})
    end
end

-- Advisory and read-only: the request repeats all native checks and the server
-- remains authoritative. An unloaded safehouse square is not created by a read.
function RVInterior.apiEntryEligibility(player)
    if not player or player:isDead() or (player.isBlockMovement and player:isBlockMovement()) then
        return nil, "player_blocked"
    end
    if not NomadWheelsAPI.isAvailable() then return nil, "map_unavailable" end
    if NomadWheelsAPI.getPlayerContext(player) then return nil, "already_inside" end
    local vehicle = ISVehicleMenu.getVehicleToInteractWith(player)
    local target, reason = NomadWheelsAPI.getVehicleSnapshot(vehicle)
    if not target then return nil, reason end
    if not vehicle:getSquare() then return nil, "vehicle_unloaded" end
    local back = RVInterior.canEnterFromBackList[target.scriptName]
    if player:getVehicle() then
        if player:getVehicle() ~= vehicle or back then return nil, "rear_access_required" end
    else
        local part = back and vehicle:getUseablePart(player)
        local id = part and part:getId()
        if not part or (id ~= "TrunkDoor" and id ~= "DoorRear" and id ~= "DoorRearLeft"
            and id ~= "DoorRearRight") then return nil, "rear_access_required" end
        if vehicle:isTrunkLocked() then return nil, "locked" end
    end
    local danger = getPlayerHassledByZombiesReason(vehicle, player)
    if danger then return nil, danger end
    if vehicle:isDriver(player) and math.abs(vehicle:getCurrentSpeedKmHour()) >= stationaryThreshold then
        return nil, "vehicle_moving"
    end
    if getWorld():getGameMode() == "Multiplayer" and not player:isAccessLevel("admin")
        and target.interiorInstance then
        local coords = RVInterior.getInteriorCoordinates(target.vehicleName, target.interiorInstance)
        local square = getCell():getGridSquare(coords.x, coords.y, coords.z)
        target.access = square and "loaded" or "unavailable"
        if square and SafeHouse.isSafeHouse(square, player:getUsername(), true) then return nil, "safehouse" end
    end
    return target
end

-- Optional UI integrations can reuse the same guarded request as the native radial.
RVInterior.enterInterior = onPlayerEnterInterior

-- Loads the textures.
local function loadRVInteriorTextures()
    getTexture("media/textures/rvInteriorEnter.png")       -- Radial Menu UI - enter (normal)
    getTexture("media/textures/rvInteriorEnterGrey.png")   -- Radial Menu UI - enter (disabled)
    getTexture("media/textures/rvInteriorExit.png")        -- Interior context menu - exit
end
Events.OnGameBoot.Add(loadRVInteriorTextures)

-- Save the default function so we can invoke it from within our wrapper
if not RVInterior.oldShowRadialMenu then
    RVInterior.oldShowRadialMenu = ISVehicleMenu.showRadialMenu
end
if not RVInterior.old_ISVehicleMenu_showRadialMenuOutside then
    RVInterior.old_ISVehicleMenu_showRadialMenuOutside = ISVehicleMenu.showRadialMenuOutside
end

-- Wrap the current version of showRadialMenu with our own version.
function ISVehicleMenu.showRadialMenu(player)
    RVInterior.oldShowRadialMenu(player)
    RVInterior.showRadialMenu(player)
end

function RVInterior.addRadialMenu(player)
    if not player or (player.isNPC and player:isNPC()) then return end
    local vehicle = ISVehicleMenu.getVehicleToInteractWith(player)
    if not vehicle then return end
    local vehicleName = vehicle:getScript():getFullName()
    if not vehicleName then return end

    -- If they're inside a supported vehicle type, add the radial option to enter the interior.
    if RVInterior.vehicleHasInteriorParameters(vehicle) and vehicle then
        local menu = getPlayerRadialMenu(player:getPlayerNum())
        local texture = getTexture("media/textures/rvInteriorEnter.png")
        if getPlayerHassledByZombiesReason(vehicle, player) or
                RVInterior.isPlayerTrespassingInInterior(vehicle, player) or
                (vehicle:isDriver(player) and math.abs(vehicle:getCurrentSpeedKmHour()) >= stationaryThreshold) then
            -- Grey out the enter option if they can't enter
            texture = getTexture("media/textures/rvInteriorEnterGrey.png")
        end
        return vehicle, vehicleName, menu, texture
    else return end
end

function RVInterior.showRadialMenu(player)
    local _vehicle, vehicleName, menu, texture = RVInterior.addRadialMenu(player)
    if not _vehicle then return end
    if player:isSeatedInVehicle() then
        if not RVInterior.canEnterFromBackList[vehicleName] then
            menu:addSlice(getText("UI_enterrvinterior"), texture, onPlayerEnterInterior, player)
        end
    end
end

function ISVehicleMenu.showRadialMenuOutside(player)
    RVInterior.old_ISVehicleMenu_showRadialMenuOutside(player)
    local vehicle, vehicleName, menu, texture = RVInterior.addRadialMenu(player)
    if not vehicle then return end
    if RVInterior.canEnterFromBackList[vehicleName] then
        local part = vehicle:getUseablePart(player)
        if not part then return end
        if not vehicle:isTrunkLocked() and (part:getId() == "TrunkDoor" or part:getId() == "DoorRear" or
                part:getId() == "DoorRearLeft" or part:getId() == "DoorRearRight") then
            menu:addSlice(getText("UI_enterrvinterior"), texture, onPlayerEnterInterior, player)
        end
    end
end

------------------------------------------------------------------------------------------------------------------------
-- Exiting vehicles
------------------------------------------------------------------------------------------------------------------------

local function onPlayerSelectExit(player)
    if player:isSitOnGround() then
        player:setSitOnGround(false)
    end
    sendClientCommand(player, "RVInterior","clientStartExitInterior", {})
end

-- This remains independent of any particular UI mod and retains the normal server path.
RVInterior.exitInterior = onPlayerSelectExit

local function addExitOption(playerId, context)
    local player = getSpecificPlayer(playerId)
    if RVInterior.playerInsideInterior(player) then
        local option = context:addOption(getText("UI_exitrvinterior"), player, onPlayerSelectExit)
        option.iconTexture = getTexture("media/textures/rvInteriorExit.png")
    end
end

Events.OnFillWorldObjectContextMenu.Add(addExitOption)

------------------------------------------------------------------------------------------------------------------------
-- Keyboard hotkey
------------------------------------------------------------------------------------------------------------------------

local keyData = {
    key = Keyboard.KEY_NONE, -- No default value, user needs to configure it.
    name = "RV_INTERIOR_ENTER", -- Maps to UI_optionscreen_binding_RV_INTERIOR_ENTER in Translate files
}

if ModOptions and ModOptions.getInstance then
    ModOptions:AddKeyBinding("[Vehicle]", keyData);
end

local function onKeyPressed(keyCode)
    if keyCode == keyData.key then
        local player = getSpecificPlayer(0) -- Keyboard shortcuts are just for the first player
        if RVInterior.playerInsideInterior(player) then
            onPlayerSelectExit(player)
        else
            onPlayerEnterInterior(player)
        end
    end
end

Events.OnKeyPressed.Add(onKeyPressed)

------------------------------------------------------------------------------------------------------------------------
-- Server commands
------------------------------------------------------------------------------------------------------------------------

local serverCommandHandlers = {}

local function onServerCommand(module, command, arguments)
    if module ~= "RVInterior" then
        return
    end
    if serverCommandHandlers[command] then
        if type(arguments) ~= "table" or type(arguments.playerId) ~= "number" then return end
        -- Online IDs are not local split-screen slots. Only target an actual local player.
        for playerNum = 0, getNumActivePlayers() - 1 do
            local player = getSpecificPlayer(playerNum)
            if player and player:getOnlineID() == arguments.playerId then
                serverCommandHandlers[command](player, arguments)
                return
            end
        end
    end
end

Events.OnServerCommand.Add(onServerCommand)

serverCommandHandlers.serverNoFreeInteriors = function(player)
    player:Say(getText("UI_noFreeInteriors"))
end

serverCommandHandlers.serverLegacyRoomsPending = function(player)
    player:Say(getText("UI_rvInteriorLegacyRoomsPending"))
end

serverCommandHandlers.serverInteriorMapMissing = function(player)
    player:Say(getText(RVInteriorBasementMap and "UI_rvInteriorBasementMapMissing" or "UI_rvInteriorMapNotSelected"))
end

-- A seat container can outlive its streamed-out VehiclePart during teleportation.
-- Retarget only this player's loot UI before unloading; never clear actual cargo.
local function clearTransitionLoot(player)
    local loot = getPlayerLoot and getPlayerLoot(player:getPlayerNum())
    if not loot or not loot.inventoryPane or not ISInventoryPage then return end
    local floor = ISInventoryPage.GetFloorContainer(player:getPlayerNum())
    loot.forceSelectedContainer = nil
    loot.inventoryPane.selected = {}
    loot:setNewContainer(floor)
    loot.inventoryPane.lastinventory = floor
    loot.title = getText("IGUI_ContainerTitle_floor")
    player:setInvPageDirty(true)
end

--- Jump to the vehicle entry point
local function sendPlayerToEntryCoordinates(player, vehicleName, interiorInstance)
    local coordinates = RVInterior.getInteriorCoordinates(vehicleName, interiorInstance)
    -- B42 teleportTo floors x/y. Let it update streaming/current square first,
    -- then centre within that same tile, including the previous position so
    -- movement/collision does not interpolate back through the wall corner.
    clearTransitionLoot(player)
    player:teleportTo(coordinates.x, coordinates.y, coordinates.z)
    player:setX(coordinates.x + 0.5)
    player:setY(coordinates.y + 0.5)
    player:setLastX(coordinates.x + 0.5)
    player:setLastY(coordinates.y + 0.5)
    -- Change facing
    player:faceLocation(coordinates.x, coordinates.y - 1)
end

--- If there are any zombies closer than 2 tiles from the player, stagger them. The cell loads asynchronously, and
--- there's no event to say that it's finished, so give the player a period of protection.
local function pushNearbyZombies(player)
    local finishTime = getTimestampMs() + 1500
    local pushZombiesClosure
    pushZombiesClosure = function ()
        if getTimestampMs() > finishTime then
            Events.OnTick.Remove(pushZombiesClosure)
        end
        local zombieList = getCell():getZombieList()
        for index = 0,zombieList:size()-1 do
            local zombie = zombieList:get(index)
            if zombie and zombie:getSquare():getMovingObjects():indexOf(zombie) >= 0 then
                local distance2 = IsoUtils.DistanceToSquared(zombie:getX(), zombie:getY(), zombie:getZ(),
                        player:getX(), player:getY(), player:getZ())
                if distance2 < 4 and not zombie:isStaggerBack() then
                    zombie:setStaggerBack(true)
                    zombie:setHitForce(1.0)
                    zombie:reportEvent("wasHit")
                end
            end
        end
    end
    Events.OnTick.Add(pushZombiesClosure)
end

local playerSeats = {}
local entryCleanups = {}
--- Handle the player entering a vehicle interior
serverCommandHandlers.serverEnterInterior = function(player, arguments)
    if not RVInterior.isInteriorMapSelected() then
        player:Say(getText(RVInteriorBasementMap and "UI_rvInteriorBasementMapMissing" or "UI_rvInteriorMapNotSelected"))
        return
    end
    local pending = pendingEntries[player]
    if not pending or pending.token ~= arguments.requestToken then return end
    pendingEntries[player] = nil
    local vehicle = pending.vehicle
    local current = ISVehicleMenu.getVehicleToInteractWith(player)
    local instance = arguments.interiorInstance
    if getTimestampMs() > pending.expires or current ~= vehicle or
            not RVInterior.vehicleHasInteriorParameters(vehicle) or
            vehicle:getId() ~= arguments.vehicleId or pending.vehicleName ~= arguments.vehicleName or
            type(instance) ~= "number" or instance ~= math.floor(instance) or
            instance < 1 or instance > RVInterior.interiorSquare * RVInterior.interiorSquare then
        player:Say(getText("UI_cantEnter"))
        return
    end
    -- ModData for a newly assigned room may still be in flight on an MP client.
    local assigned = RVInterior.getVehicleModData(vehicle)
    if assigned and assigned.interiorInstance ~= instance then
        player:Say(getText("UI_cantEnter"))
        return
    end
    if entryCleanups[player] then entryCleanups[player]() end
    local vehicleName = arguments.vehicleName
    playerSeats[player:getOnlineID()] = vehicle:getSeat(player)
    if arguments.isBoat and TickControl and TickControl.main then
        -- Disable Aquatsar's onTick which makes players in water get wet etc.
        Events.OnTick.Remove(TickControl.main)
    end
    NomadWheelsAPI._transition("entering", player, arguments, vehicle:getId())
    vehicle:exit(player)
    if ChimeTick then
        -- Remove the Vehicle Light Chime mod's onTick callback, if present.
        Events.OnTick.Remove(ChimeTick)
    end
    getPlayerVehicleDashboard(player:getPlayerNum()):setVehicle(nil)
    sendPlayerToEntryCoordinates(player, vehicleName, arguments.interiorInstance)
    -- Wait for things to load before telling the server that we've entered.
    local retries = 500
    local coordinates = RVInterior.getInteriorCoordinates(vehicleName, arguments.interiorInstance)
    local playerEnteredInteriorClosure
    local function cleanupEntry()
        Events.OnPlayerUpdate.Remove(playerEnteredInteriorClosure)
        entryCleanups[player] = nil
        if arguments.isBoat and TickControl and TickControl.main then
            Events.OnTick.Add(TickControl.main)
        end
    end
    entryCleanups[player] = cleanupEntry
    playerEnteredInteriorClosure = function(updatedPlayer)
        if updatedPlayer ~= player or entryCleanups[player] ~= cleanupEntry then return end
        retries = retries - 1
        -- After a player has entered an interior, wait until at least the tile they're on has loaded and then tell
        -- the server to update the fuel in the generator.
        local square = player:getCurrentSquare()
        if not square or square:getZ() ~= coordinates.z or
                math.abs(square:getX() - coordinates.x) > 1 or
                math.abs(square:getY() - coordinates.y) > 1 or
                not square:getFloor() or not square:getRoom() then
            if retries <= 0 then
                cleanupEntry()
                player:Say(getText("UI_rvInteriorEntryFailed"))
                NomadWheelsAPI._transition("entry_failed", player, arguments, arguments.vehicleId)
                onPlayerSelectExit(player)
            end
            return
        end
        cleanupEntry()
        sendClientCommand(player, "RVInterior", "clientFinishEnterInterior", {})
        NomadWheelsAPI._transition("entered", player, arguments, arguments.vehicleId)
        pushNearbyZombies(player)
    end
    Events.OnPlayerUpdate.Add(playerEnteredInteriorClosure)
end

-- Test if a vehicle matches the expected name and interior instance.
local function doesVehicleMatch(vehicle, vehicleName, interiorInstance)
    local canonicalVehicleName = RVInterior.getVehicleName(vehicle:getScript():getFullName(), true)
    if canonicalVehicleName ~= vehicleName then
        return false
    end
    local modData = RVInterior.getVehicleModData(vehicle, RVInterior.getInteriorParameters(canonicalVehicleName))
    return modData and interiorInstance == modData.interiorInstance
end

-- Native passenger metadata identifies KI5's non-playable placeholder slot.
local function realPassenger(vehicle, seat)
    local passenger = vehicle:getScript():getPassenger(seat)
    return passenger and passenger:getId() ~= "DAMNFakeSeat"
end

local function safeExteriorPoint(x, y, z)
    local square = getSquare(math.floor(x), math.floor(y), math.floor(z))
    return square and square:getFloor() and square:isFree(false)
end

local rearExitNeighbors = {{0, 1}, {0, -1}, {1, 0}, {-1, 0}}

local function safeTrailerSquare(square)
    return square:getFloor() and square:isFree(false) and
        not square:has(IsoFlagType.water) and not square:isVehicleIntersecting()
end

local function returnAtTrailerRear(player, vehicle, area)
    local position = vehicle:areaPositionWorld4PlayerInteract(area)
    if not position then return false end
    local x, y, z = math.floor(position:getX()), math.floor(position:getY()), math.floor(vehicle:getZ())
    local rear = getSquare(x, y, z)
    if not rear then return nil end -- The trailer can load before its exterior squares.
    if safeTrailerSquare(rear) then
        player:teleportTo(x, y, z)
        return true
    end
    local waitingForSquare = false
    for _, offset in ipairs(rearExitNeighbors) do
        local nx, ny = x + offset[1], y + offset[2]
        local square = getSquare(nx, ny, z)
        if not square then
            waitingForSquare = true
        elseif safeTrailerSquare(square) and not rear:isBlockedTo(square) then
            player:teleportTo(nx, ny, z)
            return true
        end
    end
    if waitingForSquare then return nil end
    return false
end

local function returnBesideVehicle(player, vehicle)
    -- Boats and moving vehicles need a seat; do not place a player into water/traffic.
    if math.abs(vehicle:getCurrentSpeedKmHour()) >= stationaryThreshold then return false end
    for seat = 0, vehicle:getScript():getPassengerCount() - 1 do
        if realPassenger(vehicle, seat) and not vehicle:isExitBlocked(seat) then
            local outside = vehicle:getPassengerPosition(seat, "outside")
            if outside then
                local x, y
                local areaId = outside:getArea()
                if areaId then
                    local area = vehicle:getScript():getAreaById(areaId)
                    if area then
                        local pos = vehicle:areaPositionWorld4PlayerInteract(area, Vector2.new())
                        if pos then x, y = pos:getX(), pos:getY() end
                    end
                else
                    local pos = vehicle:getPassengerPositionWorldPos(outside, Vector3f.new())
                    x, y = pos:x(), pos:y()
                end
                local z = math.floor(vehicle:getZ())
                if x and safeExteriorPoint(x, y, z) then
                    player:teleportTo(x, y, z)
                    player:Say(getText("UI_rvInteriorNoSeatOutside"))
                    return true
                end
            end
        end
    end
    return false
end

-- One return-loading callback per local player, including repeated server responses.
local exitCleanups = {}
local lastReturnTokens = {}

local function finiteReturnCoordinate(value)
    return type(value) == "number" and value == value and math.abs(value) < math.huge
end

--- Handle the player leaving an interior
serverCommandHandlers.serverLeaveInterior = function(player, arguments)
    local token = arguments.returnToken
    if type(token) ~= "number" or token ~= token or token == math.huge or
            token <= (lastReturnTokens[player] or 0) then return end
    lastReturnTokens[player] = token
    if entryCleanups[player] then entryCleanups[player]() end
    if exitCleanups[player] then exitCleanups[player]() end
    if not finiteReturnCoordinate(arguments.x) or not finiteReturnCoordinate(arguments.y) or
            not finiteReturnCoordinate(arguments.z) then
        print("[RVInteriorRepair] The room has no valid saved vehicle return position.")
        player:Say(getText("UI_rvInteriorReturnPositionMissing"))
        return
    end
    clearTransitionLoot(player)
    NomadWheelsAPI._transition("exiting", player, arguments)
    player:teleportTo(arguments.x, arguments.y, arguments.z)
    if arguments.isBoat and TickControl and TickControl.main then
        -- Disable Aquatsar's onTick which makes players in water get wet etc.
        Events.OnTick.Remove(TickControl.main)
    end
    local retries = 500
    local vehicleIndex = 1
    local loadedVehicles = {}
    local playerLeftInteriorClosure
    local function cleanupExit()
        if arguments.isBoat and TickControl and TickControl.main then
            Events.OnTick.Add(TickControl.main)
        end
        Events.OnTick.Remove(playerLeftInteriorClosure)
        exitCleanups[player] = nil
    end
    local function recoverInside()
        cleanupExit()
        sendPlayerToEntryCoordinates(player, arguments.vehicleName, arguments.interiorInstance)
        player:Say(getText("UI_rvInteriorReturnRecovered"))
        NomadWheelsAPI._transition("exit_recovered", player, arguments)
    end
    exitCleanups[player] = cleanupExit
    -- Teleports inside OnPlayerUpdate can be overwritten by native movement later
    -- in that same update. Poll and place from OnTick, after character movement.
    playerLeftInteriorClosure = function ()
        if exitCleanups[player] ~= cleanupExit then return end
        -- Loading an absent square consumes the same bounded budget as searching vehicles.
        retries = retries - 1
        if retries <= 0 then
            print("[RVInteriorRepair] Return loading timed out; stopped searching for the vehicle.")
            recoverInside()
            return
        end
        local square = player:getCurrentSquare()
        if square == nil then return end
        -- Try to locate the correct vehicle as they're loaded into memory.
        if vehicleIndex > #loadedVehicles then
            loadedVehicles = RVInterior.getLoadedVehicles()
            vehicleIndex = 1
        end
        -- A single vehicle per frame adds seconds in busy areas after streaming has finished.
        -- Check a small bounded batch without holding a native iterator across updates.
        local vehicle
        for _ = 1, 8 do
            local candidate = loadedVehicles[vehicleIndex]
            if not candidate then break end
            vehicleIndex = vehicleIndex + 1
            if doesVehicleMatch(candidate, arguments.vehicleName, arguments.interiorInstance) then
                vehicle = candidate
                break
            end
        end
        if not vehicle then return end
        local function placeReturningPlayer()
            local preferred = playerSeats[player:getOnlineID()]
            local seated = false
            local function trySeat(seat)
                if seat < 0 or not realPassenger(vehicle, seat) or
                        not vehicle:isSeatInstalled(seat) or vehicle:isSeatOccupied(seat) then return false end
                local position = vehicle:getPassengerPosition(seat, "inside")
                if not position or not position:getOffset() then return false end
                vehicle:enter(seat, player, position:getOffset())
                return player:getVehicle() == vehicle
            end
            if preferred ~= -1 then
                if preferred then seated = trySeat(preferred) end
                if not seated then
                    for seat = vehicle:getScript():getPassengerCount() - 1, 0, -1 do
                        if seat ~= preferred and trySeat(seat) then seated = true; break end
                    end
                end
            end
            if seated then
                triggerEvent("OnEnterVehicle", player)
            else
                local vehicleName = vehicle:getScript():getFullName()
                local placed = false
                if RVInterior.canEnterFromBackList[vehicleName] and
                        math.abs(vehicle:getCurrentSpeedKmHour()) < stationaryThreshold then
                    local script = vehicle:getScript()
                    local partArea = script:getAreaById("TruckBed")
                    if not arguments.isBoat and partArea and script:getPassengerCount() == 0 then
                        return returnAtTrailerRear(player, vehicle, partArea)
                    end
                    local trunkX, trunkY
                    if partArea then
                        local pos = vehicle:areaPositionWorld(partArea)
                        trunkX, trunkY = pos:getX(), pos:getY()
                    else
                        local pos = vehicle:getWorldPos(0, 0, -vehicle:getScript():getExtents():y() * 1.5, Vector3f.new())
                        trunkX, trunkY = pos:x(), pos:y()
                    end
                    local z = math.floor(vehicle:getZ())
                    if safeExteriorPoint(trunkX, trunkY, z) then
                        player:teleportTo(trunkX, trunkY, z)
                        placed = true
                    end
                end
                if not placed and not arguments.isBoat then placed = returnBesideVehicle(player, vehicle) end
                if not placed then return false end
            end
            return true
        end
        local ok, placed = pcall(placeReturningPlayer)
        if not ok then
            print("RVInterior WARNING: return placement failed: " .. tostring(placed))
            recoverInside()
            return
        end
        if placed == nil then return end
        if not placed then recoverInside(); return end
        cleanupExit()
        sendClientCommand(player, "RVInterior", "clientFinishExitInterior",
                { vehicleId = vehicle:getId(), returnToken = arguments.returnToken })
        NomadWheelsAPI._transition("exited", player, arguments, vehicle:getId())
        pushNearbyZombies(player)
    end
    Events.OnTick.Add(playerLeftInteriorClosure)
end

------------------------------------------------------------------------------------------------------------------------
-- Update modData as vehicle with interiors move.
------------------------------------------------------------------------------------------------------------------------

local function sendUpdateVehiclePosition(player, vehicle)
    if RVInterior.vehicleHasInteriorParameters(vehicle) then
        sendClientCommand(player, "RVInterior", "updateVehiclePosition", { vehicleId = vehicle:getId() })
    end
end

local drivingUpdates = {}
local function watchIfPlayerDriving(player)
    local vehicle = player:getVehicle()
    if not vehicle or drivingUpdates[vehicle] then return end
    -- OnEnterVehicle and OnSwitchVehicleSeat can both report the same driver.
    if vehicle:isDriver(player) then
        local delay = 0
        local lastSentTile
        local updateDrivingVehicleClosure
        updateDrivingVehicleClosure = function(updatedPlayer)
            if updatedPlayer ~= player then return end
            -- Only check for updates once every 100 ticks.
            if delay > 0 then
                delay = delay - 1
                return
            end
            delay = 100
            if not vehicle:getSquare() then
                drivingUpdates[vehicle] = nil
                Events.OnPlayerUpdate.Remove(updateDrivingVehicleClosure)
                return
            end
            local speed = math.abs(vehicle:getCurrentSpeedKmHour())
            -- If the vehicle starts moving, update positions immediately and every 70 meters.
            -- If the vehicle stops after previously moving, also update positions.
            if (speed >= stationaryThreshold and (not lastSentTile or lastSentTile:DistTo(player) > 70)) or
                    (speed < stationaryThreshold and lastSentTile) then
                -- If this vehicle has an interior, update its position.
                sendUpdateVehiclePosition(player, vehicle)
                -- If we're towing something with an interior, also update that vehicle's position.
                sendUpdateVehiclePosition(player, vehicle:getVehicleTowing())
                if speed < stationaryThreshold then
                    lastSentTile = nil
                else
                    lastSentTile = vehicle:getSquare()
                end
            end
            -- If they're no longer driving and the vehicle is stationary, stop updating the vehicle position.
            if not vehicle:isDriver(player) and not lastSentTile then
                drivingUpdates[vehicle] = nil
                Events.OnPlayerUpdate.Remove(updateDrivingVehicleClosure)
            end
        end
        drivingUpdates[vehicle] = {player = player, callback = updateDrivingVehicleClosure}
        Events.OnPlayerUpdate.Add(updateDrivingVehicleClosure)
    end
end

Events.OnEnterVehicle.Add(watchIfPlayerDriving)
Events.OnSwitchVehicleSeat.Add(watchIfPlayerDriving)
Events.OnPlayerDeath.Add(function(player)
    pendingEntries[player] = nil
    lastReturnTokens[player] = nil
    if entryCleanups[player] then entryCleanups[player]() end
    if exitCleanups[player] then exitCleanups[player]() end
    for vehicle, watcher in pairs(drivingUpdates) do
        if watcher.player == player then
            Events.OnPlayerUpdate.Remove(watcher.callback)
            drivingUpdates[vehicle] = nil
        end
    end
end)

------------------------------------------------------------------------------------------------------------------------
-- Other events
------------------------------------------------------------------------------------------------------------------------

--- Test if the player has spawned inside a vehicle interior (e.g. respawned in a safehouse on MP), and put them at the
--- normal vehicle interior entry point if so.
local function onPlayerRespawnInVehicleInterior(player)
    local interior = RVInterior.calculatePlayerInteriorInstance(player)
    if not interior then
        -- They didn't start inside a vehicle interior
        return
    end
    print("RVInterior info: OnNewGame spawned player inside a vehicle interior for vehicle ",
            interior.vehicleName, " instance ", interior.interiorInstance)
    -- Jump them to the normal entry point, as if they'd just entered.
    sendPlayerToEntryCoordinates(player, interior.vehicleName, interior.interiorInstance)
end

Events.OnNewGame.Add(onPlayerRespawnInVehicleInterior);
