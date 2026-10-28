# Cortado lighting, occupied restart and natural loot follow-up — 28 October 2026

Isolated Mac singleplayer, Build 42.21.0. Disposable world
`RVInteriorRepair_CortadoLightLoot_20261028_Run70` is a hash-guarded copy of
Run69, with canonical payload `e7adfa3` and one development-only helper. No
items were injected into this follow-up; existing Run69 diagnostic items remain
part of the copied fixture. Normal-game saves, Deck runtime and Blender were
untouched. Multiplayer remains explicitly deferred.

## Lit room and exact occupied restart

The previous black room was unlit. The real room switch at 22501,12004 was off,
with native electricity available and loaded room reserve at 100%. The normal
`ISWorldObjectContextMenu.onToggleLight` path queued `ISToggleLightAction`;
activation changed false → true and the room rendered correctly. No forced
switch state, lighting override or map change was needed.

![Actual native room after ordinary light-switch action](evidence/cortado-light-loot-20261028/room-lit.jpg)

A baseline captured all nine initialized room containers (35 items), then the application quit
normally while the player occupied `Base.Trailercamperscamp` instance 1.
Cold launch retained exact item IDs/types/conditions/container locations and the
switch state. Loaded power remained available. Normal guarded exit then retained
all 40 exterior part records and all three initialized vehicle cargo items, matching key
30332772 and battery charge 0.9997999668121338. It returned to a seat in the marked
grey Cortado. The normal E action then exited the vehicle for the independent
loot survey. No phase override or baseline rewrite was used.

This supersedes Run69’s unresolved black-room view and adds a clean exact
comparison after native freezer/glovebox initialization. Run69’s original
qualifications remain historical evidence; they are not rewritten as passes.

## Native parsed loot registration

Read-only reflection inspected actual parsed `ItemPickerJava` definitions,
using `getItemContainer(room, container, proceduralName, false)`, then the
`items`, `itemName` and `chance` fields. The Java item array is converted to a
Lua table by `getClassFieldVal`, so ordinary bounded iteration works. The manual
was present in all five intended native tables:

| Table | Native weight (rounded) |
| --- | ---: |
| BookstoreMisc | 0.3 |
| CrateMagazines | 0.3 |
| MagazineRackMixed | 0.3 |
| MechanicShelfBooks | 0.5 |
| PostOfficeMagazines | 0.2 |

The copied installed KI5 Step-Van `85chevyStepVan_itemDistro.lua` was a read-only
reference and uses the same table/weight pairs. This is a registration check,
separate from observing a naturally generated book. No `ItemPicker` roll/fill,
loot reset, RNG change, weight increase or manual injection was used.

The native console truncates long input at about 255 characters. Two overlong
metadata commands produced syntax errors before execution; split definitions
under that limit succeeded. These setup errors are excluded from gameplay
claims. Chunking text delivery does not bypass the input length limit.

## Natural shelf survey and final audit

Twelve nearest candidate bookstore footprints were streamed by diagnostic
teleport, allowed eight seconds to settle, then read through existing native
inventories only. Ten footprints contained stock; two small footprints had no
containers. Some footprints belong to the same building, so this is not a claim
of twelve separate shops. Exact room-name filtering and repeat suppression
bounded the sample to **257 unique containers and 932 items**. No natural manual
was observed. This remains a bounded negative sample, not evidence of a broken
distribution and not a reason to change rarity. The earlier Run69 eight-site
sample is separate and is not added into these counts.

Both application boots quit normally. The one-shot cleanup verified and restored
exact pretrial Tour payload/preferences, removed the temporary helper, and
confirmed the Run69 source save and enabled lists remained hash-identical. Raw
consoles, helper and snapshot receipts remain under ignored
`.local/cortado-light-loot-20261028/runtime-run70/`. The user-named launcher and
Camper Van UI sessions received the runtime-release handoff after cleanup; no
further Mac runtime writes were made for this pass.

Full `./scripts/validate.sh` passed 52 Lua files, 16 translation tables, 27 Lua
and 28 Python host specs, plus upstream hashes. The added host probe verifies
that the survey reads generated/explored stock, rejects unrelated rooms, skips
repeat containers, enforces its cap and cannot invoke loot generation. Host
results remain separate from the native proofs above.

No gameplay payload changed, so no new Mac/Deck deployment was needed. The
previous `e7adfa3` receipt remains the latest checksum-verified Deck delivery.
Physical Deck manual/mechanics controller readability and natural manual
observation remain open acceptance notes. Multiplayer and the extra removable
plough collider remain deliberately deferred. The approved Blender design and
existing chassis hull are unchanged.

[Machine-readable audit](evidence/cortado-light-loot-20261028/acceptance.json) ·
[exact cleanup](evidence/cortado-light-loot-20261028/cleanup.json) ·
[host validation](evidence/cortado-light-loot-20261028/validation.txt).
