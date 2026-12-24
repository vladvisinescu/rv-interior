isClient=function() return false end
isServer=isClient
package.loaded["Items/Distributions"]=true
Distributions={}
dofile("common/media/lua/server/Nomad/Stock.lua")
local total, kits=0,{}
for _, plan in ipairs(dofile("common/media/lua/shared/Nomad/Registry.lua")) do
    if plan.room~="nomad_workshop" and plan.room~="nomad_repair" then
        local crate=assert(Distributions[1][plan.room]).crate
        assert(crate.rolls==2 and #crate.items==8)
        local sorted={}
        for i=1,8,2 do sorted[#sorted+1]=crate.items[i] end
        table.sort(sorted)
        local key=table.concat(sorted,",")
        assert(not kits[key],plan.room)
        kits[key]=true
        total=total+1
    end
end
assert(total==35)
print("All 35 additional room types have distinct native loot tables")
