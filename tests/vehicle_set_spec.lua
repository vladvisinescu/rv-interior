-- Exercise the hourly job with B42's Set contract (no indexed get method).
local hourly
local callbacks = {}
Events = {
    OnClientCommand = {Add = function() end},
    EveryHours = {Add = function(fn) hourly = fn end},
    OnTick = {Add = function(fn) callbacks[fn] = true end,
              Remove = function(fn) callbacks[fn] = nil end},
}
isClient = function() return false end
local data = {}
ModData = {
    exists = function(key) return data[key] ~= nil end,
    get = function(key) return data[key] end,
    add = function(key, value) data[key] = value end,
}
local loaded, snapshots, visited = {}, 0, 0
getCell = function() return {getVehicles = function() return {
    iterator = function()
        snapshots = snapshots + 1
        local i = 0
        return {hasNext = function() return i < #loaded end,
                next = function() i = i + 1; return loaded[i] end}
    end,
} end} end
RVInterior = nil
dofile('common/media/lua/shared/rvInteriorShared.lua')
dofile('common/media/lua/server/rvInteriorServer.lua')
for i = 1, 3 do
    loaded[i] = {
        getScript = function() return {getFullName = function() return 'Base.Unsupported' end} end,
        getVehicleTowing = function() visited = visited + 1; return nil end,
    }
end
local function tick(count)
    for _ = 1, count do
        local pending = {}
        for fn in pairs(callbacks) do pending[#pending + 1] = fn end
        for _, fn in ipairs(pending) do fn() end
    end
end
hourly()
tick(100)
assert(snapshots == 1 and visited == 3 and next(callbacks) == nil,
       'hourly job failed to process a native Set once and remove its callback')
loaded = {}
hourly()
tick(10)
assert(snapshots == 2 and visited == 3 and next(callbacks) == nil,
       'empty loaded set retained background work')
local failures = 0
loaded = {
    {getScript = function() failures = failures + 1; error('native failure') end},
    {getScript = function() return {getFullName = function() return 'Base.Unsupported' end} end,
     getVehicleTowing = function() visited = visited + 1 end},
}
hourly()
hourly()
assert(snapshots == 3, 'overlapping hour events created another snapshot/pass')
tick(100)
assert(failures == 1 and visited == 4 and next(callbacks) == nil,
       'failed vehicle blocked healthy work or leaked/repeated its callback')
hourly()
tick(100)
assert(failures == 2 and visited == 5 and next(callbacks) == nil,
       'completed failed pass prevented the next hour from running')
print('Build 42 loaded-vehicle Set and hourly cleanup regressions passed')
