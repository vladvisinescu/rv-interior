-- Menu time must not exhaust a world-owned inspection timer. No native game.
package.preload['Vehicles/ISUI/ISVehiclePartMenu']=function()return {}end
package.preload['Vehicles/ISUI/ISVehicleMenu']=function()return {}end
local start,render,removed;local now=0;local records={}
Events={OnGameStart={Add=function(f)assert(not start);start=f end},OnRenderTick={
 Add=function(f)assert(not render);render=f end,
 Remove=function(f)assert(f==render);removed=true end}}
getTimestampMs=function()return now end
log=function(...)records[#records+1]={...}end
B={};N={vehicles={}};ISVehicleMechanics={cheat=false}
getPlayer=function()return {isMechanicsCheat=function()return false end,isTimedActionInstant=function()return false end}end
RVInteriorAPI={getPlayerContext=function()return nil end}
dofile('tools/motorhome/interiors/integrated-inspection.lua')
assert(start and not render and #records==0)
now=120000 -- Deliberately spend two minutes at the menu.
assert(not render and #records==0,'Menu time started a native fixture timeout')
start();assert(render)
now=120100;render();assert(not removed and #records==0,'Unloaded fixtures were accepted')
for i=1,8 do N.vehicles[i]={getPartCount=function()return 37 end,getScriptName=function()return 'Fixture'..i end}end
render();assert(removed and #records==9 and records[9][1]=='INTEGRATED_READY')
N.pending=true
assert(not pcall(B.integrationDoors),'An inspection started during a room transition')
N.pending=nil;N.running=true
assert(not pcall(B.integrationGuardRemove,3),'An inspection started during a room workflow')
print('Nomad inspection lifecycle: menu time excluded, loaded-world readiness and room-workflow exclusion pass')
