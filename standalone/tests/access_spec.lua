package.path="common/media/lua/client/?.lua;"..package.path
local Access=require "Nomad/Access"
local function fixed(v)return function()return v end end
local function none()end
local function no()return false end
local player={getX=fixed(4),getY=fixed(5),getVehicle=none}
local cargo={getId=fixed("CargoBay"),getArea=fixed("Cargo"),getItemContainer=fixed({})}
local trailer={getX=fixed(6),getY=fixed(5),getUseablePart=none,getMaxPassengers=fixed(0),
    isTrunkLocked=no,isAnyDoorLocked=no,getPartCount=fixed(1),getPartByIndex=fixed(cargo),
    getVehicleTowedBy=none,isStopped=fixed(true),getCurrentSpeedKmHour=fixed(-0.125),isInArea=function(_,area,p)
        return p==player and area=="Cargo"
    end}
assert(Access.check(trailer,player)=="CargoBay")
trailer.isAnyDoorLocked=fixed(true)
assert(not Access.check(trailer,player))
trailer.isAnyDoorLocked=no
-- A parked truck can drift slightly. A gas pedal or a moving tow still blocks entry.
trailer.isStopped=no
local route,reason=Access.check(trailer,player)
assert(not route and reason=="vehicle_moving")
trailer.isStopped=fixed(true)
trailer.getVehicleTowedBy=fixed({isStopped=fixed(true)})
assert(Access.check(trailer,player)=="CargoBay")
trailer.getVehicleTowedBy=fixed({isStopped=no})
assert(not Access.check(trailer,player))
trailer.getVehicleTowedBy=none
trailer.isInArea=no
assert(not Access.check(trailer,player))
local wall=false
local first={getX=fixed(10),getY=fixed(10),getZ=fixed(0),getRoom=none,TreatAsSolidFloor=fixed(true),
    isFree=no,isSomethingTo=function()return wall end,isBlockedTo=no}
local nextDoor={getRoom=none,TreatAsSolidFloor=fixed(true),isFree=fixed(true),getFire=none,
    isWaterSquare=no,getVehicleContainer=none,getMovingObjects=fixed({size=fixed(1),get=fixed(player)})}
getCell=fixed({getGridSquare=function(_,x,y,z)
    if x==11 and y==10 and z==0 then return nextDoor end
end})
assert(Access.landing(first,player)==nextDoor)
wall=true assert(not Access.landing(first,player)) wall=false
for _,property in ipairs({"getFire","isWaterSquare","getVehicleContainer","getRoom"}) do
    local old=nextDoor[property]
    nextDoor[property]=fixed(true)
    assert(not Access.landing(first,player))
    nextDoor[property]=old
end
nextDoor.getMovingObjects=fixed({size=fixed(1),get=fixed({})})
assert(not Access.landing(first,player))
print("Trailer cargo, proximity, locks, towing and safe adjacent landings passed")
