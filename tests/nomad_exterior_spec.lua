-- Optional vehicle integration must never mutate the original KI5 definition,
-- double-build on repeated boot, or expose the placeholder without its pack.
local source = 'common/media/lua/shared/rvInteriorNomadExterior.lua'
package.loaded.rvInteriorShared = true
local names = {'ANomadStepVan','ANomadStepVan2','ANomadStepVan3'}
local textures = {'Vehicles/NW_ANomad_Shell','Vehicles/NW_ANomad_Shell_2','Vehicles/NW_ANomad_Shell_3'}
local function assertLoadValues(body)
    -- Native VehicleScript.Load calls ScriptParser.parse without stripping
    -- comments, then reads split('=')[1] for each top-level comma-delimited
    -- value (B42.21 line 760). Check that boundary, including comment fragments;
    -- this is deliberately not a complete native vehicle-script parser.
    local depth = 0
    for token, delimiter in body:gmatch('([^{},]*)([{},])') do
        if delimiter == '{' then
            depth = depth + 1
        elseif delimiter == '}' then
            depth = depth - 1
        elseif depth == 1 then
            assert(token:match('^%s*[^=]+=%s*%S'),
                'VehicleScript.Load received a top-level value without key/value: ' .. token)
        end
    end
end
local function bootFixture(hasPack, missing)
    local callbacks, loads, disabled, finalized, scripts = {}, {}, {}, {}, {}
    RVInterior = {}
    Events = {OnGameBoot={Add=function(fn) callbacks[#callbacks+1]=fn end}}
    local original = setmetatable({}, {__index=function() error('original definition was mutated') end})
    for i, id in ipairs(names) do
      local expectedTexture = textures[i]
      scripts[id] = {
        Load=function(_, name, body)
            assert(name==id)
            assertLoadValues(body)
            assert(body:find('85chevyStepVanStock',1,true))
            local texture = body:match('texture%s*=%s*([^,%s]+)')
            assert(texture==expectedTexture, 'paint variant loaded the wrong fixed skin')
            local _, skinCount = body:gsub('skin%s*{','')
            assert(skinCount==1, 'paint selection became random')
            -- Existing rack identity/model slot is retained, so installed rack
            -- items and native cargo/install rules survive this visual override.
            assert(body:find('part STP85Roofrack',1,true))
            assert(body:find('model Roofrack0',1,true))
            assert(body:find('file = NWNomadRoofrack',1,true))
            assert(not body:find('itemType =',1,true))
            assert(not body:find('container {',1,true))
            loads[id]=(loads[id] or 0)+1
        end,
        LoadCommonBlock=function(_, body)
            assert(body:find('vehicle '..id..' {',1,true))
            assert(body:find('enabled = false',1,true)); disabled[id]=(disabled[id] or 0)+1
        end,
        Loaded=function() finalized[id]=(finalized[id] or 0)+1 end,
      }
    end
    getScriptManager=function() return {getVehicle=function(_,name)
        if name=='Base.85chevyStepVanTheCompleteRepair' and hasPack then return original end
        local id=name:match('^Base%.(.+)$')
        if id~=missing then return scripts[id] end
    end} end
    dofile(source)
    assert(#callbacks==1)
    callbacks[1](); callbacks[1]()
    return loads,disabled,finalized
end
local l,d,f=bootFixture(false)
for _, id in ipairs(names) do
    assert(not l[id] and d[id]==2 and not f[id],'absent pack exposed a numbered vehicle')
end
l,d,f=bootFixture(true,'ANomadStepVan2')
assert(not l.ANomadStepVan2 and not d.ANomadStepVan2 and not f.ANomadStepVan2,'missing placeholder was touched')
assert(l.ANomadStepVan==1 and l.ANomadStepVan3==1,'missing one variant prevented its siblings loading')
l,d,f=bootFixture(true)
for _, id in ipairs(names) do
    assert(l[id]==1 and not d[id] and f[id]==1,'repeated boot duplicated numbered parts')
end
local visible={}
RVInterior.initNomadSolar(nil,{setModelVisible=function(_,name,value) visible[name]=value end})
assert(visible.Panel==true,'roof fitting not made visible')

-- Exact alias retains native room allocation and existing durable ownership.
Events = setmetatable({}, {__index=function() return {Add=function()end}end})
RVInterior=nil
dofile('common/media/lua/shared/rvInteriorShared.lua')
dofile('common/media/lua/server/VanChevyServerDeal.lua')
local home='Base.85chevyStepVanTheCompleteRepair'
local records={}
for i, id in ipairs(names) do
    local fullName='Base.'..id
    assert(RVInterior.getVehicleName(fullName)==home)
    assert(RVInterior.canEnterFromBackList[fullName])
    local params=RVInterior.getInteriorParameters(fullName)
    local data={rvInterior={interiorInstance=i+5},cargo='kept-'..i}
    local owned=RVInterior.getVehicleModData({getModData=function()return data end},params)
    assert(owned==data.rvInterior)
    assert(data.rvInterior.interiorInstance==i+5 and data.cargo=='kept-'..i)
    records[i]=owned
end
assert(records[1]~=records[2] and records[2]~=records[3] and records[1]~=records[3], 'variants share durable ownership tables')
print('Three fixed Nomad skins: optional-pack, partial placeholders, idempotence and independent ownership passed')
