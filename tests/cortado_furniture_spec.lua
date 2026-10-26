-- Exercise lossless, exact-owner furniture replacement and retry behavior.
package.path='common/media/lua/shared/?.lua;'..package.path
local function list(values)
    return {size=function()return #values end,get=function(_,i)return values[i+1]end}
end
local function container(kind,items)
    local c={kind=kind,items=items or {}}
    function c:getType()return self.kind end
    function c:getItems()return list(self.items)end
    function c:setExplored(v)self.explored=v end
    function c:AddItem(item)
        if self.fail==item then return nil end
        self.items[#self.items+1]=item;item.owner=self;return item
    end
    function c:Remove(item)
        for i,v in ipairs(self.items)do if v==item then table.remove(self.items,i);item.owner=nil;return end end
    end
    for _,item in ipairs(c.items)do item.owner=c end
    return c
end
local function item(name)return {name=name,getContainer=function(s)return s.owner end}end
local function object(sprite,c)
    return {getSpriteName=function()return sprite end,getContainer=function()return c end,
        getContainerCount=function()return c and 1 or 0 end,
        getContainerByIndex=function()return c end,createContainersFromSpriteProperties=function()end}
end
local a,b=item('player notebook'),item('book with saved state')
local source=container('shelves',{a,b})
local shelf=object('furniture_shelving_01_45',source)
local objects={shelf};local dest;local loads=0
local square={getObjects=function()return list(objects)end,getFloor=function()return {}end,getRoom=function()return {}end,
    AddTileObject=function(_,o)objects[#objects+1]=o end,
    RemoveTileObject=function(_,o)for i,v in ipairs(objects)do if o==v then table.remove(objects,i);break end end end,
    RecalcAllWithNeighbours=function()end}
RVInterior={getInteriorCoordinates=function()return {x=22501,y=12244,z=0}end}
getCell=function()return {getGridSquare=function(_,x,y,z)assert(x==22500 and y==12245 and z==0);loads=loads+1;return square end}end
getSprite=function(name)return name end
isClient=function()return false end
isServer=function()return false end
IsoObject={new=function(_,s,sprite)assert(s==square);dest=container('fridge');return object(sprite,dest)end}
-- PZ loads shared globals; the native require contract need not return data.
local hostRequire=require
require=function(name)hostRequire(name)end
dofile('common/media/lua/server/rvInteriorCortadoFurniture.lua')
require=hostRequire
local room={vehicleName='Base.Trailercamperscamp',interiorInstance=21}
assert(RVInterior.finishCortadoRoom(room,{vehicleScript='Base.Trailer87Scamp13'}))
assert(loads==0 and #objects==1,'unrelated shared camper was touched')
local data={vehicleScript='Base.Cortado65Nightcap'}
assert(RVInterior.finishCortadoRoom(room,data))
assert(#objects==1 and objects[1]:getSpriteName()=='appliances_refrigeration_01_24')
assert(#source.items==0 and #dest.items==2 and dest.items[1]==a and dest.items[2]==b)
assert(a.owner==dest and b.owner==dest and dest.explored)
for _,name in ipairs({'Base.Cortado65Sunbrew','Base.Cortado65CriticalBrew','Base.Cortado65NightcapStock','Base.Cortado65SunbrewStock','Base.Cortado65CriticalBrewStock'}) do
    source=container('shelves',{a,b});shelf=object('furniture_shelving_01_45',source);objects={shelf}
    assert(RVInterior.finishCortadoRoom(room,{vehicleScript=name}))
    assert(#source.items==0 and dest.items[1]==a and dest.items[2]==b and a.owner==dest and b.owner==dest)
end
local oldLoads=loads
assert(RVInterior.finishCortadoRoom(room,data) and loads==oldLoads,'repeat visit rebuilt furniture')
-- A failed move rolls back every item, without changing objects or committing.
source=container('shelves',{a,b});shelf=object('furniture_shelving_01_45',source);objects={shelf}
IsoObject.new=function(_,s,sprite)dest=container('fridge');dest.fail=b;return object(sprite,dest)end
data={vehicleScript='Base.Cortado65Nightcap'}
assert(not RVInterior.finishCortadoRoom(room,data))
assert(#objects==1 and objects[1]==shelf and #source.items==2 and #dest.items==0)
assert(a.owner==source and b.owner==source and not data.cortadoFurnitureVersion)
-- Missing or player-replaced furniture must never be respawned.
objects={object('player-custom-storage',container('crate'))};data={vehicleScript='Base.Cortado65Nightcap'}
assert(RVInterior.finishCortadoRoom(room,data) and #objects==1 and objects[1]:getSpriteName()=='player-custom-storage')
print('Cortado fridge: exact owner, all item identities, rollback and player edits passed')
