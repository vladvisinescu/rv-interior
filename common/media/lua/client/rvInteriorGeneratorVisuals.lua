if isServer() then return end

-- Only the reserved power tiles belong to this mod. Never hide an ordinary
-- generator elsewhere, including one placed by the player inside an RV room.
local generatorSquares = {}
local function indexGeneratorSquares()
    generatorSquares = {}
    for name, params in pairs(RVInterior.interior) do
        if params.entryPoint then
            for instance = 1, RVInterior.interiorSquare * RVInterior.interiorSquare do
                local coords = RVInterior.getGeneratorCoordinates(name, instance)
                local column = generatorSquares[coords.x] or {}
                generatorSquares[coords.x] = column
                local row = column[coords.y] or {}
                column[coords.y] = row
                row[coords.z] = true
            end
        end
    end
end

local function isGeneratorSquare(square)
    if not square then return false end
    local column = generatorSquares[square:getX()]
    local row = column and column[square:getY()]
    return row and row[square:getZ()]
end

local function hideLoadedGenerators(square)
    if not isGeneratorSquare(square) then return end
    local objects = square:getObjects()
    for i = 0, objects:size() - 1 do
        local object = objects:get(i)
        if instanceof(object, 'IsoGenerator') then
            RVInterior.hideInteriorGenerator(object)
        end
    end
end

local function hideAddedGenerator(object)
    -- B42's AddItemToMapPacket fires this on clients after the object is added.
    if object and instanceof(object, 'IsoGenerator') and isGeneratorSquare(object:getSquare()) then
        RVInterior.hideInteriorGenerator(object)
    end
end

Events.OnLoadMapZones.Add(indexGeneratorSquares)
Events.LoadGridsquare.Add(hideLoadedGenerators)
Events.OnObjectAdded.Add(hideAddedGenerator)
