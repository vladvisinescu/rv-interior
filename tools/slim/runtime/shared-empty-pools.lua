-- Fresh-world shared-empty package only. Durable identity is physical pool + slot.
local data = require 'rvInteriorSharedEmptyData'
return function(RVInterior)
if RVInterior.SharedEmpty then return end
RVInterior.SharedEmpty = data

local function validSlot(slot)
    return type(slot) == 'number' and slot == math.floor(slot) and slot >= 1 and slot <= 25
end

function RVInterior.isRetiredRoom(pool, slot)
    return data.retired[pool] and data.retired[pool][slot] == true or false
end

function RVInterior.getRoomAllocationCandidates(script)
    local source = RVInterior.getVehicleName(script, true)
    if not source then return {} end
    local group = data.sources[source]
    local required = RVInterior.interior[script] and RVInterior.interior[script].requiredLayout
    local policy = RVInteriorCuratedLayouts and RVInteriorCuratedLayouts[source]
    if group and not policy then return {} end
    local useShared = group and (not required or required == group.theme)
    local result, seen = {}, {}
    local function add(pool, slot)
        local key = pool .. ':' .. slot
        if not seen[key] and not RVInterior.isRetiredRoom(pool, slot) then
            seen[key] = true
            result[#result + 1] = {vehicleName = pool, interiorInstance = slot}
        end
    end
    for _, slot in ipairs(RVInterior.getInteriorAllocationSlots(script)) do
        if not useShared or policy.slots[slot] ~= group.theme then add(source, slot) end
    end
    if useShared then
        for _, room in ipairs(group.rooms) do add(room.vehicleName, room.interiorInstance) end
    end
    return result
end

local function storedRoom(script, pool, slot)
    if not validSlot(slot) or RVInterior.isRetiredRoom(pool, slot) then return false end
    local source = RVInterior.getVehicleName(script, true)
    if source == pool then return true end
    local group = data.sources[source]
    if group then
        for _, room in ipairs(group.rooms) do
            if room.vehicleName == pool and room.interiorInstance == slot then return true end
        end
    end
    return false
end

function RVInterior.isVehicleRoomCompatible(vehicle, pool, slot)
    if not vehicle or type(pool) ~= 'string' or not validSlot(slot) then return false end
    local script = vehicle:getScript():getFullName()
    local assigned = vehicle:getModData().rvInterior
    local source = RVInterior.getVehicleName(script, true)
    -- Existing assignments bypass fresh theme/role rules, as in the full repair.
    if type(assigned) == 'table' and assigned.interiorInstance == slot
            and (assigned.interiorPool or source) == pool then return storedRoom(script, pool, slot) end
    for _, room in ipairs(RVInterior.getRoomAllocationCandidates(vehicle:getScript():getFullName())) do
        if room.vehicleName == pool and room.interiorInstance == slot then return true end
    end
    return false
end

-- Read only: a stored foreign/retired room is rejected, never silently rerouted.
function RVInterior.getVehicleRoomPool(vehicle)
    if not vehicle then return nil end
    local source = RVInterior.getVehicleName(vehicle:getScript():getFullName(), true)
    if not source then return nil end
    local assigned = vehicle:getModData().rvInterior
    if type(assigned) ~= 'table' then return source end
    local pool = assigned.interiorPool or source
    if type(pool) == 'string' and storedRoom(vehicle:getScript():getFullName(), pool, assigned.interiorInstance) then return pool end
    return nil
end

-- Physical empty rooms removed by this package must not be inferred from their
-- dormant shared-cell header definitions (or rebuilt by the legacy semi repair).
local calculate = RVInterior.calculatePlayerInteriorInstance
RVInterior.calculatePlayerInteriorInstance = function(player, pool)
    local room = calculate(player, pool)
    if room and not RVInterior.isRetiredRoom(room.vehicleName, room.interiorInstance) then return room end
end
end
