require "rvInteriorShared"

-- KI5's C22, S13 and B16 templates put this test in the part's lua block.
-- B42 container access reads container.test instead. Keep the placeholder
-- container and passenger intact, but exclude it from storage access.
RVInterior.noPlaceholderStorage = function()
    return false
end

local function repairCamperContainers()
    local manager = getScriptManager()
    if not manager then return end
    for _, name in ipairs({
        "Trailer54FlyingCloud22", "Trailer87Scamp13", "Trailer61Bambi16",
    }) do
        local script = manager:getVehicle("Base." .. name)
        if script and script:getPartById("FakeSeat") then
            script:Load(name, [[{
                part FakeSeat {
                    container {
                        seat = DAMNFakeSeat,
                        test = RVInterior.noPlaceholderStorage,
                    }
                }
            }]])
        end
    end
end

Events.OnGameBoot.Add(repairCamperContainers)
