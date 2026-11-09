-- Exercise the native chunk loader on two detached chunks in the probe world.
local function loadRoom(slot)
    local chunk = IsoChunk.new(getCell())
    chunk:assignLoadID()
    assert(chunk:LoadChunk(slot.x / 8, slot.y / 8, nil), "chunk load failed")
    local entry = assert(chunk:getGridSquare(0, 0, -1), "missing underground entry")
    -- Native room IDs are 64-bit and may round to the same Lua number.
    local roomID = entry:getRoomIDString()
    assert(roomID ~= "-1", "entry lacks a native room ID")
    local storage = assert(chunk:getGridSquare(1, 2, -1), "missing underground cabinet square")
    assert(storage:getRoomIDString() == roomID, "cabinet is outside the room")
    local objects = storage:getObjects()
    for i = 0, objects:size() - 1 do
        local object = objects:get(i)
        local sprite = object:getSprite()
        if sprite and sprite:getName() == "furniture_storage_01_9" then
            return roomID, assert(object:getContainer(), "missing native cabinet container")
        end
    end
    error("furnished template cabinet was not stamped")
end

Events.OnServerStarted.Add(function()
    if getWorld():getWorld() ~= "RVBasementProbe" then return end
    local idA, a = loadRoom(slots[1])
    local idB, b = loadRoom(slots[2])
    assert(idA ~= idB and a ~= b, "rooms or cabinets are shared")
    local countA, countB = a:getItems():size(), b:getItems():size()
    assert(a:AddItem("Base.Hammer"), "could not insert probe item")
    assert(a:getItems():size() == countA + 1 and b:getItems():size() == countB, "cabinet contents were not independent")
    print("RV_BASEMENT_PROBE PASS two native underground chunks, room IDs " .. idA ..
        " and " .. idB .. ", with independent cabinet contents")
end)
