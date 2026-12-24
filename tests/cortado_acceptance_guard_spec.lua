-- The development survey must never refill explored/prepopulated containers.
local world='RVInteriorRepair_CortadoAcceptance_20261028_Run69'
local now,pauses,fills,explored=false,0,0,true
local data={CortadoAcceptance69={phase='returned'}}
local count=0;local all={size=function() return count end}
local container={getType=function() return 'shelves' end,getItems=function() return all end,
 isExplored=function() return explored end,setExplored=function(_,value) explored=value end}
local object={getContainerCount=function() return 1 end,getContainerByIndex=function() return container end,
 getSpriteName=function() return 'fixture_shelf' end}
local objects={size=function() return 1 end,get=function() return object end}
local p={getModData=function() return data end,getX=function() return 10 end,getY=function() return 10 end,
 getVehicle=function() return nil end,teleportTo=function() end}
function isClient() return false end
function isServer() return false end
function getPlayer() return p end
function getWorld() return {getWorld=function() return world end} end
function getTimestampMs() return now end
function setGameSpeed(value) if value==0 then pauses=pauses+1 end end
function getSquare() return {getRoom=function() return {getName=function() return 'bookstore' end} end,
 getObjects=function() return objects end} end
UIManager={getDebugConsole=function() return nil end}
NomadWheelsAPI={getPlayerContext=function() return nil end}
ItemPicker={fillContainer=function() fills=fills+1 end}
local callback,removed
Events={OnGameStart={Add=function() end},OnTick={Add=function(fn) assert(not callback);callback=fn end,
 Remove=function(fn) assert(fn==callback);removed=fn;callback=nil end}}
dofile('tools/cortado/acceptance-native-trial.lua')
local s=CortadoAcceptance;s.lootRoom={x=10,y=10,w=1,h=1,name='bookstore'}
s.fillLoot();assert(fills==0,'Explored container rerolled')
explored=false;count=1;s.fillLoot();assert(fills==0,'Prepopulated container rerolled')
count=0;s.fillLoot();s.fillLoot();assert(fills==1 and explored,'First fill did not remain once-only')
explored=false;data.CortadoAcceptance69.lootFilled=120;s.fillLoot();assert(fills==1,'Survey exceeded its cap')
world='Unrelated';assert(not pcall(s.fillLoot) and fills==1,'Wrong world mutated loot')
world='RVInteriorRepair_CortadoAcceptance_20261028_Run69';now=0;s.rooms={s.lootRoom}
s.travel(1);local prior=pauses;world='Unrelated';callback()
assert(not callback and not s.pending and pauses==prior,'Context loss leaked callback or paused another world')
world='RVInteriorRepair_CortadoAcceptance_20261028_Run69';s.travel(1);now=20001;callback()
assert(not callback and not s.pending and pauses==prior+1,'Wall timeout did not release callback')
removed();assert(pauses==prior+1,'Late removed callback repeated work')
print('Cortado survey: first fill only, cap, world ownership and bounded callback teardown pass')
