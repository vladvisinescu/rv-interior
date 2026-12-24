-- Build 42.23 puts keys in a part named GloveBox without checking its container.
-- The KI5 camper scripts use this part for the cabin model alone. Merge just
-- the container block before vehicles are built, keeping the model and creator.
local campers = {
    "Trailer54FlyingCloud22", "Trailer61Bambi16", "Trailer61Airflyte",
    "Trailer61Astrodome", "Trailer87Scamp13", "Trailer87Scamp16",
}

local function prepareCampers()
    if isClient() or isServer() or not getActivatedMods():contains("KI5campers") then return end
    local scripts = getScriptManager()
    for _, name in ipairs(campers) do
        local script = scripts:getVehicle("Base." .. name)
        local box = script and script:getPartById("GloveBox")
        if box and box:getModelCount() > 0 and script:getPartById("KI5CRFloor") then
            script:Load(name, [[{
                part GloveBox {
                    container {
                        test = KI5CR.ContainerAccess.InnerStorage,
                    }
                }
            }]])
        end
    end
end

Events.OnGameBoot.Add(prepareCampers)
