-- Single local survivor. Multiplayer must implement its own authoritative path.
if isClient() or isServer() then return end
local api = require "NomadWheels_API"
local rooms = require "Nomad/Rooms"
local access = require "Nomad/Access"
local battery = require "Nomad/Battery"
local power = require "Nomad/Power"
local pending
local function active(player)
    return player and player == getPlayer() and not player:isDead()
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

local function inspect(player,dismount)
    if not active(player) or player:getZ() ~= 0 then return nil,"unavailable" end
    local vehicle = ISVehicleMenu.getVehicleToInteractWith(player)
    if dismount then
        if vehicle and vehicle~=dismount.vehicle then return nil,"stale_target" end
        vehicle=dismount.vehicle
    end
    local target, why = api.getVehicleSnapshot(vehicle)
    if not target then return nil,why end
    if target.freshness ~= "loaded" or vehicle:getSquare():getZ() ~= player:getZ() then
        return nil,"unloaded"
    end
    local route,reason=access.check(vehicle,player,dismount and dismount.seat)
    if not route then return nil,reason end
    target.route=route
    target.mechanicalId=vehicle:getMechanicalID()
    if danger(player) then return nil,"unsafe" end
    return target,nil,vehicle
end

function api.getEntryEligibility(player)
    local state, why = inspect(player)
    return state, why
end
local function record(state)
    return rooms.find(ModData.get("NomadWheels.Rooms") or {},state.vehicleName,state.interiorInstance)
end
local function outsideFor(state)
    local row = record(state)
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

local function position(p)
    return {x=p:getX(),y=p:getY(),z=p:getZ()}
end

-- A session ID is just a hint. After a reload the parked vehicle can have
-- another ID, so also try its saved centre and validate the permanent ticket.
local function parked(t)
    local function matches(v)
        if not v or not v:getSquare() or not v:getScript() then return false end
        local state=api.getVehicleSnapshot(v)
        return state and state.vehicleName==t.plan.name
            and state.interiorInstance==t.state.interiorInstance
    end
    local row=record(t.state)
    local v=row.session and getVehicleById(row.session)
    if matches(v) then return v end
    if row.park then
        local cx,cy=math.floor(row.park.x),math.floor(row.park.y)
        for x=cx-1,cx+1 do
            for y=cy-1,cy+1 do
                local tile=getCell():getGridSquare(x,y,0)
                v=tile and tile:getVehicleContainer()
                if matches(v) then return v end
            end
        end
    end
end
local function place(t)
    t.player:teleportTo(t.goal.x,t.goal.y,t.goal.z)
end
local function ready(t)
    local square=t.player:getCurrentSquare()
    local goal=t.goal
    if not square or square:getX()~=math.floor(goal.x) or square:getY()~=math.floor(goal.y)
        or square:getZ()~=goal.z then return false end
    local interior=goal.z==-1
    if interior then
        local plan,slot=rooms.locate(goal.x,goal.y,goal.z)
        local room=square:getRoom()
        if plan~=t.plan or slot~=t.state.interiorInstance or not room or room:getName()~=plan.room then
            return false
        end
    elseif not t.checkedParking then
        local now=getTimestampMs()
        if t.nextCheck and now<t.nextCheck then return false end
        t.nextCheck=now+200
        t.vehicle=parked(t)
        -- Don't strand someone when a vehicle was removed while they were inside.
        if not t.vehicle and now<t.untilMs-9000 then return false end
        t.checkedParking=true
    end
    local tile=access.landing(square,t.player,interior and t.plan or nil)
    if not tile then return false,"blocked" end
    if tile~=square then
        if t.adjusted then return false,"blocked" end
        t.adjusted=true
        t.goal={x=tile:getX()+0.5,y=tile:getY()+0.5,z=goal.z}
        place(t)
        return false
    end
    return true
end
local tick
local function detach()
    if pending then Events.OnTick.Remove(tick) end
    pending=nil
