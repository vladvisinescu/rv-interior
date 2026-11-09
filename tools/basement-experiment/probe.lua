-- The builder prepends the two immutable fixture coordinates.
local markerName = "RV basement slot A probe"
local target, deadline, nextCheck, stage, firstRoomID, update

local function move(player, slot, nextStage)
    target = slots[slot]
    stage = nextStage
    deadline = getTimestampMs() + 20000
    nextCheck = getTimestampMs() + 500
    player:teleportTo(target.x, target.y, -1)
end

local function cabinet()
    local square = getCell():getGridSquare(target.x + 1, target.y + 2, -1)
    if not square then return nil end
    local objects = square:getObjects()
    for i = 0, objects:size() - 1 do
        local object = objects:get(i)
        local sprite = object:getSprite()
        if sprite and sprite:getName() == "furniture_storage_01_9" then
            return object:getContainer()
        end
    end
    return nil
end

local function hasMarker(container)
    local items = container:getItems()
    for i = 0, items:size() - 1 do
        if items:get(i):getName() == markerName then return true end
    end
    return false
end

local function stop(message)
    print("RV_BASEMENT_PROBE " .. message)
    stage = nil
    Events.OnPlayerUpdate.Remove(update)
end

update = function(player)
    if not stage or player ~= getPlayer() then return end
    local now = getTimestampMs()
    if now > deadline then
        stop("FAIL " .. stage .. " room or cabinet did not load")
        return
    end
    if now < nextCheck then return end
    nextCheck = now + 250
    local square = player:getCurrentSquare()
    if not square or square:getX() ~= target.x or square:getY() ~= target.y or square:getZ() ~= -1 then return end
    local room = square:getRoom()
    if not room or room:getName() ~= "rvi_probe_stepvan" then return end
    local container = cabinet()
    if not container then return end
    local roomID = square:getRoomIDString()
    if stage == "first" then
        firstRoomID = roomID
        if hasMarker(container) then
            stop("FAIL slot A already has a marker")
            return
        end
        container:AddItem("Base.Hammer"):setName(markerName)
        print("RV_BASEMENT_PROBE slot A z=-1 room=" .. roomID .. " marker=true")
        move(player, 2, "second")
    elseif stage == "second" then
        if roomID == firstRoomID or hasMarker(container) then
            stop("FAIL slot B shares slot A identity or cargo")
            return
        end
        print("RV_BASEMENT_PROBE slot B z=-1 room=" .. roomID .. " marker=false")
        move(player, 1, "return")
    elseif roomID ~= firstRoomID or not hasMarker(container) then
        stop("FAIL slot A room ID or cargo changed")
    elseif stage == "return" then
        player:getModData().rvBasementProbeRoomID = roomID
        save(true)
        stop("PASS two unique native rooms and independent cargo after round trip")
    else
        stop("PASS saved basement room ID and cargo survived reload")
    end
end

Events.OnPlayerUpdate.Add(update)
Events.OnGameStart.Add(function()
    local maps = getWorld():getMap()
    if type(maps) ~= "string" or not (";" .. maps .. ";"):find(";rv_basement_probe;", 1, true) then return end
    local player = getPlayer()
    if not player then return end
    firstRoomID = player:getModData().rvBasementProbeRoomID
    move(player, 1, firstRoomID and "reload" or "first")
end)
