local rooms = require "Nomad/Rooms"
local api = {API_VERSION="2.0.0"}
local listeners = {}
local capabilities = {
    ["power.read"]=true, ["context.read"]=true, ["vehicle.read"]=true, ["transitions.events"]=true
}
local function duplicate(fields)
    local result = {}
    for key, value in pairs(fields) do result[key] = value end
    return result
end

function api.getVersion() return api.API_VERSION end
function api.getCapabilities()
    local copy = duplicate(capabilities)
    copy["transitions.request"] = api.requestEnter ~= nil
    return copy
end
function api.hasCapability(key)
    if key == "transitions.request" then return api.requestEnter ~= nil end
    return capabilities[key] == true
end
function api.isAvailable()
    if isClient() or isServer() then return false end
    local world = getWorld()
    local names = world and world:getMap()
    return names and string.find(";" .. names .. ";", ";vehicle_interior_basements;", 1, true) ~= nil or false
end

local function snapshot(plan, slot)
    return {vehicleName=plan.name, interiorInstance=slot,
        isBoat=plan.room=="nomad_angler" or plan.room=="nomad_marina", freshness="loaded"}
end
function api.getVehicleSnapshot(vehicle)
    if not vehicle then return nil, "no_vehicle" end
    local script = vehicle:getScript():getFullName()
    local plan = rooms.family(script)
    if not plan then return nil, "unsupported_vehicle" end
    local slot, err = rooms.ticket(ModData.get("NomadWheels.Rooms") or {}, plan, vehicle:getModData())
    if err then return nil, err end
    local state = snapshot(plan, slot)
    state.vehicleId, state.scriptName = vehicle:getId(), script
    if not vehicle:getSquare() then state.freshness="unavailable" end
    return state
end
function api.getPlayerContext(player)
    if not player or not api.isAvailable() or player:getVehicle() then return nil, "outside" end
    local plan, slot = rooms.locate(player:getX(), player:getY(), player:getZ())
    if not plan then return nil, "outside" end
    return snapshot(plan, slot)
end

function api.getConnectedPowerSnapshot(vehicle)
    if vehicle and vehicle:getSquare() then
        local lead = not vehicle:getPartById("Battery") and vehicle:getVehicleTowedBy()
        local source = lead or vehicle
        local part = source:getPartById("Battery")
        if source:getSquare() and part and part:getInventoryItem() then
            return {freshness="loaded", source=lead and "tow_battery" or "vehicle_battery",
                    batteryPercent=math.floor(100*source:getBatteryCharge()+0.5)}
        end
    end
    return {freshness="unavailable"}
end
function api.getPowerSnapshot() return {freshness="unavailable", source="interior_reserve"} end
function api.identifyGenerator() return nil end

function api.on(event, id, callback)
    if event ~= "NomadWheels.transition" or type(callback) ~= "function" or type(id) ~= "string"
        or #id > 80 or not id:match("^[%w_][%w_%-]*%.[%w_%.%-]+$") then return false,"invalid_listener" end
    if listeners[id] then return false,"duplicate_id" end
    listeners[id] = callback
    return true
end
function api.off(event, id)
    if event ~= "NomadWheels.transition" or not listeners[id] then return false end
    listeners[id] = nil
    return true
end
function api._notify(phase, player, target)
    local event = {phase=phase, playerId=player:getOnlineID(), playerNum=player:getPlayerNum(),
        vehicleName=target.vehicleName, interiorInstance=target.interiorInstance, vehicleId=target.vehicleId}
    for id, fn in pairs(duplicate(listeners)) do
        local ok, problem = pcall(fn, duplicate(event))
        if not ok then print("[NomadWheels] Listener " .. id .. " failed " .. tostring(problem)) end
    end
end

NomadWheelsAPI = api
return api
