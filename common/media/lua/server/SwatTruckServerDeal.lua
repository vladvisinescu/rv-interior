local vehicleName = "Base.87macktruckswat"

RVInterior.addInterior(vehicleName, { 23701, 12900, 0 }, {0, 14, 0})

local sharedVehicles = {
    "Base.93FL70swat"
}

for i=1,#sharedVehicles do
    RVInterior.shareInterior(sharedVehicles[i], vehicleName)
end

-- KI5 B42 identities share the existing room pool; native vehicle parts stay unchanged.
RVInterior.shareInterior("Base.87fordF700bank", vehicleName)
RVInterior.canEnterFromBack("Base.87fordF700bank", true)
RVInterior.shareInterior("Base.87fordF700swat", vehicleName)
RVInterior.canEnterFromBack("Base.87fordF700swat", true)
