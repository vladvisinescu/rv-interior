-- Rendering is local and reapplied by native lifecycle events, never a tick loop.
local function fixture(server)
    local hooks = {}
    Events = setmetatable({}, {__index = function(t, name)
        hooks[name] = {}
        local e = {Add = function(f) hooks[name][#hooks[name] + 1] = f end}
        t[name] = e
        return e
    end})
    isServer = function() return server end
    FBORenderChunk = {DIRTY_REDRAW = 64}
    instanceof = function(o, name) return o.kind == name end
    RVInterior = nil
    dofile('common/media/lua/shared/rvInteriorShared.lua')
    dofile('common/media/lua/server/TrailerSemiServerDeal.lua')
    dofile('common/media/lua/server/VanChevyServerDeal.lua')
    dofile('common/media/lua/client/rvInteriorGeneratorVisuals.lua')
    return function(name, argument)
        for _, hook in ipairs(hooks[name] or {}) do hook(argument) end
    end, hooks
end

local function square(x, y, z, objects)
    local s = {}
    function s:getX() return x end
    function s:getY() return y end
    function s:getZ() return z end
    function s:getObjects() return {
        size = function() return #objects end,
        get = function(_, i) return objects[i + 1] end,
    } end
    for _, o in ipairs(objects) do o.square = s end
    return s
end

local function object(kind)
    local o = {kind = kind or 'IsoGenerator', rendered = true, redraws = 0,
        fuel = 6.5, connected = true, activated = true, condition = 83,
        sprite = 'appliances_misc_01_0', data = {totalPowerDraw = 0.42}}
    function o:getSquare() return self.square end
    function o:getDoRender() return self.rendered end
    function o:setDoRender(value) self.rendered = value end
    function o:invalidateRenderChunkLevel(flag)
        assert(flag == FBORenderChunk.DIRTY_REDRAW)
        self.redraws = self.redraws + 1
    end
    return o
end

local fire, hooks = fixture(false)
fire('OnLoadMapZones')
for _, pool in ipairs({'Base.Trailersemi', 'Base.chevystepvan', 'Base.85chevyStepVanTheCompleteRepair'}) do
    for instance = 1, 25 do
        local c = RVInterior.getGeneratorCoordinates(pool, instance)
        local generator, cargo = object(), object('IsoObject')
        local s = square(c.x, c.y, c.z, {generator, cargo})
        fire('LoadGridsquare', s)
        assert(not generator.rendered and cargo.rendered and generator.redraws == 1)
        assert(generator.fuel == 6.5 and generator.connected and generator.activated and generator.condition == 83)
        assert(generator.sprite == 'appliances_misc_01_0' and generator.data.totalPowerDraw == 0.42)
        fire('LoadGridsquare', s)
        fire('OnObjectAdded', generator)
        assert(generator.redraws == 1, 'repeat events invalidated unchanged render cache')

        -- A cold reload reconstructs default visibility; the load event hides it.
        local reloaded = object()
        fire('LoadGridsquare', square(c.x, c.y, c.z, {reloaded}))
        assert(not reloaded.rendered)
        -- Multiplayer can deliver a newly created generator after square loading.
        local added = object()
        square(c.x, c.y, c.z, {added})
        fire('OnObjectAdded', added)
        assert(not added.rendered and added.redraws == 1)
        for _, delta in ipairs({{1,0,0}, {0,1,0}, {0,0,1}}) do
            local ordinary = object()
            local elsewhere = square(c.x + delta[1], c.y + delta[2], c.z + delta[3], {ordinary})
            fire('LoadGridsquare', elsewhere)
            fire('OnObjectAdded', ordinary)
            assert(ordinary.rendered and ordinary.redraws == 0, 'hid a generator outside the reserved tile')
        end
    end
end
local ordinary = object()
fire('LoadGridsquare', square(7137,6088,0,{ordinary}))
fire('OnObjectAdded', ordinary)
fire('OnObjectAdded', nil)
fire('OnObjectAdded', object()) -- Object not placed in the world yet.
assert(ordinary.rendered)
assert(not hooks.OnTick and not hooks.OnPlayerUpdate, 'hiding registered recurring work')
-- Refresh the lookup for another world without retaining old registrations.
RVInterior.interior = {}
fire('OnLoadMapZones')
local retired = object()
fire('LoadGridsquare', square(23401,13214,0,{retired}))
assert(retired.rendered)
fire, hooks = fixture(true)
RVInterior.hideInteriorGenerator({}) -- Dedicated server performs no visual calls.
assert(not next(hooks), 'dedicated server registered presentation callbacks')
print('Reserved generator hiding covers SP/load/MP object delivery, all 25 semi/Step-Van slots and unchanged ordinary generators')
