-- A narrow controller prompt guard for the Build 42.23 unloaded-tile crash.
local source = 'common/media/lua/client/Nomad/Controller.lua'
local version, server, originalCalls, lastDirection, lastPrompt = '42.23.0', false, 0, nil, nil
local currentSquare, player, adjacent, building = nil, nil, nil, nil
local square = {
    getAdjacentSquare = function(_, direction)
        assert(direction == 'N' or direction == 'E')
        return adjacent
    end,
    getBuilding = function() return building end,
}
local actor = {getCurrentSquare = function() return currentSquare end}
function isClient() return false end
function isServer() return server end
function getCore() return {getVersion = function() return version end} end
function getSpecificPlayer(slot) assert(slot == 0); return player end
package.preload['ISUI/ISButtonPrompt'] = function() return true end
local function original(self, direction)
    originalCalls = originalCalls + 1
    lastDirection, lastPrompt = direction, self
    -- Preserve the observed engine fault: adjacent square in a building is dereferenced without a null check.
    if player and currentSquare and building and not adjacent then error('missing adjacent square') end
    return 'native result'
end
local function reset()
    ISButtonPrompt = {testClimbThroughButtonAction = original}
    originalCalls, lastDirection, lastPrompt = 0, nil, nil
    player, currentSquare, building, adjacent = actor, square, {}, nil
end
reset()
dofile(source)
local prompt = { player = 0 }
assert(ISButtonPrompt.testClimbThroughButtonAction(prompt, 'N') == nil)
assert(originalCalls == 0, 'Unsafe adjacent square reached the original function')
adjacent = {}
assert(ISButtonPrompt.testClimbThroughButtonAction(prompt, 'N') == 'native result')
assert(originalCalls == 1 and lastDirection == 'N' and lastPrompt == prompt,
    'Loaded tile should delegate to native behavior with original self and direction')
adjacent, building = nil, nil
assert(ISButtonPrompt.testClimbThroughButtonAction(prompt, 'E') == 'native result')
assert(originalCalls == 2, 'Non-building space should retain vanilla behavior')
player = nil
assert(ISButtonPrompt.testClimbThroughButtonAction(prompt, 'E') == 'native result')
player, currentSquare = actor, nil
assert(ISButtonPrompt.testClimbThroughButtonAction(prompt, 'N') == 'native result')
local guarded = ISButtonPrompt.testClimbThroughButtonAction
dofile(source)
assert(ISButtonPrompt.testClimbThroughButtonAction == guarded, 'Do not wrap twice')
reset(); version = '42.22.2'; dofile(source)
assert(ISButtonPrompt.testClimbThroughButtonAction == original, 'Do not change older versions')
reset(); version = '42.24.0'; dofile(source)
assert(ISButtonPrompt.testClimbThroughButtonAction == original, 'Do not change newer versions')
reset(); version = '42.23.0'; server = true; dofile(source)
assert(ISButtonPrompt.testClimbThroughButtonAction == original, 'Do not apply on dedicated server')
print('[NomadWheels test] Build 42.23 missing adjacent-square prompt guard passed')
