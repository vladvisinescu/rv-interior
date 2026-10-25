-- Exercise the actual shared registry, coordinate pool and rear-entry contract.
package.path = 'common/media/lua/shared/?.lua;' .. package.path
Events=setmetatable({}, {__index=function() return {Add=function() end} end})
require 'rvInteriorShared'
dofile('common/media/lua/server/TrailercamperServerDeal.lua')
local name='Base.Cortado65Nightcap'
assert(RVInterior.getVehicleName(name)=='Base.Trailercamperscamp')
assert(RVInterior.canEnterFromBackList[name]==true)
assert(RVInterior.getInteriorParameters(name)==RVInterior.getInteriorParameters('Base.Trailercamperscamp'))
for slot=1,25 do
    local a=RVInterior.getInteriorCoordinates(name,slot)
    local b=RVInterior.getInteriorCoordinates('Base.Trailercamperscamp',slot)
    assert(a.x==b.x and a.y==b.y and a.z==b.z)
    local owner=RVInterior.calculatePlayerInteriorInstance({getX=function()return a.x+.5 end,getY=function()return a.y+.5 end})
    assert(owner.vehicleName=='Base.Trailercamperscamp' and owner.interiorInstance==slot)
end
assert(not RVInterior.hasInteriorParameters('Base.Cortado65Sunbrew'))
assert(not RVInterior.hasInteriorParameters('Base.Cortado65CriticalBrew'))
print('Cortado furnished pool and rear-entry registration passed; unbuilt variants excluded')
