package.path="common/media/lua/shared/?.lua;common/media/lua/client/?.lua;"..package.path
local function fixed(v) return function()return v end end
local function no()return false end
local function none()end
local book,handlers={},{}
local function hook(name) return {Add=function(f) handlers[name]=f end} end
Events={EveryOneMinute=hook("minute"),OnPlayerDeath=hook("death"),OnGameStart=hook("start")}
isServer=no
isClient=no
getWorld=fixed({getMap=fixed("vehicle_interior_basements")})
ModData={get=fixed(book)}
local rooms=require "Nomad/Rooms"
local api=require "NomadWheels_API"
local power=require "Nomad/Power"
local battery=require "Nomad/Battery"
local plan=rooms.family("Base.StepVan")
local home,other={},{}
assert(rooms.claim(book,plan,home)==1 and rooms.claim(book,plan,other)==2)
local row=rooms.find(book,plan.name,1)
local second=rooms.find(book,plan.name,2)
local pos=rooms.address(plan,1)
local left,top=math.floor(pos.x)-plan.door,math.floor(pos.y)
local clock=0
getGameTime=fixed({getWorldAgeHours=function()return clock end})
local player={getModData=fixed({}),isDead=no,getVehicle=none,getX=fixed(pos.x),getY=fixed(pos.y),getZ=fixed(-1)}
getPlayer=fixed(player)
local charge,id,writes=0.8,11,0
local item={getID=function()return id end,setUsedDelta=function(_,v)
    assert(v>=0 and v<=charge)
    charge=v writes=writes+1
end}
local car={getSquare=fixed({}),getPartById=function(_,key)
    assert(key=="Battery") return {getInventoryItem=fixed(item)}
end,getBatteryCharge=function()return charge end}
local trailer={getSquare=fixed({}),getPartById=none,getVehicleTowedBy=fixed(car)}
local chunks={{},{}}
for _,chunk in ipairs(chunks) do
    function chunk:addGeneratorPos(x,y,z)
        assert(x==left-1 and y==top+math.floor(plan.height/2) and z==-1)
        self.on=true
    end
    function chunk:removeGeneratorPos(x,y,z) self.on=false end
end
local load,changed,color,tint=0.12,0,{},{}
local lamp={couldBePoweredByGenerator=fixed(true),getGeneratorPowerConsumption=function()return load end,
    getSpriteName=fixed("lighting_indoor_01_10"),getModData=fixed(tint),
    checkHaveElectricity=function()changed=changed+1 end,
    setPrimaryR=function(_,r) color.r=r end,setPrimaryG=function(_,g)color.g=g end,
    setPrimaryB=function(_,b) color.b=b end}
instanceof=function(obj,cls)return obj==lamp and cls=="IsoLightSwitch" end
local room={getName=fixed(plan.room)}
getCell=fixed({getGridSquare=function(_,x,y,z)
    assert(x>=left and x<left+plan.width and y>=top and y<top+plan.height and z==-1)
    local chunk=chunks[x==left and 1 or 2]
    return {getRoom=fixed(room),getChunk=fixed(chunk),haveElectricity=function()return chunk.on end,
        getObjects=fixed({size=fixed((x==left and y==top) and 1 or 0),get=fixed(lamp)})}
end})
local state=api.getPlayerContext(player)
local function read() return api.getPowerSnapshot(state) end
battery.begin(row,trailer)
handlers.start()
assert(read().source=="tow_battery" and read().reservePercent==80 and read().load==load)
assert(chunks[1].on and chunks[2].on and color.r>color.g and color.r>color.b and changed==1)
local copy=read() copy.reservePercent=1
assert(read().reservePercent==80)
assert(api.getPowerSnapshot({vehicleName=plan.name,interiorInstance=2}).freshness=="unavailable")
clock=2 handlers.minute()
assert(read().reservePercent==70 and writes==0 and second.power==nil)
clock=50 handlers.start() -- no charge for a period with no active simulation
assert(read().reservePercent==70)
load=0 handlers.minute()
clock=60 handlers.minute()
assert(read().reservePercent==70)
power.stop()
assert(not chunks[1].on and not chunks[2].on)
charge=0.63
assert(battery.settle(row,trailer) and math.abs(charge-0.53)<0.00001)
assert(battery.settle(row,trailer) and writes==1)
battery.begin(row,car)
load=0.24 power.resume()
clock=68 handlers.minute()
assert(read().reservePercent==0 and not chunks[1].on and not chunks[2].on)
id=99
assert(not battery.settle(row,car) and writes==1)
id=11
assert(battery.settle(row,car) and charge==0)
charge=1
power.stop()
battery.begin(row,{getSquare=fixed({}),getPartById=none,getVehicleTowedBy=none})
power.resume()
assert(not read().powered and read().source=="none" and not chunks[2].on)
power.stop()
battery.begin(row,car)
power.resume()
handlers.death()
assert(not chunks[1].on and not chunks[2].on)
print("Power isolation, load changes, reload, depletion and exact battery settlement passed")
