-- Native power positions are registered only in chunks containing this room.
-- No generator object, fuel, noise, fumes, global settings or saved Java handles.
if isClient() or isServer() then return end
local rooms = require "Nomad/Rooms"
local api = require "NomadWheels_API"
local battery = require "Nomad/Battery"
local Power = {}
local current

local function scan(session,on)
    local cell,plan = getCell(),session.plan
    local left,top = session.x,session.y
    local chunks,tiles = {},{}
    for x=left,left+plan.width-1 do
        for y=top,top+plan.height-1 do
            local tile=cell:getGridSquare(x,y,-1)
            local room=tile and tile:getRoom()
            if room and room:getName()==plan.room and tile:getChunk() then
                chunks[tile:getChunk()]=true
                tiles[#tiles+1]=tile
            end
        end
    end
    -- Reserve a point in the unused west margin, outside any furniture tile.
    local px,py=left-1,top+math.floor(plan.height/2)
    for chunk in pairs(chunks) do
        if on then chunk:addGeneratorPos(px,py,-1)
        else chunk:removeGeneratorPos(px,py,-1) end
    end
    local load=0
    for _,tile in ipairs(tiles) do
        local objects=tile:getObjects()
        for i=0,objects:size()-1 do
            local obj=objects:get(i)
            if obj:couldBePoweredByGenerator() then
                if session.on~=on or not session.complete then obj:checkHaveElectricity() end
                if on and tile:haveElectricity() then
                    load=load+math.max(0,obj:getGeneratorPowerConsumption())
                end
            end
            if not session.complete and obj:getSpriteName()=="lighting_indoor_01_10"
                and instanceof(obj,"IsoLightSwitch") and not obj:getModData().nomadTint then
                obj:setPrimaryR(1)
                obj:setPrimaryG(0.06)
                obj:setPrimaryB(0.04)
                obj:getModData().nomadTint=true
            end
        end
    end
    session.complete=#tiles==plan.width*plan.height
    session.on=on
    session.power.load=load
end

local function account(session)
    local now=getGameTime():getWorldAgeHours()
    battery.consume(session.power,now-session.time)
    session.time=now
end

local function stop()
    local last=current
    current=nil
    if last then
        account(last)
        scan(last,false)
    end
end
local function update()
    local player=getPlayer()
    local state=player and not player:isDead() and api.getPlayerContext(player)
    if not state or player:getModData().nomadTransit
        or (getNumActivePlayers and getNumActivePlayers()~=1) then stop() return end
    local slot=state.interiorInstance
    local row=rooms.find(ModData.get("NomadWheels.Rooms") or {},state.vehicleName,slot)
    if not row or not row.power then stop() return end
    if not current or current.serial~=row.serial then
        stop()
        local plan=rooms.family(state.vehicleName)
        local entry=rooms.address(plan,slot)
        current={serial=row.serial,plan=plan,x=math.floor(entry.x)-plan.door,y=math.floor(entry.y),
            time=getGameTime():getWorldAgeHours(),power=row.power}
    end
    account(current)
    scan(current,current.power.remaining>0)
end

-- Travel and recovery must still work if an appliance mod throws an error.
local function safe(callback)
    local ok,err=pcall(callback)
    if not ok then
        if not Power.warned then print("[NomadWheels] Interior power interrupted " .. tostring(err)) end
        Power.warned=true
        pcall(stop)
    end
end
function Power.resume() safe(update) end
function Power.stop() safe(stop) end
Events.EveryOneMinute.Add(Power.resume)
Events.OnPlayerDeath.Add(Power.stop)
Events.OnGameStart.Add(function() current=nil Power.warned=false Power.resume() end)
return Power
