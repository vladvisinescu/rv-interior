-- Optional compatibility must tolerate missing mods and missing placeholder parts.
-- Actual VehicleScript merging and cargo preservation require native checks.
local boot
Events = {OnGameBoot = {Add = function(callback) boot = callback end}}
package.loaded.rvInteriorShared = nil
package.path = 'common/media/lua/shared/?.lua;' .. package.path
RVInterior = nil
local requested, patched = {}, {}
local present = {}
function getScriptManager()
    return {getVehicle = function(_, name)
        requested[name] = true
        return present[name]
    end}
end
dofile('common/media/lua/shared/rvInteriorCamperCompatibility.lua')
assert(type(boot) == 'function')
assert(RVInterior.noPlaceholderStorage() == false)
boot() -- All optional mods absent is a normal supported configuration.
assert(next(patched) == nil)

present['Base.Trailer54FlyingCloud22'] = {
    getPartById = function(_, name) return name == 'FakeSeat' and {} end,
    Load = function(_, name, fragment)
        assert(name == 'Trailer54FlyingCloud22')
        -- This is an engine patch request, not a replacement vehicle definition.
        assert(fragment:find('part FakeSeat', 1, true))
        assert(fragment:find('seat = DAMNFakeSeat', 1, true))
        assert(fragment:find('test = RVInterior.noPlaceholderStorage', 1, true))
        assert(not fragment:find('passenger', 1, true))
        patched[#patched + 1] = name
    end,
}
present['Base.Trailer87Scamp13'] = {
    getPartById = function() return nil end,
    Load = function() error('patched a script without the placeholder part') end,
}
boot()
assert(#patched == 1)
assert(requested['Base.Trailer61Bambi16'])
assert(not requested['Base.Trailer87Scamp16'], 'unaffected camper definition touched')
assert(not requested['Base.SportsCar'], 'unrelated vehicle definition touched')
print('Optional camper correction tolerates absent mods and skips unrelated/missing parts')
