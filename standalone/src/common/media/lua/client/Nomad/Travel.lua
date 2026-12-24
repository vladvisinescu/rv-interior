-- Single local survivor. Multiplayer must implement its own authoritative path.
if isClient() or isServer() then return end
local api = require "NomadWheels_API"
local rooms = require "Nomad/Rooms"
local pending
local function active(player)
    return player and player == getPlayer() and not player:isDead() and not player:getVehicle()
        and not player:isBlockMovement() and api.isAvailable() and not pending
        and (not getNumActivePlayers or getNumActivePlayers() == 1)
end

local function danger(player)
    local settings = SandboxVars.NomadWheels or {}
    if settings.NotWhenChased ~= false and player:getStats():getNumChasingZombies() > 0 then return true end
    local range = settings.SafeZombieDistance or 20
    if range <= 0 then return false end
    local list = player:getSpottedList()
    for i=0,list:size()-1 do
        local other = list:get(i)
        if instanceof(other,"IsoZombie") and not other:isDead() and other:getZ() == player:getZ() then
            local x, y = player:getX()-other:getX(), player:getY()-other:getY()
            if x*x+y*y <= range*range then return true end
        end
    end
    return false
end

local hatch = {DoorRear=true, DoorRearLeft=true, DoorRearRight=true, TrunkDoor=true}
local function inspect(player)
    if not active(player) or player:getZ() ~= 0 then return nil,"unavailable" end
    local vehicle = ISVehicleMenu.getVehicleToInteractWith(player)
    local target, why = api.getVehicleSnapshot(vehicle)
    if not target then return nil,why end
    if target.freshness ~= "loaded" or vehicle:getSquare():getZ() ~= player:getZ() then
        return nil,"unloaded"
    end
    local part = vehicle:getUseablePart(player)
    if not part or not hatch[part:getId()] then return nil,"rear_access_required" end
    local dx, dy = player:getX()-vehicle:getX(), player:getY()-vehicle:getY()
    if dx*dx+dy*dy > 144 then return nil,"too_far" end
    if vehicle:isTrunkLocked() then return nil,"locked" end
    if math.abs(vehicle:getCurrentSpeedKmHour()) > 0.1 then return nil,"vehicle_moving" end
    for seat=0,vehicle:getMaxPassengers()-1 do
        if vehicle:getCharacter(seat) then return nil,"occupied" end
    end
    if danger(player) then return nil,"unsafe" end
    return target,nil,vehicle
end

function api.getEntryEligibility(player)
    local state, why = inspect(player)
    return state, why
end
local function outsideFor(state)
    local row = rooms.find(ModData.get("NomadWheels.Rooms") or {},state.vehicleName,state.interiorInstance)
    local point = row and row.outside
    if point and type(point.x)=="number" and type(point.y)=="number" and point.z==0
        and point.x>0 and point.x<100000 and point.y>0 and point.y<100000 then return point end
end
function api.getExitEligibility(player)
    if not active(player) then return nil,"unavailable" end
    local state = api.getPlayerContext(player)
    if state and outsideFor(state) then return state end
    return nil,"no_return"
end

local function place(p, point)
    p:teleportTo(point.x,point.y,point.z)
end
local function ready(t)
    local square = t.player:getCurrentSquare()
    local goal = t.goal
    if not square or square:getX() ~= math.floor(goal.x) or square:getY() ~= math.floor(goal.y)
        or square:getZ() ~= goal.z then return false end
    if not square:TreatAsSolidFloor() then return false end
    if goal.z == -1 then
        local room = square:getRoom()
        return room and room:getName() == t.plan.room
    end
    return true
end
local function finish(t)
    local phase = t.enter and "entered" or "exited"
    if t.recover then phase = t.enter and "entry_failed" or "exit_recovered" end
    pending = nil
    api._notify(phase,t.player,t.state)
end
local tick
local function detach()
    Events.OnTick.Remove(tick)
    pending = nil
end
local function recover(t, why)
    print("[NomadWheels] Travel interrupted " .. tostring(why))
    if not t.recover then
        t.recover, t.goal, t.untilMs = true, t.from, getTimestampMs()+12000
        if pcall(place,t.player,t.goal) then return end
    end
    Events.OnTick.Remove(tick)
    local origin = t.from
    print("[NomadWheels] Recovery failed. Origin " .. origin.x .. "," .. origin.y .. "," .. origin.z)
    pending = nil
    api._notify(t.enter and "entry_failed" or "exit_failed",t.player,t.state)
    t.player:Say(getText("UI_Nomad_TravelFailed"))
end
tick = function()
    local t = pending
    if not t or t.player ~= getPlayer() or t.player:isDead() then detach() return end
    local ok, arrived = pcall(ready,t)
    if ok and arrived then
        Events.OnTick.Remove(tick)
        finish(t)
        if t.recover then t.player:Say(getText("UI_Nomad_Returned")) end
    elseif not ok or getTimestampMs() >= t.untilMs then
        recover(t,ok and "timeout" or arrived)
    end
end
local function start(player, state, plan, goal, entering)
    local task = {player=player,state=state,goal=goal,plan=plan,enter=entering,
        from={x=player:getX(),y=player:getY(),z=player:getZ()},untilMs=getTimestampMs()+12000}
    pending = task
    api._notify(entering and "entering" or "exiting",player,state)
    Events.OnTick.Add(tick)
    local ok, why = pcall(place,player,goal)
    if not ok then recover(task,why) return false,"travel_error" end
    return true
end
function api.requestEnter(player, expected)
    local target, why, vehicle = inspect(player)
    if not target then return false,why end
    if not expected or expected.vehicleId ~= target.vehicleId or expected.scriptName ~= target.scriptName
        or expected.interiorInstance ~= target.interiorInstance then return false,"stale_target" end
    local plan = rooms.family(target.scriptName)
    local book = ModData.getOrCreate("NomadWheels.Rooms")
    local slot, reason = rooms.claim(book,plan,vehicle:getModData())
    if not slot then return false,reason end
    target.interiorInstance = slot
    local row = rooms.find(book,plan.name,slot)
    row.outside = {x=player:getX(),y=player:getY(),z=player:getZ()}
    return start(player,target,plan,rooms.address(plan,slot),true)
end
function api.requestExit(player, expected)
    local state, why = api.getExitEligibility(player)
    if not state then return false,why end
    if not expected or state.vehicleName ~= expected.vehicleName
        or state.interiorInstance ~= expected.interiorInstance then return false,"stale_room" end
    local plan = rooms.locate(player:getX(),player:getY(),player:getZ())
    return start(player,state,plan,outsideFor(state),false)
end

local function choose(player, expected, entering)
    local fn = entering and api.requestEnter or api.requestExit
    if not fn(player,expected) then player:Say(getText("UI_Nomad_Blocked")) end
end
local function menu(number, context, objects, test)
    if test or number ~= 0 then return end
    local player = getSpecificPlayer(number)
    local inside = api.getExitEligibility(player)
    local target = inside or api.getEntryEligibility(player)
    if target then
        context:addOption(getText(inside and "UI_Nomad_Leave" or "UI_Nomad_Enter"),
            player,choose,target,not inside)
    end
end
Events.OnFillWorldObjectContextMenu.Add(menu)
Events.OnGameStart.Add(detach)
