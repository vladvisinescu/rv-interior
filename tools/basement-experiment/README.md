# Build 42.21 basement experiment

The probe takes the furnished 2×3 Step Van layout L015 from the current catalogue
and encodes it once as a native `.pzby` building template. Two named spawn
locations stamp that template into the same reserved map cell at Z −1. Both
locations have a small roof above them and use neither house access nor stairs.

## Reproduce

```sh
PYTHONDONTWRITEBYTECODE=1 python3 tools/basement-experiment/build.py .local/basement-probe-NEW
```

Use the resulting `cache/` as the cachedir of a private Build 42.21.0 sandbox.
For the headless probe, use server name `RVBasementProbe`, map order
`rv_basement_probe;Muldraugh, KY`, and mod `RVInteriorBasementProbe`. Bind the
server to loopback with Steam and public listing disabled. The fixture uses
native chunk loading to inspect the room IDs and the two cabinets. It inserts
one hammer into one cabinet and checks that the other cabinet stays separate.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 tools/basement-experiment/verify-placements.py \
  .local/basement-probe-NEW/cache/Saves/Multiplayer/RVBasementProbe/map_basements.bin
```

The optional client probe only runs on the probe map. It attempts a round trip
between the two slots, saves a marker in one cabinet and checks for it again
when the disposable world is reopened.

## Measured map bytes

| Two slots in one cell | Bytes |
| --- | ---: |
| Static rooms with a black ground mask | 805,806 |
| Sparse static rooms and roofs | 19,646 |
| Basement anchor cell, one template and registration | 19,714 |

The static controls use the same interior and perimeter tiles, and neither
includes a neighboring halo. These are raw map bytes, excluding assets shared
by all three builds. At two rooms per cell the black floor is responsible for
almost the entire size difference. The sparse static control has a comparable
disk footprint and still needs an in-game visual check. Reusing the template
avoids shipping another copy of its tile records for each additional slot.

## Native result

On the isolated Mac Build 42.21.0 server, a fresh world wrote two 2×3 basement
placements and two independent building records to `map_basements.bin`. A
process restart preserved the placement file byte-for-byte. The probe loaded
both chunks and received room IDs `15481553215815680` and `15481553215815681`.
Adding the hammer to one cabinet increased only that cabinet's item count.
The probe uses the native string IDs to preserve all 64 bits through Lua.

Two independent builds matched byte-for-byte. Generated Lua syntax checks
and the repository host validator passed. This initial run used the headless
server. The subsequent single-player client result is below.

## Step Van round-trip fixture

```sh
PYTHONDONTWRITEBYTECODE=1 python3 tools/basement-experiment/build.py .local/basement-vehicle-NEW --vehicle
```

Use the generated `cache/` with the isolated 42.21.0 Mac app in debug mode.
This fixture starts a fresh `RVBasementVehicleProbe` Sandbox world or continues
that same world on the second boot. It stages the existing RV Interior client
and server handlers with one experimental `Base.StepVan` allocation. The
normal vehicle entry and exit requests run against that allocation. A native
floor beside the underground room supports the hidden generator.

The first run checks rear-door entry, mains-off battery power, the light
switch, return to the van, and re-entry. It captures the lit room and saves
while inside. The second run checks the room ID and named cargo marker, then
returns to the tagged van. Look for `RV_BASEMENT_VEHICLE` in the cache log.

### Mac single-player result

- The normal rear-door request put the player in slot 1 at Z −1. A 65%
  vehicle battery supplied 6.5 L to the active hidden generator. The light
  switch square had electricity with mains off.
- The 1920×1200 client screenshot shows the lit room against a black surround,
  with no visible surface terrain at the tested camera position.
- The player returned outside the tagged van at Z 0, re-entered the same room,
  and saved inside. After a full process restart, the room ID, named cabinet
  hammer, powered light and return to the van passed again. The battery still
  read 65% and the native placement file was byte-identical.
- The harness now initializes its timeout on the first simulation tick and
  preserves fractional coordinates at the rear interaction point. The initial
  disposable save was missing its mod list and was corrected before the run.
  Future fixture creation copies the default mod list as the native Solo flow does.

[Native log and save verification](../../docs/evidence/basement-vehicle-20261109/native.txt)
and [in-game screenshot](../../docs/evidence/basement-vehicle-20261109/room.png).

## Two-chunk workshop and zoom test

```sh
PYTHONDONTWRITEBYTECODE=1 python3 tools/basement-experiment/build.py .local/basement-workshop-NEW --workshop
```

This variant uses the shipped furnished Ford 3×13 workshop tile stacks in a
two-chunk template. The Step Van serves as the disposable exterior fixture.
It creates or reopens `RVBasementWorkshopProbe`. The Mac Build 42.21.0
single-player run passed rear-door entry, 65% battery power with mains off,
walking the aisle across the chunk boundary, return, re-entry and cold cargo
reload. Two native placements and their building records survived restart.

The background stayed black at the 50%, 100% and 200% zooms tested at 1920×1200.
The far end was hidden from the entrance and became visible after the walk.
At the far end the wide view shows the furnished room across both chunks.

[50% close view](../../docs/evidence/basement-workshop-20261109/close.png),
[100% default view](../../docs/evidence/basement-workshop-20261109/default.png),
[200% wide view](../../docs/evidence/basement-workshop-20261109/wide.png),
[native log](../../docs/evidence/basement-workshop-20261109/native.txt) and
[map byte counts](../../docs/evidence/basement-workshop-20261109/sizes.json).

## Installed-size estimate

The current main package totals 78,744,124 raw file bytes, including 73,181,409
for maps and 5,562,715 for the rest of `common/` and `42/`. Cortado is a separate
package. The 3×13 sample replaces an 807,435-byte black map cell with a 19,479-byte
sparse cell, a 1,658-byte template and 368 bytes of registration for two slots.

For the full catalogue, the estimate uses 924 usable slots across 37 room
pools. It encodes one sample per active pool and layout pair, including the
two fixed layouts, for 132 templates and 125,653 bytes. Generic perimeter
tiles and a generator pad approximate the regular templates. The 924 roof
pads occupy 915,399 bytes in 37 sparse cells, with a 96,360-byte allowance for
placement and template registration. That gives 6.70 MB installed. Budgeting
the overhead of all 106 current cells with the same roof coverage raises it to
7.98 MB. Both scenarios retain the current 5.56 MB of non-map files.

Allow about 7–9 MB for a fresh-world basement package if the rest of the
catalogue can drop the black cells. These are projections from encoded samples
and modeled placement, and any legacy maps shipped for existing worlds would
add to the installed size.

## L-shaped smoke test

```sh
PYTHONDONTWRITEBYTECODE=1 python3 tools/basement-experiment/build.py .local/basement-irregular-NEW --irregular
```

The disposable `RVBasementIrregularProbe` uses a 6×4 wing joined to a 3×9
aisle. On Mac Build 42.21.0 single-player, the game assigned both legs the
same room ID and excluded the cutout. Rear entry and battery lighting worked.
The scripted walk into the wing timed out. Using normal movement and the
game's Walk To command, the player crossed from the wing into the aisle, then
used Exit to return to the Step Van.

[In-game screenshot](../../docs/evidence/basement-irregular-20261109/room.png)
and [native log](../../docs/evidence/basement-irregular-20261109/native.txt).
