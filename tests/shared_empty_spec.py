"""Build-only runtime fixture; exercise public server commands across families."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('slim_shared_spec', ROOT / 'scripts/build-slim.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)
sharing = builder.module('sharing_spec', 'tools/slim/shared_empty.py')
source = json.loads((ROOT / 'tools/interior-curation/selection.json').read_text())
config = json.loads((ROOT / 'tools/slim/selection.json').read_text())
slim, _, _, _ = builder.plan(config, source)
shared, data, regions = sharing.plan(slim)
assert len(data['groups']) == 6 and len(data['removed']) == 115
old_pools = {p['vehicle']: p for p in slim['pools']}
for pool in shared['pools']:
    old = old_pools[pool['vehicle']]
    if pool.get('fixed'):
        assert pool == old
        continue
    assert pool['slots'] == old['slots'], 'Furnished layout or logical theme changed'
    for slot in set(pool['blocked']) - set(old['blocked']):
        assert old['slots'][slot - 1] in slim['empty_library']
for group in data['groups'].values():
    assert len(group['rooms']) == 25
    keys = {(r['vehicleName'], r['interiorInstance']) for r in group['rooms']}
    assert len(keys) == 25
    for name in group['source_pools']:
        assert old_pools[name]['size'] == old_pools[group['rooms'][0]['vehicleName']]['size']

with tempfile.TemporaryDirectory(prefix='rv-shared-runtime-') as tmp:
    package = Path(tmp)
    shutil.copytree(ROOT / 'common/media/lua', package / 'common/media/lua')
    for name in config['removed_registration_files']:
        (package / 'common/media/lua/server' / name).unlink()
    (package / 'common/media/lua/shared/rvInteriorCuratedLayouts.lua').write_text(builder.curator.allocation_lua(shared))
    sharing.integrate(package, data)
    for path in (package / 'common/media/lua').rglob('*.lua'):
        subprocess.run(['/opt/homebrew/bin/luac', '-p', str(path)], check=True)
    fixture = (ROOT / 'tests/interior_selection_spec.lua').read_text().split('local function setup(')[0]
    declarations = sorted(p.name for p in (package / 'common/media/lua/server').glob('*ServerDeal.lua'))
    registration = '''
local function register()
    Events.OnGameStart={Add=function()end}; Events.OnServerStarted={Add=function()end}
    dofile('common/media/lua/shared/rvInteriorCuratedLayouts.lua')
'''
    registration += '\n'.join('    dofile(' + json.dumps('common/media/lua/server/' + n) + ')' for n in declarations)
    registration += '\nend\n'
    scenario = r'''
for _,mp in ipairs({true,false}) do
    local p,v,d,replies,request,setServer=fixture(); setServer(mp); register()
    local owners,keys={},{}
    ZombRand=function(n) assert(n>0 and n<=49); return n-1 end
    for i=1,25 do
        local name=i%2==0 and 'Base.93c10boxambulance' or 'Base.isuzubox'
        v:getScript().getFullName=function()return name end; v.data={nativeCargo='supplies'..i}
        request('RVInterior','clientStartEnterInterior',{vehicleId=123,interiorPool='Base.isoContainer2',theme='L077'})
        local assigned=v.data.rvInterior; assert(assigned and assigned.interiorPool=='Base.isuzubox')
        assert(v.data.nativeCargo=='supplies'..i,'Unrelated vehicle data was replaced')
        local key=assigned.interiorPool..':'..assigned.interiorInstance
        assert(not keys[key], 'Two vehicles received one physical room'); keys[key]=true
        owners[i]={name=name,assigned=assigned}
        d.rvInteriorMod.interiors[assigned.interiorPool].interiorData[assigned.interiorInstance].cargoMarker=i
    end
    local before=#replies
    v:getScript().getFullName=function()return 'Base.isuzubox' end; v.data={}
    ZombRand=function()error('Exhausted pool rolled')end
    request('RVInterior','clientStartEnterInterior',{vehicleId=123})
    assert(not v.data.rvInterior and #replies==before+1 and replies[#replies].command=='serverNoFreeInteriors')
    -- Other compatible furnished choices remain usable after the shared pool fills.
    v:getScript().getFullName=function()return 'Base.93c10boxambulance' end
    ZombRand=function(n)return n-1 end
    request('RVInterior','clientStartEnterInterior',{vehicleId=123})
    assert(v.data.rvInterior.interiorPool=='Base.93c10boxambulance')
    -- Return, power and persistence use the physical bank, not the vehicle family.
    v:getScript().getFullName=function()return owners[2].name end
    v.data={rvInterior=owners[2].assigned}; ZombRand=function()error('Existing owner rerolled')end
    request('RVInterior','clientStartEnterInterior',{vehicleId=123})
    local owner=v.data.rvInterior; local bank=d.rvInteriorMod.interiors[owner.interiorPool]
    assert(bank.interiorData[owner.interiorInstance].cargoMarker==2)
    local pos=RVInterior.getInteriorCoordinates(owner.interiorPool,owner.interiorInstance)
    p.x,p.y=pos.x,pos.y
    local gp=RVInterior.getGeneratorCoordinates(owner.interiorPool,owner.interiorInstance)
    local generator={fuel=5,refreshes=0}
    function generator:getFuel()return self.fuel end
    function generator:setFuel(fuel)self.fuel=fuel end
    function generator:getDoRender()return false end
    function generator:setConnected()end
    function generator:setCondition()end
    function generator:setActivated()end
    function generator:setSurroundingElectricity()self.refreshes=self.refreshes+1 end
    instanceof=function(value,class)return value==generator and class=='IsoGenerator' end
    getSquare=function(x,y,z)
        assert(x==gp.x and y==gp.y and z==gp.z, 'Power addressed the vehicle family instead of its shared bank')
        return {getObjects=function()return {size=function()return 1 end,get=function()return generator end}end}
    end
    request('RVInterior','clientStartExitInterior',{})
    local leave=replies[#replies]
    assert(leave.command=='serverLeaveInterior' and leave.args.vehicleName==owner.interiorPool)
    assert(leave.args.interiorInstance==owner.interiorInstance)
    assert(generator.refreshes==1 and bank.interiorData[owner.interiorInstance].fuelLevel==generator.fuel)
    p.x,p.y=10,20
    request('RVInterior','clientFinishExitInterior',{vehicleId=123,returnToken=leave.args.returnToken})
    assert(bank.interiorData[owner.interiorInstance].cargoMarker==2)
    -- Cross-footprint spoofing and a bad persisted pool cannot redirect an owner.
    local old=owner.interiorPool
    owner.interiorPool='Base.isoContainer2'; before=#replies
    request('RVInterior','clientStartEnterInterior',{vehicleId=123})
    assert(#replies==before and RVInterior.getVehicleRoomPool(v)==nil and RVInterior.getVehicleModData(v)==nil)
    owner.interiorPool=old
    p.admin=true
    local originalSlot=owner.interiorInstance
    request('RVInteriorAdmin','clientSetAssignedNumber',{vehicleId=123,interiorInstance=owners[1].assigned.interiorInstance})
    assert(v.data.rvInterior==owner and owner.interiorInstance==originalSlot)
    request('RVInteriorAdmin','clientResetVehicle',{vehicleId=123})
    assert(not v.data.rvInterior and not bank.interiorData[owner.interiorInstance])
    assert(bank.interiorData[owners[1].assigned.interiorInstance].cargoMarker==1)
    -- Fresh VM helpers plus persisted plain tables recover the same bank/slot.
    local saved=d.rvInteriorMod
    p,v,d,replies,request,setServer=fixture(); setServer(mp); register()
    ModData.add('rvInteriorMod',saved)
    v:getScript().getFullName=function()return owners[4].name end
    v.data={rvInterior={interiorPool=owners[4].assigned.interiorPool,interiorInstance=owners[4].assigned.interiorInstance}}
    ZombRand=function()error('Reload rerolled')end
    request('RVInterior','clientStartEnterInterior',{vehicleId=123})
    assert(replies[#replies].args.vehicleName=='Base.isuzubox')
    assert(saved.interiors['Base.isuzubox'].interiorData[v.data.rvInterior.interiorInstance].cargoMarker==4)
    RVInterior.shareInterior('Addon.EmptyOnly','Base.93c10boxambulance')
    RVInterior.interior['Addon.EmptyOnly'].requiredLayout='L051'
    local emptyOnly=RVInterior.getRoomAllocationCandidates('Addon.EmptyOnly')
    assert(#emptyOnly==25)
    for _,room in ipairs(emptyOnly)do assert(room.vehicleName=='Base.isuzubox')end
    local api=dofile('common/media/lua/shared/NomadWheels_API.lua')
    assert(api.getVehicleSnapshot(v).vehicleName=='Base.isuzubox')
    -- Saved native ownership outlives fresh profession restrictions.
    local security
    for slot,theme in ipairs(RVInteriorCuratedLayouts['Base.86fordE150'].slots)do if theme=='L009'then security=slot;break end end
    v:getScript().getFullName=function()return 'Base.86fordE150' end
    v.data={rvInterior={interiorPool='Base.86fordE150',interiorInstance=security}}
    assert(RVInterior.getVehicleRoomPool(v)=='Base.86fordE150')
    assert(RVInterior.isVehicleRoomCompatible(v,'Base.86fordE150',security))
    for _,candidate in ipairs(RVInterior.getRoomAllocationCandidates('Base.86fordE150'))do
        assert(candidate.vehicleName~='Base.86fordE150' or candidate.interiorInstance~=security)
    end
    request('RVInterior','clientStartEnterInterior',{vehicleId=123})
    assert(v.data.rvInterior.interiorInstance==security and replies[#replies].command=='serverEnterInterior')
end
local lookup,zone={}
Events.OnLoadMapZones={Add=function(fn)zone=fn end}
Events.LoadGridsquare={Add=function()end}
getWorld=function()return {getMetaGrid=function()return {getRoomAt=function(_,x,y)
    lookup[x..':'..y]=true; return nil
end}end}end
dofile('common/media/lua/shared/rvInteriorRoomRepairs.lua'); zone()
local looked=0;for _ in pairs(lookup)do looked=looked+1 end
assert(looked==12,'Semi repair inspected or rebuilt retired empty rooms')
for pool,slots in pairs(RVInterior.SharedEmpty.retired)do
    for slot in pairs(slots)do
        local pos=RVInterior.getInteriorCoordinates(pool,slot)
        local fake={getX=function()return pos.x end,getY=function()return pos.y end}
        assert(not RVInterior.calculatePlayerInteriorInstance(fake),'Retired room remained interactive')
    end
end
print('Shared empty rooms: SP/MP host dispatch; cross-family uniqueness, exhaustion/furnished fallback, repeat entry, physical-bank return/power, forged target rejection, reset isolation and persisted reload passed')
'''
    subprocess.run(['/opt/homebrew/bin/lua', '-'], input=fixture + registration + scenario,
                   text=True, cwd=package, check=True)
    client_fixture = (ROOT / 'tests/client_return_spec.lua').read_text().split('-- Online IDs with')[0]
    client = r'''
local players=fixture(); register(); local player=players[0]
getWorld=function()return {getMap=function()return 'vehicle_interior' end,getGameMode=function()return 'Sandbox' end}end
SandboxVars={RVInterior={NotWhenChased=false,SafeZombieDistance=0}}
getCell=function()return {getNearestVisibleZombie=function()end,getZombieList=function()return {size=function()return 0 end}end}end
getPlayerVehicleDashboard=function()return {setVehicle=function()end}end
triggerEvent=function()end
local function vehicle(slot,id)
    local v={data={rvInterior={interiorPool='Base.isuzubox',interiorInstance=slot}}}
    local script={getFullName=function()return 'Base.93c10boxambulance' end,getPassengerCount=function()return 1 end,
        getPassenger=function()return {getId=function()return 'Driver' end}end}
    function v:getScript()return script end
    function v:getModData()return self.data end
    function v:getId()return id end
    function v:getCurrentSpeedKmHour()return 0 end
    function v:getUseablePart()return {getId=function()return 'TrunkDoor' end}end
    function v:isTrunkLocked()return false end
    function v:isDriver()return false end
    function v:getSeat()return 0 end
    function v:exit(p)p.vehicle=nil end
    function v:isSeatInstalled()return true end
    function v:isSeatOccupied()return false end
    function v:getPassengerPosition()return {getOffset=function()return {} end}end
    function v:enter(_,p)p.vehicle=self end
    return v
end
local wrong,target=vehicle(6,7),vehicle(7,8)
target.data={}; ISVehicleMenu.getVehicleToInteractWith=function()return target end
local sent={}
sendClientCommand=function(_,_,command,args)sent[#sent+1]={command=command,args=args}end
RVInterior.enterInterior(player)
local request=sent[#sent].args; local moves=player.moves
Events.OnServerCommand.fire('RVInterior','serverEnterInterior',{playerId=6,requestToken=request.requestToken,
    vehicleId=8,vehicleName='Base.isoContainer2',interiorInstance=7})
assert(player.moves==moves,'Client accepted a mismatched footprint')
RVInterior.enterInterior(player); request=sent[#sent].args
Events.OnServerCommand.fire('RVInterior','serverEnterInterior',{playerId=6,requestToken=request.requestToken,
    vehicleId=8,vehicleName='Base.isuzubox',interiorInstance=7})
local expected=RVInterior.getInteriorCoordinates('Base.isuzubox',7)
assert(player.moves==moves+1 and player.X==expected.x+0.5 and player.Y==expected.y+0.5,
    'Client rejected a valid shared bank while assignment ModData was in flight')
target.data={rvInterior={interiorPool='Base.isuzubox',interiorInstance=7}}
RVInterior.getLoadedVehicles=function()return {wrong,target}end
player.square={}
Events.OnServerCommand.fire('RVInterior','serverLeaveInterior',{playerId=6,returnToken=1,x=10,y=20,z=0,
    vehicleName='Base.isuzubox',interiorInstance=7})
Events.OnTick.fire()
assert(player:getVehicle()==target and sent[#sent].command=='clientFinishExitInterior')
assert(sent[#sent].args.vehicleId==8,'Return matched another owner in the shared bank')
assert(Events.OnPlayerUpdate.count()==0,'Shared entry callback leaked through exit')
getTimestampMs=function()return 2000 end; Events.OnTick.fire()
assert(Events.OnTick.count()==0,'Shared return/protection callback leaked')
player.vehicle=nil; RVInterior.enterInterior(player); request=sent[#sent].args; moves=player.moves
Events.OnServerCommand.fire('RVInterior','serverEnterInterior',{playerId=6,requestToken=request.requestToken,
    vehicleId=8,vehicleName='Base.isuzubox',interiorInstance=8})
assert(player.moves==moves,'Shared entry overwrote an existing owner assignment')
print('Shared client: rejects wrong footprint, accepts valid in-flight bank assignment, returns to exact cross-family owner')
'''
    subprocess.run(['/opt/homebrew/bin/lua', '-'], input=client_fixture + registration + client,
                   text=True, cwd=package, check=True)
    generator_fixture = (ROOT / 'tests/generator_visuals_spec.lua').read_text().split('local fire, hooks = fixture(false)')[0]
    generators = r'''
local fire,hooks=fixture(false);fire('OnLoadMapZones')
local active,retired=0,0
for slot=1,25 do
    local pos=RVInterior.getGeneratorCoordinates('Base.Trailersemi',slot)
    local g=object();fire('LoadGridsquare',square(pos.x,pos.y,pos.z,{g}))
    if RVInterior.isRetiredRoom('Base.Trailersemi',slot)then
        assert(g.rendered and g.redraws==0);retired=retired+1
    else
        assert(not g.rendered and g.redraws==1);active=active+1
    end
end
assert(active==12 and retired==13 and not hooks.OnTick and not hooks.OnPlayerUpdate)
print('Shared generator index: active service generators hidden; retired locations left alone; no recurring worker')
'''
    subprocess.run(['/opt/homebrew/bin/lua', '-'],
                   input="package.path='common/media/lua/shared/?.lua;'..package.path\n" + generator_fixture + generators,
                   text=True, cwd=package, check=True)
print('Shared plan: six 25-room groups; 115 empty-only retirements; all furnished/fixed data unchanged')
