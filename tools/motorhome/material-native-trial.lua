-- Development-only, exact disposable Mac world. Never copy into a release.
if isClient() or isServer() then return end
local REFINEMENT=getWorld():getWorld()=='RVInteriorRepair_MotorhomeRefinement_20261027_Run43'
local CONTACT=getWorld():getWorld()=='RVInteriorRepair_MotorhomeContact_20261027_Run44'
local WORLD=CONTACT and 'RVInteriorRepair_MotorhomeContact_20261027_Run44' or
 (REFINEMENT and 'RVInteriorRepair_MotorhomeRefinement_20261027_Run43' or 'RVInteriorRepair_MotorhomeMaterials_20261026_Run42')
local D={index=1,night=false,lights=false}
local names={'NWNomadCompactIvory','NWNomadCompactForest','NWNomadCompactIvoryArmored','NWNomadCompactForestArmored',
 'NWNomadMotorhomeIvory','NWNomadMotorhomeForest','NWNomadMotorhomeIvoryArmored','NWNomadMotorhomeForestArmored',
 'NWMaterialReferenceCompact','NWMaterialReferenceMotorhome'}
local positions={{10809,9923},{10813,9923},{10812,9933},{10816,9933},
 {10815,9943},{10819,9943},{10818,9953},{10822,9953},{10808,9933},{10814,9953}}
if REFINEMENT then
 table.remove(names,10);table.remove(names,9)
 table.remove(positions,10);table.remove(positions,9)
end
local function log(...) print('NWMATERIAL\t'..table.concat({...},'\t')) end
local function guard() assert(getWorld():getWorld()==WORLD,'Wrong disposable world') end
local function console(show)
 local c=UIManager.getDebugConsole();if not c then return end
 if not show then
  for i=0,getNumClassFields(c)-1 do
   local field=getClassField(c,i)
   if field:getName()=='commandLine' then getClassFieldVal(c,field):unfocus();break end
  end
 end
 c:setVisible(show)
end
function D.scene()
 guard();local v=assert(D.vehicles[D.index]);local p=getPlayer()
 if p:getVehicle() then p:getVehicle():exit(p) end
 p:teleportTo(v:getX()+2.4,v:getY()+1,0)
 getGameTime():setTimeOfDay(D.night and 0 or 12);v:setHeadlightsOn(D.lights)
 if D.settle then Events.OnRenderTick.Remove(D.settle) end
 local start=getTimestampMs();local stable
 D.settle=function()
  local c=getClimateManager();local now=getTimestampMs()
  local ready=(D.night and c:getNightStrength()>.8 and c:getDayLightStrength()<.2) or
    (not D.night and c:getDayLightStrength()>.7)
  if not ready then stable=nil elseif not stable then stable=now end
  if (stable and now-stable>3500) or now-start>30000 then
   Events.OnRenderTick.Remove(D.settle);D.settle=nil;setGameSpeed(0)
   log('SCENE',D.index,v:getScriptName(),tostring(ready),c:getDayLightStrength(),c:getNightStrength(),tostring(v:getHeadlightsOn()))
  end
 end
 Events.OnRenderTick.Add(D.settle);console(false);setGameSpeed(1)
end
function D.keys(key)
 if not D.vehicles or getWorld():getWorld()~=WORLD then return end
 if key==88 then D.index=D.index%#names+1;D.scene()
 elseif key==208 then D.night=not D.night;D.scene()
 elseif key==63 then D.lights=not D.lights;D.scene()
 elseif key==60 and not REFINEMENT then D.index=(D.index<=4 or D.index==9) and 9 or 10;D.scene()
 elseif key==62 then console(true) end
end
Events.OnKeyPressed.Add(D.keys)
Events.OnGameStart.Add(function()
 if getWorld():getWorld()~=WORLD then return end
 local p=getPlayer();p:setGodMod(true);if p:getVehicle() then p:getVehicle():exit(p) end
 p:teleportTo(10820.5,9947.5,0)
 local start=getTimestampMs();local tick
 tick=function()
  if getTimestampMs()-start>45000 then Events.OnTick.Remove(tick);log('TIMEOUT');setGameSpeed(0);return end
  if getTimestampMs()-start<3000 then return end
  for _,pos in ipairs(positions) do if not getSquare(pos[1],pos[2],0) then return end end
  Events.OnTick.Remove(tick)
  local ok,err=pcall(function()
   for _,v in ipairs(RVInterior.getLoadedVehicles()) do
    if v:getModData().nwFinishedFixture then v:permanentlyRemove() end
   end
   D.vehicles={}
   for i,name in ipairs(names) do
    local script=assert(getScriptManager():getVehicle('Base.'..name))
    assert(script:getWheelCount()==4 and script:getPassengerCount()==2)
    local pos=positions[i]
    local v=assert(addVehicleDebug('Base.'..name,IsoDirections.S,nil,getSquare(pos[1],pos[2],0)))
    v:getModData().nwMaterialFixture=i;v:repair();v:setRust(0);v:setTrunkLocked(false)
    assert(v:getPartById('Battery'):getInventoryItem())
    D.vehicles[i]=v
    log('SPAWN',i,v:getScriptName(),v:getPartCount())
   end
   D.scene()
  end)
  if not ok then log('ERROR',tostring(err));setGameSpeed(0) end
 end
 Events.OnTick.Add(tick);setGameSpeed(1)
end)
NWMotorhomeMaterialTrial=D
log('CONTROLS',WORLD,'F12 next; Down day/night; F5 lamps; F2 reference (Run42/44); F4 console')
