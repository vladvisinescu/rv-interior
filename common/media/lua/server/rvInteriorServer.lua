-- Do nothing in multiplayer on the client (isClient always returns false in single player)
if isClient() then return end

local modDataName = "rvInteriorMod"
local batteryChargeToFuel = 10 -- litres in the native B42.21 hidden generator at full battery charge.

-- ModData access functions

local function checkModData(vehicleName)
    if not ModData.exists(modDataName) then
        ModData.add(modDataName, {
            interiors = {}
        })
    end
    if vehicleName and ModData.get(modDataName).interiors[vehicleName] == nil then
        ModData.get(modDataName).interiors[vehicleName] = {
            interiorCount = 0,
            interiorData = {}
        }
    end
end

local function getInteriorModData(vehicleName, interiorInstance, create)
    checkModData(vehicleName)
    if not interiorInstance then
        return ModData.get(modDataName).interiors[vehicleName]
    else
        local interiorData = ModData.get(modDataName).interiors[vehicleName].interiorData[interiorInstance]
        if interiorData or not create then
            return interiorData
        else
            return {}
        end
    end
end

local function countInteriorRecords(vehicleName)
    local count = 0
    for instance = 1, RVInterior.interiorSquare * RVInterior.interiorSquare do
        if getInteriorModData(vehicleName, instance) then count = count + 1 end
    end
    return count
end

local function setInteriorModData(vehicleName, interiorInstance, interiorData)
    checkModData(vehicleName)
    local data = ModData.get(modDataName)
    data.interiors[vehicleName].interiorData[interiorInstance] = interiorData
    ModData.add(modDataName, data)
    return interiorData
end

-- Wrap sendServerCommand to invoke the event handler for singleplayer, because the game engine stupidly doesn't do it.
local function sendServerCommandTo(player, module, command, arguments)
    arguments = arguments or {}
    arguments.playerId = player:getOnlineID()
    if isServer() then
        sendServerCommand(player, module, command, arguments)
    else
        triggerEvent("OnServerCommand", module, command, arguments)
    end
end

local function finiteNumber(value)
    return type(value) == "number" and value == value and value > -math.huge and value < math.huge
end

local function vehicleIdNumber(value)
    return finiteNumber(value) and value == math.floor(value)
end

local function validInstance(value)
    return finiteNumber(value) and value == math.floor(value) and value >= 1 and
        value <= RVInterior.interiorSquare * RVInterior.interiorSquare
end

local function assignedRoom(vehicle)
    if not RVInterior.vehicleHasInteriorParameters(vehicle) then return end
    local name = RVInterior.getVehicleName(vehicle:getScript():getFullName())
    local data = RVInterior.getVehicleModData(vehicle, RVInterior.getInteriorParameters(name))
    if type(data) == "table" and validInstance(data.interiorInstance) then return name, data.interiorInstance end
end

local function nearby(player, vehicle)
    if not vehicle then return false end
    local occupied = player:getVehicle()
    if occupied == vehicle then return true end
    if occupied then return false end
    local dx, dy = player:getX() - vehicle:getX(), player:getY() - vehicle:getY()
    return math.floor(player:getZ()) == math.floor(vehicle:getZ()) and dx * dx + dy * dy <= 144
end

-- These capabilities are transient; durable ownership remains canonical pool + room.
local pendingReturns = setmetatable({}, {__mode = "k"})
local drivingLeases = setmetatable({}, {__mode = "k"})
local returnSequence = 0
local function authorizeReturn(player, name, instance)
    returnSequence = returnSequence + 1
    pendingReturns[player] = {vehicleName = name, interiorInstance = instance,
        token = returnSequence, expires = getTimestampMs() + 120000}
    return returnSequence
end

-- Generic handler for client commands
local clientCommandHandlers = {}
local adminClientCommandHandlers = {}
local clientVehicleCommandHandlers = {}

local allCommandHandlers = {
    RVInterior = clientCommandHandlers,
    RVInteriorAdmin = adminClientCommandHandlers,
    vehicle = clientVehicleCommandHandlers
}

local function onClientCommand(module, command, player, arguments)
    local handers = allCommandHandlers[module]
    if not handers or not handers[command] or not player then return end
    -- B42 delivers an empty client command table as nil. Only these two commands have no payload.
    if arguments == nil and module == "RVInterior" and
            (command == "clientFinishEnterInterior" or command == "clientStartExitInterior") then
        arguments = {}
    end
    if type(arguments) ~= "table" then return end
    if module == "RVInteriorAdmin" then
        -- A hidden client menu is not an authority check. Server debug must never grant a remote client admin.
        if not player:isAccessLevel("admin") and (isServer() or not isDebugEnabled()) then return end
        if not vehicleIdNumber(arguments.vehicleId) then return end
        local vehicle = getVehicleById(arguments.vehicleId)
        if not RVInterior.vehicleHasInteriorParameters(vehicle) then return end
        if command == "clientSetAssignedNumber" or command == "clientAdminTeleport" then
            local instance = arguments.interiorInstance
            if type(instance) ~= "number" or instance ~= math.floor(instance) or
                    instance < 1 or instance > RVInterior.interiorSquare * RVInterior.interiorSquare then return end
        end
    end
    handers[command](player, arguments)
