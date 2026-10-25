local vehicleName = "Base.chevystepvan"

RVInterior.addInterior(vehicleName, { 24600, 12300, 0 }, {0, 13, 0})
RVInterior.canEnterFromBack(vehicleName,true)

local sharedVehicles = {
    "Base.93vandura",
    "Base.93vanduraKnoxDisti",
    "Base.93vanduraScarlet",
    "Base.93vandurafossoil",
    "Base.93vanduramassgenfacvo",
    "Base.93vanduraspiffo"
}

for i=1,#sharedVehicles do
    RVInterior.shareInterior(sharedVehicles[i], vehicleName)
    RVInterior.canEnterFromBack(sharedVehicles[i], true)
end

-- KI5 B42.21 Step-Van scripts use new names; retain the existing Chevy room pool.
local ki5StepVans = {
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
    "Base.85chevyStepVanTimelessGlass",
    "Base.85chevyStepVanUsLogistics",
    "Base.85chevyStepVanZippeeMarket",
}
for _, name in ipairs(ki5StepVans) do
    RVInterior.shareInterior(name, vehicleName)
    RVInterior.canEnterFromBack(name, true)
end

-- Approved compact survival home for this exact livery only. Other Step-Vans
-- retain their existing Chevy/SWAT rooms and rear-entry contracts.
RVInterior.addInterior("Base.85chevyStepVanTheCompleteRepair", {26373, 13825, 0}, {1, 9, 0})
RVInterior.canEnterFromBack("Base.85chevyStepVanTheCompleteRepair", true)

-- Same furnished home, independently owned instances from the same pool.
for _, name in ipairs({"Base.ANomadStepVan", "Base.ANomadStepVan2", "Base.ANomadStepVan3"}) do
    RVInterior.shareInterior(name, "Base.85chevyStepVanTheCompleteRepair")
    RVInterior.canEnterFromBack(name, true)
end
