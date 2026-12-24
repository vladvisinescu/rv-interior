-- Selected doors are native interaction targets, never arbitrary points near a car.
local Access = {}
local rear = {DoorRear=true, DoorRearLeft=true, DoorRearRight=true,
    TrunkDoor=true, TrunkDoorOpened=true, TruckBed=true, TrailerTrunk=true}
local function route(vehicle, player)
    if player:getVehicle() then
        local seat = vehicle:getSeat(player)
        if seat < 0 or vehicle:getCharacter(seat) ~= player or vehicle:isExitBlocked(player,seat) then
            return nil,"blocked_seat"
        end
        return "seat" .. seat
    end
    local part = vehicle:getUseablePart(player)
    if part then
        local name = part:getId()
        local door = part:getDoor()
        if rear[name] or (door and name ~= "EngineDoor" and name ~= "Hood"
            and (name:find("Door",1,true) or name:find("Hatch",1,true))) then
            if (door and door:isLocked() and not door:isOpen())
                or (rear[name] and vehicle:isTrunkLocked()) then return nil,"locked" end
            return name
        end
    end
    -- A custom passenger door may have no Door prefix or usable-part callback.
    for i=0,vehicle:getMaxPassengers()-1 do
        local entry = vehicle:getPassengerDoor(i)
        local area = entry and entry:getArea()
        if area and vehicle:isInArea(area,player) and not vehicle:isEnterBlocked(player,i) then
            local door = entry:getDoor()
            if door and (door:isOpen() or not door:isLocked()) then return entry:getId() end
        end
    end
    -- Doorless trailers can expose only a cargo interaction area.
    if vehicle:getMaxPassengers()==0 and not vehicle:isTrunkLocked() and not vehicle:isAnyDoorLocked() then
        for i=0,vehicle:getPartCount()-1 do
            local cargo = vehicle:getPartByIndex(i)
            local area = cargo:getArea()
            if area and cargo:getItemContainer() and vehicle:isInArea(area,player) then
                return cargo:getId()
            end
        end
    end
    return nil,"door_required"
end

function Access.check(vehicle,player,dismountedSeat)
    local dx, dy = player:getX()-vehicle:getX(), player:getY()-vehicle:getY()
    if dx*dx+dy*dy > 144 then return nil,"too_far" end
    local tow = vehicle:getVehicleTowedBy()
    -- Match ISExitVehicle. Parked heavy vehicles can report slight physics drift.
    if not vehicle:isStopped() or (tow and not tow:isStopped()) then return nil,"vehicle_moving" end
    for seat=0,vehicle:getMaxPassengers()-1 do
        local occupant = vehicle:getCharacter(seat)
        if occupant and occupant ~= player then return nil,"occupied" end
    end
    if dismountedSeat then
        -- The native exit may leave the player facing away from the door.
        -- Require the original seat's real world-space exit, even with no hatch.
        local outside=vehicle:getPassengerPosition(dismountedSeat,"outside")
        local doorPart=vehicle:getPassengerDoor(dismountedSeat)
        local door=doorPart and doorPart:getDoor()
        if door and door:isLocked() and not door:isOpen() then return nil,"locked" end
        if outside then
            local at=vehicle:getPassengerPositionWorldPos(outside,Vector3f.new())
            if player:DistToSquared(at:x(),at:y())<=1 then return "seat" .. dismountedSeat end
        end
    end
    return route(vehicle,player)
end

local function clear(square, player)
    if not square:TreatAsSolidFloor() or not square:isFree(false) or square:getFire()
        or square:isWaterSquare() or square:getVehicleContainer() then return false end
    local all = square:getMovingObjects()
    for i=0,all:size()-1 do
        if all:get(i) ~= player then return false end
    end
    return true
end
local steps = {{0,-1},{1,0},{0,1},{-1,0}}
-- Only relocate to the same room or a neighbouring tile on the same side of a wall.
function Access.landing(square,player,plan)
    local function valid(tile)
        if not tile then return false end
        if plan then
            local room = tile:getRoom()
            if not room or room:getName() ~= plan.room then return false end
        end
        return clear(tile,player)
    end
    if valid(square) then return square end
    for _,step in ipairs(steps) do
        local other = getCell():getGridSquare(square:getX()+step[1],square:getY()+step[2],square:getZ())
        if valid(other) and square:getRoom()==other:getRoom()
            and not square:isSomethingTo(other) and not square:isBlockedTo(other) then return other end
    end
end
return Access
