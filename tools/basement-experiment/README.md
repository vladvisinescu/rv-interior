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
and the repository host validator passed. The desktop probe did not reach a
playable world. Rendering, vehicle entry and return, vehicle power, and
cargo persistence across a player save and reload still need client tests.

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

The first boot checks entry, mains-off battery power, the light switch,
driver-seat return, and re-entry. It captures the lit room and saves while
inside. The second boot checks the room ID and named cargo marker, then
returns to the tagged van. Look for `RV_BASEMENT_VEHICLE` in the cache log.

The staged fixture built reproducibly and passed Lua parsing and the repository
host validator. The native client reached the fresh cache's Terms of Service
and Privacy Notice. The round trip is pending a manual acknowledgement.
