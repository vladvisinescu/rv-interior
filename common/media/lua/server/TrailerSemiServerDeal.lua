local vehicleName = "Base.Trailersemi"

RVInterior.addInterior(vehicleName, { 23401, 13200, 0 }, {0, 14, 0})
RVInterior.canEnterFromBack(vehicleName,true)

local sharedVehicles = {
    "Base.TrailerM747lowbed",
    "Rotators.SemiTruckBox",
}

for i=1,#sharedVehicles do
    RVInterior.shareInterior(sharedVehicles[i], vehicleName)
    RVInterior.canEnterFromBack(sharedVehicles[i], true)
end

-- Development layout: every Ford gets the living-quarters/workshop map. The
-- native cell contains 25 independent, identically furnished rooms; no random
-- cargo variants, runtime furniture respawning, or changes to other semis.
RVInterior.addInterior("Base.FordTranscontinentalTrailer", {25606, 13825, 0}, {0, 14, 0})
RVInterior.canEnterFromBack("Base.FordTranscontinentalTrailer", true)