end
local function finish(t)
    local phase=t.enter and "entered" or "exited"
    if t.recover then phase=t.enter and "entry_failed" or "exit_recovered" end
    detach()
    t.player:getModData().nomadTransit=nil
    if t.goal.z==-1 then
        power.resume()
    elseif t.vehicle then
        local ok,paid=pcall(battery.settle,record(t.state),t.vehicle)
        if not ok or not paid then print("[NomadWheels] Battery settlement deferred") end
    else
        t.player:Say(getText("UI_Nomad_MissingVehicle"))
    end
    api._notify(phase,t.player,t.state)
    if t.recover then t.player:Say(getText("UI_Nomad_Returned")) end
end
local function recover(t,why)
    print("[NomadWheels] Travel interrupted " .. tostring(why))
    if not t.recover then
        t.recover,t.goal,t.untilMs=true,t.from,getTimestampMs()+12000
        t.adjusted,t.checkedParking,t.nextCheck,t.vehicle=nil,nil,nil,nil
        t.player:getModData().nomadTransit.recover=true
        if pcall(place,t) then return end
    end
    detach()
    power.resume()
    local origin=t.from
    print("[NomadWheels] Recovery failed. Origin " .. origin.x .. "," .. origin.y .. "," .. origin.z)
    api._notify(t.enter and "entry_failed" or "exit_failed",t.player,t.state)
    t.player:Say(getText("UI_Nomad_TravelFailed"))
end

local function start(player,state,plan,goal,entering,from,recovering)
    local task={player=player,state=state,goal=goal,plan=plan,enter=entering,
        from=from or position(player),untilMs=getTimestampMs()+12000,recover=recovering}
    pending=task
    player:getModData().nomadTransit={name=plan.name,slot=state.interiorInstance,
        serial=record(state).serial,enter=entering,recover=recovering}
    if not entering then power.stop() end
    api._notify(entering and "entering" or "exiting",player,state)
    Events.OnTick.Add(tick)
    local ok,why=pcall(place,task)
    if not ok then recover(task,why) return false,"travel_error" end
    return true
end

local function enter(player,target,vehicle)
    local plan=rooms.family(target.scriptName)
    local book=ModData.getOrCreate("NomadWheels.Rooms")
    local slot,reason=rooms.claim(book,plan,vehicle:getModData())
    if not slot then return false,reason end
    target.interiorInstance=slot
    local row=rooms.find(book,plan.name,slot)
    row.outside=position(player)
    row.session=target.vehicleId
    row.park={x=vehicle:getX(),y=vehicle:getY()}
    battery.begin(row,vehicle)
    return start(player,target,plan,rooms.address(plan,slot),true)
end

local function matches(target,expected)
    return target and expected and target.vehicleId==expected.vehicleId
        and target.mechanicalId==expected.mechanicalId
        and target.scriptName==expected.scriptName and target.interiorInstance==expected.interiorInstance
end
local function seated(t)
    local player=t.player
    if getTimestampMs()>=t.untilMs or (player:getVehicle() and player:getVehicle()~=t.vehicle) then
        return false
    end
    local queue=ISTimedActionQueue.getTimedActionQueue(player)
    if #queue.queue>0 or ISTimedActionQueue.isPlayerDoingAction(player) then return true end
    if player:getVehicle() then return false end
    detach()
    local target,why,vehicle=inspect(player,t)
    if vehicle~=t.vehicle or not matches(target,t.state) then return false end
    return enter(player,target,vehicle)
end

tick=function()
    local t=pending
    if not t or t.player~=getPlayer() or t.player:isDead() then detach() return end
    if t.seated then
        local ok,keep=pcall(seated,t)
        if not ok or not keep then
            if pending==t then detach() end
            t.player:Say(getText("UI_Nomad_Blocked"))
        end
        return
    end
    local ok,arrived,why=pcall(ready,t)
    if ok and arrived then finish(t)
    elseif not ok or why or getTimestampMs()>=t.untilMs then
        recover(t,why or (ok and "timeout" or arrived))
    end
end

