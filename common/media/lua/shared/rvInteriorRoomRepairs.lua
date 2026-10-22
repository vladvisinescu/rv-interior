-- Private B42 repairs to the original walkable maps; retain room/vehicle ownership.
local ORIGIN_X, ORIGIN_Y, STRIDE = 23400, 13200, 60
local LENGTH, VERSION = 13, 1
local rooms = {}

-- Run before chunks load: the engine assigns its exact 64-bit room IDs itself.
-- Passing those IDs through Lua numbers would lose precision on Build 42.
local function expandSemiRooms()
    rooms = {}
    local meta = getWorld():getMetaGrid()
    for column = 0, 4 do
        for row = 0, 4 do
            local x, y = ORIGIN_X + column * STRIDE, ORIGIN_Y + row * STRIDE
            local def = meta:getRoomAt(x + 1, y, 0)
            if def and def:getRects():size() == 1 then
                local rect = def:getRects():get(0)
                if rect:getX() == x and rect:getY() == y and rect:getW() == 3
                        and (rect:getH() == 6 or rect:getH() == LENGTH) then
                    -- This footprint fits in one cell for every semi allocation.
                    local cx, cy = math.floor(x / 256), math.floor(y / 256)
                    local cell = meta:getCellData(cx, cy)
                    cell:removeRoom(def)
                    rect:set(x, y, 3, LENGTH)
                    def:CalculateBounds()
                    cell:addRoom(def, cx * 256, cy * 256)
                    local building = def:getBuilding()
                    if building then building:CalculateBounds(ArrayList.new()) end
                    rooms[column * 5 + row] = true
                end
            end
        end
    end
end

local northPanels = {
    f_rvinterior2_43 = true, f_rvinterior2_44 = true, f_rvinterior2_45 = true,
    f_rvinterior2_46 = true, f_rvinterior2_47 = true,
    f_rvinterior2_48 = true, f_rvinterior2_49 = true, f_rvinterior2_50 = true,
    f_rvinterior2_51 = true, f_rvinterior2_52 = true, f_rvinterior2_53 = true,
    f_rvinterior2_54 = true, f_rvinterior2_55 = true,
}

local function plainObject(object)
    return object:getObjectName() == 'IsoObject' and not object:getContainer()
end

local function removeMatching(square, names)
    local objects = square:getObjects()
    for i = objects:size() - 1, 0, -1 do
        local object = objects:get(i)
        if names[object:getSpriteName()] and plainObject(object) then
            -- Native helper removes locally in SP and broadcasts on the server.
            square:transmitRemoveItemFromSquare(object)
        end
    end
end

local function addMissing(square, sprite)
    local objects = square:getObjects()
    for i = 0, objects:size() - 1 do
        if objects:get(i):getSpriteName() == sprite then return end
    end
    local object = IsoObject.new(square, sprite)
    square:AddTileObject(object)
    if isServer() then object:transmitCompleteItemToClients() end
end

local oldSouth = {
    f_rvinterior1_41 = true, f_rvinterior1_43 = true,
    overlay_grime_wall_01_1 = true, overlay_grime_wall_01_3 = true,
}
local blackFloor = {f_rvinterior1_0 = true}

local function repairSquare(square)
    if isClient() or square:getZ() ~= 0 then return end
    local x, y = square:getX(), square:getY()
    -- Decorative north doors are opaque, non-interactive overlays. Limit removal
    -- to the original interior map region; actual doors and storage survive.
    if x >= 22500 and x < 25200 and y >= 12000 and y < 13500 then
        removeMatching(square, northPanels)
    end
    local rx, ry = x - ORIGIN_X, y - ORIGIN_Y
    if rx < 0 or ry < 0 or rx >= 5 * STRIDE or ry >= 5 * STRIDE then return end
    local column, row = math.floor(rx / STRIDE), math.floor(ry / STRIDE)
    local dx, dy = rx % STRIDE, ry % STRIDE
    if not rooms[column * 5 + row] or dx > 3 or dy < 6 or dy > LENGTH then return end
    local data = square:getModData()
    if data.rvInteriorSemiLayout == VERSION then return end

    if dy == 6 then removeMatching(square, oldSouth) end
    if dx < 3 and dy < LENGTH then
        removeMatching(square, blackFloor)
        local floor = square:getFloor()
        local name = floor and floor:getSpriteName()
        -- Preserve any floor the player has already laid beyond the old wall.
        if not floor or (name and string.sub(name, 1, 17) == 'blends_street_01_') then
            local object = square:addFloor('floors_interior_tilesandwood_01_42')
            if isServer() then object:transmitCompleteItemToClients() end
        end
        if dx == 0 then addMissing(square, 'f_rvinterior1_60') end
        local roof = getCell():getOrCreateGridSquare(x, y, 1)
        if not roof:getFloor() then
            local object = roof:addFloor('floors_exterior_street_01_14')
            if isServer() then object:transmitCompleteItemToClients() end
        end
    elseif dx == 3 and dy < LENGTH then
        addMissing(square, 'f_rvinterior1_40')
        addMissing(square, 'overlay_grime_wall_01_0')
    elseif dy == LENGTH then
        addMissing(square, dx == 3 and 'f_rvinterior1_43' or 'f_rvinterior1_41')
        addMissing(square, dx == 3 and 'overlay_grime_wall_01_3' or 'overlay_grime_wall_01_1')
    end
    square:RecalcAllWithNeighbours(true)
    -- Per-square marker prevents rebuilding walls/floors after player edits.
    data.rvInteriorSemiLayout = VERSION
end

Events.OnLoadMapZones.Add(expandSemiRooms)
Events.LoadGridsquare.Add(repairSquare)
