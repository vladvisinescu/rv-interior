-- Existing cached rooms must expand without reallocation, container loss or rebuilds.
local init, load
Events = {
    OnLoadMapZones = {Add = function(f) init = f end},
    LoadGridsquare = {Add = function(f) load = f end},
}
ArrayList = {new = function() return {} end}
local client, server = false, false
function isClient() return client end
function isServer() return server end
local function list(rows)
    return {size = function() return #rows end, get = function(_, i) return rows[i + 1] end}
end
local defs, index, calculated = {}, {}, 0
local meta = {}
function meta:getRoomAt(x,y,z) return defs[x..','..y] end
function meta:getCellData(cx,cy)
    return {
        removeRoom = function(_, def) index[def] = nil end,
        addRoom = function(_, def, x,y)
            assert(x == cx*256 and y == cy*256)
            assert(def.rect.h == 13 and def.area == 39)
            index[def] = true
        end,
    }
end
function getWorld() return {getMetaGrid = function() return meta end} end
for c=0,4 do for r=0,4 do
    local x,y = 23400+c*60,13200+r*60
    local rect = {x=x,y=y,w=3,h=6}
    function rect:getX() return self.x end
    function rect:getY() return self.y end
    function rect:getW() return self.w end
    function rect:getH() return self.h end
    function rect:set(xx,yy,w,h) self.x,self.y,self.w,self.h=xx,yy,w,h end
    local def={rect=rect,ownership={owner='retained'},id='14355614654267411'}
    function def:getID() error('64-bit ID passed through a Lua number') end
    function def:getRects() return list({rect}) end
    function def:CalculateBounds() self.area=rect.w*rect.h end
    function def:getBuilding() return {CalculateBounds=function() calculated=calculated+1 end} end
    defs[(x+1)..','..y]=def
end end
local grid = {}
local additions, transmissions, removals = 0,0,0
local function object(sprite,kind,container)
    return {
        sprite=sprite, getSpriteName=function(self) return self.sprite end,
        getObjectName=function() return kind or 'IsoObject' end,
        getContainer=function() return container end,
        transmitCompleteItemToClients=function() transmissions=transmissions+1 end,
    }
end
local function square(x,y,z,objects,floor)
    local sq={x=x,y=y,z=z,objects=objects or {},floor=floor,data={}}
    function sq:getX() return self.x end
    function sq:getY() return self.y end
    function sq:getZ() return self.z end
    function sq:getObjects() return list(self.objects) end
    function sq:getModData() return self.data end
    function sq:getFloor() return self.floor end
    function sq:transmitRemoveItemFromSquare(o)
        for i=#self.objects,1,-1 do if self.objects[i]==o then table.remove(self.objects,i);removals=removals+1;return end end
        error('double removal')
    end
    function sq:AddTileObject(o) self.objects[#self.objects+1]=o;additions=additions+1 end
    function sq:addFloor(sprite)
        if self.floor then self:transmitRemoveItemFromSquare(self.floor) end
        self.floor=object(sprite);self:AddTileObject(self.floor);return self.floor
    end
    function sq:RecalcAllWithNeighbours() self.recalculated=true end
    grid[x..','..y..','..z]=sq
    return sq
end
function getCell() return {getOrCreateGridSquare=function(_,x,y,z)
    return grid[x..','..y..','..z] or square(x,y,z)
end} end
IsoObject={new=function(_,sprite) return object(sprite) end}
dofile('common/media/lua/shared/rvInteriorRoomRepairs.lua')
init();assert(calculated==25)
for _,def in pairs(defs) do assert(index[def] and def.area==39 and def.ownership.owner=='retained' and def.id=='14355614654267411') end
init();assert(calculated==50,'metadata must be repeatable without duplicate room definitions')

local container={item='kept',id='original'}
local crate=object('furniture_storage_02_16','IsoObject',container)
local actualDoor=object('f_rvinterior2_48','IsoDoor')
local light=object('lighting_indoor_01_1','IsoLightSwitch')
local north=square(23400,13200,0,{object('f_rvinterior2_48'),crate,actualDoor,light})
load(north)
assert(#north.objects==3 and north.objects[1]==crate and north.objects[2]==actualDoor and north.objects[3]==light)
assert(container.item=='kept' and container.id=='original')
local outside=square(100,100,0,{object('f_rvinterior2_48')});load(outside);assert(#outside.objects==1)
for id=43,55 do
    local panel=square(24000,12300,0,{object('f_rvinterior2_'..id)})
    load(panel);assert(#panel.objects==0,'north variant remains '..id)
end
local western=square(23401,13200,0,{object('f_rvinterior2_40')});load(western);assert(#western.objects==1)
local grass=object('blends_street_01_102')
local extension=square(23400,13206,0,{grass,object('f_rvinterior1_0'),object('f_rvinterior1_41'),object('overlay_grime_wall_01_1'),crate},grass)
load(extension)
assert(extension:getFloor():getSpriteName()=='floors_interior_tilesandwood_01_42')
assert(extension.data.rvInteriorSemiLayout==1 and extension.recalculated)
assert(grid['23400,13206,1']:getFloor():getSpriteName()=='floors_exterior_street_01_14')
assert(extension.objects[1]==crate,'cargo moved or removed')
local a,r=additions,removals;load(extension);assert(a==additions and r==removals,'duplicate upgrade')
-- Once upgraded, removing a wall or floor is a player edit, not a repair trigger.
extension.objects={crate};extension.floor=nil;load(extension);assert(not extension.floor and #extension.objects==1)
local customFloor=object('floors_interior_carpet_01_1')
local custom=square(23401,13209,0,{customFloor,crate},customFloor);load(custom);assert(custom.floor==customFloor)
local last=square(23403,13213,0,{});server=true;load(last);assert(transmissions==2 and #last.objects==2)
local untouched=square(23400,13207,0,{});client=true;load(untouched);assert(#untouched.objects==0 and not untouched.data.rvInteriorSemiLayout)
client=false
local neighbor=square(23404,13207,0,{});load(neighbor);assert(#neighbor.objects==0)
local roof=square(23400,13207,1,{});load(roof);assert(#roof.objects==0)
defs={};init() -- Missing map selection must not mutate unrelated metadata.
local absent=square(23400,13208,0,{});load(absent);assert(#absent.objects==0)
print('Room repairs preserve ownership, cargo, interactive doors, player edits and exact native IDs; server alone mutates geometry')