function api.requestEnter(player,expected)
    local target,why,vehicle=inspect(player)
    if not target then return false,why end
    if not matches(target,expected) or target.route~=expected.route then return false,"stale_target" end
    if player:getVehicle() then
        if ISTimedActionQueue.isPlayerDoingAction(player) or #ISTimedActionQueue.getTimedActionQueue(player).queue>0 then
            return false,"busy"
        end
        pending={seated=true,player=player,vehicle=vehicle,state=target,
            seat=vehicle:getSeat(player),untilMs=getTimestampMs()+15000}
        Events.OnTick.Add(tick)
        local ok=pcall(ISVehicleMenu.onExit,player,vehicle:getSeat(player))
        if not ok then detach() return false,"seat_error" end
        return true
    end
    return enter(player,target,vehicle)
end
function api.requestExit(player,expected)
    local state,why=api.getExitEligibility(player)
    if not state then return false,why end
    if not expected or state.vehicleName~=expected.vehicleName
        or state.interiorInstance~=expected.interiorInstance then return false,"stale_room" end
    return start(player,state,rooms.family(state.vehicleName),outsideFor(state),false)
end

-- Restart only a recorded journey for this character and this room. Normal
-- saves inside keep their exact position. Never trust raw travel coordinates.
local function resume()
    detach()
    local player=getPlayer()
    if not player or player:isDead() or player:getVehicle() or not api.isAvailable()
        or (getNumActivePlayers and getNumActivePlayers()~=1) then return end
    local trip=player:getModData().nomadTransit
    if type(trip)~="table" then return end
    local state={vehicleName=trip.name,interiorInstance=trip.slot}
    local row=record(state)
    local plan=rooms.family(trip.name)
    local outside=outsideFor(state)
    if not row or row.serial~=trip.serial or not outside or not plan
        or type(trip.enter)~="boolean" then
        player:getModData().nomadTransit=nil
        player:Say(getText("UI_Nomad_TravelFailed"))
        return
    end
    local inside=rooms.address(plan,trip.slot)
    local from=trip.enter and outside or inside
    local goal=trip.enter and inside or outside
    start(player,state,plan,trip.recover and from or goal,trip.enter,from,trip.recover)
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

-- Both the standard wheel and Knox Deck's captured vehicle menu use these
-- functions. The base menu delegates to the outside menu when on foot.
local function wrap(name,inSeat)
    local original=ISVehicleMenu[name]
    if not original then return end
    ISVehicleMenu[name]=function(player,...)
        local wheel=getPlayerRadialMenu(player:getPlayerNum())
        local opening=wheel and not wheel:isReallyVisible() and (player:getVehicle()~=nil)==inSeat
        local before=wheel and wheel.slices
        local result=original(player,...)
        -- Vanilla clear() replaces slices, even when the caller captures the wheel offscreen.
        if opening and wheel.slices~=before then
            local inside=api.getExitEligibility(player)
            local target=inside or api.getEntryEligibility(player)
            if target then
                local empty=wheel:isEmpty()
                wheel:addSlice(getText(inside and "UI_Nomad_Leave" or "UI_Nomad_Enter"),
                    getTexture("media/ui/vehicles/vehicle_exit.png"),choose,player,target,not inside)
                if empty and inside then
                    local n=player:getPlayerNum()
                    wheel:setX(getPlayerScreenLeft(n)+(getPlayerScreenWidth(n)-wheel:getWidth())/2)
                    wheel:setY(getPlayerScreenTop(n)+(getPlayerScreenHeight(n)-wheel:getHeight())/2)
                    wheel:addToUIManager()
                    if JoypadState.players[n+1] then
                        wheel:setHideWhenButtonReleased(Joypad.DPadUp)
                        setJoypadFocus(n,wheel)
                    end
                end
            end
        end
        return result
    end
end
local installed=false
Events.OnGameStart.Add(function()
    if not installed then
        wrap("showRadialMenu",true)
        wrap("showRadialMenuOutside",false)
        installed=true
    end
    resume()
end)