end

Events.OnClientCommand.Add(onClientCommand)

--- Battery charge and generator fuel need to be synched, but the current values for both are rarely available at the
--- same time because they're in very distant cells.  We handle this by storing the last value for both that was last
--- synched, as well as tracking pending changes from each that hasn't yet been applied to the other.  After this
--- function in invoked with a given current level (batteryCharge or fuelLevel), the value of that level in
--- interiorData can be immediately applied back to the source (battery or generator).
---@param interiorData table The mod data stored for this particular interior.  Modified by this function.
---@param batteryCharge nil | number The current battery charge, if available.
---@param fuelLevel nil | number The current generator fuel level, if available.
local function synchBatteryAndGenerator(interiorData, batteryCharge, fuelLevel)
    if interiorData.powerVersion == nil then
        -- Upstream records generator fuel as 0..100 percent; B42 uses 0..10 litres.
        -- Convert both the baseline and pending usage once, preserving battery charge/usage.
        if interiorData.fuelLevel then interiorData.fuelLevel = interiorData.fuelLevel / 10 end
        if interiorData.fuelUsage then interiorData.fuelUsage = interiorData.fuelUsage / 10 end
        interiorData.powerVersion = 2
    end
    if fuelLevel and not interiorData.fuelLevel and interiorData.batteryCharge then
        -- Special case: a freshly created generator's fuel should be set purely based on batteryCharge.
        fuelLevel = interiorData.batteryCharge * batteryChargeToFuel
    end
    -- Track how much the battery charge and fuel level have changed since the last time things were synched.
    interiorData.batteryUsage = interiorData.batteryUsage or 0
    if batteryCharge and interiorData.batteryCharge then
        interiorData.batteryUsage = interiorData.batteryUsage + interiorData.batteryCharge - batteryCharge
    end
    interiorData.fuelUsage = interiorData.fuelUsage or 0
    if fuelLevel and interiorData.fuelLevel then
        interiorData.fuelUsage = interiorData.fuelUsage + interiorData.fuelLevel - fuelLevel
    end
    -- Update the current battery charge and fuel level with available new values, applying any pending usage.
    if batteryCharge then
        if interiorData.fuelUsage ~= 0 then
            -- There is pending fuelUsage - apply it to the battery charge.
            batteryCharge = math.min(1, math.max(0, batteryCharge - interiorData.fuelUsage / batteryChargeToFuel))
            interiorData.fuelUsage = 0
        end
        interiorData.batteryCharge = batteryCharge
    end
    if fuelLevel then
        if interiorData.batteryUsage ~= 0 then
            -- There is pending batteryUsage - apply it to the fuel level.
            fuelLevel = math.min(batteryChargeToFuel, math.max(0, fuelLevel - interiorData.batteryUsage * batteryChargeToFuel))
            interiorData.batteryUsage = 0
        end
        interiorData.fuelLevel = fuelLevel
    end
end

local function getConnectedBattery(vehicle)
    if vehicle:getPartById("Battery") and vehicle:getPartById("Battery"):getCategory() ~= "nodisplay" then
        return vehicle:getPartById("Battery"):getInventoryItem()
    elseif vehicle:getVehicleTowedBy() and vehicle:getVehicleTowedBy():getPartById("Battery") then
        return vehicle:getVehicleTowedBy():getPartById("Battery"):getInventoryItem()
    else
        return nil
    end
end

local function getBatteryCharge(vehicle)
    local battery = getConnectedBattery(vehicle)
    if battery then
        return battery:getCurrentUsesFloat()
    else
        return 0
    end
end

local function updateVehicleBattery(vehicleName, interiorInstance, vehicle)
    local interiorData = getInteriorModData(vehicleName, interiorInstance, true)
    synchBatteryAndGenerator(interiorData, getBatteryCharge(vehicle))
    -- Apply any changes back to the battery
    local battery = getConnectedBattery(vehicle)
    -- It's legal for a vehicle to have no battery.
    if battery ~= nil then
        battery:setUsedDelta(interiorData.batteryCharge)
    end
    setInteriorModData(vehicleName, interiorInstance, interiorData)
    return interiorData
end

local function updateInteriorGenerator(vehicleName, interiorInstance, generator)
    local interiorData = getInteriorModData(vehicleName, interiorInstance, true)
    synchBatteryAndGenerator(interiorData, nil, generator:getFuel())
    -- Apply any changes back to the generator
    generator:setFuel(interiorData.fuelLevel)
    generator:setActivated(interiorData.fuelLevel > 0)
    generator:setSurroundingElectricity()
    setInteriorModData(vehicleName, interiorInstance, interiorData)
    return interiorData
end

