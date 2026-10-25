-- Exact Cortado-only finishing of its claimed compact furnished room.
-- Preserve the shared pool, durable room number, player edits and every item.
if isClient() then return end

local VERSION=1
require 'rvInteriorCortadoFamily'
local CORTADOS=RVInteriorCortadoFamily
local BOOKCASE='furniture_shelving_01_45'
local FRIDGE='appliances_refrigeration_01_24' -- native east-facing Mini Fridge

RVInterior.finishCortadoRoom=function(interior,data)
    if not CORTADOS[data.vehicleScript] or data.cortadoFurnitureVersion==VERSION then return true end
    if interior.vehicleName~='Base.Trailercamperscamp' then return true end
    local at=RVInterior.getInteriorCoordinates(interior.vehicleName,interior.interiorInstance)
    -- L026: x=0/y=3 is the tall bookcase; x=1 is the clear aisle.
    local square=getCell():getGridSquare(at.x-1,at.y+1,at.z)
    if not square or not square:getFloor() or not square:getRoom() then return false end
    local old
    for i=0,square:getObjects():size()-1 do
        local object=square:getObjects():get(i)
        if object:getSpriteName()==FRIDGE then
            data.cortadoFurnitureVersion=VERSION;return true
        end
        if object:getSpriteName()==BOOKCASE then old=object end
    end
    -- Never overwrite a different layout or furniture the player has moved.
    if not old then data.cortadoFurnitureVersion=VERSION;return true end
    local replacement=IsoObject.new(getCell(),square,getSprite(FRIDGE))
    replacement:createContainersFromSpriteProperties()
    local destination=replacement:getContainer()
    if not destination or destination:getType()~='fridge' then return false end
    for i=0,replacement:getContainerCount()-1 do replacement:getContainerByIndex(i):setExplored(true) end
    -- Snapshot item references before transferring; capacity must never discard
    -- an existing item. An overfull replacement can be emptied normally.
    local moved={}
    for i=0,old:getContainerCount()-1 do
        local source=old:getContainerByIndex(i)
        local items={}
        for j=0,source:getItems():size()-1 do items[#items+1]=source:getItems():get(j) end
        for _,item in ipairs(items) do
            source:Remove(item)
            local ok,added=pcall(function() return destination:AddItem(item) end)
            if not ok or not added then
                if item:getContainer()==destination then destination:Remove(item) end
                source:AddItem(item)
                for _,record in ipairs(moved) do
                    destination:Remove(record.item);record.source:AddItem(record.item)
                end
                return false
            end
            moved[#moved+1]={item=item,source=source}
        end
    end
    square:AddTileObject(replacement)
    if isServer() then
        replacement:transmitCompleteItemToClients()
        square:transmitRemoveItemFromSquare(old)
    end
    square:RemoveTileObject(old)
    square:RecalcAllWithNeighbours(true)
    data.cortadoFurnitureVersion=VERSION
    return true
end
