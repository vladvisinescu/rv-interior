-- Approved Complete Repair home: bounded once-only native starter inventories.
-- No periodic refill, capacity overrides, or dependency on other user projects.
if isClient() then return end
require 'Items/Distributions'
local armory = require 'rvInteriorFordArmory'
local roomName = 'rvstepvanhome'
local distribution = {}
for _, group in ipairs(Distributions) do
    if group.livingroom then
        for key, value in pairs(group.livingroom) do distribution[key] = value end
        break
    end
end
for _, kind in ipairs({'crate', 'counter', 'medicine', 'wardrobe', 'militarylocker'}) do
    distribution[kind] = {rolls=0, items={}}
end
table.insert(Distributions, 1, {[roomName]=distribution})

local kits = {
    tools = {{'Crowbar',1}, {'Hammer',1}, {'Screwdriver',2}, {'Wrench',1},
        {'PipeWrench',1}, {'GardenSaw',1}, {'BlowTorch',1}, {'WeldingMask',1},
        {'HandAxe',1}, {'Shovel',1}, {'Jack',1}, {'LugWrench',1},
        {'TirePump',1}, {'DuctTape',4}, {'Rope',3}, {'Sledgehammer',1},
        {'CarBatteryCharger',1}, {'MetalworkingPliers',1}, {'File',1},
        {'MetalworkingChisel',1}, {'MetalworkingPunch',1}, {'Pliers',1},
        {'Saw',1}, {'GardenHoe',1}, {'Woodglue',2}, {'PropaneTank',2}, {'Scissors',1}},
    nails = {{'NailsBox',20}, {'Hammer',1}, {'Saw',1}, {'HacksawBlade',2},
        {'ScrewsBox',7}, {'Woodglue',2}},
    reading = {},
    pantry = {{'Pasta',2}, {'Macaroni',2}, {'DriedBlackBeans',2},
        {'DriedKidneyBeans',2}, {'DriedLentils',2}, {'CannedBolognese',4},
        {'TinnedBeans',4}, {'CannedCorn',4}, {'TunaTin',4}, {'OilOlive',1},
        {'OilVegetable',1}, {'Salt',1}, {'Pepper',1}, {'BouillonCube',4}, {'TinOpener',1},
        {'Rice',4}, {'Flour2',4}, {'Coffee2',2}, {'Sugar',2}, {'PeanutButter',4},
        {'Teabag2',8}, {'Chocolate',10}, {'Lard',2}, {'DriedChickpeas',1}},
    kitchen = {{'Bowl',20}, {'Pot',4}, {'Pan',4}, {'Saucepan',1},
        {'WaterBottle',4}, {'Matches',2}, {'Bucket',2}, {'BoxOfJars',4}, {'Kettle',1},
        {'MortarPestle',1}, {'Spatula',1}, {'BottleOpener',1}, {'KitchenKnife',1},
        {'BreadKnife',1}, {'Fork',2}, {'Spoon',2}, {'DishCloth',4}},
    cleaning = {{'CleaningLiquid2',2}, {'Bleach',2}, {'Soap2',4},
        {'BucketEmpty',2}, {'Sponge',4}, {'Mop',1}},
    medicine = {{'Bandage',12}, {'AlcoholBandage',12}, {'Disinfectant',2},
        {'AlcoholWipes',2}, {'CottonBalls',10}, {'Tweezers',1}, {'SutureNeedle',4},
        {'SutureNeedleHolder',1}, {'Scissors',1}, {'Antibiotics',2}, {'Pills',2},
        {'PillsVitamins',1}, {'Gloves_Surgical',2}},
    clothes = {{'Shoes_ArmyBoots',2}, {'Shoes_TrainerTINT',2},
        {'Tshirt_DefaultTEXTURE_TINT',5}, {'HoodieDOWN_WhiteTINT',3}, {'PonchoGreen',1}},
    repair = {{'Trousers_Denim',5}, {'Vest_BulletSWAT',1}, {'Needle',2},
        {'Thread',5}, {'Scissors',1}, {'LeatherStrips',10}, {'DenimStrips',10},
        {'RippedSheets',10}},
    emergency = {{'Bag_ALICEpack_Army',1}, {'Extinguisher',1}, {'HandTorch',2}, {'Battery',12},
        {'CampingTentKit2_Packed',1}, {'SleepingBag_Camo_Packed',1}, {'Tarp',1},
        {'Pillow',1}, {'WaterBottle',8}, {'TinnedBeans',16}, {'TinOpener',1},
        {'Bandage',10}, {'Disinfectant',2}, {'Pills',2}, {'WaterPurificationTablets',4},
        {'BathTowel',4}, {'FishingRod',1}, {'FishingLine',2}, {'Rope',4},
        {'Lighter',2}, {'Garbagebag',4}, {'HuntingKnife',1}, {'DuctTape',4}},
}
local backpackKit = {{'WaterBottle',2}, {'TinnedBeans',2}, {'TinOpener',1},
    {'Bandage',6}, {'Disinfectant',1}, {'Pills',1}, {'HandTorch',1},
    {'Battery',4}, {'Matches',1}, {'HuntingKnife',1}, {'Rope',1}}
