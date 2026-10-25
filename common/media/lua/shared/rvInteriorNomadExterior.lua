require 'rvInteriorShared'

-- Visual roof fitting only. Charging/power simulation is a separate feature.
RVInterior.initNomadSolar = function(_, part)
    part:setModelVisible('Panel', true)
end

local built = false
local function prepareNomad()
    if built then return end
    local manager = getScriptManager()
    if not manager then return end
    local script = manager:getVehicle('Base.ANomadStepVan')
    if not script then return end
    if not manager:getVehicle('Base.85chevyStepVanTheCompleteRepair') then
        script:LoadCommonBlock('vehicle ANomadStepVan { enabled = false, }')
        return
    end
    -- Native Load/Loaded are also used by the repair's existing conditional
    -- camper integration. All original part and animation assets stay external.
    script:Load('ANomadStepVan', [[{
        enabled = true,
        forcedColor = 0 0 1,
        template! = 85chevyStepVanStock,
        skin {
            texture = Vehicles/NW_ANomad_Shell,
        }
        template = DAMNglobal,
        template = DAMN85chevyStepVanTheCompleteRepair,
        /* Replace only this variant's installed rack visual. The inherited
           item, inventory capacity, access and install/remove rules stay intact. */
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
    }]])
    script:Loaded()
    built = true
end
Events.OnGameBoot.Add(prepareNomad)
