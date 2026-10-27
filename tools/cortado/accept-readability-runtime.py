"""Archive the scoped Run56 assertions and previously observed native views.

No game/Blender access. Run only after exact owned cleanup has completed.
The pane loops assert engine state; selected images separately establish visuals.
"""
import json
import review_contract as rc

work=rc.ROOT/'.local/cortado-bodywork-20261027/runtime-readability'
session=json.loads((work/'session.json').read_text())
cleanup=json.loads((work/'cleanup.json').read_text())
assert session['world']=='RVInteriorRepair_CortadoReadability_20261027_Run56'
assert cleanup['normal_quit'] and all(cleanup[k] for k in (
    'exact_payload_restored','exact_preferences_restored','enabled_lists_unchanged','source_save_unchanged','helper_removed'))
assert rc.sha(work/'helper-used.lua')==session['helper_sha256']
console=(work/'native-console.txt').read_text();assert session['world'] in console
panes=('Windshield','WindshieldRear','WindowFrontLeft','WindowFrontRight','WindowRearLeft','WindowRearRight')
states={};cases=set();collisions={};milestones=[]
for line in console.splitlines():
    if 'CORTADO_GLAZING\tSTATE\t' in line:
        script,pane,condition,destroyed=line.split('CORTADO_GLAZING\tSTATE\t')[1].split('\t')
        states[(script,pane)]=(int(condition),destroyed=='true')
    elif 'CORTADO_GLAZING\tCASE\t' in line:
        script,pane,condition,other=line.split('CORTADO_GLAZING\tCASE\t')[1].split('\t')
        assert other=='other_panes=100'
        for window in panes:
            expected=int(condition) if window==pane else 100
            assert states[(script,window)]==(expected,expected==0)
        if pane!='INTACT':cases.add((script,pane,int(condition)))
        milestones.append(line);states={}
    elif 'CORTADO_READABILITY\tCOLLISION\t' in line:
        values=line.split('CORTADO_READABILITY\tCOLLISION\t')[1].split('\t')
        assert values[1:3]==['0','true']
        collisions[values[0]]=dict(scripted_shapes=0,chassis_collision=True,
            extents=list(map(float,values[3:6])),chassis=list(map(float,values[6:9])),offset=list(map(float,values[9:12])))
        milestones.append(line)
    elif 'CORTADO_READABILITY\tBOTH_LIVING_REMOVED\t' in line:milestones.append(line)
expected={(script,pane,c) for script in ('Base.Cortado65Nightcap','Base.Cortado65NightcapStock')
          for pane in panes for c in (0,20,50)}
assert expected<=cases and set(collisions)==set(rc.EDITIONS)
assert 'CORTADO_READABILITY\tBOTH_LIVING_REMOVED\tBase.Cortado65NightcapStock' in console
views={
    'equipped-living-left-50.png':'Moderate cracks visible behind the retained coarse guard.',
    'equipped-windshield-50.png':'Both windshield halves visibly cracked; other windows intact.',
    'stock-living-left-50.png':'Moderate living-pane impact star visible without a guard.',
    'stock-both-living-removed.png':'Both native living panes absent; clear structural apertures.',
    'stock-living-right-20.png':'Severe branching cracks on the opposite living pane.',
    'stock-cab-door-open-50.png':'Moderately cracked cab glass follows the normally opened leaf.',
}
review=[dict(image=name,sha256=rc.sha(work/name),observed=True,observation=observation) for name,observation in views.items()]
report=dict(world=session['world'],shaders=session['shaders'],native_console_sha256=rc.sha(work/'native-console.txt'),
    unique_native_pane_state_cases=len(expected),cases=sorted(expected),resolved_collision=collisions,visual_review=review,
    caveats=['Pane-loop assertions are immediate native state checks, not 36 separately observed rendered frames.',
            'Only selected grey equipped/stock views were inspected; other colours share the checked programs.',
            'Action-pad reuse/slot exhaustion guards interrupted fixture selection; recovered through the existing factory-only replacement guard.',
            'No new crash, protective collider, driving, MP, loot-discovery or occupied-room result.',
            'An initial menu-only launch was normally quit before staging; no world was entered.'])
(work/'accepted-milestones.txt').write_text('\n'.join(milestones)+'\n')
(work/'acceptance.json').write_text(json.dumps(report,indent=2)+'\n')
print('Accepted 36 unique native pane-state assertions, six observed views and six resolved chassis records; cleanup verified')
