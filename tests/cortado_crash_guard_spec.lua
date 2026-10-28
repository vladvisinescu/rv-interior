-- Exercise diagnostic teardown when native context changes or reads fail.
local expected='RVInteriorRepair_CortadoCrash_20261028_Run68'
local world,now,god,speed=expected,0,false,0
local active,removed,pauseCount,failRead=nil,0,0,false
local condition=100
local part={getId=function() return 'Windshield' end,
 getCondition=function() if failRead then error('native read failed') end return condition end,
 getInventoryItem=function() return {getID=function() return 42 end} end,
 getWindow=function() return nil end}
local v={getSeat=function() return 0 end,getCurrentSpeedKmHour=function() return speed end,
 getPartCount=function() return 1 end,getPartByIndex=function() return part end,
 getX=function() return 10 end,getY=function() return 10 end,
 getScriptName=function() return 'Base.Cortado65Nightcap' end,getId=function() return 1 end,
 getCurrentSteering=function() return 0 end,getEngineState=function() return 'Running' end}
local p={getVehicle=function() return v end,isGodMod=function() return god end}
local current=p;local onStart,setupTick;local setupRegistrations,setupRemovals=0,0
function isClient() return false end
function isServer() return false end
function getWorld() return {getWorld=function() return world end} end
function getPlayer() return current end
function getTimestampMs() return now end
function getCore() return {isDoingTextEntry=function() return false end} end
function setGameSpeed(value) if value==0 then pauseCount=pauseCount+1 end end
UIManager={getDebugConsole=function() return nil end}
Events={OnGameStart={Add=function(fn) onStart=fn end},
 OnTick={Add=function(fn) setupRegistrations=setupRegistrations+1;setupTick=fn end,
 Remove=function(fn) assert(fn==setupTick);setupRemovals=setupRemovals+1 end},
 OnRenderTick={Add=function(fn) assert(not active);active=fn end,
 Remove=function(fn) assert(fn==active);active=nil;removed=removed+1 end}}
dofile('tools/cortado/crash-native-trial.lua')
local c=CortadoCrash;c.vehicle=v;c.x=10;c.y=10;c.length=80
local function arm()
 now=0;god=false;world=expected;current=p;failRead=false;condition=100;speed=0
 c.arm();assert(active and c.tick)
end
local function stoppedWithoutThrow()
 local fn=assert(active);assert(pcall(fn),'Diagnostic callback leaked an exception')
 assert(not active and not c.tick,'Diagnostic callback leaked a registration')
end
arm();world='OtherSession';stoppedWithoutThrow();assert(pauseCount==0,'Paused another world')
arm();current={};stoppedWithoutThrow();assert(pauseCount==0,'Paused another player')
arm();god=true;stoppedWithoutThrow();assert(pauseCount==1)
arm();now=40001;stoppedWithoutThrow();assert(pauseCount==2)
arm();failRead=true;stoppedWithoutThrow();assert(pauseCount==3,'Failed AFTER snapshot prevented teardown')
arm();condition=50;now=250;active();assert(active,'Paused before observation delay')
now=1000;stoppedWithoutThrow();assert(pauseCount==4 and removed==6)
god=true;local ok=pcall(c.arm);assert(not ok and not active)
god=false;speed=1;ok=pcall(c.arm);assert(not ok and not active)
-- Simulate duplicate startup delivery and a callback already queued at removal.
local setupMutations,setups=0,0
p.setGodMod=function() setupMutations=setupMutations+1 end
p.teleportTo=function() setupMutations=setupMutations+1 end
v.exit=function() setupMutations=setupMutations+1 end
c.prepare=function() setups=setups+1 end
now=0;onStart();onStart()
assert(setupMutations==3 and setupRegistrations==1,'Startup ran twice')
now=8001;setupTick();setupTick()
assert(setups==1 and setupRemovals==1,'Removed setup callback repeated work')
print('Cortado crash teardown survives context changes, god mode, timeout and failed native reads')
