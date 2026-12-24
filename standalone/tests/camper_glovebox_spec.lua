-- Only real KI5 camper cabin parts should get the native key destination.
local boot, enabled, client, server
Events = {OnGameBoot={Add=function(f) boot=f end}}
function isClient() return client end
function isServer() return server end
function getActivatedMods()
    return {contains=function(_,id) return enabled and id=="KI5campers" end}
end
local scripts, queries, patched = {}, 0, {}
function getScriptManager()
    return {getVehicle=function(_,id) queries=queries+1; return scripts[id] end}
end
local function vehicle(id, modelCount, hasFloor)
    local box = modelCount and {getModelCount=function() return modelCount end}
    scripts[id] = {
        getPartById=function(_,part)
            if part=="GloveBox" then return box end
            if part=="KI5CRFloor" and hasFloor then return {} end
        end,
        Load=function(_,name,fragment)
            assert("Base."..name==id and not patched[id])
            assert(fragment:match("part%s+GloveBox%s*{%s*container%s*{%s*test%s*=%s*KI5CR%.ContainerAccess%.InnerStorage%s*,%s*}%s*}"))
            assert(not fragment:find("neverSpawnKey") and not fragment:find("itemType"))
            patched[id]=true
        end
    }
end
dofile("common/media/lua/client/Nomad/CamperGloveBox.lua")
boot()
enabled,client=true,true
boot()
client,server=false,true
boot()
assert(queries==0)
server=false
vehicle("Base.StepVan",1,true)
vehicle("Base.Trailer61Bambi16",0,true)
vehicle("Base.Trailer87Scamp13",1,false)
vehicle("Base.Trailer61Airflyte",nil,true)
vehicle("Base.Trailer61Astrodome",3,true)
boot()
assert(next(patched)=="Base.Trailer61Astrodome" and not next(patched,"Base.Trailer61Astrodome"))
patched={}
local count=0
for _,group in ipairs(require "common.media.lua.shared.Nomad.Registry") do
    for _,id in ipairs(group.scripts) do
        if id:match("^Base%.Trailer%d%d%u") then
            vehicle(id,1,true)
            count=count+1
        end
    end
end
boot()
assert(count==6)
for id in pairs(scripts) do assert((patched[id] or false)==(id~="Base.StepVan"),id) end
print("Camper glovebox scope, part guards and optional-pack isolation passed")
