# Nomad interior prototype — 27 October 2026

Latest delivery: [combined eight-variant integration, Mac acceptance and Deck sync](motorhome-integrated-20261027.md). The dated prototype results and pending states below describe this earlier checkpoint.

Run55 completes bounded isolated-Mac singleplayer warm/cold acceptance on all
eight variants. No canonical room promotion or saved-world migration.
COD-117–119/122 remain open. The new 3×5 compact and 3×8 larger
layouts, 54 native map files and eight exact registrations are described in
[`tools/motorhome/interiors/README.md`](../tools/motorhome/interiors/README.md).
Earlier failed pilots below are historical evidence, not the current result.
See the final Run55 checkpoint for the accepted scope and remaining gates.

## Run51 first compact pilot

The Cortado chat explicitly released Tour after Run50 normal quit and exact
cleanup. `prepare-runtime.py` took a new snapshot of the restored Tour payload
and preferences, then cloned the already disposable Run48 into
`RVInteriorRepair_NomadLiving_20261027_Run51`. Only the Nomad bodywork candidate,
new room stage and world-guarded development helper were overlaid. Enabled lists,
the normal game, Blender, Workshop and Deck were untouched.

Eight existing fixtures load with 37 native parts each. The source world has
10 unrelated pools and 12 allocation records; the helper records these as an
unchanged comparison baseline. That comparison has not yet run at return/cold
boundaries and must not be reported as a native preservation pass.

Compact Ivory fixture 1 passed ordinary guarded rear targeting and entry into
its newly allocated compact instance 24. Native generator loading completed.
The actual room has its floor, roof, enclosure, both mattress tiles and seven
native storage containers. It passed a full central-aisle walk and normal
withdraw/return actions in all seven containers. Native map generation supplied
contents; the helper injected no loadout or furniture.

The native red lamp is activated, switchable and placed at render offset −2
on its crate. Its observed light RGB is 181/255, 45/255, 70/255, matching the
installed tile definition; the actual screenshot shows red emission. No lamp
initialization or tabletop fix was necessary. Lamp toggle/restoration is still
pending in this pilot.

The first Rest assertion timed out because it required
`isSittingOnFurniture()`. Actual native state instead reports
`isSitOnGround() == true` with `getBed()` bound to `carpentry_02_78`. Installed
B42 `ISWorldObjectContextMenu.onRestPathFailed` deliberately queues
`ISSitOnGround` when a sleeping object lacks furniture-seat data, and that
action binds the selected bed. This is a harness error; no room geometry was
changed. The corrected source accepts a native Rest pose bound to either real
half of the selected sleeping asset and uses normal get-up actions for either
pose. This correction has syntax checks but has not yet been rerun natively.
Actual Sleep is not claimed.

The Mac initially locked before ordinary return. After manual unlock, explicit
bracket lookup of the development helper completed ordinary return and its
parts/cargo/key/power comparison. Two dotted console-lookup errors are retained
as console pilots, not native acceptance. Normal save/quit and exact cleanup
then passed: 568 common files, three 42 files, fresh preferences, enabled lists
and the source world verified; the helper was removed.

Frozen partial evidence is in
[`docs/evidence/motorhome-interiors-20261027/run51-pilot.json`](evidence/motorhome-interiors-20261027/run51-pilot.json)
and its bounded native log excerpt. Full unmodified console, exact installed
helper and session record are retained under
`.local/motorhome-interiors-20261027/runtime/pilot-before-lock/`, with hashes in
the receipt. Progress screenshots stay in `.local/` and chat, not Git.

## Run52 corrected Rest pilot

The fresh Run52 clone passed three compact room sequences: 21 real storage
round trips, mattress-bound native floor Rest, ordinary get-up/full-aisle walks,
and lamp toggles/restoration. The first two exterior return snapshots passed.
The third return stopped at a rear-only harness assertion. Its settled player
position was (10810,9932,0), matching the owned vehicle's native side-exit tile
from world point (10810.709961,9932.25). The game visibly reported its existing
safe-beside-vehicle fallback. The existing return code intentionally permits
this native side exit. A later read found the rear square free; the exact
reason that the original rear attempt was unavailable was not established.

The corrected harness now waits for the exact native `exited` API event for
the player's canonical pool/instance, compares its reported loaded vehicle ID
with the actual owned fixture, verifies a safe floor and the actual native rear
or side exit tile, then compares parts/cargo/keys/power and unrelated records.
The transient event ID is not durable ownership. Listener cleanup is bounded
on completion or failure. No gameplay return code was changed.

An explicit parked (0,0,0) Euler heading produces an actual front view, confirming
the old getter-based heading issue is avoided. Cab fracture readability remains
open in this view; no shader adjustment was made in the interior trial.
Run52 normally saved/quit and restored its exact fresh payload/preferences;
its failed assertion and diagnostic log are retained, not promoted as a pass.

Closed pilot receipts/excerpts and cleanup records are in this evidence folder;
complete raw consoles/helpers/session records remain in the ignored runtime
folders. The user then explicitly requested Deck synchronization. The current
validated canonical payload passed full host validation, Steam/Proton path checks
and both payload checksum comparisons; the existing enabled state was preserved
and no game was launched. New room/bodywork candidates are still temporary.

## Run53 pilot and native boundary measurements

