-- ItemPickerContainer is native userdata whose field indexing can throw.
function instanceof(value, name)
    assert(name == 'ItemContainer')
    return type(value) == 'table' and getmetatable(value) == nil
end
-- First-loot authority, physical stack identity, capacity and durable non-refill.
local client, server = false, false
function isClient() return client end
function isServer() return server end
package.preload['Items/Distributions'] = function() end
local armorySides={}
local roundTripStock
package.preload['rvInteriorFordArmory'] = function() return {stock=function(side,add) armorySides[side]=true;if roundTripStock then roundTripStock(add) end end} end
FluidType={Water='water'}
local inherited = {fridge = {sentinel = 'original living room'}}
Distributions = {{livingroom = inherited}}
local handler, groundHandler
Events = {OnFillContainer = {Add = function(fn) handler = fn end},
    LoadGridsquare={Add=function(fn) groundHandler=fn end}}
local durable = {}
ModData = {getOrCreate = function(name)
    assert(name == 'rvInteriorFordSupplies'); return durable
end}
local weights = {NailsBox = 2, Hammer = 1.5, Saw = 1,
    DuctTape = 0.5, Vest_BulletSWAT = 5, WaterBottle = 1,
    Bag_ALICEpack_Army = 2, Extinguisher = 2, HandTorch = 0.5, Battery = 0.1,
    Pasta=2, Macaroni=2, DriedKidneyBeans=2, DriedBlackBeans=2, DriedLentils=2,
    CannedBolognese=0.8, TinnedBeans=0.8, TunaTin=0.3, CannedCornedBeef=0.8,
    OilOlive=0.2, OilVegetable=0.2, Salt=0.2, Pepper=0.2, BouillonCube=0.1, TinOpener=0.6}
