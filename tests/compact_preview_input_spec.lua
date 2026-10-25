-- Reproduce a native console command: hiding the window alone leaves its text
-- entry consuming driving keys. Only that entry may release its own focus.
local source = 'tools/motorhome/native-smoke.lua'
local worldName = 'RVInteriorRepair_CompactCamper_20261025_Run26'
local activeEntry, consoleFocused, visible, speed
local unfocused, hidden, prepared, queued, directEntries = 0, 0, 0, 0, 0
local console, commandEntry, otherEntry = {}, {}, {}
local player, vehicle = {}, {}
local key = {}
function commandEntry:unfocus()
    unfocused = unfocused+1
    consoleFocused = false
    if activeEntry == self then activeEntry = nil end
end
function console:setVisible(value)
    -- Emulate native setVisible: it changes visibility without touching focus.
    assert(value == false and not consoleFocused, 'console hidden before its entry released focus')
    hidden = hidden+1
    visible = value
end
UIManager = { getDebugConsole=function() return console end }
Core = { UnfocusActiveTextEntryBox=function() error('unrelated UI focus must not be cleared') end }
getNumClassFields=function(object) assert(object == console); return 1 end
getClassField=function(object, index)
    assert(object == console and index == 0)
    return { getName=function() return 'commandLine' end }
end
getClassFieldVal=function(object, member)
    assert(object == console and member:getName() == 'commandLine')
    return commandEntry
end
function player:getVehicle() return nil end
function player:getInventory() return { AddItem=function(_, item) assert(item == key); return key end } end
function vehicle:getModData() return { nwCompactFixture=1 } end
function vehicle:repair() prepared=prepared+1 end
function vehicle:createVehicleKey() return key end
function vehicle:getPartCount() return 1 end
function vehicle:getPartByIndex(index)
    assert(index == 0)
    return { getDoor=function() return { setLocked=function(_, value) assert(not value) end } end }
end
function vehicle:enter() directEntries=directEntries+1; error('ordinary check bypassed normal entry') end
isClient=function() return false end
isServer=function() return false end
getWorld=function() return { getWorld=function() return worldName end } end
getPlayer=function() return player end
setGameSpeed=function(value) speed=value end
RVInterior = { getLoadedVehicles=function() return {vehicle} end }
local onGameStart
Events = { OnGameStart={Add=function(fn) onGameStart=fn end} }
package.loaded['Vehicles/ISUI/ISVehicleMenu'] = true
ISVehicleMenu = { onEnter=function(p, v, seat)
    assert(p == player and v == vehicle and seat == 0)
    assert(not consoleFocused and visible == false and speed == 1)
    queued=queued+1
end }
local originalPrint = print
print=function() end
dofile(source)
assert(onGameStart and prepared == 0 and hidden == 0, 'loading ran the fixture')

-- Native ProcessCommand focuses this entry before running the Lua command.
activeEntry, consoleFocused, visible, speed = commandEntry, true, true, 0
NWCompactReadyToDrive(1)
assert(not activeEntry and not consoleFocused and not visible and speed == 1)
assert(prepared == 1 and queued == 1 and directEntries == 0)
assert(unfocused == 1 and hidden == 1)

-- A stale focused flag on the hidden console must not unfocus another UI box.
activeEntry, consoleFocused, visible, speed = otherEntry, true, true, 0
NWCompactReadyToDrive(1)
assert(activeEntry == otherEntry and not consoleFocused and not visible and speed == 1)
assert(prepared == 2 and queued == 2 and unfocused == 2 and hidden == 2)

worldName = 'ProductionWorld'
activeEntry, consoleFocused, visible, speed = commandEntry, true, true, 0
local ok = pcall(NWCompactReadyToDrive, 1)
assert(not ok, 'fixture helper accepted an unrelated world')
assert(activeEntry == commandEntry and consoleFocused and visible and speed == 0)
assert(prepared == 2 and queued == 2 and unfocused == 2 and hidden == 2 and directEntries == 0)
print = originalPrint
print('Compact preview input: targeted console unfocus precedes hide, normal entry resumes, unrelated focus/world preserved')
