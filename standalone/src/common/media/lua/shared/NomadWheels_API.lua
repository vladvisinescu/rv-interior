local rooms = require "Nomad/Rooms"
local battery = require "Nomad/Battery"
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
    local definition = vehicle:getScript()
    if not definition then return nil, "unloaded" end
    local script = definition:getFullName()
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
    local item,kind,charge = battery.connected(vehicle)
    if not item then return {freshness="unavailable"} end
    return {freshness="loaded",source=kind,batteryPercent=math.floor(100*charge+0.5)}
end
function api.getPowerSnapshot(state)
    local current = state and api.getPlayerContext(getPlayer())
    if current and current.vehicleName==state.vehicleName and current.interiorInstance==state.interiorInstance then
        local row=rooms.find(ModData.get("NomadWheels.Rooms") or {},current.vehicleName,current.interiorInstance)
        local power=row and row.power
        if power then
            return {freshness="loaded",source=power.source,reservePercent=math.floor(100*power.remaining+0.5),
                load=power.load or 0, powered=power.remaining>0}
        end
    end
    return {freshness="unavailable",source="interior_reserve"}
end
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
