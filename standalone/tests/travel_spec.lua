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
Events={EveryOneMinute=hook("minute"),OnPlayerDeath=hook("death"),OnTick=hook("tick"),OnFillWorldObjectContextMenu=hook("menu"),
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
assert(count==189 and not rooms.family("Base.StepVanMadeUp"))
-- Model variants share the same room pool, even across a module rename.
for _,name in ipairs({"SemiTruck","SemiTrailerVan","SemiTruckBox"}) do
    assert(rooms.family("Base."..name) and rooms.family("Base."..name)==rooms.family("Rotators."..name))
end
assert(rooms.family("Base.SC_FordF700Armored_Brinks")==rooms.family("Base.87fordF700bank"))
assert(rooms.family("Base.SC_FordF700Armored_Transport")==rooms.family("Base.87fordF700swat"))
assert(not rooms.family("Base.SC_FordF700ArmoredPolice"))
assert(rooms.family("Base.SC_ChevroletP30")==rooms.family("Base.StepVan"))
assert(rooms.family("Base.SC_ChevroletP30_SWAT")==rooms.family("Base.85chevyStepVanSWAT"))
local x,y,z=312.5,999.5,0
local loaded, data,locked, speed, seat, chased, notices=true,{},false,0,nil,0,0
local actorData,seatVehicle,queue,blocked={},nil,{queue={}},false
local wheel={slices={},isReallyVisible=no}
function wheel:isEmpty() return #self.slices==0 end
function wheel:addSlice(...) self.slices[#self.slices+1]={...} end
getPlayerRadialMenu=fixed(wheel)
getTexture=fixed("texture")
ISTimedActionQueue={getTimedActionQueue=fixed(queue),isPlayerDoingAction=no}
local gameHours=12
getGameTime=fixed({getWorldAgeHours=function()return gameHours end})
getCell=fixed({getGridSquare=nilValue})
local square={isFree=function() return not blocked or z==-1 end,
    getFire=nilValue,isWaterSquare=no,getVehicleContainer=nilValue,getMovingObjects=fixed({size=zero}),
    getX=function()return math.floor(x)end,getY=function()return math.floor(y)end,
    getZ=function()return z end,TreatAsSolidFloor=fixed(true),
    getRoom=function() if z==-1 then return {getName=fixed("nomad_repair"),getLightSwitches=nilValue} end end}
local p={getX=function() return x end,getY=function() return y end,getZ=function() return z end,
    isDead=no,getModData=fixed(actorData),getVehicle=function()return seatVehicle end,isBlockMovement=no,getPlayerNum=zero,getOnlineID=fixed(19),
    getCurrentSquare=function() if loaded then return square end end,
    getSpottedList=fixed({size=zero}),getStats=fixed({getNumChasingZombies=function()return chased end}),
    Say=function() notices=notices+1 end,teleportTo=function(_,a,b,c)x,y,z=a,b,c end}
local id=55
local doorLocked,hatch,seatBlocked=false,"DoorRear",false
local door={isLocked=function()return doorLocked end,isOpen=no}
local part={getId=function()return hatch end,getDoor=fixed(door)}
local mechanical,charge=888,0.73
local item={getID=fixed(289),setUsedDelta=function(_,v)charge=v end}
local vehicle={getMechanicalID=function()return mechanical end,getPassengerPosition=nilValue,
    getVehicleTowedBy=nilValue,getPassengerDoor=nilValue,getSeat=zero,
    isExitBlocked=function()return seatBlocked end,getX=fixed(312),getY=fixed(999),getSquare=fixed({getZ=zero}),
    getModData=fixed(data),getId=function()return id end,
    getScript=fixed({getFullName=fixed("Base.85chevyStepVanTheCompleteRepair")}),
    getUseablePart=fixed(part),isTrunkLocked=function()return locked end,
    isStopped=function()return speed==0 end,getMaxPassengers=fixed(1),getCharacter=function()return seat end,
    getBatteryCharge=function()return charge end,getPartById=function(_,key)
        if key=="Battery" then return {getInventoryItem=fixed(item)} end
        if key=="GasTank" then return {getContainerCapacity=fixed(100),getContainerContentAmount=fixed(41)} end
    end}
getPlayer=fixed(p)
getVehicleById=fixed(vehicle)
ISVehicleMenu={getVehicleToInteractWith=fixed(vehicle),
    onExit=function(who,n) assert(who==p and n==0) queue.queue={true} end,
    showRadialMenu=function() wheel.slices={{"native"}} end}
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
mechanical=887 assert(not api.requestEnter(p,target)) mechanical=888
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
if road then assert(road.update(p,2000).reserve==73) end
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
-- A captured wheel is intentionally not displayed, but must keep native slices.
seatVehicle,seat=vehicle,p
seatBlocked=true assert(not api.getEntryEligibility(p)) seatBlocked=false
ISVehicleMenu.showRadialMenu(p)
assert(#wheel.slices==2 and wheel.slices[1][1]=="native" and wheel.slices[2][1]=="UI_Nomad_Enter")
local slice=wheel.slices[2]
slice[3](slice[4],slice[5],slice[6])
hooks.tick()
assert(z==0 and #queue.queue==1 and not actorData.nomadTransit)
seatVehicle,seat,queue.queue=nil,nil,{}
chased=1 hooks.tick() chased=0
assert(not hooks.tick and z==0,"A chase started during the native exit")
seatVehicle,seat=vehicle,p
Vector3f={new=fixed({})}
vehicle.getPassengerPosition=fixed({})
vehicle.getPassengerPositionWorldPos=fixed({x=fixed(x),y=fixed(y)})
p.DistToSquared=zero
assert(api.requestEnter(p,api.getEntryEligibility(p)))
ISVehicleMenu.getVehicleToInteractWith=nilValue
seatVehicle,seat,queue.queue=nil,nil,{}
hooks.tick()
assert(z==-1 and actorData.nomadTransit.enter)
ISVehicleMenu.getVehicleToInteractWith=fixed(vehicle)
-- Quit during travel. Resume using only the verified room and serial.
for _,fn in ipairs(hooks) do fn() end
hooks.tick()
assert(not actorData.nomadTransit and not hooks.tick and z==-1)
y=y+2
for _,fn in ipairs(hooks) do fn() end
assert(y==13827.5 and api.getExitEligibility(p) and not hooks.tick)
blocked=true
assert(api.requestExit(p,api.getExitEligibility(p)))
hooks.tick() hooks.tick()
assert(z==-1 and y==13827.5 and not hooks.tick)
blocked=false
-- Recycled ID, same model, another slot. Find the original ticket at the car instead.
local impostor=setmetatable({getModData=fixed({})},{__index=vehicle})
local owner=rooms.family(room.vehicleName)
assert(rooms.claim(book,owner,impostor:getModData())==2)
getVehicleById=fixed(impostor)
id=212
local paid=rooms.find(book,owner.name,1).power
paid.spent=0.11
getCell=fixed({getGridSquare=function(_,cx,cy,cz)
    if cx==312 and cy==999 and cz==0 then return {getVehicleContainer=fixed(vehicle)} end
end})
assert(api.requestExit(p,api.getExitEligibility(p)))
hooks.tick()
assert(z==0 and math.abs(charge-0.62)<0.0001 and paid.spent==0)
getCell=fixed({getGridSquare=nilValue})
-- No vehicle at the old location. Bound the wait and retain the outstanding debit.
assert(api.requestEnter(p,api.getEntryEligibility(p)))
hooks.tick()
local unpaid=rooms.find(book,owner.name,1).power
unpaid.spent=0.02
assert(api.requestExit(p,api.getExitEligibility(p)))
hooks.tick() assert(hooks.tick)
now=now+3100 hooks.tick()
assert(not hooks.tick and unpaid.spent==0.02 and z==0)
getVehicleById=fixed(vehicle)
assert(api.requestEnter(p,api.getEntryEligibility(p)))
hooks.tick()
assert(math.abs(charge-0.60)<0.0001)
assert(api.requestExit(p,api.getExitEligibility(p)))
hooks.tick()
print("Recycled session ID, parking lookup, missing vehicle and deferred debit passed")
hatch="DoorFrontRight"
local side=assert(api.getEntryEligibility(p))
doorLocked=true assert(not api.requestEnter(p,side)) doorLocked=false
hatch="EngineDoor" assert(not api.getEntryEligibility(p))
hatch="DoorRear" assert(not api.requestEnter(p,side))
print("Seated radial, interrupted dismount, side door, recovery and reload passed")
getNumActivePlayers=fixed(2)
assert(not api.getEntryEligibility(p))
getNumActivePlayers=fixed(1)
isClient=fixed(true)
assert(not api.isAvailable() and not api.getEntryEligibility(p))
isClient=no
getWorld=fixed({getMap=fixed("other_vehicle_interior_basements;Muldraugh, KY")})
assert(not api.isAvailable())
print("Exit recovery, retry and multiplayer, split-screen and wrong-map gates passed")
