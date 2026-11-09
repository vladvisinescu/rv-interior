-- Private Ford prototype supplies. Native first-loot callback, server/SP only.
-- No periodic restocking, capacity changes, or changes to other vehicle rooms.
if isClient() then return end
require 'Items/Distributions'
local armory = require 'rvInteriorFordArmory'

local roomName = 'rvfordhome'
local roomDistribution = {}
for _, group in ipairs(Distributions) do
    if group.livingroom then
        for key, value in pairs(group.livingroom) do roomDistribution[key] = value end
        break
    end
end
-- Keep the original living-room loot elsewhere; these container types have exact
-- starter inventories below. Explicit types preserve roomName in OnFillContainer.
for _, kind in ipairs({'crate', 'medicine', 'wardrobe', 'militarylocker', 'counter'}) do
    roomDistribution[kind] = {rolls = 0, items = {}}
end
table.insert(Distributions, 1, {[roomName] = roomDistribution})

local lists = {
    tools = {
        {'Crowbar', 1}, {'Hammer', 1}, {'BallPeenHammer', 1}, {'ClubHammer', 1},
        {'Screwdriver', 2}, {'BlowTorch', 2}, {'WeldingMask', 1},
        {'Sledgehammer', 1}, {'Wrench', 1}, {'PipeWrench', 1},
        {'GardenSaw', 1}, {'Saw', 1}, {'Pliers', 1}, {'MetalworkingPliers', 1},
        {'File', 1}, {'MetalworkingChisel', 1}, {'MetalworkingPunch', 1},
        {'Jack', 1}, {'LugWrench', 1}, {'TirePump', 1}, {'CarBatteryCharger', 1},
        {'HandAxe', 1}, {'Shovel', 1}, {'PropaneTank', 1},
        {'DuctTape', 4}, {'Woodglue', 2}, {'Rope', 2}, {'HacksawBlade', 2},
    },
    nails = {{'Hammer', 1}, {'Saw', 1}, {'NailsBox', 25}},
    magazines = {},
    books = {},
    kitchen = {{'Bowl', 20}, {'Pot', 2}, {'Pan', 2}, {'Saucepan', 2}, {'WaterBottle', 6}},
    pantry = {
        {'Pasta', 4}, {'Macaroni', 4}, {'DriedKidneyBeans', 3},
        {'DriedBlackBeans', 3}, {'DriedLentils', 3}, {'CannedBolognese', 4},
        {'TinnedBeans', 4}, {'TunaTin', 4}, {'CannedCornedBeef', 4},
        {'OilOlive', 1}, {'OilVegetable', 1}, {'Salt', 1}, {'Pepper', 1},
        {'BouillonCube', 6}, {'TinOpener', 1},
    },
    emergency = {{'Bag_ALICEpack_Army', 1}, {'Extinguisher', 1},
        {'HandTorch', 2}, {'Battery', 12}},
    medicine = {
        {'Bandage', 12}, {'AlcoholBandage', 12}, {'Disinfectant', 2},
        {'AlcoholWipes', 2}, {'CottonBalls', 10}, {'Tweezers', 1},
        {'SutureNeedle', 4}, {'SutureNeedleHolder', 1}, {'Scissors', 1},
        {'Antibiotics', 2}, {'Pills', 2}, {'PillsVitamins', 1},
        {'Gloves_Surgical', 2},
    },
    clothes = {
        {'Shoes_ArmyBoots', 2}, {'Shoes_TrainerTINT', 2},
        {'Tshirt_DefaultTEXTURE_TINT', 5}, {'HoodieDOWN_WhiteTINT', 5},
        {'PonchoGreen', 1},
    },
    protection = {
        {'Trousers_Denim', 5}, {'Vest_BulletSWAT', 2},
        -- Clothing repair kit: loose native supplies, immediately usable.
        {'Needle', 2}, {'Thread', 5}, {'Scissors', 1},
        {'LeatherStrips', 10}, {'DenimStrips', 10}, {'RippedSheets', 10},
    },
}
local escapeKit = {
    {'WaterBottle', 2}, {'CannedCornedBeef', 2}, {'TunaTin', 2}, {'TinOpener', 1},
    {'Bandage', 6}, {'Disinfectant', 1}, {'Pills', 1}, {'HandTorch', 1},
    {'Battery', 4}, {'Lighter', 1}, {'Matches', 1}, {'Crowbar', 1},
}

