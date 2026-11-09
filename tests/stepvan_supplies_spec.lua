-- ItemPickerContainer is native userdata whose field indexing can throw.
function instanceof(value, name)
    assert(name == 'ItemContainer')
    return type(value) == 'table' and getmetatable(value) == nil
end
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
-- Installed B42.21 base weights; native initial fluids are modeled separately.
-- Recipe magazines weigh .5, skill books 1, and packed-bag contents add their
-- full weight to the containing crate rather than applying worn reduction.
local weights={
    AlcoholBandage=0.1,AlcoholWipes=0.3,Antibiotics=0.1,Bag_ALICEpack_Army=2,Bandage=0.1,
    BathTowel=0.3,Battery=0.1,Bleach=0.2,BlowTorch=1,BottleOpener=0.2,
    BouillonCube=0.1,Bowl=0.5,BoxOfJars=1.5,BreadKnife=1,Bucket=1,
    BucketEmpty=1,CampingTentKit2_Packed=3,CannedBolognese=0.8,CannedCorn=0.8,CarBatteryCharger=2,
    Chocolate=0.2,CleaningLiquid2=0.3,Coffee2=1,CottonBalls=0.1,Crowbar=2,
    DenimStrips=0.2,DishCloth=0.3,Disinfectant=0.2,DriedBlackBeans=2,DriedChickpeas=2,
    DriedKidneyBeans=2,DriedLentils=2,DuctTape=0.5,Extinguisher=2,File=1,
    FishingLine=0.3,FishingRod=1,Flour2=2,Fork=0.25,Garbagebag=0.1,
    GardenHoe=2,GardenSaw=1,Gloves_Surgical=0.1,HacksawBlade=0.5,Hammer=1.5,
    HandAxe=1.5,HandTorch=0.5,HerbalistMag=0.5,HoodieDOWN_WhiteTINT=1,HuntingKnife=1,
    Jack=1.5,Kettle=1,KitchenKnife=0.7,Lard=0.3,LeatherStrips=0.2,
    Lighter=0.1,LugWrench=1,Macaroni=2,Matches=0.1,MetalworkingChisel=1,
    MetalworkingPliers=0.5,MetalworkingPunch=1,Mop=2,MortarPestle=0.8,NailsBox=2,
    Needle=0.01,OilOlive=0.2,OilVegetable=0.2,Pan=1.5,Pasta=2,
    PeanutButter=0.3,Pepper=0.2,Pillow=1,Pills=0.2,PillsVitamins=0.2,
    PipeWrench=1.5,PlayerCargo=1,Pliers=0.3,PonchoGreen=1,Pot=1,
    PropaneTank=10,Rice=2,RippedSheets=0.1,Rope=0.8,Salt=0.2,
    Saucepan=0.7,Saw=1,Scissors=0.5,Screwdriver=0.5,ScrewsBox=2,
    Shoes_ArmyBoots=1,Shoes_TrainerTINT=1,Shovel=2,Sledgehammer=6,SleepingBag_Camo_Packed=3,
    Soap2=0.2,Spatula=0.6,Sponge=0.1,Spoon=0.25,Sugar=0.6,
    SutureNeedle=0.1,SutureNeedleHolder=0.3,Tarp=2,Teabag2=0.1,Thread=0.1,
    TinOpener=0.6,TinnedBeans=0.8,TirePump=2,Trousers_Denim=1,Tshirt_DefaultTEXTURE_TINT=1,
    TunaTin=0.3,Tweezers=0.1,Vest_BulletSWAT=5,WaterBottle=0.1,WaterPurificationTablets=0.2,
    WeldingMask=1,Woodglue=1,Wrench=1,
}
local nativeFluids={WaterBottle={1,0},Bucket={10,0},BucketEmpty={10,0},
    CleaningLiquid2={.5,.5},Bleach={1,1},Disinfectant={.5,.5}}
