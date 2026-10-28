-- Read-only natural-loot survey: generated stock is inspected, never filled/reset.
local world='RVInteriorRepair_CortadoLightLoot_20261028_Run70'
local room='bookstore';local pause=0
local md={CortadoLightLoot70={phase='returned'}}
local book={getID=function()return 101 end,getFullType=function()return 'Base.CortadoBodyworkManual' end}
local a={size=function()return 1 end,get=function()return book end}
local c=setmetatable({getItems=function()return a end,isExplored=function()return true end},
 {__index=function(_,k)error('Read-only inventory attempted '..k)end})
local o={getContainerCount=function()return 1 end,getContainerByIndex=function()return c end,
 getSpriteName=function()return 'native_shelf' end}
local objects={size=function()return 1 end,get=function()return o end}
local player={getX=function()return 10 end,getY=function()return 10 end,getModData=function()return md end}
function isClient()return false end
function isServer()return false end
function getPlayer()return player end
function getWorld()return {getWorld=function()return world end}end
function getSquare()return {getObjects=function()return objects end,
 getRoom=function()return {getName=function()return room end}end}end
function setGameSpeed(value)assert(value==0);pause=pause+1 end
Events={OnGameStart={Add=function()end}}
ItemPicker=setmetatable({}, {__index=function()error('Survey invoked loot generation')end})
dofile('tools/cortado/light-loot-native-trial.lua')
local s=CortadoLightLoot;s.lootRoom={x=10,y=10,w=1,h=1,name='bookstore'}
room='mechanic';s.scan();assert(not md.CortadoLightLoot70.found,'Unrelated room searched')
room='bookstore';s.scan();assert(s.foundItem==book and s.foundContainer==c)
assert(md.CortadoLightLoot70.found.id==101,'Generated item identity not retained')
local prior=pause;a.size=function()error('Repeat visit rescanned inventory')end;s.scan();assert(pause==prior+1)
md.CortadoLightLoot70.reads={};for i=1,1200 do md.CortadoLightLoot70.reads['prior:'..i]=true end
assert(not pcall(s.scan),'Survey exceeded unique-container bound')
world='Unrelated';local last=pause;assert(not pcall(s.scan) and pause==last,'Wrong world was read or paused')
print('Cortado natural loot: explored/generated stock, exact room, no generation, repeat suppression, ownership and cap pass')
