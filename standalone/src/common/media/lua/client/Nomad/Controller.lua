-- During chunk loads 42.23.0 can evaluate a wall with no adjoining square.
if isServer() or isClient() then return end
local version = tostring(getCore():getVersion())
if version ~= "42.23.0" and version:sub(1,8) ~= "42.23.0 " then return end
require "ISUI/ISButtonPrompt"
local prompt = ISButtonPrompt
if not prompt or prompt.nomadWheelsGuard then return end
local native = prompt.testClimbThroughButtonAction
if not native then return end
function prompt:testClimbThroughButtonAction(direction)
    local actor = getSpecificPlayer(self.player)
    local tile = actor and actor:getCurrentSquare()
    if direction and tile and tile:getBuilding() and not tile:getAdjacentSquare(direction) then return end
    return native(self, direction)
end
prompt.nomadWheelsGuard = true
