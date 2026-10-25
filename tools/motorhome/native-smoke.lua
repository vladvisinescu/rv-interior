-- Development-only disposable-world driver. Never copy into the source payload.
if isClient() or isServer() then return end
local WORLD = 'RVInteriorRepair_CompactCamper_20261025_Run26'
local names = {'NWBlockCamperIvory', 'NWBlockCamperForest',
    'NWBlockCamperIvoryArmored', 'NWBlockCamperForestArmored'}
local started, tick, phase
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
local function stop(message)
    if tick then Events.OnTick.Remove(tick) end
    print('NWCOMPACT', message)
    setGameSpeed(0)
end
local function fixtures()
    local found = {}
    for _, vehicle in ipairs(RVInterior.getLoadedVehicles()) do
        local tag = vehicle:getModData().nwCompactFixture
        if tag then found[tag] = vehicle end
    end
    return found
end
local function verify(found)
    for i, name in ipairs(names) do
        local vehicle = assert(found[i], 'missing fixture '..i)
        assert(vehicle:getScriptName() == 'Base.'..name)
        assert(vehicle:getScript():getWheelCount() == 4)
        assert(vehicle:getScript():getPassengerCount() == 2)
        assert(vehicle:getScript():getSkinCount() == 1)
        assert(vehicle:getPartById('Battery'):getInventoryItem())
        assert(vehicle:getPartById('DoorRear'):getDoor())
        local cargo = assert(vehicle:getPartById('TruckBed'):getItemContainer())
        assert(cargo:getItems():size() >= 1)
        print('NWCOMPACT VEHICLE_PASS', name, vehicle:getId(), vehicle:getX(),
            vehicle:getY(), vehicle:getZ(), vehicle:getPartCount())
    end
end
function NWCompactEnter(index)
    assert(getWorld():getWorld() == WORLD)
    local player = getPlayer()
    local vehicle = assert(fixtures()[index])
    if player:getVehicle() then player:getVehicle():exit(player) end
    vehicle:enter(0, player, vehicle:getPassengerPosition(0,'inside'):getOffset())
    triggerEvent('OnEnterVehicle', player)
    assert(player:getVehicle() == vehicle)
    print('NWCOMPACT SEAT_ENTER_PASS', index)
    closeTestConsole()
    setGameSpeed(1)
end
function NWCompactExit()
    assert(getWorld():getWorld() == WORLD)
    local player = getPlayer()
    local vehicle = assert(player:getVehicle())
    local pos = vehicle:areaPositionWorld(vehicle:getScript():getAreaById('SeatFrontLeft'))
    vehicle:exit(player)
    player:teleportTo(pos:getX(),pos:getY(),0)
    assert(not player:getVehicle())
    print('NWCOMPACT SEAT_EXIT_PASS')
    closeTestConsole()
    setGameSpeed(0)
end
-- Explicit preparation for an ordinary input/drive check after visual review.
-- The automatic smoke run intentionally pauses; its direct seat calls above do
-- not establish that the walking/door animation/input path works.
function NWCompactReadyToDrive(index)
    assert(getWorld():getWorld() == WORLD)
    local player = assert(getPlayer())
    local vehicle = assert(fixtures()[index], 'missing compact fixture')
    assert(not player:getVehicle() or player:getVehicle()==vehicle,
        'Exit the current vehicle before selecting another fixture')
    vehicle:repair()
    local key = assert(vehicle:createVehicleKey(), 'could not create matching test key')
    assert(player:getInventory():AddItem(key), 'could not give test key')
    for j=0,vehicle:getPartCount()-1 do
        local door=vehicle:getPartByIndex(j):getDoor()
        if door then door:setLocked(false) end
    end
    closeTestConsole()
    setGameSpeed(1)
    if not player:getVehicle() then
        require 'Vehicles/ISUI/ISVehicleMenu'
        ISVehicleMenu.onEnter(player,vehicle,0)
    end
    print('NWCOMPACT ORDINARY_DRIVE_CHECK_PREPARED',index)
end
Events.OnGameStart.Add(function()
    if getWorld():getWorld() ~= WORLD then return end
    local player = getPlayer()
    if player:getVehicle() then player:getVehicle():exit(player) end
    player:setGodMod(true)
    player:teleportTo(10832.5,9961.5,0)
    getGameTime():setTimeOfDay(12)
    started, phase = getTimestampMs(), 'loading'
    tick = function()
        local ok, err = pcall(function()
            if getTimestampMs()-started > 45000 then stop('TIMEOUT'); return end
            if getTimestampMs()-started < 5000 then return end
            if phase == 'loading' then
                local found = fixtures()
                if player:getModData().nwCompactStageVersion ~= 2 then
                    -- Only our tagged fixtures in this disposable clone are replaced.
                    for _,old in ipairs(RVInterior.getLoadedVehicles()) do
                        local md=old:getModData()
                        if md.nwCompactFixture or md.rvNomadExteriorFixture then old:permanentlyRemove() end
                    end
                    for i,name in ipairs(names) do
                        local square = getSquare(10820+i*6,9954,0)
                        if not square then return end
                    end
                    for i,name in ipairs(names) do
                        local script = assert(getScriptManager():getVehicle('Base.'..name))
                        assert(script:getWheelCount() == 4)
                        local vehicle = assert(addVehicleDebug('Base.'..name,
                            i%2==0 and IsoDirections.S or IsoDirections.N,nil,
                            getSquare(10820+i*6,9954,0)), 'spawn failed '..name)
                        vehicle:getModData().nwCompactFixture = i
                        vehicle:repair()
                        vehicle:setRust(0)
                        vehicle:setTrunkLocked(false)
                        for j=0,vehicle:getPartCount()-1 do
                            local part=vehicle:getPartByIndex(j)
                            if part:getDoor() then part:getDoor():setLocked(false) end
                        end
                        assert(vehicle:getPartById('TruckBed'):getItemContainer():AddItem('Base.Bandage'))
                        found[i] = vehicle
                    end
                    player:getModData().nwCompactStaged = true
                    player:getModData().nwCompactStageVersion = 2
                    print('NWCOMPACT FOUR_SPAWNED')
                else print('NWCOMPACT RELOAD_FOUND') end
                verify(found)
                phase, started = 'settling', getTimestampMs()
            elseif phase == 'settling' then
                local found=fixtures()
                verify(found)
                for i=1,4 do
                    local vehicle=found[i]
                    vehicle:enter(0,player,vehicle:getPassengerPosition(0,'inside'):getOffset())
                    assert(player:getVehicle()==vehicle,'driver seat failed '..i)
                    vehicle:exit(player)
                    assert(not player:getVehicle(),'driver exit failed '..i)
                    print('NWCOMPACT DRIVER_ENTER_EXIT_PASS',i)
                end
                player:teleportTo(10832.5,9961.5,0)
                closeTestConsole()
                stop('READY_FOUR_VARIANTS')
            end
        end)
        if not ok then stop('FAILED '..tostring(err)) end
    end
    Events.OnTick.Add(tick)
    setGameSpeed(1)
end)
