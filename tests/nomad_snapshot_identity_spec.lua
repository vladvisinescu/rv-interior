local identity=dofile('tools/motorhome/interiors/item_identity.lua')
local original='Base.Mov_FlagUSALarge'
local alias='Base.location_military_knox_01_8'
local sprite='location_military_knox_01_8'
for _,kind in ipairs({original,alias}) do
 local normalized,recognized=identity(kind,sprite,true)
 assert(normalized==alias and recognized)
 assert(identity(kind,sprite,false)==kind,'Normalized a non-moveable item')
 assert(identity(kind,sprite,true,'Base.CustomItem')==kind,'Normalized custom-item moveable')
 assert(identity(kind,'',true)==kind and identity(kind,nil,true)==kind)
 assert(identity(kind,'location_military_knox_01_9',true)~=normalized,'A changed world sprite retained identity')
end
for _,kind in ipairs({'Base.Pencil','Base.Mov_FlagUSA','Other.Mov_FlagUSALarge','Base.location_military_knox_01_9'}) do
 local normalized,recognized=identity(kind,sprite,false)
 assert(normalized==kind and not recognized,'Broadened the exact native alias exception')
end
assert(identity('Other.Mov_FlagUSALarge',sprite,true)=='Other.'..sprite,'Lost native module identity')
print('Nomad snapshot: native non-custom moveable load identity; different sprites/modules/classes/custom items remain distinct')
