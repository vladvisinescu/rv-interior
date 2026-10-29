-- Exercise the registered menus and their existing actions after adding artwork.
package.path = 'common/media/lua/shared/?.lua;' .. package.path
local hooks = {}
Events = setmetatable({}, {__index = function(t, key)
    local event = {Add = function(fn) hooks[key] = hooks[key] or {}; table.insert(hooks[key], fn) end}
    rawset(t, key, event); return event
end})
isServer = function() return false end
getText = function(key) return key end
getTexture = function(path)
    local file = assert(io.open('common/' .. path, 'rb'), 'Missing menu texture: ' .. path)
    file:close(); return path
end
Keyboard = {KEY_NONE = 0}
ISVehicleMenu = {showRadialMenu = function() end, showRadialMenuOutside = function() end}
local inside, admin, vehicle = true, true, nil
local player = {sitting = true}
function player:isSitOnGround() return self.sitting end
function player:setSitOnGround(value) self.sitting = value end
function player:getOnlineID() return 101 end
function player:getPlayerNum() return 0 end
getSpecificPlayer = function(slot) assert(slot == 0); return player end
isAdmin = function() return admin end
isDebugEnabled = function() return false end
ISVehicleMenu.getVehicleToInteractWith = function() return vehicle end
local commands = {}
sendClientCommand = function(...) commands[#commands+1] = {...} end
dofile('common/media/lua/client/rvInteriorClient.lua')
RVInterior.playerInsideInterior = function() return inside end
RVInterior.hasInteriorParameters = function(name) return name == 'Base.MenuTest' end
dofile('common/media/lua/client/rvInteriorClientAdminMenu.lua')
local function context()
    return {options = {}, addOption = function(self, name, target, callback, actor)
        local option = {name = name, target = target, callback = callback, actor = actor}
        self.options[#self.options+1] = option; return option
    end, addSubMenu = function(_, parent, child) parent.subMenu = child end}
end
ISContextMenu = {getNew = function() return context() end}
local function menu()
    local result = context()
    result:addOption('Other mod action', {})
    local objects = {}
    for _, fn in ipairs(hooks.OnFillWorldObjectContextMenu) do fn(0, result, objects) end
    assert(#commands == 0, 'Opening menus executed a gameplay/admin action')
    return result, objects
end
for _, fn in ipairs(hooks.OnGameBoot) do fn() end
local root = menu()
assert(#root.options == 3 and root.options[1].name == 'Other mod action')
local exit = root.options[2]
assert(exit.iconTexture == 'media/textures/rvInteriorExit.png' and exit.target == player)
exit.callback(exit.target)
assert(not player.sitting and #commands == 1)
assert(commands[1][1] == player and commands[1][2] == 'RVInterior'
    and commands[1][3] == 'clientStartExitInterior')
commands = {}
inside, admin = false, false
root = menu()
assert(#root.options == 1, 'Outside/unprivileged menu gained exit/admin actions')
admin = true
vehicle = {getId = function() return 42 end,
    getScript = function() return {getFullName = function() return 'Base.MenuTest' end} end}
local objects
root, objects = menu()
local tools = root.options[2]
assert(tools.iconTexture == 'media/textures/rvInteriorTools.png')
local options = tools.subMenu.options
assert(#options == 4)
for i, stem in ipairs({'RoomNumber', 'Teleport', 'Assign', 'Reset'}) do
    assert(options[i].iconTexture == 'media/textures/rvInterior' .. stem .. '.png')
    assert(options[i].target == objects and options[i].actor == player)
end
for i, command in ipairs({'clientGetAssignedNumber', 'clientPromptTeleport', 'clientPromptAssignedNumber'}) do
    options[i].callback(options[i].target, options[i].actor)
    local sent = commands[#commands]
    assert(sent[1] == 'RVInteriorAdmin' and sent[2] == command)
    assert(sent[3].vehicleId == 42 and sent[3].playerId == 101)
end
commands = {}
Core = {getInstance = function() return {
    getScreenWidth = function() return 1280 end, getScreenHeight = function() return 800 end} end}
JoypadState = {players = {}}
local confirm
ISModalDialog = {new = function(_, _, _, _, _, _, _, _, closure)
    confirm = closure
    return {initialise = function() end, addToUIManager = function() end}
end}
options[4].callback(options[4].target, options[4].actor)
assert(#commands == 0 and confirm, 'Reset bypassed its existing confirmation')
confirm(nil, {internal = 'NO'})
assert(#commands == 0)
confirm(nil, {internal = 'YES'})
assert(#commands == 1 and commands[1][2] == 'clientResetVehicle')
assert(commands[1][3].vehicleId == 42 and commands[1][3].playerId == 101)
print('Menu artwork preserves exit eligibility, admin access, callback routing, other actions and reset confirmation')
