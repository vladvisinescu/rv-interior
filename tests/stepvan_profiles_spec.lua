-- Exercise exact supported identities without loading optional vehicle packs.
Events = setmetatable({}, {__index = function() return {Add = function() end} end})
RVInterior = nil
dofile('common/media/lua/shared/rvInteriorShared.lua')
dofile('common/media/lua/server/VanChevyServerDeal.lua')
dofile('common/media/lua/server/SwatVanServerDeal.lua')
local expected = {
    "Base.85chevyStepVan",
    "Base.85chevyStepVanBlacksmith",
    "Base.85chevyStepVanButchers",
    "Base.85chevyStepVanCitrusWave",
    "Base.85chevyStepVanDelirosPlonkies",
    "Base.85chevyStepVanFlorist",
    "Base.85chevyStepVanGenuine",
    "Base.85chevyStepVanHerald",
    "Base.85chevyStepVanJorgensen",
    "Base.85chevyStepVanLibrary",
    "Base.85chevyStepVanLvAirportCatering",
    "Base.85chevyStepVanLvMotorshop",
    "Base.85chevyStepVanMarineBites",
    "Base.85chevyStepVanMasonry",
    "Base.85chevyStepVanMrHuangsLaundry",
    "Base.85chevyStepVanPostal",
    "Base.85chevyStepVanPropane",
    "Base.85chevyStepVanRandys",
    "Base.85chevyStepVanScarletOak",
    "Base.85chevyStepVanSeHospitality",
    "Base.85chevyStepVanSePaintingServices",
    "Base.85chevyStepVanSmartCut",
    "Base.85chevyStepVanSunBallz",
    "Base.85chevyStepVanTheCompleteRepair",
    "Base.85chevyStepVanTimelessGlass",
    "Base.85chevyStepVanUsLogistics",
    "Base.85chevyStepVanZippeeMarket",
}
for _, name in ipairs(expected) do
    assert(RVInterior.getVehicleName(name) == 'Base.chevystepvan')
    assert(RVInterior.canEnterFromBackList[name] == true)
end
assert(RVInterior.getVehicleName('Base.85chevyStepVanSWAT') == 'Base.chevystepvanswat')
assert(RVInterior.canEnterFromBackList['Base.85chevyStepVanSWAT'])
assert(RVInterior.interior['Base.85chevyStepVanUnknown'] == nil, 'unverified future variant gained support')
assert(RVInterior.interior['Base.76chevyK20'] == nil, 'step-van integration affected another vehicle family')
print('KI5 Step-Van explicit registration regressions passed')
