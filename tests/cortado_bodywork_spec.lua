-- Future-loot integration must be idempotent and leave unrelated tables alone.
local tables={
 BookstoreMisc={items={'Base.Book',7}},
 CrateMagazines={items={'Base.Magazine',2}},
 MechanicShelfBooks={items={'Base.MechanicMag1',3}},
 Unrelated={items={'Base.SheetMetal',9}},
}
ProceduralDistributions={list=tables}
local originalRequire=require
require=function(name)
 if name=='Items/ProceduralDistributions' then return end
 return originalRequire(name)
end
local file='packages/Cortado/common/media/lua/server/Items/CortadoBodyworkManualLoot.lua'
dofile(file);dofile(file)
for name,expected in pairs({BookstoreMisc=7,CrateMagazines=2,MechanicShelfBooks=3}) do
 local items=tables[name].items
 assert(#items==4 and items[2]==expected and items[3]=='Base.CortadoBodyworkManual')
 assert(type(items[4])=='number' and items[4]>0 and items[4]<=3)
end
assert(#tables.Unrelated.items==2 and tables.Unrelated.items[2]==9)
assert(tables.MagazineRackMixed==nil and tables.PostOfficeMagazines==nil,'Missing vanilla tables were invented')
print('Cortado manual loot: single insertion, existing weights preserved, missing/unrelated tables untouched')
