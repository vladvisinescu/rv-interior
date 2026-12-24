local mods = ...
package.path = "common/media/lua/shared/?.lua;common/media/lua/client/?.lua;" .. package.path
local function no() return false end
local function nilValue() end
local function zero() return 0 end
local function fixed(v) return function() return v end end
local hooks, now, book = {}, 0, nil
local function hook(name)
    return {Add=function(f) assert(not hooks[name]) hooks[name]=f end,
        Remove=function(f) if hooks[name] == f then hooks[name]=nil end end}
end
Events={OnTick=hook("tick"),OnFillWorldObjectContextMenu=hook("menu"),
    OnGameStart={Add=function(f) hooks[#hooks+1]=f end}}
isServer=no
isClient=no
getTimestampMs=function() return now end
getWorld=fixed({getMap=fixed("vehicle_interior_basements;Muldraugh, KY")})
getText=function(k) return k end
ModData={get=function() return book end, getOrCreate=function() book=book or {} return book end}
SandboxVars={}
local rooms = require "Nomad/Rooms"
local scripts, count = {},0
for _,g in ipairs(require "Nomad/Registry") do
    local ledger = {}
    for _,script in ipairs(g.scripts) do
        assert(rooms.family(script)==g and not scripts[script])
        scripts[script]=true
        count=count+1
    end
    for i=1,25 do
        local d={}
        assert(rooms.claim(ledger,g,d)==i and rooms.claim(ledger,g,d)==i)
        local pos=rooms.address(g,i)
        local family, slot=rooms.locate(pos.x,pos.y,pos.z)
        assert(family==g and slot==i and not rooms.locate(pos.x,pos.y,0))
        assert(not rooms.locate(pos.x-g.door+g.width,pos.y,-1))
        d.nomadWheels.serial=-1
        local ok,reason=rooms.claim(ledger,g,d)
        assert(not ok and reason=="invalid_ticket")
    end
    assert(not rooms.claim(ledger,g,{}))
end
assert(count==178 and not rooms.family("Base.StepVanMadeUp"))
local x,y,z=312.5,999.5,0
local loaded, data,locked, speed, seat, chased, notices=true,{},false,0,nil,0,0
local square={getX=function()return math.floor(x)end,getY=function()return math.floor(y)end,
    getZ=function()return z end,TreatAsSolidFloor=fixed(true),
    getRoom=function() if z==-1 then return {getName=fixed("nomad_repair"),getLightSwitches=nilValue} end end}
local p={getX=function() return x end,getY=function() return y end,getZ=function() return z end,
    isDead=no,getVehicle=nilValue,isBlockMovement=no,getPlayerNum=zero,getOnlineID=fixed(19),
    getCurrentSquare=function() if loaded then return square end end,
    getSpottedList=fixed({size=zero}),getStats=fixed({getNumChasingZombies=function()return chased end}),
    Say=function() notices=notices+1 end,teleportTo=function(_,a,b,c)x,y,z=a,b,c end}
local id=55
local vehicle={getX=fixed(312),getY=fixed(999),getSquare=fixed({getZ=zero}),
    getModData=fixed(data),getId=function()return id end,
    getScript=fixed({getFullName=fixed("Base.85chevyStepVanTheCompleteRepair")}),
    getUseablePart=fixed({getId=fixed("DoorRear")}),isTrunkLocked=function()return locked end,
    getCurrentSpeedKmHour=function()return speed end,getMaxPassengers=fixed(1),getCharacter=function()return seat end,
    getBatteryCharge=fixed(0.73),getPartById=function(_,key)
        if key=="Battery" then return {getInventoryItem=fixed({})} end
        if key=="GasTank" then return {getContainerCapacity=fixed(100),getContainerContentAmount=fixed(41)} end
    end}
getPlayer=fixed(p)
getVehicleById=fixed(vehicle)
ISVehicleMenu={getVehicleToInteractWith=fixed(vehicle)}
local actions,road
if mods then actions=dofile(mods.."/RadialReach/42/media/lua/client/RadialReach/RVInterior.lua") end
local api=require "NomadWheels_API"
assert(api==NomadWheelsAPI and api.getVersion()=="2.0.0" and not api.hasCapability("transitions.request"))
require "Nomad/Travel"
if mods then
    package.loaded.ZomBoy_Device=true
    ZomBoyDevice={getWorn=fixed({getID=fixed(10)})}
    road=dofile(mods.."/ZomBoy/common/media/lua/client/ZomBoy_RoadReady.lua")
end
for _,fn in ipairs(hooks) do fn() end
local phases={}
assert(api.on("NomadWheels.transition","test.observe",function(e)
    phases[#phases+1]=e.phase
    e.vehicleName="changed"
end))
local target=assert(api.getEntryEligibility(p))
assert(not data.nomadWheels and not book)
locked=true assert(not api.requestEnter(p,target)) locked=false
seat={} assert(not api.requestEnter(p,target)) seat=nil
speed=3 assert(not api.requestEnter(p,target)) speed=0
chased=1 assert(not api.requestEnter(p,target)) chased=0
id=56 assert(not api.requestEnter(p,target)) id=55
assert(not book and not hooks.tick)
if actions then
    local entry=assert(actions.forOpening(p,{}))
    assert(entry.kind=="rvEnter" and actions.execute(p,entry))
    assert(road.state.snapshot.fuel==41 and road.state.snapshot.battery==73)
else assert(api.requestEnter(p,target)) end
assert(z==-1 and x==26373.5 and y==13825.5)
assert(not api.getExitEligibility(p))
hooks.tick()
local room=assert(api.getPlayerContext(p))
assert(room.interiorInstance==1 and not hooks.tick)
assert(not api.requestExit(p,{vehicleName=room.vehicleName,interiorInstance=2}))
if actions then
    local exit=assert(actions.forOpening(p,{}))
    assert(exit.kind=="rvExit" and actions.execute(p,exit))
else assert(api.requestExit(p,room)) end
hooks.tick()
assert(x==312.5 and y==999.5 and z==0 and not hooks.tick)
id=111
assert(api.getVehicleSnapshot(vehicle).interiorInstance==1)
loaded=false
assert(api.requestEnter(p,api.getEntryEligibility(p)))
now=13000 hooks.tick()
assert(z==0)
loaded=true hooks.tick()
assert(not hooks.tick and notices==1)
assert(table.concat(phases,",")=="entering,entered,exiting,exited,entering,entry_failed")
assert(book.sequence==1)
print("All 925 room claims and addresses, access rechecks, return and timeout passed")
if mods then print("Knox Deck Y in/out and ZomBoy departure readings passed") end

-- Leaving the interior can also time out. Preserve the same return record.
assert(api.requestEnter(p,api.getEntryEligibility(p)))
hooks.tick()
loaded=false
assert(api.requestExit(p,api.getExitEligibility(p)))
now=26000 hooks.tick()
assert(z==-1)
loaded=true hooks.tick()
assert(phases[#phases]=="exit_recovered" and not hooks.tick)
assert(api.requestExit(p,api.getExitEligibility(p)))
hooks.tick()
assert(z==0 and not hooks.tick)
getNumActivePlayers=fixed(2)
assert(not api.getEntryEligibility(p))
getNumActivePlayers=fixed(1)
isClient=fixed(true)
assert(not api.isAvailable() and not api.getEntryEligibility(p))
isClient=no
getWorld=fixed({getMap=fixed("other_vehicle_interior_basements;Muldraugh, KY")})
assert(not api.isAvailable())
print("Exit recovery, retry and multiplayer, split-screen and wrong-map gates passed")
