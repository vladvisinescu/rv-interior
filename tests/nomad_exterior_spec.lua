-- Optional vehicle integration must never mutate the original KI5 definition,
-- double-build on repeated boot, or expose the placeholder without its pack.
local source = 'common/media/lua/shared/rvInteriorNomadExterior.lua'
package.loaded.rvInteriorShared = true
local function bootFixture(hasPack, hasPlaceholder)
    local callbacks, loads, disabled, finalized = {}, 0, 0, 0
    RVInterior = {}
    Events = {OnGameBoot={Add=function(fn) callbacks[#callbacks+1]=fn end}}
    local original = setmetatable({}, {__index=function() error('original definition was mutated') end})
    local script = {
        Load=function(_, name, body)
            assert(name=='ANomadStepVan')
            assert(body:find('85chevyStepVanStock',1,true))
            -- Existing rack identity/model slot is retained, so installed rack
            -- items and native cargo/install rules survive this visual override.
            assert(body:find('part STP85Roofrack',1,true))
            assert(body:find('model Roofrack0',1,true))
            assert(body:find('file = NWNomadRoofrack',1,true))
            assert(not body:find('itemType =',1,true))
            assert(not body:find('container {',1,true))
            loads=loads+1
        end,
        LoadCommonBlock=function(_, body)
            assert(body:find('enabled = false',1,true)); disabled=disabled+1
        end,
        Loaded=function() finalized=finalized+1 end,
    }
    getScriptManager=function() return {getVehicle=function(_,name)
        if name=='Base.ANomadStepVan' and hasPlaceholder then return script end
        if name=='Base.85chevyStepVanTheCompleteRepair' and hasPack then return original end
    end} end
    dofile(source)
    assert(#callbacks==1)
    callbacks[1](); callbacks[1]()
    return loads,disabled,finalized
end
local l,d,f=bootFixture(false,true)
assert(l==0 and d==2 and f==0,'absent pack built a vehicle')
l,d,f=bootFixture(true,false)
assert(l==0 and d==0 and f==0,'absent placeholder was touched')
l,d,f=bootFixture(true,true)
assert(l==1 and d==0 and f==1,'repeated boot duplicated parts')
local visible={}
RVInterior.initNomadSolar(nil,{setModelVisible=function(_,name,value) visible[name]=value end})
assert(visible.Panel==true,'roof fitting not made visible')

-- Exact alias retains native room allocation and existing durable ownership.
Events = setmetatable({}, {__index=function() return {Add=function()end}end})
RVInterior=nil
dofile('common/media/lua/shared/rvInteriorShared.lua')
dofile('common/media/lua/server/VanChevyServerDeal.lua')
local home='Base.85chevyStepVanTheCompleteRepair'
assert(RVInterior.getVehicleName('Base.ANomadStepVan')==home)
assert(RVInterior.canEnterFromBackList['Base.ANomadStepVan'])
local params=RVInterior.getInteriorParameters('Base.ANomadStepVan')
local data={rvInterior={interiorInstance=6},cargo='kept'}
assert(RVInterior.getVehicleModData({getModData=function()return data end},params)==data.rvInterior)
assert(data.rvInterior.interiorInstance==6 and data.cargo=='kept')
print('Nomad optional-pack, idempotence and ownership checks passed')
