-- Independent durable grants, native limits, nested emergency kit and SP authority.
local client,server=false,false
function isClient() return client end
function isServer() return server end
package.preload['Items/Distributions']=function() end
local armoryCalls=0
package.preload['rvInteriorFordArmory']=function() return {stock=function(side,add)
    assert(side=='armoryB');armoryCalls=armoryCalls+1
end} end
local hook
Events={OnFillContainer={Add=function(fn)hook=fn end}}
Distributions={{livingroom={fridge={native=true}}}}
local durable={}
ModData={getOrCreate=function(name)assert(name=='rvInteriorStepVanSupplies');return durable end}
FluidType={Water='water'}
local function inventory(capacity)
    local items={}
    return {getItems=function()return{size=function()return #items end}end,
        getCapacity=function()return capacity end,
        getContentsWeight=function()local sum=0;for _,v in ipairs(items)do sum=sum+v:getUnequippedWeight()end;return sum end,
        AddItem=function(_,item)items[#items+1]=item;return item end},items
end
-- Installed B42.21 weights. Inherited clothing defaults conservatively use 1;
-- full water bottles include their native one-litre contents. Books and recipe
-- magazines are 1/.5, so the complete reading kit must fit at its real 44.5.
local weights={CleaningLiquid2=.8,Bleach=1.2,Soap2=.2,BucketEmpty=1,Sponge=.1,Mop=2,NailsBox=2,AlcoholBandage=.1,AlcoholWipes=.3,Antibiotics=.1,
    Bag_ALICEpack_Army=2,Bandage=.1,Battery=.1,BlowTorch=1,BouillonCube=.1,
    Bowl=.5,CannedBolognese=.8,CannedCorn=.8,CottonBalls=.1,Crowbar=2,
    DenimStrips=.2,Disinfectant=.2,DriedBlackBeans=2,DriedKidneyBeans=2,
    DriedLentils=2,DuctTape=.5,Extinguisher=2,GardenSaw=1,Gloves_Surgical=.1,
    HacksawBlade=.5,Hammer=1.5,HandAxe=1.5,HandTorch=.5,HuntingKnife=1,
    Jack=1.5,LeatherStrips=.2,LugWrench=1,Macaroni=2,Matches=.1,Needle=.01,
    OilOlive=.2,OilVegetable=.2,Pan=1.5,Pasta=2,Pepper=.2,Pills=.2,
    PillsVitamins=.2,PipeWrench=1.5,Pot=1,RadioMag1=.5,RippedSheets=.1,
    Rope=.8,Salt=.2,Saucepan=.7,Saw=1,Scissors=.5,Screwdriver=.5,Shovel=2,
    SutureNeedle=.1,SutureNeedleHolder=.3,Thread=.1,TinOpener=.6,TinnedBeans=.8,
    TirePump=2,TunaTin=.3,Tweezers=.1,Vest_BulletSWAT=5,WaterBottle=.1,Wrench=1}
function instanceItem(name)
    if name=='Base.Missing' then return end
    local nested=inventory(28)
    local short=name:sub(6)
    local weight=weights[short] or (string.find(short,'Mag') and .5 or 1)
    local water=0
    local fluid={removeFluid=function()water=0 end,getCapacity=function()return 1 end,
        addFluid=function(_,kind,n)assert(kind=='water' and n==1);water=n end}
    return {name=name,getUnequippedWeight=function()return weight+water+(short=='Bag_ALICEpack_Army' and nested:getContentsWeight() or 0) end,
        getInventory=function()return nested end,getFluidContainer=function()return fluid end,
        water=function()return water end}
end
local targets={
    tools={2,2,'crate','carpentry_01_16',0,60},
    nails={2,2,'crate','carpentry_01_16',32,60},
    reading={2,2,'crate','carpentry_01_16',64,60},
    armory={0,1,'militarylocker','location_military_generic_01_23',0,50},
    pantry={2,3,'counter','fixtures_counters_01_39',0,50},
    kitchen={2,3,'counter','fixtures_counters_01_28',0,50},
    cleaning={0,3,'counter','fixtures_counters_01_35',0,50},
    medicine={2,6,'medicine','fixtures_bathroom_01_38',0,10},
    emergency={2,5,'crate','carpentry_01_16',0,60},
    clothes={0,6,'wardrobe','furniture_storage_01_37',0,25},
    repair={0,7,'wardrobe','furniture_storage_01_36',0,25}}
local function fixture(role,opts)
    opts=opts or {};local v=targets[role]
    local data={}
    local square={getX=function()return 26372+v[1]+(opts.shiftX or 0)end,
        getY=function()return 13825+v[2]+(opts.shiftY or 0)end,
        getZ=function()return opts.z or 0 end,
        getRoom=function()return {getName=function()return opts.room or 'rvstepvanhome' end}end}
    local object={getSquare=function()return square end,getSpriteName=function()return opts.sprite or v[4]end,
        getRenderYOffset=function()return opts.offset or v[5]end,getModData=function()return data end,
        transmitModData=function()opts.sent=true end}
    local c,items=inventory(opts.capacity or v[6]);c.getParent=function()return object end
    c.getType=function()return v[3]end;c.isHasBeenLooted=function()return opts.looted or false end
    return c,items,data
end
local function load()hook=nil;dofile('common/media/lua/server/rvInteriorStepVanSupplies.lua')end
local function fill(c)hook('rvstepvanhome',c:getType(),c)end
load();assert(Distributions[1].rvstepvanhome.fridge.native)
for role in pairs(targets) do
    local c,items,data=fixture(role);fill(c)
    assert(data.rvInteriorStepVanSupplies==role and c:getContentsWeight()<=c:getCapacity())
    if role~='armory'then assert(#items>0)end
    local n=#items;fill(c);assert(#items==n,'duplicate grant '..role)
    if role=='cleaning'then
        local found={};for _,it in ipairs(items) do found[it.name]=(found[it.name] or 0)+1 end
        assert(math.abs(c:getContentsWeight()-9.2)<.001)
        assert(#items==15 and found['Base.BucketEmpty']==2 and found['Base.CleaningLiquid2']==2 and found['Base.Bleach']==2 and found['Base.Soap2']==4 and found['Base.Sponge']==4 and found['Base.Mop']==1)
    end
    if role=='reading'then assert(#items==65 and math.abs(c:getContentsWeight()-44.5)<.001)end
    if role=='pantry'then assert(#items==35 and math.abs(c:getContentsWeight()-32.6)<.001)end
    if role=='kitchen'then
        local bottles,bowls=0,0
        for _,it in ipairs(items)do if it.name=='Base.WaterBottle'then bottles=bottles+1;assert(it.water()==1)end;if it.name=='Base.Bowl'then bowls=bowls+1 end end
        assert(bottles==4 and bowls==8)
    elseif role=='emergency'then
        local bag=items[1];assert(bag.name=='Base.Bag_ALICEpack_Army')
        assert(bag:getInventory():getItems():size()==21 and bag:getInventory():getContentsWeight()<=28)
        assert(#items==16,'missing extinguisher, lights or battery spares')
    end
    for i=#items,1,-1 do items[i]=nil end
    load();local replacement,ri=fixture(role);fill(replacement);assert(#ri==0,'replacement refilled '..role)
end
assert(armoryCalls==1)
-- Independent physical rooms, blocked wrong identity/position, and player stock preserved.
local c,items=fixture('reading',{shiftX=240,shiftY=240});server=true;fill(c);server=false;assert(#items==65)
for _,opts in ipairs({{room='rvfordhome'},{shiftX=-60},{shiftY=300},{z=1},{sprite='player_built_crate'},{offset=16}})do
    local c,items=fixture('tools',opts);fill(c);assert(#items==0)
end
local c,items=fixture('reading',{shiftY=60});items[1]=instanceItem('Base.PlayerCargo');fill(c);assert(#items==1)
items[1]=nil;fill(c);assert(#items==0)
local c,items=fixture('medicine',{shiftY=120,capacity=0.25});fill(c);assert(c:getContentsWeight()<=0.25)
local c,items=fixture('kitchen',{shiftY=180,looted=true});fill(c);assert(#items==0)
client=true;load();assert(hook==nil,'client registered starter-stock mutation')
print('Complete Repair supplies: exact native targets, independent once-only stock, nested ready bag, water and capacity limits pass')
