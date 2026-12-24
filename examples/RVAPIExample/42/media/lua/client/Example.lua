-- Optional external observer; no gameplay writes or idle polling.
Events.OnGameStart.Add(function()
    local api = NomadWheelsAPI
    if not api or not api.hasCapability("transitions.events") then return end
    api.on("NomadWheels.transition", "RVAPIExample.log", function(snapshot)
        print("[RVAPIExample] " .. snapshot.phase .. " // " .. snapshot.vehicleName)
    end)
end)
