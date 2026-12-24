if not RVInterior then require "rvInteriorShared" end

-- Presentation boundary only. Never call the migrating ModData accessor here.
NomadWheelsAPI = NomadWheelsAPI or {}
local API = NomadWheelsAPI
API.API_VERSION = "2.0.0"
local capabilities = { ["context.read"] = true, ["vehicle.read"] = true,
    ["power.read"] = true, ["generators.identify"] = true, ["transitions.events"] = true }
local listeners = {}
local function copy(value)
    if type(value) ~= "table" then return value end
    local result = {}
    for k, v in pairs(value) do result[k] = copy(v) end
    return result
end
local function instance(value)
    return type(value) == "number" and value == math.floor(value)
        and value >= 1 and value <= RVInterior.interiorSquare ^ 2
end
function API.getVersion() return API.API_VERSION end
function API.hasCapability(name)
    if name == "transitions.request" then return type(RVInterior.apiEntryEligibility) == "function" end
    return capabilities[name] == true
end
function API.getCapabilities()
    local result = copy(capabilities)
    result["transitions.request"] = API.hasCapability("transitions.request")
    return result
end
function API.isAvailable() return RVInterior.isInteriorMapSelected() end
function API.getVehicleSnapshot(vehicle)
    if not vehicle then return nil, "no_vehicle" end
    local name = vehicle:getScript():getFullName()
    local canonical = RVInterior.getVehicleName(name, true)
    if not canonical then return nil, "unsupported_vehicle" end
    local params = RVInterior.interior[canonical]
    local data = vehicle:getModData()
    local assigned = data.rvInterior and data.rvInterior.interiorInstance
    if not assigned then
        for _, alias in ipairs(params.interiorInstanceAlias or {}) do
            if instance(data[alias]) then assigned = data[alias]; break end
        end
    end
    return { vehicleName = canonical, scriptName = name, vehicleId = vehicle:getId(),
        interiorInstance = instance(assigned) and assigned or nil, isBoat = params.isBoat == true,
        freshness = vehicle:getSquare() and "loaded" or "unavailable" }
end
function API.getPlayerContext(player)
    if not player or player:getVehicle() or not API.isAvailable() then return nil, "outside" end
    local room = RVInterior.calculatePlayerInteriorInstance(player)
    if not room or not instance(room.interiorInstance) then return nil, "outside" end
    return { vehicleName = room.vehicleName, interiorInstance = room.interiorInstance,
        isBoat = RVInterior.interior[room.vehicleName].isBoat == true, freshness = "loaded" }
end
function API.identifyGenerator(position)
    if type(position) ~= "table" then return nil end
    for name, params in pairs(RVInterior.interior) do
        if params.entryPoint then
            local origin = RVInterior.getGeneratorCoordinates(name, 1)
            local column = type(position.x) == "number" and (position.x - origin.x) / RVInterior.interiorStride
            local row = type(position.y) == "number" and (position.y - origin.y) / RVInterior.interiorStride
            if position.z == origin.z and column and row and column >= 0 and row >= 0
                and column < RVInterior.interiorSquare and row < RVInterior.interiorSquare
                and column == math.floor(column) and row == math.floor(row) then
                return { vehicleName = name, interiorInstance = 1 + column + row * RVInterior.interiorSquare,
                    kind = "interior_service" }
            end
        end
    end
end
function API.getPowerSnapshot(room)
    if type(room) ~= "table" or not instance(room.interiorInstance)
        or not RVInterior.getVehicleName(room.vehicleName, true) then return nil, "invalid_room" end
    local position = RVInterior.getGeneratorCoordinates(room.vehicleName, room.interiorInstance)
    local square = getCell():getGridSquare(position.x, position.y, position.z)
    local objects = square and square:getObjects()
    if objects then
        for i = 0, objects:size() - 1 do
            local object = objects:get(i)
            if instanceof(object, "IsoGenerator") then
                return { freshness = "loaded", source = "interior_reserve", capacityLitres = 10,
                    reservePercent = math.floor(math.max(0, math.min(100, object:getFuel() * 10)) + 0.5) }
            end
        end
    end
    return { freshness = "unavailable", source = "interior_reserve" }
end
function API.getConnectedPowerSnapshot(vehicle)
    if not vehicle or not vehicle:getSquare() then return { freshness = "unavailable" } end
    local part = vehicle:getPartById("Battery")
    local fromTow = not part or part:getCategory() == "nodisplay"
    if fromTow then
        local tow = vehicle:getVehicleTowedBy()
        part = tow and tow:getPartById("Battery")
    end
    local item = part and part:getInventoryItem()
    return { freshness = "loaded", source = fromTow and "tow_battery" or "vehicle_battery",
        batteryPercent = item and math.floor(math.max(0, math.min(1, item:getCurrentUsesFloat())) * 100 + 0.5)
            or part and 0 or nil }
end
function API.getEntryEligibility(player)
    if not API.hasCapability("transitions.request") then return nil, "client_unavailable" end
    return RVInterior.apiEntryEligibility(player)
end
function API.getExitEligibility(player)
    local room = API.getPlayerContext(player)
    if not room then return nil, "outside" end
    if player:isDead() or (player.isBlockMovement and player:isBlockMovement()) then return nil, "player_blocked" end
    return room
end
function API.requestEnter(player, expected)
    local target, reason = API.getEntryEligibility(player)
    if not target then return false, reason end
    if type(expected) ~= "table" or target.vehicleId ~= expected.vehicleId
        or target.scriptName ~= expected.scriptName or target.interiorInstance ~= expected.interiorInstance then
        return false, "target_changed"
    end
    RVInterior.enterInterior(player)
    return true -- dispatched, never a promise of server acceptance
end
function API.requestExit(player, expected)
    local room, reason = API.getExitEligibility(player)
    if not room then return false, reason end
    if type(expected) ~= "table" or room.vehicleName ~= expected.vehicleName
        or room.interiorInstance ~= expected.interiorInstance then return false, "room_changed" end
    if type(RVInterior.exitInterior) ~= "function" then return false, "client_unavailable" end
    RVInterior.exitInterior(player)
    return true
end
function API.on(event, id, callback)
    if event ~= "NomadWheels.transition" or type(id) ~= "string" or #id > 80
        or not id:match("^[%w][%w_.%-]+%.[%w_.%-]+$") or type(callback) ~= "function" then
        return false, "invalid_listener"
    end
    if listeners[id] then return false, "duplicate_id" end
    listeners[id] = callback
    return true
end
function API.off(event, id)
    if event ~= "NomadWheels.transition" or not listeners[id] then return false end
    listeners[id] = nil
    return true
end
-- Internal lifecycle publisher: emits only an explicit primitive whitelist.
function API._transition(phase, player, room, vehicleId)
    local payload = { phase = phase, playerId = player:getOnlineID(), playerNum = player:getPlayerNum(),
        vehicleName = room.vehicleName, interiorInstance = room.interiorInstance, vehicleId = vehicleId }
    local pending = {}
    for id, callback in pairs(listeners) do pending[#pending + 1] = { id, callback } end
    for _, entry in ipairs(pending) do
        local ok, err = pcall(entry[2], copy(payload))
        if not ok then print("[NomadWheels] API listener failed: " .. entry[1] .. " // " .. tostring(err)) end
    end
end
return API
