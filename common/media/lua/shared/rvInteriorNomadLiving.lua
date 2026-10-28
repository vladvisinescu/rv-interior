require "rvInteriorShared"
-- New original vehicle IDs only; prior pools/allocations remain untouched.
local function registerNomadHomes()
if not RVInterior.interior["Base.NWNomadCompactIvory"] then
    RVInterior.addInterior("Base.NWNomadCompactIvory", {27397, 13825, 0}, {3, 7, 0})
else
    local p = RVInterior.getInteriorParameters("Base.NWNomadCompactIvory")
    local entry, generator = {27397, 13825, 0}, {3, 7, 0}
    for axis = 1, 3 do assert(p.entryPoint[axis] == entry[axis] and p.generatorOffset[axis] == generator[axis], "Nomad room remap requires a migration") end
end
RVInterior.canEnterFromBack("Base.NWNomadCompactIvory", true)
if not RVInterior.interior["Base.NWNomadCompactForest"] then RVInterior.shareInterior("Base.NWNomadCompactForest", "Base.NWNomadCompactIvory") else assert(RVInterior.getVehicleName("Base.NWNomadCompactForest") == "Base.NWNomadCompactIvory", "Nomad alias changed") end
RVInterior.canEnterFromBack("Base.NWNomadCompactForest", true)
if not RVInterior.interior["Base.NWNomadCompactIvoryArmored"] then RVInterior.shareInterior("Base.NWNomadCompactIvoryArmored", "Base.NWNomadCompactIvory") else assert(RVInterior.getVehicleName("Base.NWNomadCompactIvoryArmored") == "Base.NWNomadCompactIvory", "Nomad alias changed") end
RVInterior.canEnterFromBack("Base.NWNomadCompactIvoryArmored", true)
if not RVInterior.interior["Base.NWNomadCompactForestArmored"] then RVInterior.shareInterior("Base.NWNomadCompactForestArmored", "Base.NWNomadCompactIvory") else assert(RVInterior.getVehicleName("Base.NWNomadCompactForestArmored") == "Base.NWNomadCompactIvory", "Nomad alias changed") end
RVInterior.canEnterFromBack("Base.NWNomadCompactForestArmored", true)
if not RVInterior.interior["Base.NWNomadMotorhomeIvory"] then
    RVInterior.addInterior("Base.NWNomadMotorhomeIvory", {28421, 13825, 0}, {3, 10, 0})
else
    local p = RVInterior.getInteriorParameters("Base.NWNomadMotorhomeIvory")
    local entry, generator = {28421, 13825, 0}, {3, 10, 0}
    for axis = 1, 3 do assert(p.entryPoint[axis] == entry[axis] and p.generatorOffset[axis] == generator[axis], "Nomad room remap requires a migration") end
end
RVInterior.canEnterFromBack("Base.NWNomadMotorhomeIvory", true)
if not RVInterior.interior["Base.NWNomadMotorhomeForest"] then RVInterior.shareInterior("Base.NWNomadMotorhomeForest", "Base.NWNomadMotorhomeIvory") else assert(RVInterior.getVehicleName("Base.NWNomadMotorhomeForest") == "Base.NWNomadMotorhomeIvory", "Nomad alias changed") end
RVInterior.canEnterFromBack("Base.NWNomadMotorhomeForest", true)
if not RVInterior.interior["Base.NWNomadMotorhomeIvoryArmored"] then RVInterior.shareInterior("Base.NWNomadMotorhomeIvoryArmored", "Base.NWNomadMotorhomeIvory") else assert(RVInterior.getVehicleName("Base.NWNomadMotorhomeIvoryArmored") == "Base.NWNomadMotorhomeIvory", "Nomad alias changed") end
RVInterior.canEnterFromBack("Base.NWNomadMotorhomeIvoryArmored", true)
if not RVInterior.interior["Base.NWNomadMotorhomeForestArmored"] then RVInterior.shareInterior("Base.NWNomadMotorhomeForestArmored", "Base.NWNomadMotorhomeIvory") else assert(RVInterior.getVehicleName("Base.NWNomadMotorhomeForestArmored") == "Base.NWNomadMotorhomeIvory", "Nomad alias changed") end
RVInterior.canEnterFromBack("Base.NWNomadMotorhomeForestArmored", true)
end
Events.OnGameBoot.Add(registerNomadHomes)
