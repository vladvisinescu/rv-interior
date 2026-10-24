-- Native inventory API doubles verify optional integration, loaded ammunition,
-- bounded capacity and complete presets before spending room on extra ammo.
local absent={}
local made=0
function getScriptManager() return {FindItem=function(_,name) if not absent[name] then return {} end end} end
function instanceItem(name)
    made=made+1
    local isMag=name:find('Magazine')~=nil
    local capacity=isMag and (name:find('150') and 150 or name:find('100') and 100 or 17) or 5
    local parts,md={},{}
    local it={name=name,rounds=0,max=capacity}
    function it:getMaxAmmo() return self.max end
    function it:setMaxAmmo(n) self.max=n end
    function it:setCurrentAmmoCount(n) self.rounds=n end
    function it:getAmmoType() return {getItemKey=function() return 'test:'..name end} end
    function it:getModData() return md end
    function it:attachWeaponPart(part) parts[#parts+1]=part end
    function it:setMagazineType(t) self.magazine=t end
    function it:setContainsClip(v) self.clip=v end
    function it:setRoundChambered(v) self.chamber=v end
    it.parts=parts
    return it
end
local armory=dofile('common/media/lua/server/rvInteriorFordArmory.lua')
for _,side in ipairs({'armoryA','armoryB'}) do
    local items={}
    local function add(it) if #items>=200 then return false end;items[#items+1]=it;return true end
    armory.stock(side,add)
    assert(#items<=200 and made<2000,'unbounded filler')
    local guns=0;local carMags=0;local types={}
    for _,it in ipairs(items) do
        types[it.name]=(types[it.name] or 0)+1
        if #it.parts>0 then
            guns=guns+1
            assert(it.rounds==it.max and it.chamber and #it:getModData().AmmoList==it.max+1)
            if it.name=='MarzGuns.CAR15' then assert(#it.parts==10 and it.clip and it.max==150) end
        elseif it.name:find('Magazine') then
            assert(it.rounds==it.max and #it:getModData().AmmoList==it.max)
            if it.name=='MarzGuns.556x45Magazine150_STANAG' then carMags=carMags+1 end
        end
    end
    assert(guns==3 and carMags>=6,'missing presets or prioritized CAR-15 spares')
    for _,ammo in ipairs({'545x39_Box','9x19_Box','12Gauge_Box_Buckshot','556x45_Box','762x51_Box','3006_Box','40mm_Box_HE'}) do assert(types['MarzGuns.'..ammo]) end
end
-- No installed Marz definitions: zero stock, no dependency or error.
function getScriptManager() return {FindItem=function() return nil end} end
local n=0;armory.stock('armoryA',function() n=n+1 end);assert(n==0)
-- A later magazine rename still resolves the preset's alternate item identity.
function getScriptManager() return {FindItem=function(_,name) return name~='MarzGuns.9x19Magazine17_GLOCK' and {} or nil end} end
local alternate=false
armory.stock('armoryA',function(it)
    if it.name=='MarzGuns.GLOCK17' then alternate=it.magazine=='MarzGuns.9x19Magazine17_GLOCK17' end
    return true
end)
assert(alternate)
print('Ford armory: optional definitions, complete loaded presets, magazine fallback and bounded spare stock pass')
