-- Development-only helper for one disposable isolated Mac world. Never ship.
if isClient() or isServer() then return end
local WORLD='RVInteriorRepair_Cortado_20261025_Run30'
local tick,started
CortadoCheck={}
local function closeConsole()
    local console=UIManager.getDebugConsole()
    if not console then return end
    for i=0,getNumClassFields(console)-1 do
        local f=getClassField(console,i)
        if f:getName()=='commandLine' then getClassFieldVal(console,f):unfocus();break end
    end
    console:setVisible(false)
end
function CortadoCheck.vehicle()
    assert(getWorld():getWorld()==WORLD,'wrong world')
    if CortadoCheck.cached then return CortadoCheck.cached end
    for _,v in ipairs(RVInterior.getLoadedVehicles()) do
        if v:getModData().cortadoFixture then return v end
    end
    error('Cortado fixture is not loaded')
end
function CortadoCheck.snapshot()
    local v=CortadoCheck.vehicle();local p=getPlayer()
    print('CORTADO SNAPSHOT',v:getScriptName(),v:getX(),v:getY(),v:getCurrentSpeedKmHour(),v:getEngineState(),v:getPartCount(),v:getScript():getWheelCount(),p:getX(),p:getY(),p:getVehicle()==v)
end
function CortadoCheck.ready()
    local v=CortadoCheck.vehicle();local p=getPlayer()
    if p:getVehicle() then p:getVehicle():exit(p) end
    p:teleportTo(v:getX()+2,v:getY()+.6,0)
    closeConsole();setGameSpeed(1)
end
function CortadoCheck.pose(x,y,z)
    local v=CortadoCheck.vehicle();local p=getPlayer()
    assert(p:getVehicle()==v and v:getSeat(p)==0)
    local position=v:getPassengerPosition(0,'inside')
    position:getOffset():set(x,y,z)
    v:exit(p);v:enter(0,p,position:getOffset())
    print('CORTADO DRIVER_POSE',x,y,z)
    closeConsole();setGameSpeed(1)
end
function CortadoCheck.normalEntry()
    local v=CortadoCheck.vehicle();local p=getPlayer()
    if p:getVehicle() then p:getVehicle():exit(p) end
    local at=v:areaPositionWorld(v:getScript():getAreaById('SeatFrontLeft'))
    p:teleportTo(at:getX(),at:getY(),0)
    require 'Vehicles/ISUI/ISVehicleMenu'
    ISVehicleMenu.onEnter(p,v,0)
    closeConsole();setGameSpeed(1)
end
function CortadoCheck.enterRoom()
    local v=CortadoCheck.vehicle();local p=getPlayer()
    closeConsole();setGameSpeed(1)
    print('CORTADO INTERIOR_REQUEST')
    RVInterior.enterInterior(p)
end
function CortadoCheck.drive(seconds)
    assert(seconds>0 and seconds<=20)
    local v=CortadoCheck.vehicle();assert(getPlayer():getVehicle()==v)
    local started=getTimestampMs();local x,y=v:getX(),v:getY()
    local high,low,last=0,0,0;local check
    check=function()
        local now=getTimestampMs();local speed=v:getCurrentSpeedKmHour()
        high=math.max(high,speed);low=math.min(low,speed)
        if now-last>500 then
            last=now;print('CORTADO DRIVE_SAMPLE',speed,v:getX(),v:getY(),tostring(v:getEngineState()))
        end
        if now-started>=seconds*1000 then
            Events.OnRenderTick.Remove(check)
            print('CORTADO DRIVE_DONE',low,high,x,y,v:getX(),v:getY())
        end
    end
    Events.OnRenderTick.Add(check);closeConsole();setGameSpeed(1)
end
function CortadoCheck.exitRoom()
    closeConsole();setGameSpeed(1);RVInterior.exitInterior(getPlayer())
end
function CortadoCheck.lights()
    assert(getWorld():getWorld()==WORLD)
    local p=getPlayer();local room=assert(NomadWheelsAPI.getPlayerContext(p))
    local at=RVInterior.getInteriorCoordinates(room.vehicleName,room.interiorInstance)
    local count=0
    for x=at.x-2,at.x+2 do for y=at.y-3,at.y+3 do
        local s=getSquare(x,y,0)
        if s then for i=0,s:getObjects():size()-1 do
            local o=s:getObjects():get(i)
            if instanceof(o,'IsoLightSwitch') then
                print('CORTADO ROOM_LIGHT',x,y,o:isActivated(),s:haveElectricity())
                if not o:isActivated() then
                    ISWorldObjectContextMenu.onToggleLight({},o,p:getPlayerNum())
                end
                count=count+1
            end
        end end
    end end
    print('CORTADO ROOM_LIGHTS_FOUND',count);closeConsole();setGameSpeed(1)
end
local function start()
    if getWorld():getWorld()~=WORLD then return end
    local p=assert(getPlayer());p:setGodMod(true)
    for _,v in ipairs(RVInterior.getLoadedVehicles()) do
        if v:getModData().cortadoFixture then
            print('CORTADO RELOADED_EXISTING',v:getModData().rvInterior and 'has interior' or 'no interior')
            CortadoCheck.snapshot();setGameSpeed(0);return
        end
    end
    if p:getVehicle() then p:getVehicle():exit(p) end
    p:teleportTo(10822,9953,0);getGameTime():setTimeOfDay(12)
    started=getTimestampMs()
    tick=function()
        local elapsed=getTimestampMs()-started
        if elapsed>45000 then Events.OnTick.Remove(tick);print('CORTADO TIMEOUT');setGameSpeed(0);return end
        if elapsed<5000 or not getSquare(10820,9953,0) then return end
        Events.OnTick.Remove(tick)
        local ok,err=pcall(function()
            for _,v in ipairs(RVInterior.getLoadedVehicles()) do
                local md=v:getModData()
                if md.nwFinishedFixture or md.cortadoFixture then v:permanentlyRemove() end
            end
            local script=assert(getScriptManager():getVehicle('Base.Cortado65Nightcap'))
            assert(script:getWheelCount()==4 and script:getPassengerCount()==2)
            local v=assert(addVehicleDebug('Base.Cortado65Nightcap',IsoDirections.S,nil,getSquare(10820,9953,0)))
            CortadoCheck.cached=v
            v:getModData().cortadoFixture=true;v:repair();v:setRust(0);v:setTrunkLocked(false)
            for i=0,v:getPartCount()-1 do
                local part=v:getPartByIndex(i)
                if part:getDoor() then part:getDoor():setLocked(false) end
            end
            local fuel=assert(v:getPartById('GasTank'))
            fuel:setContainerContentAmount(fuel:getContainerCapacity()*.85)
            assert(p:getInventory():AddItem(v:createVehicleKey()))
            local cargo=assert(v:getPartById('TruckBed'):getItemContainer())
            assert(cargo:AddItem('Base.Bandage'))
            for seat=0,1 do
                v:enter(seat,p,v:getPassengerPosition(seat,'inside'):getOffset())
                assert(p:getVehicle()==v);v:exit(p);assert(not p:getVehicle())
            end
            assert(RVInterior.getVehicleName('Base.Cortado65Nightcap')=='Base.Trailercamperscamp')
            p:teleportTo(10823,9955,0)
            CortadoCheck.snapshot();closeConsole();setGameSpeed(0)
            print('CORTADO SPAWN_PARTS_DIRECT_SEATS_CARGO_PASS')
        end)
        if not ok then print('CORTADO FAILED',tostring(err));setGameSpeed(0) end
    end
    Events.OnTick.Add(tick);setGameSpeed(1)
end
Events.OnGameStart.Add(start)