for _, skill in ipairs({'Carpentry', 'Carving', 'Cooking', 'Electrician',
        'Farming', 'FirstAid', 'Fishing', 'FlintKnapping', 'Foraging',
        'Glassmaking', 'Masonry', 'Mechanic', 'MetalWelding', 'Blacksmith',
        'Pottery', 'Tailoring', 'Trapping', 'Aiming', 'Reloading', 'Husbandry',
        'Butchering', 'Tracking', 'LongBlade', 'Maintenance'}) do
    -- Volume 1 teaches levels 1-2; volume 2 teaches levels 3-4.
    lists.books[#lists.books + 1] = {'Book' .. skill .. '1', 1}
end
for _, series in ipairs({{'ElectronicsMag', 5}, {'MechanicMag', 3},
        {'MetalworkMag', 4}, {'CookingMag', 3}, {'FarmingMag', 4},
        {'FishingMag', 2}, {'TailoringMag', 4}, {'SmithingMag', 6},
        {'ArmorMag', 2}, {'GlassmakingMag', 1}, {'PrimitiveToolMag', 3},
        {'RadioMag', 3}}) do
    for i = 1, series[2] do lists.magazines[#lists.magazines + 1] = {series[1] .. i, 1} end
end
lists.magazines[#lists.magazines + 1] = {'HerbalistMag', 1}
-- All reading material fits in one native 60-capacity crate (44.5 weight).
for _, row in ipairs(lists.books) do lists.magazines[#lists.magazines + 1] = row end
lists.books = nil

local function coordinates(square)
    local z = RVInteriorBasementFloors and RVInteriorBasementFloors['Base.FordTranscontinentalTrailer'] or 0
    if not square or square:getZ() ~= z then return end
    local x, y = square:getX() - 25604, square:getY() - 13825
    if x < 0 or x > 242 or y < 0 or y > 252 then return end
    local room = square:getRoom()
    if not room or room:getName() ~= roomName then return end
    return x % 60, y % 60
end

local function target(container)
    local object = container:getParent()
    local square = object and object:getSquare()
    local dx, dy = coordinates(square)
    if dx == nil then return end
    local sprite, kind = object:getSpriteName(), container:getType()
    if (dx == 0 or dx == 1) and dy == 0 and kind == 'militarylocker' and sprite == 'location_military_generic_01_22' then
        return dx == 0 and 'armoryA' or 'armoryB', object, square
    elseif dx == 0 and dy == 4 and kind == 'counter' and sprite == 'fixtures_counters_01_31' then
        return 'kitchen', object, square
    elseif dx == 0 and dy == 4 and kind == 'counter' and sprite == 'fixtures_counters_01_35' then
        return 'pantry', object, square
    elseif dx == 2 and dy == 3 and kind == 'crate' and sprite == 'carpentry_01_16' then
        return 'emergency', object, square
    elseif dx == 0 and dy == 2 and kind == 'medicine' and sprite == 'fixtures_bathroom_01_29' then
        return 'medicine', object, square
    elseif dx == 2 and kind == 'wardrobe' then
        if dy == 11 and sprite == 'furniture_storage_02_21' then return 'clothes', object, square end
        if dy == 12 and sprite == 'furniture_storage_02_20' then return 'protection', object, square end
    elseif dy == 8 and (dx == 0 or dx == 1) and kind == 'crate' and sprite == 'carpentry_01_16' then
        -- B42 normalizes stacked crate sprites to _16. Physical render offsets
        -- remain 0/32/64, independently of unrelated objects or list ordering.
        local offset = object:getRenderYOffset()
        if dx == 0 then
            if math.abs(offset) < 0.01 then return 'tools', object, square end
            if math.abs(offset - 32) < 0.01 then return 'nails', object, square end
            if math.abs(offset - 64) < 0.01 then return 'magazines', object, square end
        end
    end
end

local function fill(_, _, container)
    -- B42 also emits loot definitions here for newly rolled bags/boxes.
    -- Only physical ItemContainers have parents and room-owned stock.
    if isClient() or not container or not instanceof(container, "ItemContainer") then return end
    local role, object, square = target(container)
    if not role then return end
    local ledger = ModData.getOrCreate('rvInteriorFordSupplies')
    local key = square:getX() .. ':' .. square:getY() .. ':' .. role
    -- The ledger outlives object pickup/replacement; removed supplies stay removed.
    if ledger[key] then return end
    ledger[key] = true
    -- Never clear or overwrite player cargo, including an already-looted save.
    if container:getItems():size() > 0 or container:isHasBeenLooted() then return end
    local added, missing, overflow = 0, {}, {}
    local stockLimit = container:getCapacity()
    if role == 'armoryA' or role == 'armoryB' then
        -- Native hasRoomFor rounds the remaining contents to two decimals
        -- before adding a returned item's weight. A .01 reserve prevents a
        -- nominally sub-50 load from rejecting a withdrawn rifle on return.
        stockLimit = stockLimit - 0.01
    end
    local function addItem(item)
        if not item then return false end
        if container:getContentsWeight() + item:getUnequippedWeight() > stockLimit + 0.0001 then return false end
        if not container:AddItem(item) then return false end
        added = added + 1
        return true
    end
    local function make(name)
        local item = instanceItem('Base.' .. name)
        if not item then missing[#missing + 1] = name; return end
        if name == 'WaterBottle' then
            local fluid = item:getFluidContainer()
            fluid:removeFluid()
            fluid:addFluid(FluidType.Water, fluid:getCapacity())
        end
        return item
    end
    local function add(name)
        local item = make(name)
        if not item then return false end
        if name == 'Bag_ALICEpack_Army' then
            local inside = item:getInventory()
            for _, row in ipairs(escapeKit) do
                for i = 1, row[2] do
                    local supply = make(row[1])
                    if supply then
                        if inside:getContentsWeight() + supply:getUnequippedWeight() <= inside:getCapacity() - 0.01 then
                            if not inside:AddItem(supply) then overflow[#overflow + 1] = 'backpack:' .. row[1] end
                        else overflow[#overflow + 1] = 'backpack:' .. row[1] end
                    end
                end
            end
        end
        if not addItem(item) then
            overflow[#overflow + 1] = name
            return false
        end
        return true
    end
    if role == 'armoryA' or role == 'armoryB' then
        armory.stock(role, addItem)
    else
        for _, row in ipairs(lists[role]) do
            for i = 1, row[2] do add(row[1]) end
        end
    end
    -- Useful consumable spares fill the tool crate without exceeding its native
    -- 60 capacity. The bound prevents a zero-weight/missing-item loop.
    if role == 'tools' then
        for i = 1, 120 do
            if container:getCapacity() - container:getContentsWeight() < 0.5 - 0.0001 then break end
            if not add('DuctTape') then break end
        end
    end
    object:getModData().rvInteriorFordSupplies = role
    if isServer() then object:transmitModData() end
    print('[RVInteriorRepair] Ford supplies ' .. role .. ': ' .. added
        .. ' items, weight ' .. container:getContentsWeight() .. '/' .. container:getCapacity()
        .. ', missing=' .. table.concat(missing, ',') .. ', overflow=' .. table.concat(overflow, ','))
end
Events.OnFillContainer.Add(fill)

local function groundSupplies(square)
    if isClient() then return end
    local dx, dy = coordinates(square)
    if dx ~= 1 or dy ~= 3 then return end
    local ledger = ModData.getOrCreate('rvInteriorFordSupplies')
    local key = square:getX() .. ':' .. square:getY() .. ':propane'
    if ledger[key] then return end
    ledger[key] = true
    -- Keep all five on B4: the moved freezer now occupies A4. Loose native
    -- inventory objects remain reachable and do not obstruct the B passage.
    local offsets = {{0.2,0.2},{0.7,0.2},{0.45,0.5},{0.2,0.8},{0.75,0.8}}
    for _, offset in ipairs(offsets) do square:AddWorldInventoryItem('Base.PropaneTank', offset[1], offset[2], 0) end
end
Events.LoadGridsquare.Add(groundSupplies)
