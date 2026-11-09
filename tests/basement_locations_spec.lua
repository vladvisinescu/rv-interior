-- Fresh-world destinations must agree with the native map on both floors.
dofile("common/media/lua/shared/rvInteriorShared.lua")
dofile("common/media/lua/shared/rvInteriorBasementLocations.lua")
RVInterior.addInterior("Base.StepVan", {24300, 13200, 0}, {0, 13, 0})
RVInterior.addInterior("Base.DoubleDeckerBus", {24302, 12007, 0}, {-1, 8, 0})
RVInterior.shareInterior("Test.StepVanAlias", "Base.StepVan")

local map = "vehicle_interior;Muldraugh, KY"
function getWorld() return {getMap = function() return map end} end
assert(not RVInterior.isInteriorMapSelected(), "old world opened basement entry")
map = "Muldraugh, KY;vehicle_interior_basements"
assert(RVInterior.isInteriorMapSelected(), "basement map missing in a new map chain")

local entry = RVInterior.getInteriorCoordinates("Test.StepVanAlias", 25)
assert(entry.x == 24540 and entry.y == 13440 and entry.z == -1)
local generator = RVInterior.getGeneratorCoordinates("Base.StepVan", 25)
assert(generator.x == entry.x + 2 and generator.y == entry.y and generator.z == -1)
local player = {
    getX = function(self) return self.x end,
    getY = function(self) return self.y end,
    getZ = function(self) return self.z end,
    x = entry.x, y = entry.y, z = 0,
}
assert(not RVInterior.calculatePlayerInteriorInstance(player), "roof recognized as a vehicle room")
assert(not RVInterior.calculatePlayerInteriorInstance(player, "Test.StepVanAlias"))
player.z = -1
assert(RVInterior.calculatePlayerInteriorInstance(player).interiorInstance == 25)

entry = RVInterior.getInteriorCoordinates("Base.DoubleDeckerBus", 1)
assert(entry.z == -2)
player.x, player.y, player.z = entry.x, entry.y, entry.z
assert(RVInterior.calculatePlayerInteriorInstance(player).vehicleName == "Base.DoubleDeckerBus")
player.z = -1
assert(RVInterior.calculatePlayerInteriorInstance(player).interiorInstance == 1, "upper deck lost room ownership")
player.z = 0
assert(not RVInterior.calculatePlayerInteriorInstance(player))
print("Basement locations: fresh-world map guard, alias and generator coordinates, two decks and roof exclusion pass")
