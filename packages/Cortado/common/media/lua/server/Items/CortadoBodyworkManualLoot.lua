-- Original Cortado manual: future procedural loot only, using vanilla tables.
require "Items/ProceduralDistributions"
local manual = "Base.CortadoBodyworkManual"
local shelves = { BookstoreMisc = 0.3, CrateMagazines = 0.3,
    MagazineRackMixed = 0.3, MechanicShelfBooks = 0.5, PostOfficeMagazines = 0.2 }
for name, weight in pairs(shelves) do
    local distribution = ProceduralDistributions.list[name]
    if distribution and distribution.items then
        local found = false
        for index = 1, #distribution.items, 2 do
            if distribution.items[index] == manual then found = true; break end
        end
        if not found then
            table.insert(distribution.items, manual)
            table.insert(distribution.items, weight)
        end
    end
end
