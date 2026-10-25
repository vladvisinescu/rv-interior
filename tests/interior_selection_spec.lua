-- Authoritative fresh allocation: profession routing, exhaustion and preserved saved rooms.
package.path='common/media/lua/shared/?.lua;'..package.path
local function fixture()
    getTimestampMs = function() return 1000 end
    getWorld = function() return {getMap = function() return 'vehicle_interior;Muldraugh, KY' end} end
    local commandHandler
    Events = {
        OnClientCommand = {Add = function(fn) commandHandler = fn end},
        EveryHours = {Add = function() end},
    }
    local dedicated, debugMode = true, true
    isClient = function() return false end
    isServer = function() return dedicated end
    isDebugEnabled = function() return debugMode end
    local data, responses = {}, {}
    ModData = {
        exists = function(key) return data[key] ~= nil end,
        get = function(key) return data[key] end,
        add = function(key, value) data[key] = value end,
    }
    sendServerCommand = function(player, module, command, args)
        responses[#responses + 1] = {command = command, args = args}
    end
    triggerEvent = function(_, module, command, args)
        responses[#responses + 1] = {command = command, args = args}
    end
    ZombRand = function() return 0 end
    RVInterior = nil
    dofile('common/media/lua/shared/rvInteriorShared.lua')
    RVInterior.addInterior('Base.TestRV', {1000, 1000, 0})
    RVInterior.canEnterFromBack('Base.TestRV', true)
    RVInterior.isPlayerTrespassingInInterior = function(_, player) return player.trespassing end
    local script = {getFullName = function() return 'Base.TestRV' end}
    local vehicle = {data = {}, speed = 0, id = 123}
    function vehicle:getId() return self.id end
    function vehicle:getSquare() return {} end
    function vehicle:getDriver() return self.driver end
    function vehicle:getVehicleTowing() return self.towing end
    function vehicle:getScript() return script end
    function vehicle:getModData() return self.data end
    function vehicle:isTrunkLocked() return self.locked end
    function vehicle:getUseablePart() return self.part end
    function vehicle:isDriver(player) return self.driver == player end
    function vehicle:getCurrentSpeedKmHour() return self.speed end
    function vehicle:getPartById() return nil end
    function vehicle:getVehicleTowedBy() return nil end
    function vehicle:getX() return 10 end
    function vehicle:getY() return 20 end
    function vehicle:getZ() return 0 end
    getVehicleById = function(id) if id == vehicle.id then return vehicle end end
    local player = {vehicle = vehicle}
    function player:getX() return self.x or 10 end
    function player:getY() return self.y or 20 end
    function player:getZ() return 0 end
    function player:getVehicle() return self.vehicle end
    function player:isAccessLevel(level) return self.admin and level == 'admin' end
    function player:getOnlineID() return 42 end
    function player:getFullName() return 'Test Player' end
    dofile('common/media/lua/server/rvInteriorServer.lua')
    local function request(module, command, args, actor)
        -- Baseline scenarios speak the current wire protocol. Rejection cases below
        -- call the public event directly to exercise missing/forged values.
        if command == 'clientStartEnterInterior' and args and args.requestToken == nil then args.requestToken = 1 end
        if command == 'clientFinishExitInterior' and args and args.returnToken == nil then
            for i = #responses, 1, -1 do
                if responses[i].command == 'serverLeaveInterior' then args.returnToken = responses[i].args.returnToken; break end
            end
        end
        commandHandler(module, command, actor or player, args)
    end
    return player, vehicle, data, responses, request,
        function(value) dedicated = value end
end

local function setup(name, registration)
    local p,v,d,r,request,setServer = fixture()
    Events.OnGameStart = {Add=function() end}
    Events.OnServerStarted = {Add=function() end}
    dofile('common/media/lua/shared/rvInteriorCuratedLayouts.lua')
    dofile('common/media/lua/server/' .. registration .. 'ServerDeal.lua')
    v:getScript().getFullName = function() return name end
    return p,v,d,r,request,setServer
end
local function themes(name)
    local result={}
    local canonical=RVInterior.getVehicleName(name)
    local policy=RVInteriorCuratedLayouts[canonical]
    for _,slot in ipairs(RVInterior.getInteriorAllocationSlots(name)) do
        assert(type(slot)=='number' and slot>=1 and slot<=25)
        assert(not policy.blocked[slot])
        result[policy.slots[slot]]=true
    end
    return result
end
local p,v,d,responses,request = setup('Base.88navistarbox','BoxNavistar')
local generic=themes('Base.88navistarbox')
assert(generic.L111 and generic.L113 and not generic.L112 and not generic.L116,'Generic truck received profession-only props')
local spiffo=themes('Base.88navistarboxspiffo')
local distillery=themes('Base.88navistarboxknoxdistillery')
assert(spiffo.L116 and not spiffo.L112 and distillery.L112 and not distillery.L116)
assert(RVInterior.getVehicleName('Base.88navistarboxspiffo')=='Base.88navistarbox','Profession selection split durable ownership')
local a=RVInterior.getInteriorAllocationSlots('Base.88navistarbox');a[1]=999
assert(RVInterior.getInteriorAllocationSlots('Base.88navistarbox')[1]~=999,'Caller mutated policy')
assert(#RVInterior.getInteriorAllocationSlots('Unknown.Script')==0)

-- Exhaust every compatible room while incompatible rooms remain free. Entry
-- must terminate with a clear reply without rolling or claiming a wrong room.
local claimed={interiorCount=0,interiorData={}}
for _,slot in ipairs(RVInterior.getInteriorAllocationSlots('Base.88navistarbox')) do
    claimed.interiorCount=claimed.interiorCount+1
    claimed.interiorData[slot]={vehicleX=10,vehicleY=20,vehicleZ=0}
end
assert(claimed.interiorCount<25)
ModData.add('rvInteriorMod',{interiors={['Base.88navistarbox']=claimed}})
ZombRand=function() error('Allocation rolled with no compatible room') end
request('RVInterior','clientStartEnterInterior',{vehicleId=123})
assert(not v.data.rvInterior and responses[#responses].command=='serverNoFreeInteriors')

-- A saved assignment is never rerolled or rejected by a later profession rule.
local legacySlot
for slot,theme in ipairs(RVInteriorCuratedLayouts['Base.88navistarbox'].slots) do if theme=='L116' then legacySlot=slot;break end end
local record={vehicleX=10,vehicleY=20,vehicleZ=0,batteryCharge=0.65,batteryUsage=0,fuelLevel=6.5,fuelUsage=0,powerVersion=2,keptCargo='saved-marker'}
claimed.interiorData[legacySlot]=record
v.data.rvInterior={interiorInstance=legacySlot}
request('RVInterior','clientStartEnterInterior',{vehicleId=123})
assert(v.data.rvInterior.interiorInstance==legacySlot and claimed.interiorData[legacySlot]==record and record.keptCargo=='saved-marker')
assert(responses[#responses].command=='serverEnterInterior')

-- The authoritative vehicle script, not an extra client field, determines the
-- fresh selection. Verify both MP and SP dispatch paths and one bounded roll.
for _,mp in ipairs({true,false}) do
    local setServer
    p,v,d,responses,request,setServer=setup('Base.88navistarbox','BoxNavistar')
    setServer(mp)
    local calls=0
    ZombRand=function(n) calls=calls+1;assert(n>0 and n<=25);return n-1 end
    request('RVInterior','clientStartEnterInterior',{vehicleId=123,scriptName='Base.88navistarboxspiffo',theme='L116'})
    local slot=v.data.rvInterior.interiorInstance
    local chosen=RVInteriorCuratedLayouts['Base.88navistarbox'].slots[slot]
    assert((chosen=='L111' or chosen=='L113') and calls==1 and responses[#responses].command=='serverEnterInterior')
    request('RVInterior','clientStartEnterInterior',{vehicleId=123})
    assert(v.data.rvInterior.interiorInstance==slot and calls==1,'Repeated entry rerolled a room')
end

p,v,d,responses,request=setup('Base.isuzubox','BoxIsuzu')
assert(not themes('Base.isuzubox').L052 and not themes('Base.isuzubox').L054)
assert(themes('Base.isuzuboxelec').L052 and not themes('Base.isuzuboxelec').L054)
assert(themes('Base.isuzuboxfood').L054 and not themes('Base.isuzuboxfood').L052)
p,v,d,responses,request=setup('Base.Trailercamperscamp','Trailercamper')
local slots=RVInterior.getInteriorAllocationSlots('Base.Trailercamperscamp');assert(#slots==24)
for _,slot in ipairs(slots) do assert(slot~=20,'Displaced slot allocated') end
-- Preserve a saved slot-20 identity; existing bounded entry/recovery guards
-- remain responsible for the previously broken floor, not an invented migration.
v.data.rvInterior={interiorInstance=20}
request('RVInterior','clientStartEnterInterior',{vehicleId=123})
assert(v.data.rvInterior.interiorInstance==20 and responses[#responses].command=='serverEnterInterior')

p,v,d,responses,request=setup('Base.FordTranscontinentalTrailer','TrailerSemi')
assert(#RVInterior.getInteriorAllocationSlots('Base.FordTranscontinentalTrailer')==25)
p,v,d,responses,request=setup('Base.85chevyStepVanTheCompleteRepair','VanChevy')
assert(#RVInterior.getInteriorAllocationSlots('Base.85chevyStepVanTheCompleteRepair')==25)
assert(#RVInterior.getInteriorAllocationSlots('Base.TestRV')==25,'External mod registration lost its default pool')
print('Curated selection: exact-script role matching, unchanged canonical ownership/saved claims, SP/MP paths, bounded exhaustion and displaced-slot exclusion passed')
