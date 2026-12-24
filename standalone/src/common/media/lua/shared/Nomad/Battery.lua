-- Only the room's original battery can pay for its use. Never write a saved
-- percentage back to a live item: engines and other mods can change its charge.
local Battery = {}

function Battery.connected(vehicle)
    if not vehicle or not vehicle:getSquare() then return end
    local source = vehicle
    local part = source:getPartById("Battery")
    if not part then
        source = vehicle:getVehicleTowedBy()
        if not source or not source:getSquare() then return end
        part = source:getPartById("Battery")
    end
    local item = part and part:getInventoryItem()
    if not item then return end
    return item, source==vehicle and "vehicle_battery" or "tow_battery",
        math.max(0,math.min(1,source:getBatteryCharge()))
end

function Battery.settle(row,vehicle)
    local power = row.power
    if not power or power.spent<=0 then return true end
    local item,kind,charge = Battery.connected(vehicle)
    if not item or kind~=power.source or item:getID()~=power.id then return false end
    item:setUsedDelta(math.max(0,charge-power.spent))
    power.spent=0
    return true
end

function Battery.begin(row,vehicle)
    if not Battery.settle(row,vehicle) then
        -- A replaced or detached battery cannot be billed for another item.
        print("[NomadWheels] Previous battery unavailable. Discarding its outstanding draw.")
    end
    local item,kind,charge = Battery.connected(vehicle)
    row.power={id=item and item:getID(),source=kind or "none",remaining=charge or 0,spent=0}
end

function Battery.consume(power,elapsed)
    if elapsed<=0 or power.remaining<=0 then return end
    -- One full battery supplies 2.4 native load units for one game hour.
    local draw = math.min(power.remaining, elapsed*(power.load or 0)/2.4)
    power.remaining=power.remaining-draw
    power.spent=power.spent+draw
end
return Battery