--- Handle players entering vehicles
clientCommandHandlers.clientStartEnterInterior = function (player, arguments)
    local vehicleId = arguments.vehicleId
    if not vehicleIdNumber(vehicleId) or not finiteNumber(arguments.requestToken) or
            arguments.requestToken < 1 or arguments.requestToken ~= math.floor(arguments.requestToken) then return end
    local vehicle = getVehicleById(vehicleId)
    if vehicle == nil then
        print("RVInterior ERROR: player tried to enter interior for unknown vehicleId ", vehicleId)
        return
    end
    if not RVInterior.vehicleHasInteriorParameters(vehicle) then return end
    if not RVInterior.isInteriorMapSelected() then
        sendServerCommandTo(player, "RVInterior", "serverInteriorMapMissing")
        return
    end
    local occupiedVehicle = player:getVehicle()
    if occupiedVehicle ~= vehicle then
        if occupiedVehicle or vehicle:isTrunkLocked() then return end
        local vehicleName = vehicle:getScript():getFullName()
        if not RVInterior.canEnterFromBackList[vehicleName] then return end
        -- The native usable-part lookup enforces the rear interaction range on the server too.
        local part = vehicle:getUseablePart(player)
        if not part or (part:getId() ~= "TrunkDoor" and part:getId() ~= "DoorRear" and
                part:getId() ~= "DoorRearLeft" and part:getId() ~= "DoorRearRight") then return end
    end
    if vehicle:isDriver(player) and math.abs(vehicle:getCurrentSpeedKmHour()) >= 0.2 then return end
    if RVInterior.isPlayerTrespassingInInterior(vehicle, player) then
        -- This shouldn't happen, since we check for safehouses in the client, but you can't trust the client.
        print("RVInterior WARNING: player ", player:getFullName(),
                " tried to enter no-trespass safehouse interior.  Their client should have prevented them from trying.")
        return
    end
    local vehicleName = RVInterior.getVehicleName(vehicle:getScript():getFullName())
    checkModData(vehicleName)
    local interiorParams = RVInterior.getInteriorParameters(vehicleName)
    local vehicleModData = RVInterior.getVehicleModData(vehicle, interiorParams)
    -- Initialise vehicle modData if required
    if not vehicleModData then
        local maxInteriors = RVInterior.interiorSquare * RVInterior.interiorSquare
        -- The interiorCount might have got out of sync in previous versions or through use of the debug menu, so
        -- recalculate it whenever we try to assign a new interior.
        local interiorCount = countInteriorRecords(vehicleName)
        local legacyCount = getInteriorModData(vehicleName).legacyInteriorCount
        if legacyCount and interiorCount < legacyCount then
            -- A legacy count does not identify the still-unloaded owners' slots.
            -- Existing assignments can be visited to populate their actual records.
            sendServerCommandTo(player, "RVInterior", "serverLegacyRoomsPending")
            return
        end
        if interiorCount ~= getInteriorModData(vehicleName).interiorCount then
            print('RVInterior WARNING: interiorCount for ' .. vehicleName .. ' is ' ..
                    getInteriorModData(vehicleName).interiorCount .. ' but should be ' .. interiorCount ..
                    ' - setting to '.. interiorCount)
            getInteriorModData(vehicleName).interiorCount = interiorCount
        end
        if interiorCount >= maxInteriors then
            print("RVInterior WARNING: no more interiors available for vehicle type ", vehicleName)
            -- Send the player an explanation
            sendServerCommandTo(player, "RVInterior", "serverNoFreeInteriors")
            return
        end
        -- Bound the search and select by the authoritative vehicle's exact
        -- script. Never accept a client-supplied theme or reroll an assignment.
        local free = {}
        for _, instance in ipairs(RVInterior.getInteriorAllocationSlots(vehicle:getScript():getFullName())) do
            if not getInteriorModData(vehicleName, instance) then free[#free + 1] = instance end
        end
        if #free == 0 then
            sendServerCommandTo(player, "RVInterior", "serverNoFreeInteriors")
            return
        end
        local interiorInstance = free[ZombRand(#free) + 1]
        vehicleModData = {
            interiorInstance = interiorInstance
        }
        vehicle:getModData().rvInterior = vehicleModData
    end
    if type(vehicleModData) ~= "table" then return end
    local interiorInstance = vehicleModData.interiorInstance
    if not validInstance(interiorInstance) then return end
    -- Increment the interior count if there's no current modData for this interior
    if not getInteriorModData(vehicleName, interiorInstance) then
        local pool = getInteriorModData(vehicleName)
        pool.interiorCount = math.max(countInteriorRecords(vehicleName) + 1, pool.legacyInteriorCount or 0)
    end
    -- Update the mod data for the interior
    local interiorData = updateVehicleBattery(vehicleName, interiorInstance, vehicle)
    interiorData.vehicleScript = vehicle:getScript():getFullName()
    interiorData.vehicleX = vehicle:getX()
    interiorData.vehicleY = vehicle:getY()
    interiorData.vehicleZ = vehicle:getZ()
    -- Send command to the client to teleport the player to the vehicle interior
    sendServerCommandTo(player, "RVInterior", "serverEnterInterior",
            { interiorInstance = interiorInstance, isBoat = interiorParams.isBoat,
                vehicleId = vehicleId, vehicleName = vehicleName, requestToken = arguments.requestToken })
end

--- Delete surplus generators on the nominated tile location, possibly keeping one or even creating one.
---@param coordinates {x = number, y = number, z = number} The coordinates of the tile.
---@param wantGenerator boolean If true, a generator is found (or created if necessary) and returned.  If false, all
--- generators on the tile are deleted.
---@return boolean | IsoGenerator Returns false if the tile fails to load, true if tile loads and wantGenerator is
--- false, and a generator instance on the tile if the tile loads and wantGenerator is true.
local function findAndCleanGeneratorsAtCoords(coordinates, wantGenerator)
    local square = getSquare(coordinates.x, coordinates.y, coordinates.z)
    if not square then
        return false
    end
    local result = not wantGenerator
    local created = false
    local objects = square:getObjects()
    if objects then
        for index = objects:size() - 1, 0, -1 do
            local object = objects:get(index)
            if instanceof(object, "IsoGenerator") then
                if not result then
                    result = object
                else
                    square:transmitRemoveItemFromSquare(object)
                    object:remove()
                end
            end
        end
    end
    if wantGenerator then
        if not result then
            -- If no generator was found and wantGenerator is true, create one
            local item = instanceItem("Base.Generator")
            if not item then return false end
            result = IsoGenerator.new(item, square:getCell(), square)
            created = true
        end
        -- Ensure the generator is connected, and reset its condition so it's always functional.
        RVInterior.hideInteriorGenerator(result)
        result:setConnected(true)
        result:setCondition(100)
    end
    return result, created
end

local function getInteriorGenerator(vehicleName, interiorInstance)
    -- Clean up any generators in superseded locations.
    local deleteGeneratorCoords = RVInterior.getDeleteGeneratorCoordinates(vehicleName, interiorInstance)
    for _, coordinates in pairs(deleteGeneratorCoords) do
        if findAndCleanGeneratorsAtCoords(coordinates, false) == false then
            return nil
        end
    end
    -- Find or create an existing generator.  Also clean up from previous bug which created multiple generators
    local coordinates = RVInterior.getGeneratorCoordinates(vehicleName, interiorInstance)
    local generator, created = findAndCleanGeneratorsAtCoords(coordinates, true)
    if generator and created then
        -- Recreating a missing hidden generator is not fuel consumption. Restore its persisted
        -- baseline before normal synchronization applies any pending battery use.
        local data = getInteriorModData(vehicleName, interiorInstance)
        if data and data.fuelLevel then
            local fuel = data.fuelLevel
            if data.powerVersion == nil then fuel = fuel / 10 end
            generator:setFuel(fuel)
        end
    end
    return generator
end

local generatorJobs = setmetatable({}, {__mode = "k"})

--- Handle the updating of an interior's generator when a player enters
clientCommandHandlers.clientFinishEnterInterior = function(player)
    local interior = RVInterior.calculatePlayerInteriorInstance(player)
    if not interior then
        print("RVInterior ERROR: clientFinishEnterInterior for player ", player:getFullName(), " at coordinates ",
                player:getX(), ",", player:getY(), ", not inside an interior.")
        return
    end
    if generatorJobs[player] then Events.OnTick.Remove(generatorJobs[player]) end
    -- Because the generator tile isn't always immediately available, keep trying in onTick for a while.
    local retries = 20
    local basementDeadline = RVInteriorBasementMap and getTimestampMs() + 5000
    local updateGeneratorClosure
    updateGeneratorClosure = function()
        -- Consume the budget before calling native code. Exceptions must not leave a ticking callback.
        retries = retries - 1
        local ok, generator = pcall(getInteriorGenerator, interior.vehicleName, interior.interiorInstance)
        if not ok then
            Events.OnTick.Remove(updateGeneratorClosure)
            generatorJobs[player] = nil
            print("RVInterior ERROR: generator initialization stopped: " .. tostring(generator))
            return
        end
        if not generator then
            -- Generator tile is not yet loaded, try again next tick or give up.
            if (basementDeadline and getTimestampMs() >= basementDeadline) or
                    (not basementDeadline and retries <= 0) then
                print("RVInterior WARNING: clientFinishEnterInterior was unable to access the interior's generator, giving up.")
                Events.OnTick.Remove(updateGeneratorClosure)
                generatorJobs[player] = nil
            end
            return
        end
        Events.OnTick.Remove(updateGeneratorClosure)
        generatorJobs[player] = nil
        updateInteriorGenerator(interior.vehicleName, interior.interiorInstance, generator)
        if RVInterior.finishCortadoRoom then
            local data = getInteriorModData(interior.vehicleName, interior.interiorInstance)
            if data then RVInterior.finishCortadoRoom(interior, data) end
        end
    end
    generatorJobs[player] = updateGeneratorClosure
    Events.OnTick.Add(updateGeneratorClosure)
end

---@param player IsoPlayer
clientCommandHandlers.clientStartExitInterior = function (player)
    local interior = RVInterior.calculatePlayerInteriorInstance(player)
    if not interior then
        print("RVInterior ERROR: player ", player:getFullName(), " at coordinates ", player:getX(), ",", player:getY(),
                " tried to exit an interior when not inside one?")
        return
    end
    -- Synchronise generator fuel with battery charge
    -- Protect lookup and synchronization: native reads and writes can both fail.
    -- Keep recorded coordinates available even when power cannot be synchronized.
    local ok, interiorData = pcall(function()
        local generator = getInteriorGenerator(interior.vehicleName, interior.interiorInstance)
        if generator then
            return updateInteriorGenerator(interior.vehicleName, interior.interiorInstance, generator)
        end
    end)
    if not ok then
        print("RVInterior WARNING: leaving without generator synchronization: " .. tostring(interiorData))
        interiorData = nil
    end
    if not interiorData then
        interiorData = getInteriorModData(interior.vehicleName, interior.interiorInstance)
        if not interiorData then
            error("RVInterior ERROR: Unable to get generator when player leaving the interior, and no mod data for the interior found?")
        elseif ok then
            -- This doesn't matter too much, as long as the values are synched eventually.
            print("RVInterior WARNING: Unable to get generator when player leaving the interior?")
        end
    end
    -- Send client command to move the player back to the vehicle
    sendServerCommandTo(player, "RVInterior", "serverLeaveInterior", {
        x = interiorData.vehicleX, y = interiorData.vehicleY, z = interiorData.vehicleZ,
        vehicleName = interior.vehicleName, interiorInstance = interior.interiorInstance,
        returnToken = authorizeReturn(player, interior.vehicleName, interior.interiorInstance),
        isBoat = RVInterior.getInteriorParameters(interior.vehicleName).isBoat
    })
end

clientCommandHandlers.clientFinishExitInterior = function(player, arguments)
    local expected = pendingReturns[player]
    if not expected then return end
    if getTimestampMs() > expected.expires then pendingReturns[player] = nil; return end
    if arguments.returnToken ~= expected.token or not vehicleIdNumber(arguments.vehicleId) then return end
    local vehicle = getVehicleById(arguments.vehicleId)
    local name, instance = assignedRoom(vehicle)
    if name ~= expected.vehicleName or instance ~= expected.interiorInstance or not nearby(player, vehicle) then return end
    if not getInteriorModData(name, instance) then return end
    pendingReturns[player] = nil
    updateVehicleBattery(name, instance, vehicle)
end

clientCommandHandlers.updateVehiclePosition = function(player, arguments)
    if not vehicleIdNumber(arguments.vehicleId) then return end
    local vehicle = getVehicleById(arguments.vehicleId)
    local name, instance = assignedRoom(vehicle)
    if not name then return end
    local occupied = player:getVehicle()
    local driver = occupied and occupied:isDriver(player) and occupied
    local authorized = driver and (driver == vehicle or driver:getVehicleTowing() == vehicle)
    if authorized then
        drivingLeases[player] = {vehicle = driver, expires = getTimestampMs() + 30000}
    else
        -- A recently verified driver may report its still-rolling, now empty vehicle.
        local lease = drivingLeases[player]
        local source = lease and lease.vehicle
        authorized = source and getTimestampMs() <= lease.expires and source:getSquare() and
            getVehicleById(source:getId()) == source and not source:getDriver() and
            (source == vehicle or source:getVehicleTowing() == vehicle)
        if lease and getTimestampMs() > lease.expires then drivingLeases[player] = nil end
    end
    if not authorized then return end
    local interiorData = getInteriorModData(name, instance)
    if not interiorData then return end
    interiorData.vehicleX = vehicle:getX()
    interiorData.vehicleY = vehicle:getY()
    interiorData.vehicleZ = vehicle:getZ()
end

------------------------------------------------------------------------------------------------------------------------
-- Data Migration
------------------------------------------------------------------------------------------------------------------------

RVInterior.migrateSinglePlayer = function(vehicleName, interiorCount, playerData)
    checkModData(vehicleName)
    local pool = getInteriorModData(vehicleName)
    local alreadyMigrated = pool.legacyInteriorCount ~= nil or pool.interiorCount > 0
    -- Preserve the original lower bound, including previously partial migrations.
    -- Do not assume the unknown room numbers are consecutive. Never raise this
    -- again after an explicit reset has deliberately released a known claim.
    if pool.legacyInteriorCount == nil and finiteNumber(interiorCount) and
            interiorCount >= 0 and interiorCount == math.floor(interiorCount) then
        pool.legacyInteriorCount = math.min(interiorCount, RVInterior.interiorSquare * RVInterior.interiorSquare)
    end
    -- Already migrated records include coordinates and energy; retain them.
    if alreadyMigrated then return end
    pool.interiorCount = pool.legacyInteriorCount or 0
    -- playerData is {true|false,{player:getX(),player:getY(),player:getZ()},housedelX,housedelY}
    if playerData and playerData[1] then
        local interiorInstance = 1 + playerData[3] + 5 * playerData[4]
        if not getInteriorModData(vehicleName, interiorInstance) then
            setInteriorModData(vehicleName, interiorInstance, {
                vehicleX = playerData[2][1],
                vehicleY = playerData[2][2],
                vehicleZ = playerData[2][3]
            })
        end
        pool.interiorCount = math.max(pool.interiorCount, countInteriorRecords(vehicleName))
    end
end

RVInterior.migrateMultiPlayer = function(vehicleName, interiorCount, interiorData)
    checkModData(vehicleName)
    -- If the data has already been migrated, do nothing
    if getInteriorModData(vehicleName).interiorCount > 0 then
        return
    end
    getInteriorModData(vehicleName).interiorCount = interiorCount
    for interiorInstance, data in pairs(interiorData) do
        setInteriorModData(vehicleName, interiorInstance, {
            vehicleX = data[1],
            vehicleY = data[2],
            vehicleZ = data[3]
        })
    end
end

------------------------------------------------------------------------------------------------------------------------
-- RVInterior Admin Commands
------------------------------------------------------------------------------------------------------------------------

adminClientCommandHandlers.clientGetAssignedNumber = function(player, arguments)
    local vehicle = getVehicleById(arguments.vehicleId)
    local vehicleModData = RVInterior.getVehicleModData(vehicle)
    if vehicleModData then
        sendServerCommandTo(player,"RVInteriorAdmin", "serverGetAssignedNumber",
                {vehicleModData.interiorInstance})
    else
        sendServerCommandTo(player,"RVInteriorAdmin", "serverGetAssignedNumber",{-1})
    end
end

---------------------------------------------------------------

adminClientCommandHandlers.clientPromptTeleport = function(player, arguments)
    local vehicle = getVehicleById(arguments.vehicleId);
    local vehicleModData = RVInterior.getVehicleModData(vehicle)
    local interiorInstance = 1;
    if vehicleModData then
        interiorInstance = vehicleModData.interiorInstance;
    end
    local vehicleName = RVInterior.getVehicleName(vehicle:getScript():getFullName());
    local options = {}
    for instance = 1, RVInterior.interiorSquare * RVInterior.interiorSquare do
        if getInteriorModData(vehicleName, instance) then
            table.insert(options, instance)
        end
    end
    sendServerCommandTo(player,'RVInteriorAdmin', 'serverPromptTeleport',
            {interiorInstance = interiorInstance, options = options, vehicleId = arguments.vehicleId});
end

adminClientCommandHandlers.clientAdminTeleport = function(player, arguments)
    local vehicle = getVehicleById(arguments.vehicleId);
    local vehicleName = RVInterior.getVehicleName(vehicle:getScript():getFullName());
    local interiorInstance = arguments.interiorInstance;
    local interiorData = getInteriorModData(vehicleName, interiorInstance);
    if interiorData and interiorData.vehicleX then
        sendServerCommandTo(player, "RVInterior", "serverLeaveInterior", {
            x = interiorData.vehicleX, y = interiorData.vehicleY, z = interiorData.vehicleZ,
            vehicleName = vehicleName, interiorInstance = interiorInstance,
            returnToken = authorizeReturn(player, vehicleName, interiorInstance),
            isBoat = RVInterior.getInteriorParameters(vehicleName).isBoat
        })
    end
end

---------------------------------------------------------------

adminClientCommandHandlers.clientPromptAssignedNumber = function(player, arguments)
    local vehicle = getVehicleById(arguments.vehicleId);
    local vehicleModData = RVInterior.getVehicleModData(vehicle)
    local interiorInstance = 1;
    if vehicleModData then
        interiorInstance = vehicleModData.interiorInstance;
    end
    local vehicleName = RVInterior.getVehicleName(vehicle:getScript():getFullName());
    local used = {}
    for instance = 1, RVInterior.interiorSquare * RVInterior.interiorSquare do
        if getInteriorModData(vehicleName, instance) then
            table.insert(used, instance)
        end
    end
    sendServerCommandTo(player,'RVInteriorAdmin', 'serverPromptAssignedNumber',
    {interiorInstance = interiorInstance, used = used, vehicleId = arguments.vehicleId});
end

adminClientCommandHandlers.clientSetAssignedNumber = function(player, arguments)
    local vehicle = getVehicleById(arguments.vehicleId);
    local vehicleModData = RVInterior.getVehicleModData(vehicle)
    if vehicleModData then
        vehicleModData.interiorInstance = arguments.interiorInstance;
    else
        vehicle:getModData().rvInterior = {interiorInstance = arguments.interiorInstance};
    end
    local vehicleName = RVInterior.getVehicleName(vehicle:getScript():getFullName());
    checkModData(vehicleName)
    local interiorCount = ModData.get(modDataName).interiors[vehicleName].interiorCount;
    sendServerCommandTo(player,'RVInteriorAdmin', 'serverGetAssignedNumber',
            {arguments.interiorInstance, interiorCount});
end

---------------------------------------------------------------

adminClientCommandHandlers.clientResetVehicle = function(player, arguments)
    local vehicle = getVehicleById(arguments.vehicleId)
    local vehicleModData = RVInterior.getVehicleModData(vehicle)
    if vehicleModData and vehicle:getModData().rvInterior then
        local vehicleName = RVInterior.getVehicleName(vehicle:getScript():getFullName());
        local interiorInstance = vehicle:getModData().rvInterior.interiorInstance
        local pool = getInteriorModData(vehicleName)
        local aliases = RVInterior.getInteriorParameters(vehicleName).interiorInstanceAlias or {}
        local legacyClaim = false
        for _, alias in pairs(aliases) do
            if vehicle:getModData()[alias] == interiorInstance then legacyClaim = true end
            -- Reset is explicit; retained aliases would recreate the released claim.
            vehicle:getModData()[alias] = nil
        end
        if getInteriorModData(vehicleName, interiorInstance) or (legacyClaim and pool.legacyInteriorCount) then
            pool.interiorCount = math.max(0, pool.interiorCount - 1)
            if pool.legacyInteriorCount and
                    (legacyClaim or countInteriorRecords(vehicleName) >= pool.legacyInteriorCount) then
                pool.legacyInteriorCount = math.max(0, pool.legacyInteriorCount - 1)
            end
            -- A partial old migration may already contain a newer claim. Its
            -- reset must not release an unknown legacy owner's slot.
            pool.interiorCount = math.max(pool.interiorCount, pool.legacyInteriorCount or 0)
        end
        setInteriorModData(vehicleName, interiorInstance, nil)
        vehicle:getModData().rvInterior = nil
        sendServerCommandTo(player, "RVInteriorAdmin", "serverResetVehicle")
    end
end

------------------------------------------------------------------------------------------------------------------------
-- Sync the battery and generator fuel on various events.
------------------------------------------------------------------------------------------------------------------------

--- Synchronise the battery charge and generator fuel if both the vehicle and its interior's generator are loaded.
local function synchBatteryAndGeneratorIfBothLoaded(vehicle)
    if not vehicle then
        return
    end
    if not RVInterior.vehicleHasInteriorParameters(vehicle) then
        -- Test in case the vehicle is towing an interior-capable trailer.
        vehicle = vehicle:getVehicleTowing()
        if not RVInterior.vehicleHasInteriorParameters(vehicle) then
            -- Nope.
            return
        end
    end
    local vehicleName, interiorInstance = assignedRoom(vehicle)
    if not vehicleName then return end
    local interiorData = getInteriorModData(vehicleName, interiorInstance)
    -- An admin can assign a number before a room record exists; entry initializes it.
    if not interiorData then return end
    local generator = getInteriorGenerator(vehicleName, interiorInstance)
    if not generator then return end
    -- Both the assigned vehicle and its recorded room's generator are in memory.
    synchBatteryAndGenerator(interiorData, getBatteryCharge(vehicle), generator:getFuel())
    local battery = getConnectedBattery(vehicle)
    -- It's legal for a vehicle to have no battery.
    if battery ~= nil then
        battery:setUsedDelta(interiorData.batteryCharge)
    end
    generator:setFuel(interiorData.fuelLevel)
    generator:setActivated(interiorData.fuelLevel > 0)
    generator:setSurroundingElectricity()
    setInteriorModData(vehicleName, interiorInstance, interiorData)
end

-- The separate vanilla listener is not an authorization boundary for our mutations.
local function authorizedPartVehicle(player, id, partId)
    if not vehicleIdNumber(id) then return end
    local vehicle = getVehicleById(id)
    if not nearby(player, vehicle) or player:getVehicle() then return end
    local part = vehicle:getPartById(partId)
    if not part then return end
    local area = part:getArea()
    if not area or not vehicle:isInArea(area, player) then return end
    local hood = partId == "Battery" and vehicle:getPartById("EngineDoor") or part
    local door = hood and hood:getDoor()
    if door and door:isLocked() then return end
    return vehicle
end

--- Synch when the hood is opened (because if there is pending generator fuelUsage to apply to the battery, applying it
--- when we get the uninstallPart client command is too late to update the battery's charge.)
clientVehicleCommandHandlers.setDoorOpen = function(player, arguments)
    -- arguments = { vehicle = vehicleId, part = partId, open = boolean }
    if arguments.part == "EngineDoor" and arguments.open then
        -- Synch when the vehicle hood has been opened
        synchBatteryAndGeneratorIfBothLoaded(authorizedPartVehicle(player, arguments.vehicle, arguments.part))
    end
end

--- Synch when a battery is removed
clientVehicleCommandHandlers.uninstallPart = function(player, arguments)
    -- arguments = { vehicle = vehicleId, part = partId, perks = perksTable, mechanicSkill = playerSkillLevel,
    --               contentAmount = part:getContainerContentAmount() }
    if arguments.part == "Battery" then
        synchBatteryAndGeneratorIfBothLoaded(authorizedPartVehicle(player, arguments.vehicle, arguments.part))
    end
end

--- Synch when a battery is installed
clientVehicleCommandHandlers.installPart = function(player, arguments)
    -- arguments = { vehicle = vehicleId, part = partId, perks = perksTable, mechanicSkill = playerSkillLevel,
    --               item = itemBeingInstalled }
    if arguments.part == "Battery" then
        synchBatteryAndGeneratorIfBothLoaded(authorizedPartVehicle(player, arguments.vehicle, arguments.part))
    end
end

--- Synch when a trailer is attached.
clientVehicleCommandHandlers.attachTrailer = function(player, arguments)
    -- arguments = { vehicleA = vehicleId (towing), vehicleB = vehicleId (trailer/towed), attachmentA = string,
    --  attachmentB = string }
    if not vehicleIdNumber(arguments.vehicleA) or not vehicleIdNumber(arguments.vehicleB) then return end
    local towing, trailer = getVehicleById(arguments.vehicleA), getVehicleById(arguments.vehicleB)
    if not nearby(player, towing) or not nearby(player, trailer) then return end
    -- Listener order may be before or after vanilla attachment. Validate either native state.
    if trailer:getVehicleTowedBy() ~= towing and
            (type(arguments.attachmentA) ~= "string" or type(arguments.attachmentB) ~= "string" or
             not towing:canAttachTrailer(trailer, arguments.attachmentA, arguments.attachmentB)) then return end
    synchBatteryAndGeneratorIfBothLoaded(trailer)
end

-- list of attachment names to iterate through in pairs.
local attachments = { "trailer", "trailer", "trailerfront", "trailerfront", "trailer" }

--- Duplicate of ISVehicleTrailerUtils.getTowableVehicleNear, because it's not available on the server :(
local function getTowableVehicleNear(square, ignoreVehicle, attachmentA, attachmentB)
    for y=square:getY() - 6,square:getY()+6 do
        for x=square:getX()-6,square:getX()+6 do
            local searchSquare = getCell():getGridSquare(x, y, square:getZ())
            if searchSquare then
                for index=0, searchSquare:getMovingObjects():size() - 1 do
                    local obj = searchSquare:getMovingObjects():get(index)
                    if instanceof(obj, "BaseVehicle") and obj ~= ignoreVehicle and ignoreVehicle:canAttachTrailer(obj, attachmentA, attachmentB) then
                        return obj
                    end
                end
            end
        end
    end
    return nil
end

--- Synch when a trailer is detached.
clientVehicleCommandHandlers.detachTrailer = function(player, arguments)
    -- arguments = { vehicle = vehicleId (towing) }
    if not vehicleIdNumber(arguments.vehicle) then return end
    local vehicle = getVehicleById(arguments.vehicle)
    if not nearby(player, vehicle) or not vehicle:getSquare() then return end
    local trailer = vehicle:getVehicleTowing()
    -- Depending on which OnClientCommand function runs first (this one or the vanilla game one), the trailer may
    -- already be detached by the time this function runs.  If vehicle:getVehicleTowing() returns nil, use the same
    -- logic the game does to find a trailer you can attach to the current vehicle, on the assumption that the
    -- just-detached trailer will be in a legal position to re-attach.
    local attachmentIndex = 1
    while not trailer and attachmentIndex < #attachments do
        trailer = getTowableVehicleNear(vehicle:getSquare(), vehicle,
                attachments[attachmentIndex], attachments[attachmentIndex + 1])
        attachmentIndex = attachmentIndex + 1
    end
    if trailer then
        synchBatteryAndGeneratorIfBothLoaded(trailer)
    end
end

-- Only one bounded pass may be active, even if another game-hour event arrives.
local hourlyClosure
local function syncOnTheHour()
    if hourlyClosure then return end
    checkModData()
    local loadedVehicles = RVInterior.getLoadedVehicles()
    if #loadedVehicles == 0 then return end
    local vehicleIndex, delay = 1, 0
    local reportedFailure = false
    hourlyClosure = function()
        if delay > 0 then
            delay = delay - 1
            return
        end
        delay = 10
        -- Advance before native work: one bad/unloaded vehicle must not retain this callback.
        local vehicle = loadedVehicles[vehicleIndex]
        vehicleIndex = vehicleIndex + 1
        local ok, err = pcall(synchBatteryAndGeneratorIfBothLoaded, vehicle)
        if not ok and not reportedFailure then
            reportedFailure = true
            print("RVInterior WARNING: hourly power sync skipped a failed vehicle: " .. tostring(err))
        end
        if vehicleIndex > #loadedVehicles then
            Events.OnTick.Remove(hourlyClosure)
            hourlyClosure = nil
        end
    end
    Events.OnTick.Add(hourlyClosure)
end

Events.EveryHours.Add(syncOnTheHour)
