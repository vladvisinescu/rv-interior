-- Vanilla Chevalier Step Van: original RV Interior vanilla-addon room pool.
-- Keep this independent of the KI5 Chevrolet pool and its persisted allocations.
local vehicleName = "Base.StepVan"
RVInterior.addInterior(vehicleName, {24300, 13200, 0}, {0, 13, 0})
RVInterior.canEnterFromBack(vehicleName, true)

-- Exact intact B42.21 scripts, verified against the installed vanilla game.
-- Wrecks and unrelated vanilla-addon vehicles are deliberately excluded.
local sharedVehicles = {
    "Base.StepVanMail",
    "Base.StepVanAirportCatering",
    "Base.StepVan_Blacksmith",
    "Base.StepVan_Butchers",
    "Base.StepVan_Cereal",
    "Base.StepVan_Citr8",
    "Base.StepVan_CompleteRepairShop",
    "Base.StepVan_Florist",
    "Base.StepVan_Genuine_Beer",
    "Base.StepVan_Glass",
    "Base.StepVan_Heralds",
    "Base.StepVan_HuangsLaundry",
    "Base.StepVan_Jorgensen",
    "Base.StepVan_LouisvilleMotorShop",
    "Base.StepVan_LouisvilleSWAT",
    "Base.StepVan_MarineBites",
    "Base.StepVan_Masonry",
    "Base.StepVan_Mechanic",
    "Base.StepVan_MobileLibrary",
    "Base.StepVan_Plonkies",
    "Base.StepVan_Propane",
    "Base.StepVan_RandisPlants",
    "Base.StepVan_Scarlet",
    "Base.StepVan_SmartKut",
    "Base.StepVan_SouthEasternHosp",
    "Base.StepVan_SouthEasternPaint",
    "Base.StepVan_USL",
    "Base.StepVan_Zippee",
}
for _, name in ipairs(sharedVehicles) do
    RVInterior.shareInterior(name, vehicleName)
    RVInterior.canEnterFromBack(name, true)
end