local bagCapacity = 28
function instanceItem(name)
    local fluid={removeFluid=function() end, addFluid=function(_,kind,amount) assert(kind=='water' and amount==1) end, getCapacity=function() return 1 end}
    local nested={}
    local function nestedWeight() local w=0;for _,it in ipairs(nested) do w=w+it:getUnequippedWeight() end;return w end
    local inside={getContentsWeight=nestedWeight,getCapacity=function() return bagCapacity end,
        AddItem=function(_,it) nested[#nested+1]=it;return it end}
    return {name=name,nested=nested,getUnequippedWeight=function() return (weights[name:sub(6)] or 0.1)+nestedWeight() end,
        getFluidContainer=function() return fluid end,getInventory=function() return inside end}
end
local function load()
    handler = nil
    dofile('common/media/lua/server/rvInteriorFordSupplies.lua')
    return handler
end
load()
local lootDefinition=setmetatable({}, {__index=function() error('loot definition must not be indexed') end})
handler('Container','ProduceBox_Medium',lootDefinition)
handler('Container','Bag_Schoolbag',lootDefinition)
handler('mechanic','shelves',nil)
assert(next(durable)==nil,'Nonphysical loot event wrote the durable supply ledger')
assert(Distributions[1].rvfordhome.fridge == inherited.fridge)
assert(Distributions[1].rvfordhome.crate.rolls == 0)
local function fixture(role, opts)
    opts = opts or {}
    local coords = {tools={0,8,'crate','carpentry_01_16',0},
        nails={0,8,'crate','carpentry_01_16',32},
        magazines={0,8,'crate','carpentry_01_16',64},
        books={1,8,'crate','carpentry_01_16',0},
        armoryA={0,0,'militarylocker','location_military_generic_01_22',0},
        armoryB={1,0,'militarylocker','location_military_generic_01_22',0},
        kitchen={0,4,'counter','fixtures_counters_01_31',0},
        pantry={0,4,'counter','fixtures_counters_01_35',0},
        emergency={2,3,'crate','carpentry_01_16',0},
        medicine={0,2,'medicine','fixtures_bathroom_01_29',0},
        clothes={2,11,'wardrobe','furniture_storage_02_21',0},
        protection={2,12,'wardrobe','furniture_storage_02_20',0}}
    local v = coords[role]
    local items, data = {}, {}
    local sq = {
        getX=function() return 25604 + v[1] + (opts.shiftX or 0) end,
        getY=function() return 13825 + v[2] + (opts.shiftY or 0) end,
        getZ=function() return opts.z or 0 end,
        getRoom=function() return {getName=function() return opts.room or 'rvfordhome' end} end,
    }
    local o = {getSquare=function() return sq end, getSpriteName=function() return opts.sprite or v[4] end,
        getRenderYOffset=function() return opts.offset or v[5] end, getModData=function() return data end,
        transmitModData=function() opts.sent=true end}
    local c = {getParent=function() return o end, getType=function() return v[3] end,
        getItems=function() return {size=function() return #items end} end,
        isHasBeenLooted=function() return opts.looted or false end,
        getCapacity=function() return opts.capacity or (v[3]=='crate' and 60 or v[3]=='counter' and 50 or v[3]=='medicine' and 10 or 25) end,
        getContentsWeight=function() local sum=0;for _,it in ipairs(items) do sum=sum+it:getUnequippedWeight() end;return sum end,
        AddItem=function(_,it) items[#items+1]=it;return it end}
    return c, items, data
end
local function counts(items)
    local out={};for _,it in ipairs(items) do out[it.name]=(out[it.name] or 0)+1 end;return out
end
local function fill(c) handler('rvfordhome', c:getType(), c) end
for _,role in ipairs({'tools','nails','magazines','kitchen','pantry','emergency','medicine','clothes','protection'}) do
    local c, items, data = fixture(role)
    fill(c)
    assert(#items>0 and data.rvInteriorFordSupplies==role)
    assert(c:getContentsWeight()<=c:getCapacity()+0.0001)
    local n=#items;fill(c);assert(#items==n,'duplicate event refilled '..role)
    local cs=counts(items)
    if role=='tools' then assert(cs['Base.Crowbar']==1 and cs['Base.BlowTorch']==2 and cs['Base.WeldingMask']==1);assert(c:getCapacity()-c:getContentsWeight()<0.5001) end
    if role=='nails' then assert(cs['Base.NailsBox']==25 and cs['Base.Hammer']==1 and cs['Base.Saw']==1) end
    if role=='kitchen' then assert(cs['Base.Bowl']==20 and cs['Base.WaterBottle']==6 and cs['Base.Pot']==2 and cs['Base.Pan']==2) end
    if role=='pantry' then assert(#items==44 and cs['Base.Pasta']==4 and cs['Base.Pepper']==1 and cs['Base.OilOlive']==1 and cs['Base.BouillonCube']==6);assert(math.abs(c:getContentsWeight()-46.8)<0.001) end
    if role=='emergency' then
        assert(#items==16 and cs['Base.Extinguisher']==1 and cs['Base.HandTorch']==2 and cs['Base.Battery']==12)
        local bag;for _,it in ipairs(items) do if it.name=='Base.Bag_ALICEpack_Army' then bag=it end end
        local kit=counts(assert(bag).nested);assert(#bag.nested==23 and kit['Base.WaterBottle']==2 and kit['Base.Crowbar']==1 and kit['Base.Battery']==4)
        assert(bag:getInventory():getContentsWeight()<28)
    end
    if role=='magazines' then assert(#items==65 and cs['Base.BookCarpentry1']==1 and not cs['Base.BookCarpentry2'] and cs['Base.ElectronicsMag4']==1 and cs['Base.HerbalistMag']==1) end
    if role=='clothes' then assert(cs['Base.Shoes_ArmyBoots']==2 and cs['Base.Shoes_TrainerTINT']==2 and cs['Base.Tshirt_DefaultTEXTURE_TINT']==5 and cs['Base.HoodieDOWN_WhiteTINT']==5 and cs['Base.PonchoGreen']==1) end
    if role=='protection' then assert(cs['Base.Trousers_Denim']==5 and cs['Base.Vest_BulletSWAT']==2 and cs['Base.Needle']==2 and cs['Base.Scissors']==1) end
    -- Removed stock and a replacement cabinet must stay empty even after reloading Lua.
    for i=#items,1,-1 do items[i]=nil end
    fill(c);assert(#items==0)
    load();local replacement, ri=fixture(role);fill(replacement);assert(#ri==0)
end
-- Other physical rooms receive independent once-only kits.
local c, items=fixture('magazines',{shiftX=240,shiftY=240});server=true;fill(c);assert(#items==65);server=false
for _,opts in ipairs({{room='livingroom'},{shiftX=-60},{shiftY=300},{shiftX=3},
        {z=1},{sprite='player_built_crate'},{offset=16}}) do
    local wrong, wi=fixture('tools',opts);fill(wrong);assert(#wi==0)
end
-- Existing cargo and already-looted inventories are never overwritten or topped up.
local c2, i2=fixture('magazines',{shiftY=60});i2[1]=instanceItem('Base.PlayerCargo');fill(c2);assert(#i2==1)
i2[1]=nil;fill(c2);assert(#i2==0)
local c3, i3=fixture('magazines',{shiftY=120,looted=true});fill(c3);assert(#i3==0)
-- Capacity failures remain bounded and never bypass the native limit.
local tiny, ti=fixture('medicine',{shiftY=180,capacity=0.25});fill(tiny);assert(tiny:getContentsWeight()<=0.25)
for _,side in ipairs({'armoryA','armoryB'}) do local c=fixture(side);fill(c);assert(armorySides[side]) end
-- Native rounds the weight left in a locker before adding the returned gun.
-- These two items total less than 50, but the 8.6135 gun cannot return to
-- 41.38598 rounded to 41.39. A small reserve must reject that last filler.
roundTripStock=function(add)
 local function item(w) return {getUnequippedWeight=function() return w end} end
 assert(add(item(41.38598)))
 assert(not add(item(8.6135)),'native rounding leaves rifle unable to return')
 assert(add(item(8.60)))
end
local precise, pi=fixture('armoryA',{shiftY=60,capacity=50});fill(precise)
for _,it in ipairs(pi) do
 local remaining=precise:getContentsWeight()-it:getUnequippedWeight()
 assert(math.floor(remaining*100+0.5)/100+it:getUnequippedWeight()<=50,'return blocked by native rounding')
end
roundTripStock=nil
bagCapacity=0.25
local smallBag, smallBagItems=fixture('emergency',{shiftY=120});fill(smallBag)
for _,it in ipairs(smallBagItems) do if it.name=='Base.Bag_ALICEpack_Army' then assert(it:getInventory():getContentsWeight()<=bagCapacity) end end
bagCapacity=28
-- Freed B9 bottom is empty; ground supplies are limited to B4, clear of the moved freezer.
local freed, fi=fixture('books');fill(freed);assert(#fi==0)
local oldKitchen, oldKitchenItems=fixture('kitchen',{sprite='fixtures_counters_01_35',shiftY=3})
fill(oldKitchen);assert(#oldKitchenItems==0,'removed counter received cookware')
local fridgeCupboard, fridgeCupboardItems=fixture('kitchen',{shiftY=3})
fill(fridgeCupboard);assert(#fridgeCupboardItems==0,'fridge position received a duplicate kit')
local oldMedicine, oldMedicineItems=fixture('medicine',{shiftY=7})
fill(oldMedicine);assert(#oldMedicineItems==0,'old dispenser position received medicine')
local placed=0
local function ground(x,y,z)
    return {getX=function() return x end,getY=function() return y end,getZ=function() return z or 0 end,
        getRoom=function() return {getName=function() return 'rvfordhome' end} end,
        AddWorldInventoryItem=function(_,name,dx,dy,dz)
            assert(name=='Base.PropaneTank' and dx>0 and dx<1 and dy>0 and dy<1 and dz==0);placed=placed+1
        end}
end
local a,b=ground(25604,13828),ground(25605,13828)
groundHandler(a);assert(placed==0,'tanks intersect moved freezer');groundHandler(b);assert(placed==5)
groundHandler(a);load();groundHandler(b);assert(placed==5,'ground supplies duplicated')
groundHandler(ground(25606,13828));groundHandler(ground(25604,13828,1));assert(placed==5)

dofile('common/media/lua/shared/rvInteriorBasementLocations.lua')
local fordZ=assert(RVInteriorBasementFloors['Base.FordTranscontinentalTrailer'])
local basement, basementItems=fixture('magazines',{shiftX=60,z=fordZ})
fill(basement)
assert(#basementItems==65,'The Ford basement crate did not receive its starter kit')
for i=#basementItems,1,-1 do basementItems[i]=nil end
load();local reopened, reopenedItems=fixture('magazines',{shiftX=60,z=fordZ})
fill(reopened);assert(#reopenedItems==0,'The basement kit repeated after reload')
local roof, roofItems=fixture('magazines',{shiftX=120})
fill(roof);assert(#roofItems==0,'A surface square received the basement kit')
groundHandler(ground(25665,13828,fordZ))
groundHandler(ground(25665,13828,fordZ))
assert(placed==10,'Basement propane did not spawn exactly once')

client=true;load();assert(handler==nil,'client registered a stock mutation');client=false
print('Ford supplies: exact physical targets, independent durable claims, capacity bounds and server-only mutation pass')