Run53 completed all eight native room action sequences (92 storage round trips),
including four larger beds and powered kitchens. It is still a failed pilot:
the settled-position assertion rejected fixture 7 at X 10817.9990234375 beside
the rear point X 10818. The player stood safely outside the correct owned vehicle;
parts/cargo/keys/power and unrelated records had already compared successfully.
The later rear point was (10818,9956.716796875), while player Y was 9956.3271484375.
Subsequent ordinary returns observed exact native event coordinates (10818,9956)
for fixture 7 and (10822,9956) for fixture 8. Fixture 8 settled to
(10822.0009765625,9956.3271484375). The measured boundary difference is below
0.002 tile; its precise native physics cause was not established.

Primary engine verification: the isolated B42 jar SHA256 is
`e1a69eb743ede60b213a0fe7f8b83d4fcab773036d256cc4543a336f3b058a33`.
`IsoGameCharacter.teleportTo(float,float,int)` applies `PZMath.fastfloor` to
X/Y and calls the integer overload, which sets X/Y/Z and last-X/Y then
`ensureOnTile`. Thus the event's integer exit coordinates are confirmed engine
behavior, while later fractional settlement is a distinct observation. The
read-only bytecode dump remains ignored under the runtime evidence root.

The next helper certified the actual rear/side tile synchronously at the
`exited` event, then required a safe exterior floor on the same tile with a
0.002 tile edge tolerance. No gameplay code changed. Run53 normally saved/quit
and restored its exact fresh payload/preferences; full raw evidence and the
failed assertion are preserved, with portable excerpts and cleanup hashes here.

Run54 passed all four compact sequences and exact native-event returns, including
the legitimate side fallbacks. Larger fixture 5 completed its 16 storage/bed/
appliance actions and passed the exact native event-tile and safe-floor checks,
but its settled Y 9941.994140625 crossed side-exit tile 9942 by 0.005859375.
The actual native side point was (10813.7099609375,9942.1162109375). Thus a later
same-tile requirement itself was an invalid harness assumption. Run54's failed
assertion, 44 storage round trips, four completed return snapshots and diagnostic
console errors are retained as a pilot. Normal quit and exact cleanup passed.

Run55 keeps the exact native rear/side tile proof at completion, records those
coordinates immediately, then independently checks a safe floor and settlement
within one tile of that exact event position. This is an explicit bounded test
criterion, not a claimed engine guarantee about collision settling. Parts/cargo/
keys/power, canonical instance and actual completed vehicle identity must still
match. Proximity alone never substitutes for the native completion proof.

## Completed Run55 checkpoint

All eight completed the full ordinary native workflow, normally saved/quit,
restarted the entire application, and repeated the workflow in their saved rooms.
The exact frozen helper and candidate payload were retained across both phases.
The checker accepts the real warm/cold evidence and rejects eleven missing,
corrupted, substituted or actual failed-pilot controls. Receipt:
[`run55-native-warm-cold.json`](evidence/motorhome-interiors-20261027/run55-native-warm-cold.json).

* Four distinct compact owners retained instances 2/3/25/16; four distinct larger
  owners retained 7/15/13/1. Per-family instance reuse across the independent
  pools is valid. Keys and canonical ownership persisted through streaming and
  cold restart; temporary native vehicle IDs were not used as durable identity.
* Seven native storage compartments per compact and sixteen per larger room
  completed 92 normal round trips per phase, 184 total. Actual item identities,
  contents, nested inventories and fluid amounts compared before/after and cold.
* Both room designs retained complete enclosure/roof, full aisle and two-tile
  beds. Compact native mattress-bound ground Rest/get-up and larger furniture
  Rest/get-up passed. Actual Sleep was not tested.
* Native red lamp offset/RGB and ordinary toggle/restore passed all eight in
  both phases. All larger fridge/freezer compartments had power, and their
  normal oven toggle/restore passed. No furniture, stock or generator injection.
* Sixteen returns matched the exact native completion event, canonical room and
  actual owned loaded vehicle. Parts/cargo/keys/power compared at each return;
  eight exact exterior snapshots survived cold restart. Rear and supported
  native side fallbacks were observed. Maximum measured post-event settlement
  was 0.328149 tile, within the separate one-tile safe-floor guard.
* All ten unrelated pools and twelve existing allocation records compared
  unchanged at every return and cold startup. This is bounded preservation of
  that actual baseline, not general migration or multiplayer acceptance.

Both phases normally saved/quit. Final cleanup restored the exact fresh 568-file
common/ and three-file 42/ snapshots, options/latestSave, removed the helper and
verified unchanged enabled lists and source Run48 save. Tour is closed and was
explicitly released to the other chat. Each pilot retains its own fresh backup;
never restore an older one over a later owner. Raw logs/helpers/session records
remain in `.local/motorhome-interiors-20261027/runtime-run55/`; portable excerpts,
hashes, cleanup, negative controls and full validation are in the linked evidence
folder. Progress pictures were sent only to chat and remain ignored.

Room stage-v5 and bodywork payload-v8 remain temporary candidates. Cab-fracture
readability, canonical assembly/map-manifest integration and promotion remain
open, followed by the separate driving/night/performance, physical-controller
and independent MP gates. The user-requested Deck sync delivered the validated
canonical payload; it did not deploy these experimental room/bodywork stages.
