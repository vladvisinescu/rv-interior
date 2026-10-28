-- Appended to the exact-world-guarded existing development helpers only.
-- B's historical fixture repair/loadout/startup is deliberately not included.
require 'Vehicles/ISUI/ISVehiclePartMenu'
require 'Vehicles/ISUI/ISVehicleMenu'
local function refreshFixtures()
 assert(not N.pending and not N.running and not RVInteriorAPI.getPlayerContext(getPlayer()),'Finish the room sequence first')
 B.vehicles=N.vehicles
 for index=1,8 do assert(B.vehicles[index] and B.vehicles[index]:getPartCount()==37,'Current exterior fixture unavailable')end
end
function B.integrationDoors()
 refreshFixtures()
 local plan={}
 for index=1,8 do for _,id in ipairs(doors) do
  assert(not B.vehicles[index]:getPartById(id):getDoor():isOpen(),'Start from closed reviewed fixture leaves')
  plan[#plan+1]={index,'open',id};plan[#plan+1]={index,'close',id}
 end end
 B.run(plan,'INTEGRATED_ALL_DOORS')
end
function B.integrationGuardRemove(index)
 refreshFixtures()
 assert(index==3 or index==4 or index==7 or index==8,'Armored fixture required')
 local plan={};for _,id in ipairs({'WindowFrontLeft','WindowFrontRight','Windshield'})do plan[#plan+1]={index,'remove',id}end
 B.run(plan,'INTEGRATED_GUARD_REMOVE_'..index)
end
function B.integrationGuardRefit(index)
 refreshFixtures()
 assert(index==3 or index==4 or index==7 or index==8,'Armored fixture required')
 local plan={};for _,id in ipairs({'Windshield','WindowFrontLeft','WindowFrontRight'})do plan[#plan+1]={index,'install',id}end
 B.run(plan,'INTEGRATED_GUARD_REFIT_'..index)
end
Events.OnGameStart.Add(function()
local started=getTimestampMs();local ready
ready=function()
 if getTimestampMs()-started>45000 then Events.OnRenderTick.Remove(ready);log('FAIL','Integrated fixture readiness timeout');return end
 if not N.vehicles[8] then return end
 Events.OnRenderTick.Remove(ready);B.vehicles=N.vehicles
 for index,v in ipairs(B.vehicles)do assert(v:getPartCount()==37);log('INTEGRATED_LOADED',index,v:getScriptName(),v:getPartCount())end
 assert(not getPlayer():isMechanicsCheat() and not getPlayer():isTimedActionInstant() and not ISVehicleMechanics.cheat)
 log('INTEGRATED_READY','Existing owned fixtures/keys/tools/skills only; no new repair, stock or cargo')
end
Events.OnRenderTick.Add(ready)
end)
NWNomadBodywork=B
