# Nomad interior prototype — 27 October 2026

Partial isolated-Mac pilot only; no canonical room promotion or saved-world
migration. COD-117–119/122 remain open. The new 3×5 compact and 3×8 larger
layouts, 54 native map files and eight exact registrations are described in
[`tools/motorhome/interiors/README.md`](../tools/motorhome/interiors/README.md).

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

The Mac locked before ordinary return could be requested. The UI tool could
not unlock it; manual unlock was requested. Tour remains paused and reserved
by this chat. Normal return/save/quit and exact cleanup are **pending**, not
completed. Do not replace its cachedir or launch another Tour test until the
current owner explicitly releases it.

Frozen partial evidence is in
[`docs/evidence/motorhome-interiors-20261027/run51-pilot.json`](evidence/motorhome-interiors-20261027/run51-pilot.json)
and its bounded native log excerpt. Full unmodified console, exact installed
helper and session record are retained under
`.local/motorhome-interiors-20261027/runtime/pilot-before-lock/`, with hashes in
the receipt. Progress screenshots stay in `.local/` and chat, not Git.

## Resume

After manual unlock, use the normal exit path and normal save/quit. Then run
`prepare-runtime.py cleanup` for Run51 and verify the exact restoration receipt.
Retain the failed pilot. A fresh rerun can use
`prepare-runtime.py prepare ROOM_STAGE BODY_STAGE 52`; `cleanup 52` addresses
only that new run's fresh backups. Never restore Run51 over a later owner.

Run the corrected native checks on all eight, inspect both room designs and
repeat after a full cold application restart. Required gates include distinct
assignments, ordinary rear returns, preserved actual container contents and
exterior item identities, lamp/oven actions and power. Physical-controller,
driving/night/performance and independent MP acceptance remain separate. The
bodywork cab-fracture visual check also remains open; inspect an actual front
view with the corrected flat-pad heading before changing its shader again.
