-- Development-only visual preview in one disposable Mac world. Never ship.
if isClient() or isServer() then return end
local WORLD = 'RVInteriorRepair_FinishedMotorhomes_20261025_Run29'
local names = {'NWNomadMotorhomeIvoryArmored','NWNomadMotorhomeForestArmored',
    'NWNomadMotorhomeIvory','NWNomadMotorhomeForest',
    'NWNomadCompactIvoryArmored','NWNomadCompactForestArmored',
    'NWNomadCompactIvory','NWNomadCompactForest'}
local positions={{10818,9953},{10822,9953},{10815,9943},{10819,9943},
    {10812,9933},{10816,9933},{10809,9923},{10813,9923}}
local tick,started,phase
local function closeTestConsole()
    local console = UIManager.getDebugConsole()
    if not console then return end
    local entry
    for index = 0, getNumClassFields(console)-1 do
        local member = getClassField(console, index)
        if member:getName() == 'commandLine' then
            entry = getClassFieldVal(console, member)
            break
        end
    end
    assert(entry, 'Could not release the test console command entry')
    -- Native setVisible(false) does not release keyboard focus. UITextBox2
    -- unfocus clears Core.currentTextEntryBox only when it owns that focus,
    -- preserving a different active UI entry instead of globally unfocusing.
    entry:unfocus()
    console:setVisible(false)
end

local function found()
    local result={}
    for _,v in ipairs(RVInterior.getLoadedVehicles()) do
        local index=v:getModData().nwFinishedFixture
        if index then result[index]=v end
    end
    return result
end
local function stop(message)
    Events.OnTick.Remove(tick)
    print('NWFINISHED',message)
    closeTestConsole()
    setGameSpeed(0)
end
function NWFinishedView(index)
    assert(getWorld():getWorld()==WORLD)
    local v=assert(found()[index])
    local p=assert(getPlayer())
    if p:getVehicle() then p:getVehicle():exit(p) end
    p:teleportTo(v:getX()+2.8,v:getY()+4.5,0)
    closeTestConsole()
    setGameSpeed(0)
    print('NWFINISHED VIEW',index,v:getScriptName())
end
function NWFinishedStart()
    if getWorld():getWorld()~=WORLD then return end
    if tick then Events.OnTick.Remove(tick) end
    local p=assert(getPlayer())
    if p:getVehicle() then p:getVehicle():exit(p) end
    p:setGodMod(true)
    p:teleportTo(10820.5,9947.5,0)
    getGameTime():setTimeOfDay(12)
    started,phase=nil,'loading'
    tick=function()
        if not started then started=getTimestampMs() end
        local ok,err=pcall(function()
            if getTimestampMs()-started>45000 then stop('TIMEOUT');return end
            if getTimestampMs()-started<5000 then return end
            if phase=='loading' then
                for i=1,8 do
                    local x,y=positions[i][1],positions[i][2]
                    if not getSquare(x,y,0) then return end
                end
                for _,v in ipairs(RVInterior.getLoadedVehicles()) do
                    local md=v:getModData()
                    if md.nwCompactFixture or md.rvNomadExteriorFixture or md.nwFinishedFixture then v:permanentlyRemove() end
                end
                for i,name in ipairs(names) do
                    local script=assert(getScriptManager():getVehicle('Base.'..name))
                    assert(script:getWheelCount()==4 and script:getPassengerCount()==2)
                    local x,y=positions[i][1],positions[i][2]
                    local v=assert(addVehicleDebug('Base.'..name,(i<=2 or i%2==0) and IsoDirections.S or IsoDirections.N,nil,getSquare(x,y,0)))
                    v:getModData().nwFinishedFixture=i
                    v:repair();v:setRust(0);v:setTrunkLocked(false)
                    for j=0,v:getPartCount()-1 do
                        local door=v:getPartByIndex(j):getDoor()
                        if door then door:setLocked(false) end
                    end
                    assert(v:getPartById('TruckBed'):getItemContainer():AddItem('Base.Bandage'))
                end
                print('NWFINISHED EIGHT_SPAWNED')
                phase,started='settling',getTimestampMs()
            else
                local vehicles=found()
                for i,name in ipairs(names) do
                    local v=assert(vehicles[i], 'missing fixture '..i)
                    assert(v:getScriptName()=='Base.'..names[i])
                    assert(v:getPartById('Battery'):getInventoryItem())
                    v:enter(0,p,v:getPassengerPosition(0,'inside'):getOffset())
                    assert(p:getVehicle()==v)
                    v:exit(p)
                    assert(not p:getVehicle())
                    print('NWFINISHED VEHICLE_AND_DIRECT_SEAT_PASS',i,v:getScriptName(),v:getPartCount(),v:getX(),v:getY())
                end
                p:teleportTo(10820.5,9958.5,0)
                stop('READY_EIGHT_FINISHED_VARIANTS')
            end
        end)
        if not ok then stop('FAILED '..tostring(err)) end
    end
    Events.OnTick.Add(tick)
    setGameSpeed(1)
end
Events.OnGameStart.Add(NWFinishedStart)
