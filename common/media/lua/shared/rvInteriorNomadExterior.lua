require 'rvInteriorShared'

-- Visual roof fitting only. Charging/power simulation is a separate feature.
RVInterior.initNomadSolar = function(_, part)
    part:setModelVisible('Panel', true)
end

-- Keep the original durable vehicle script as number 1. Each additional paint
-- has its own script and one fixed skin, so the spawner never randomizes it.
local variants = {
    {name='ANomadStepVan', texture='Vehicles/NW_ANomad_Shell'},
    {name='ANomadStepVan2', texture='Vehicles/NW_ANomad_Shell_2'},
    {name='ANomadStepVan3', texture='Vehicles/NW_ANomad_Shell_3'},
}
local built = {}
local function prepareNomad()
    local manager = getScriptManager()
    if not manager then return end
    local hasPack = manager:getVehicle('Base.85chevyStepVanTheCompleteRepair') ~= nil
    -- Native Load/Loaded are also used by the repair's existing conditional
    -- camper integration. All original part and animation assets stay external.
    -- Replace only this variant's installed rack visual. The inherited item,
    -- inventory capacity, access and install/remove rules stay intact. Keep
    -- explanations outside the string: direct Load does not strip comments.
    local body = [[{
        enabled = true,
        forcedColor = 0 0 1,
        template! = 85chevyStepVanStock,
        skin {
            texture = %s,
        }
        template = DAMNglobal,
        template = DAMN85chevyStepVanTheCompleteRepair,
        part STP85Roofrack {
            model Roofrack0 {
                file = NWNomadRoofrack,
            }
        }
        part NWNomadSolar {
            category = Other,
            model Panel {
                file = NWNomadSolar,
            }
            lua {
                init = RVInterior.initNomadSolar,
            }
        }
    }]]
    for _, variant in ipairs(variants) do
        if not built[variant.name] then
            local script = manager:getVehicle('Base.' .. variant.name)
            if script then
                if hasPack then
                    script:Load(variant.name, string.format(body, variant.texture))
                    script:Loaded()
                    built[variant.name] = true
                else
                    script:LoadCommonBlock('vehicle ' .. variant.name .. ' { enabled = false, }')
                end
            end
        end
    end
end
Events.OnGameBoot.Add(prepareNomad)
