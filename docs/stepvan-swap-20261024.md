# Step-Van revised furnishings — 2026-10-24

Superseded later the same day by the [six-crate revision](stepvan-crates-20261024.md). This document records the previous accepted layout.

This revision implements the user's follow-up to the approved Complete Repair
home. It keeps the dedicated 25-room 3×8 pool, C1 entry and unobstructed B aisle.
The original [approved layout](stepvan-home-20261024.md) is historical.

## Revised layout

- A1: small radio table and east-facing military radio.
- A2: east-facing military locker, opposite its former wall.
- A4 floor steel cabinet: cleaning supplies.
- A7–A8: east-facing large oak wardrobe, 25 capacity per half.
- C7–C8: the same blue single bed, with the west-facing medicine cabinet above C7.
- Popsicle freezer removed; C2 and C5 are clear. No TV or chairs.

The wardrobe uses the native east-facing oak pair from `furniture_storage_01`
37/36; its west-facing counterpart lives in another sprite sheet. The authored
bed/wardrobe footprints do not overlap. Storage is now **675 across 16 native
compartments**, including the fridge's two cold compartments. The water dispenser
has separate native fluid capacity.

A4 holds two full 0.5-litre cleaning-liquid bottles, two full 1-litre bleach
bottles, four soaps, two empty 10-litre buckets, four sponges and one mop: 15
native items, 9.2 weight in a 50-capacity cabinet. Native item initialization
provides the cleaner/bleach fluids; buckets remain empty. The bounded first-loot
supply handler targets the new coordinates/sprites and keeps durable per-role
claims. It does not migrate or refill previously looted gameplay saves.

## Verification

The host validator passes with 46 Lua files, 14 translation dictionaries,
14 Lua specs and six Python specs, including independent map decoding and the
new shared-Chevy curation regression. Upstream hashes remain unchanged.

Native Mac Build 42.21 checks use disposable
`RVInteriorRepair_StepVanSwap_20261024_Run22`, cloned from the prior inspection
world Run20. The authored, previously unvisited room 25 loaded the complete new
layout with all 24 floor/roof tiles, correct native facings, no freezer, and
16 compartments / 675 capacity. The cleaning kit spawned with all 15 items.

The cloned occupied room 11 retains its original native ownership identity.
The temporary test fixture captured both freezer halves and transferred all
four existing items to A3's overhead cabinet before removing either half. Its
recursive before/after item-count comparison passed across the complete room.
All 16 containers passed ordinary timed take/return actions, including both
wardrobe halves, overhead medicine and the packed 21-item emergency backpack.
C1 and the full B aisle were walked normally. Cleaner/bleach fluid amounts and
empty buckets passed native checks. The existing radio retained its battery,
charge and 93200 channel and passed normal on/off with its prior state restored.

Two development-only fixture issues were corrected: native removal of one
freezer half also removes its partner, so both must be emptied first; moving an
existing IsoObject without invalidating its cached screen position draws it at
its old location until reload. The radio's placement also reapplies table
height, so its native −4 render offset was restored after adding it. These
fixture operations are not included in the shipping mod.

A full process restart preserved all 16 recursive item/fluid snapshots, native
room identity, radio charge/channel/on state and ordinary access. Resting on the
C7–C8 bed succeeded. The bed and wardrobe render on opposite sides after reload,
as shown in the [native screenshot](images/stepvan-swap-reloaded-20261024.png).

Mac and Deck preview payloads passed checksum parity via `sync-previews.sh`.
Mac's standard preview remains disabled; the Deck was already enabled. No mod
lists changed and no Deck game was launched. Native verification here is Mac
single-player only; multiplayer and Deck runtime remain separate checks.

The retained shared-Chevy themes passed native checks in separate disposable
`RVInteriorRepair_StepVanFreshPool_20261024_Run23`: slot2 empty, slot3 oak
bed, slot8 cold storage, slot9 bed/toaster. Only their four cached chunk files
were reset inside this new clone; Run20 and Run22 were preserved. This avoids
mistaking previously saved furniture for newly authored map data. The native
loader found each retained theme and no trash or cardboard objects in the four
samples. All 25 slots are covered by the independent host decoder.

[Native evidence](stepvan-swap-native-20261024.txt) includes the intermediate
fixture assertion and subsequent passing normal/reload checks.

All temporary helpers were removed from the Tour snapshot, and clean common/42
payload checksum parity was verified. After the user manually unlocked the Mac,
a clean process loaded revised Run22 successfully with no temporary helper
files. The game remains open and paused, with its debug console hidden, for
inspection. [Final native view](images/stepvan-swap-final-20261024.png).
Backed-up options and latest-save preferences were restored. A bounded native
keep-awake/user-active assertion runs until 02:00 Madrid on 2026-10-25; no lock
or security preferences were changed.
