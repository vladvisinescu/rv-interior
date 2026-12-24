-- Exercise the emitted B42 registration file, independent of the Python builder.
package.path = "common/media/lua/shared/?.lua;" .. package.path
local definitions, sites
local native = {}
function native:addBasementDefinitions(map, rows)
    assert(map=="vehicle_interior_basements" and not definitions)
    definitions = rows
end
function native:addSpawnLocations(map, rows)
    assert(map=="vehicle_interior_basements" and not sites)
    sites = rows
end
Basements = {getAPIv1=function() return native end}
dofile("common/media/maps/vehicle_interior_basements/basements.lua")
local rooms=require "Nomad/Rooms"
local counts, book, unique, families = {}, {}, {}, 0
assert(#sites==925)
for _,site in ipairs(sites) do
    local id = site.choices[1]
    local shape = assert(definitions[id])
    local family, slot = rooms.locate(site.x+0.5,site.y+0.5,-1)
    assert(family.room==id and #site.choices==1)
    counts[id] = (counts[id] or 0) + 1
    assert(slot==counts[id] and rooms.claim(book,family,{})==slot)
    local address=rooms.address(family,slot)
    assert(address.x==site.x+family.door+0.5 and address.y==site.y+0.5)
    assert(shape.width==family.width+1 and shape.height==family.height+1)
    for x=-1,shape.width-1 do
        for y=-1,shape.height-1 do
            local wx, wy = site.x+x, site.y+y
            local owner, number = rooms.locate(wx+0.5,wy+0.5,-1)
            if x<0 or y<0 or x==family.width or y==family.height then
                assert(not owner, "wall or gap resolves to an interior")
            else
                local tile = wx .. "/" .. wy
                assert(not unique[tile] and owner==family and number==slot, tile)
                unique[tile]=true
            end
        end
    end
end
for id in pairs(definitions) do
    assert(counts[id]==25)
    families=families+1
end
assert(families==37 and book.sequence==925)
print("925 distinct claims match map sites, every floor tile and perimeter checked")
dofile("common/media/maps/vehicle_interior_basements/objects.lua")
assert(#objects==37)
for _,site in ipairs(sites) do
    local count=0
    local plan=rooms.locate(site.x,site.y,-1)
    for _,zone in ipairs(objects) do
        assert(zone.type=="NoPower" and zone.z==0)
        if zone.x<=site.x and zone.y<=site.y and zone.x+zone.width>=site.x+plan.width
            and zone.y+zone.height>=site.y+plan.height then count=count+1 end
    end
    assert(count==1)
end
print("Each room has exactly one mains power exclusion zone")
