-- Exercise the manual diagnostic against read-only game objects. This checks
-- callback ownership and observation, not native driving or physics behavior.
local source = 'tools/motorhome/native-driving-check.lua'
local WORLD = 'RVInteriorRepair_CompactCamper_20261025_Run26'
local now, worldName, scriptName = 1000, WORLD, 'Base.NWBlockCamperIvory'
local mutations, additions, removals, logs = 0, 0, 0, 0
local handlers, fields = {}, {}
local function mutate() mutations = mutations+1; error('game mutation attempted') end
local function readonly(methods)
    return setmetatable({}, {
        __index = function(_, key)
            if methods[key] then return methods[key] end
            if key:match('^[sS]et') or key == 'enter' or key == 'exit' or
                key == 'repair' or key == 'teleportTo' then return mutate end
        end,
        __newindex = mutate,
    })
end
local player, vehicle
local controls, controller = readonly({}), readonly({})
fields[controls] = { forward=false, backward=false, brake=false, shift=false, steering=0 }
fields[controller] = { clientControls=controls, engineForce=0, brakingForce=10,
    acceleratorOn=false, brakeOn=false }
local function newVehicle()
    return readonly({
        getScriptName=function() return scriptName end, getId=function() return 26 end,
        getSeat=function(_, p) assert(p == player); return 0 end,
        getCharacter=function(_, seat) assert(seat == 0); return player end,
        getController=function() return controller end,
        getEngineState=function() return 'Running' end,
        isOperational=function() return true end, isKeyboardControlled=function() return true end,
        getJoypad=function() return -1 end, getTransmissionNumberEnum=function() return 'N' end,
        getCurrentSpeedKmHour=function() return 0 end,
        getRemainingFuelPercentage=function() return 100 end, hasLiveBattery=function() return true end,
    })
end
local function newPlayer()
    return readonly({
        getVehicle=function() return vehicle end, isBlockMovement=function() return false end,
        getCurrentStateName=function() return 'PlayerInVehicleState' end,
        GetVariable=function(_, name)
            assert(name == 'bEnteringVehicle' or name == 'EnterAnimationFinished')
            return 'false'
        end,
    })
end
player, vehicle = newPlayer(), newVehicle()
local world = readonly({ getWorld=function() return worldName end })
getWorld=function() return world end
getPlayer=function() return player end
getTimestampMs=function() return now end
isClient=function() return false end
isServer=function() return false end
setGameSpeed, triggerEvent = mutate, mutate
UIManager = readonly({ getSpeedControls=function()
    return readonly({ getCurrentGameSpeed=function() return 0 end })
end })
getNumClassFields=function(object)
    local count = 0
    for _ in pairs(assert(fields[object], 'unexposed object')) do count=count+1 end
    return count
end
getClassField=function(object, index)
    local names = {}
    for name in pairs(assert(fields[object])) do names[#names+1]=name end
    table.sort(names)
    return readonly({ getName=function() return assert(names[index+1]) end })
end
getClassFieldVal=function(object, member) return fields[object][member:getName()] end
Events = { OnRenderTick = {
    Add=function(fn) assert(not handlers[fn]); handlers[fn]=true; additions=additions+1 end,
    Remove=function(fn) assert(handlers[fn]); handlers[fn]=nil; removals=removals+1 end,
} }
local originalPrint = print
print=function() logs=logs+1 end
local function render(at)
    now = at or now
    local callbacks = {}
    for fn in pairs(handlers) do callbacks[#callbacks+1]=fn end
    for _, fn in ipairs(callbacks) do fn() end
end
local function clean(probe)
    assert(not probe.running and next(handlers) == nil, 'monitor callback leaked')
end
dofile(source)
local probe = NWCompactDriveProbe
clean(probe); assert(additions == 0 and logs == 0, 'probe started on load')
worldName = 'ProductionWorld'
assert(probe.snapshot() == nil and not probe.start(1)); clean(probe)
worldName, scriptName = WORLD, 'Base.StepVan'
assert(not probe.start(1)); clean(probe)
scriptName = 'Base.NWBlockCamperIvory'
for _, seconds in ipairs({0,-1,21,math.huge}) do assert(not probe.start(seconds)) end
assert(not probe.start(0/0)); clean(probe)
local sample = assert(probe.snapshot())
assert(next(sample.errors) == nil, 'supported native getters were not observed')
assert(sample.paused and sample.gameSpeed == 0 and sample.seat == 0)
assert(sample.driverIsPlayer and sample.engineState == 'Running' and sample.transmission == 'N')
assert(sample.engineForce == 0 and sample.forward == false and sample.blockMovement == false)
assert(mutations == 0, 'snapshot modified a game object')

assert(probe.start(1))
for _=1,10 do render(1000) end
assert(#probe.samples == 1, 'render frequency escaped sample rate')
render(1249); assert(#probe.samples == 1)
render(1250); render(1500); render(1750); render(1999)
assert(#probe.samples == 4 and probe.running)
render(2000); clean(probe)
assert(probe.stopReason == 'wall-clock expiry', 'paused render deadline did not expire')
assert(not probe.stop(), 'expired stop was not idempotent')
assert(probe.start(10) and probe.stop() and not probe.stop()); clean(probe)

assert(probe.start(10)); player = newPlayer(); render(); clean(probe)
assert(probe.start(10)); vehicle = newVehicle(); render(); clean(probe)
assert(probe.start(10)); worldName = 'OtherWorld'; render(); clean(probe)
worldName = WORLD
assert(probe.start(10))
local previous = probe
dofile(source)
probe = NWCompactDriveProbe
clean(previous); clean(probe)
assert(probe ~= previous and not probe.stop(), 'reload retained the old monitor')

-- Missing optional native exposure degrades individual fields, not the probe.
UIManager, getClassFieldVal = nil, nil
sample = assert(probe.snapshot())
assert(sample.gameSpeed == 'unavailable' and sample.engineForce == 'unavailable')
assert(sample.errors.gameSpeed and sample.errors.engineForce and sample.engineState == 'Running')
assert(probe.start(.5)); render(2000); render(2500); clean(probe)
assert(additions == removals and mutations == 0, 'monitor changed the game or leaked a callback')
print = originalPrint
print('Compact driving probe: read-only snapshots, guards, bounded paused monitoring and lifecycle cleanup pass')
