-- Optional external observer; no gameplay writes or idle polling.
Events.OnGameStart.Add(function()
    local api = RVInteriorAPI
    if not api or not api.hasCapability("transitions.events") then return end
    api.on("RVInterior.transition", "RVAPIExample.log", function(snapshot)
        print("[RVAPIExample] " .. snapshot.phase .. " // " .. snapshot.vehicleName)
    end)
end)