for _, skill in ipairs({'Carpentry','Carving','Cooking','Electrician','Farming',
        'FirstAid','Fishing','FlintKnapping','Foraging','Glassmaking','Masonry',
        'Mechanic','MetalWelding','Blacksmith','Pottery','Tailoring','Trapping',
        'Aiming','Reloading','Husbandry','Butchering','Tracking','LongBlade','Maintenance'}) do
    kits.reading[#kits.reading+1] = {'Book'..skill..'1',1}
end
for _, series in ipairs({{'ElectronicsMag',5},{'MechanicMag',3},{'MetalworkMag',4},
        {'CookingMag',3},{'FarmingMag',4},{'FishingMag',2},{'TailoringMag',4},
        {'SmithingMag',6},{'ArmorMag',2},{'GlassmakingMag',1},{'PrimitiveToolMag',3},{'RadioMag',3}}) do
    for i=1,series[2] do kits.reading[#kits.reading+1] = {series[1]..i,1} end
end
kits.reading[#kits.reading+1] = {'HerbalistMag',1}
for _, skill in ipairs({'Carpentry','Cooking','Electrician','Farming','FirstAid',
        'Fishing','Foraging','Mechanic','MetalWelding','Blacksmith','Tailoring',
        'Trapping','Maintenance','Carving'}) do
    kits.reading[#kits.reading+1] = {'Book'..skill..'2',1}
end
local crateRoles = {'tools','nails','reading','pantry','kitchen','emergency'}

local function identify(container)
    local object = container:getParent()
    local square = object and object:getSquare()
    local z = RVInteriorBasementFloors and RVInteriorBasementFloors['Base.85chevyStepVanTheCompleteRepair'] or 0
    if not square or square:getZ() ~= z then return end
    local room = square:getRoom()
    if not room or room:getName() ~= roomName then return end
    local x, y = square:getX()-26372, square:getY()-13825
    if x < 0 or x > 242 or y < 0 or y > 247 then return end
    local dx, dy, kind, sprite = x%60, y%60, container:getType(), object:getSpriteName()
    if dx==0 and dy==1 and kind=='militarylocker' and sprite=='location_military_generic_01_23' then
        return 'armory', object, square
    elseif dx==2 and dy>=0 and dy<=5 and kind=='crate' and sprite=='carpentry_01_16'
            and math.abs(object:getRenderYOffset())<0.01 then
        return crateRoles[dy+1],object,square
    elseif dx==0 and dy==3 and kind=='counter' and sprite=='fixtures_counters_01_35' then
        return 'cleaning',object,square
    elseif dx==2 and dy==6 and kind=='medicine' and sprite=='fixtures_bathroom_01_38' then
        return 'medicine',object,square
    elseif dx==0 and kind=='wardrobe' then
        if dy==6 and sprite=='furniture_storage_01_37' then return 'clothes',object,square end
        if dy==7 and sprite=='furniture_storage_01_36' then return 'repair',object,square end
    end
end

local function prepare(name)
    local item = instanceItem('Base.'..name)
    if item and (name=='WaterBottle' or name=='Bucket') then
        local fluid = item:getFluidContainer()
        fluid:removeFluid()
        fluid:addFluid(FluidType.Water,fluid:getCapacity())
    end
    return item
end

local function fill(_, _, container)
    -- B42 also emits loot definitions here for newly rolled bags/boxes.
    -- Only physical ItemContainers have parents and room-owned stock.
    if isClient() or not container or not instanceof(container, "ItemContainer") then return end
    local role, object, square = identify(container)
    if not role then return end
    local ledger = ModData.getOrCreate('rvInteriorStepVanSupplies')
    local key = square:getX()..':'..square:getY()..':'..role
    if ledger[key] then return end
    ledger[key] = true
    if container:getItems():size()>0 or container:isHasBeenLooted() then return end
    local added, missing, overflow = 0, {}, {}
    -- Native hasRoomFor rounds remaining weight before returning a withdrawn
    -- item. Keep a .01 reserve on every kit, including the nested backpack.
    local limit = container:getCapacity() - 0.01
    local function addItem(item)
        if not item or container:getContentsWeight()+item:getUnequippedWeight()>limit+0.0001 then return false end
        if not container:AddItem(item) then return false end
        added=added+1
        return true
    end
    local function add(name)
        local item=prepare(name)
        if not item then missing[#missing+1]=name;return end
        if name=='Bag_ALICEpack_Army' then
            local inside=item:getInventory()
            for _,row in ipairs(backpackKit) do
                for i=1,row[2] do
                    local supply=prepare(row[1])
                    if not supply then missing[#missing+1]='backpack:'..row[1]
                    elseif inside:getContentsWeight()+supply:getUnequippedWeight()<=inside:getCapacity()-0.01+0.0001 then
                        if not inside:AddItem(supply) then overflow[#overflow+1]='backpack:'..row[1] end
                    else overflow[#overflow+1]='backpack:'..row[1] end
                end
            end
        end
        if not addItem(item) then overflow[#overflow+1]=name end
    end
    if role=='armory' then
        -- The same private optional preset data, with CAR15/M24/M1903 in one locker.
        armory.stock('armoryB',addItem)
    else
        for _,row in ipairs(kits[role]) do for i=1,row[2] do add(row[1]) end end
    end
    object:getModData().rvInteriorStepVanSupplies=role
    if isServer() then object:transmitModData() end
    print('[RVInteriorRepair] Step-Van supplies '..role..': '..added..' items, weight '
        ..container:getContentsWeight()..'/'..container:getCapacity()
        ..', missing='..table.concat(missing,',')..', overflow='..table.concat(overflow,','))
end
Events.OnFillContainer.Add(fill)
