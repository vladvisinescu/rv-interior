local vehicleName = "Base.Trailercamperscamp"

RVInterior.addInterior(vehicleName, { 22501, 12004, 0 }, {-1, 11, 0})

local function migrateTrailerCampersCamp()
    if getWorld():getGameMode() ~= "Multiplayer" then
        if getGameTime():getModData().trailercampernum then
            -- Migrate old single player data
            local player = getPlayer()
            RVInterior.migrateSinglePlayer(vehicleName, getGameTime():getModData().trailercampernum,
                    player:getModData().trailercamperpos)
            RVInterior.addVehicleInteriorInstanceAlias(vehicleName, "carishousenum")
        end
    elseif isServer() then
        if getGameTime():getModData().servertrailercampernum then
            -- Migrate old multiplayer data
            RVInterior.migrateMultiPlayer(vehicleName, getGameTime():getModData().servertrailercampernum,
                    getGameTime():getModData().servertrailercamper)
            RVInterior.addVehicleInteriorInstanceAlias(vehicleName, "servertrailercampernum")
        end
    end
end

Events.OnGameStart.Add(migrateTrailerCampersCamp)
Events.OnServerStarted.Add(migrateTrailerCampersCamp)

-- KI5 B42 identities share the existing room pool; native vehicle parts stay unchanged.
RVInterior.shareInterior("Base.Trailer87Scamp13", vehicleName)
RVInterior.shareInterior("Base.Trailer87Scamp16", vehicleName)

-- All equipped/stock editions use the furnished pool; ownership stays per vehicle.
require 'rvInteriorCortadoFamily'
for scriptName in pairs(RVInteriorCortadoFamily) do
    RVInterior.shareInterior(scriptName, vehicleName)
    RVInterior.canEnterFromBack(scriptName, true)
    RVInterior.interior[scriptName].requiredLayout = "L026"
end