function instanceItem(name)
    if name=='Base.Missing' then return end
    local nested=inventory(28)
    local short=name:sub(6)
    local weight=weights[short] or (string.find(short,'Mag') and .5)
        or (string.match(short,'^Book%a+[12]$') and 1)
    if not weight then return nil end
    local native=nativeFluids[short]
    local water=native and native[2] or 0
    local capacity=native and native[1] or 0
    local fluid={removeFluid=function()water=0 end,getCapacity=function()return capacity end,
        addFluid=function(_,kind,n)assert(kind=='water' and n==capacity);water=n end}
    return {name=name,getUnequippedWeight=function()return weight+water+(short=='Bag_ALICEpack_Army' and nested:getContentsWeight() or 0) end,
        getInventory=function()return nested end,getFluidContainer=function()return fluid end,
        water=function()return water end}
end
local targets={
    tools={2,0,'crate','carpentry_01_16',0,60},
    nails={2,1,'crate','carpentry_01_16',0,60},
    reading={2,2,'crate','carpentry_01_16',0,60},
    armory={0,1,'militarylocker','location_military_generic_01_23',0,50},
    pantry={2,3,'crate','carpentry_01_16',0,60},
    kitchen={2,4,'crate','carpentry_01_16',0,60},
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
    c.getType=function()return opts.kind or v[3]end;c.isHasBeenLooted=function()return opts.looted or false end
    return c,items,data
end
local function load()hook=nil;dofile('common/media/lua/server/rvInteriorStepVanSupplies.lua')end
local function fill(c)hook('rvstepvanhome',c:getType(),c)end
-- The layout change may add supplies but must not discard the previous kits.
local original={
    tools={Crowbar=1,Hammer=1,Screwdriver=2,Wrench=1,PipeWrench=1,GardenSaw=1,
        BlowTorch=1,WeldingMask=1,HandAxe=1,Shovel=1,Jack=1,LugWrench=1,
        TirePump=1,DuctTape=4,Rope=2},
    nails={NailsBox=20,Hammer=1,Saw=1,HacksawBlade=2},
    pantry={Pasta=2,Macaroni=2,DriedBlackBeans=2,DriedKidneyBeans=2,DriedLentils=2,
        CannedBolognese=4,TinnedBeans=4,CannedCorn=4,TunaTin=4,OilOlive=1,
        OilVegetable=1,Salt=1,Pepper=1,BouillonCube=4,TinOpener=1},
    kitchen={Bowl=8,Pot=2,Pan=2,Saucepan=1,WaterBottle=4,Matches=2},
    emergency={Bag_ALICEpack_Army=1,Extinguisher=1,HandTorch=2,Battery=12},
}
load()
local lootDefinition=setmetatable({}, {__index=function() error('loot definition must not be indexed') end})
hook('Container','ProduceBox_Medium',lootDefinition)
hook('Container','Bag_Schoolbag',lootDefinition)
hook('mechanic','shelves',nil)
assert(next(durable)==nil,'Nonphysical loot event wrote the durable supply ledger')
assert(Distributions[1].rvstepvanhome.fridge.native)
for role in pairs(targets) do
    local c,items,data=fixture(role);fill(c)
    assert(data.rvInteriorStepVanSupplies==role and c:getContentsWeight()<=c:getCapacity())
    if role~='armory'then assert(#items>0)end
    local counts={}
    for _,it in ipairs(items)do counts[it.name]=(counts[it.name] or 0)+1 end
    for name,n in pairs(original[role] or {})do
        assert((counts['Base.'..name] or 0)>=n,'lost original '..role..' supply: '..name)
    end
    if role=='reading'then
        local first,second,magazines=0,0,0
        for _,it in ipairs(items)do
            if it.name:match('^Base%.Book%a+1$')then first=first+1
            elseif it.name:match('^Base%.Book%a+2$')then second=second+1
            elseif it.name:find('Mag')then magazines=magazines+1 end
        end
        assert(first==24 and second==14 and magazines==41,
            'lost beginner books/recipes or missing useful follow-up volumes')
    end
    local n=#items;fill(c);assert(#items==n,'duplicate grant '..role)
    if role=='tools' or role=='nails' or role=='reading' or role=='pantry'
            or role=='kitchen' or role=='emergency' then
        assert(c:getContentsWeight()>=55 and c:getContentsWeight()<=59.8+.001,
            'crate not usefully stocked with normal return headroom: '..role)
    end
    if role=='tools'then assert(#items==35 and math.abs(c:getContentsWeight()-59.7)<.001)end
    if role=='nails'then
        assert(#items==33 and math.abs(c:getContentsWeight()-59.5)<.001)
        assert(counts['Base.ScrewsBox']==7 and counts['Base.Woodglue']==2)
    end
    if role=='cleaning'then
        local found={};for _,it in ipairs(items) do found[it.name]=(found[it.name] or 0)+1 end
        assert(math.abs(c:getContentsWeight()-9.2)<.001)
        assert(#items==15 and found['Base.BucketEmpty']==2 and found['Base.CleaningLiquid2']==2 and found['Base.Bleach']==2 and found['Base.Soap2']==4 and found['Base.Sponge']==4 and found['Base.Mop']==1)
    end
    if role=='reading'then assert(#items==79 and math.abs(c:getContentsWeight()-58.5)<.001)end
    if role=='pantry'then assert(#items==72 and math.abs(c:getContentsWeight()-58.4)<.001)end
    if role=='kitchen'then
        local bottles,bowls=0,0
        for _,it in ipairs(items)do if it.name=='Base.WaterBottle'then bottles=bottles+1;assert(it.water()==1)end;if it.name=='Base.Bowl'then bowls=bowls+1 end end
        assert(bottles==4 and bowls==20)
        local buckets=0
        for _,it in ipairs(items)do if it.name=='Base.Bucket'then buckets=buckets+1;assert(it.water()==10)end end
        assert(buckets==2 and math.abs(c:getContentsWeight()-59.8)<.001)
    elseif role=='emergency'then
        local bag=items[1];assert(bag.name=='Base.Bag_ALICEpack_Army')
        assert(bag:getInventory():getItems():size()==21 and bag:getInventory():getContentsWeight()<=28)
        assert(#items==85 and math.abs(c:getContentsWeight()-59.3)<.001,
            'missing emergency rations, camping gear, extinguisher, lights or battery spares')
        assert(math.abs(bag:getInventory():getContentsWeight()-8.7)<.001)
    end
    for i=#items,1,-1 do items[i]=nil end
    load();local replacement,ri=fixture(role);fill(replacement);assert(#ri==0,'replacement refilled '..role)
end
assert(armoryCalls==1)
-- Independent physical rooms, blocked wrong identity/position, and player stock preserved.
local c,items=fixture('reading',{shiftX=240,shiftY=240});server=true;fill(c);server=false;assert(#items==79)
for _,opts in ipairs({{room='rvfordhome'},{shiftX=-60},{shiftY=300},{z=1},{sprite='player_built_crate'},{offset=16},{offset=32},{offset=64},{kind='counter',sprite='fixtures_counters_01_39'}})do
    local c,items=fixture('tools',opts);fill(c);assert(#items==0)
end
local c,items=fixture('reading',{shiftY=60});items[1]=instanceItem('Base.PlayerCargo');fill(c);assert(#items==1)
items[1]=nil;fill(c);assert(#items==0)
local c,items=fixture('medicine',{shiftY=120,capacity=0.25});fill(c);assert(c:getContentsWeight()<=0.25)
local c,items=fixture('kitchen',{shiftY=180,looted=true});fill(c);assert(#items==0)
dofile('common/media/lua/shared/rvInteriorBasementLocations.lua')
local stepVanZ=assert(RVInteriorBasementFloors['Base.85chevyStepVanTheCompleteRepair'])
local basement,basementItems=fixture('reading',{shiftX=60,z=stepVanZ})
fill(basement);assert(#basementItems==79,'The Complete Repair basement did not receive its starter kit')
local roof,roofItems=fixture('reading',{shiftX=120})
fill(roof);assert(#roofItems==0,'A surface square received the basement kit')
client=true;load();assert(hook==nil,'client registered starter-stock mutation')
print('Complete Repair supplies: exact native targets, independent once-only stock, nested ready bag, water and capacity limits pass')
