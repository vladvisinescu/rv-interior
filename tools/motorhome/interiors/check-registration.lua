package.path='common/media/lua/shared/?.lua;'..package.path
local boot
Events=setmetatable({OnGameBoot={Add=function(f) boot=f end}},{__index=function() return {Add=function()end}end})
require 'rvInteriorShared'
dofile('common/media/lua/server/VanChevyServerDeal.lua')
local oldCount=0;local old={};for k,v in pairs(RVInterior.interior) do oldCount=oldCount+1;old[k]=v end
local oldRear={};for k,v in pairs(RVInterior.canEnterFromBackList) do oldRear[k]=v end
local cargo={rvInterior={interiorInstance=17},cargo={keep='original'}}
assert(arg[1], 'Pass the staged map root')
dofile(arg[1]..'/common/media/lua/shared/rvInteriorNomadLiving.lua')
assert(boot);boot();boot()
for k,v in pairs(old) do assert(RVInterior.interior[k]==v,'Existing pool replaced') end
for k,v in pairs(oldRear) do assert(RVInterior.canEnterFromBackList[k]==v,'Other rear access changed') end
local n=0;for _ in pairs(RVInterior.interior) do n=n+1 end;assert(n==oldCount+8)
for _,family in ipairs({'Compact','Motorhome'}) do
 local canonical='Base.NWNomad'..family..'Ivory';local first=RVInterior.getInteriorCoordinates(canonical,1)
 for _,suffix in ipairs({'Ivory','Forest','IvoryArmored','ForestArmored'}) do
  local name='Base.NWNomad'..family..suffix
  assert(RVInterior.getVehicleName(name)==canonical and RVInterior.canEnterFromBackList[name])
  local room=RVInterior.getInteriorCoordinates(name,25);assert(room.x==first.x+240 and room.y==first.y+240)
  local params=RVInterior.getInteriorParameters(name)
  assert(RVInterior.getVehicleModData({getModData=function()return cargo end},params)==cargo.rvInterior)
 end
end
local params=RVInterior.getInteriorParameters('Base.NWNomadCompactIvory')
for _,field in ipairs({'entryPoint','generatorOffset'}) do for axis=1,3 do
 local before=params[field][axis];params[field][axis]=before+1
 local ok,err=pcall(boot);assert(not ok and tostring(err):find('requires a migration'), 'Accepted changed '..field..axis)
 params[field][axis]=before;boot()
end end
assert(cargo.rvInterior.interiorInstance==17 and cargo.cargo.keep=='original')
print('PASS eight new exact IDs, two independent pools, all rear flags, slot 25, repeat boot and preserved existing allocation/cargo data')
