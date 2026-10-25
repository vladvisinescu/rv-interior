-- Optional registrations must retain the canonical room/ownership contracts.
package.path='common/media/lua/shared/?.lua;'..package.path
Events = setmetatable({}, {__index = function() return {Add = function() end} end})
RVInterior = nil
dofile('common/media/lua/shared/rvInteriorShared.lua')
for _, file in ipairs({'VanG10', 'BoxF700', 'SwatTruck', 'Trailercamper',
        'TrailerHome', 'TrailerHomeHartman', 'TrailerHomeExplorer'}) do
    dofile('common/media/lua/server/' .. file .. 'ServerDeal.lua')
end
local profiles = {
    {'Base.83gmcG1500lwb', 'Base.93G10van', true},
    {'Base.83gmcG1500aTeam', 'Base.93G10van', true},
    {'Base.87fordF700box', 'Base.f700box', true},
    {'Base.87fordF700bank', 'Base.87macktruckswat', true},
    {'Base.87fordF700swat', 'Base.87macktruckswat', true},
    {'Base.Trailer87Scamp13', 'Base.Trailercamperscamp'},
    {'Base.Trailer87Scamp16', 'Base.Trailercamperscamp'},
    {'Base.Trailer61Bambi16', 'Base.TrailerHome'},
    {'Base.Trailer61Airflyte', 'Base.TrailerHomeHartman'},
    {'Base.Trailer61Astrodome', 'Base.TrailerHomeHartman'},
    {'Base.Trailer54FlyingCloud22', 'Base.TrailerHomeExplorer'},
}
for _, row in ipairs(profiles) do
    local name, canonical, rear = unpack(row)
    assert(RVInterior.getVehicleName(name) == canonical)
    assert(not not RVInterior.canEnterFromBackList[name] == not not rear,
           'camper seating/rear cargo entry contract changed: ' .. name)
    local params = RVInterior.getInteriorParameters(name)
    assert(params == RVInterior.getInteriorParameters(canonical), 'alias created a second map pool')
    local one = RVInterior.getInteriorCoordinates(name, 1)
    local two = RVInterior.getInteriorCoordinates(name, 2)
    assert(two.x - one.x == 60 and two.y == one.y, 'shared model variants overlap individual rooms')
    -- Existing owners keep their persisted instance and unrelated native mod data.
    local data = {rvInterior = {interiorInstance = 7}, nativeCargo = {kept = true}}
    local owner = RVInterior.getVehicleModData({getModData = function() return data end}, params)
    assert(owner == data.rvInterior and owner.interiorInstance == 7 and data.nativeCargo.kept)
end
for _, name in ipairs({'Base.83gmcG1500Unknown', 'Base.87fordF700Unknown',
        'Base.Trailer61Unknown', 'Base.TrailerM101A3cargo', 'Base.76chevyK20'}) do
    assert(not RVInterior.interior[name], 'uninspected vehicle acquired a room')
end
assert(not RVInterior.canEnterFromBackList['Base.87macktruckswat'], 'new aliases changed upstream access rules')
print('KI5 enclosed vans/trucks and seated campers retain room ownership/access contracts')
