# Fresh-world slim build and remaining assets — 6 November 2026

## Delivered package

[RVInteriorRepairSlim.zip](../.local/slim-build-20261106/RVInteriorRepairSlim.zip)
is a separate **fresh-world-only** build with selection ID `RVInteriorRepairSlim`.
It is **not installed or deployed**. The regular `RVInteriorRepair` payload,
existing saves, enabled-mod lists, original Workshop content and all source
artwork remain unchanged. Enable only one RV Interior version; both packages
retain the original runtime namespaces/map/tile assets.

The user selected: remove boats; remove every themed cargo layout; replace only
those cargo slots with empty rooms; retain ordinary living layouts. The build
uses exact registered pools and their known footprints, with no guessed support
for unrelated vehicle scripts.

| Measurement | Full repair | Slim package |
| --- | ---: | ---: |
| Runtime payload (`common/` + `42/`) | 136.75 MiB | **133.87 MiB** |
| Logical bytes | 143,389,657 | 140,376,031 |
| Runtime files | 664 | 656 |
| Active canonical room pools | 39 | **37** |
| Compatible registered vehicle IDs, including aliases | 189 | **185** |
| Compiled B42 cells | 124 | **122** |

**Savings: 3,013,626 bytes / 2.87 MiB / 2.1%.** The ZIP is
50,642,379 bytes (**48.30 MiB**). ZIP compression is a transport measurement,
not the installed footprint. The four custom home halos still account for
24.56 MiB; this build does not change their visual coverage.

Archive SHA-256:
`c8087a4bf0813131a3226b54cbcf67deb4eb3610d4ebc0771ecd9770c9414034`.

## Removed and replaced

- Removed motorboat/yacht registration modules, both canonical pools and both
  grounded aliases. Removed **181,475 compiled tile records** in their original
  300×300 source regions, including all Z levels, then omitted two empty B42
  cell triplets (`87_52`, `88_52`). Other B42 cells span several source regions;
  their unrelated tiles and native room references are preserved.
- Replaced **166 slots / 3,468 ground squares** across 12 pools with their
  existing same-footprint empty design. All **24 cargo design IDs** are absent
  from the slim allocation policy: laundry racks, cold storage, machinery,
  furniture loads, crates/baskets, building materials, shelving, military cargo,
  distilleries, Spiffo cargo, utility loads, roadwork, produce and barrels.
- Preserved ordinary furnished living rooms, bus/SWAT seating and security
  layouts, medical rooms, fixed homes, physical slot numbers and native geometry
  outside those exact replacements. The displaced camper slot 20 remains
  quarantined. New empty rooms keep structural floors/walls, switches and access.
- Removed cargo profession restrictions from the generated slim policy. Exact
  aliases share the same canonical fallback and ownership rules. Every retained
  registered vehicle has at least one eligible allocation; unknown vehicle
  scripts still require a valid registration and matching map pool.

The retirement list is [tools/slim/selection.json](../tools/slim/selection.json).
The complete [slot replacement list and remaining designs](evidence/slim-build-20261106/remaining-layouts.json)
records both before/after theme IDs. Dormant native boat room definitions remain
in shared-cell header metadata: the physical boat tiles and registrations are
removed, while retained room indices/building/light metadata stay exact. A future
full metadata rebuild is separate work, with little remaining byte leverage.

## Assets remaining

![Measured asset sizes](evidence/slim-build-20261106/asset-sizes.svg)

| Runtime category | Remaining | Logical size |
| --- | --- | ---: |
| Interior maps | **122 cells**, each with header/lotpack/chunkdata, plus `map.info` | **80.77 MiB** |
| Vehicle models | **88 FBX files**: bodies, doors, wheels and removable bodywork | **20.54 MiB** |
| Textures | **78 PNG files**: vehicle paint/material/mask/light art and item/menu icons | **27.06 MiB** |
| Tile texture packs | **2 packs** (`rvinterior`, `rvinterior2x`) | **1.52 MiB** |
| Shaders | **36 files**, 18 fragment plus 18 vertex shaders | **0.18 MiB** |
| Lua and translations | **50 Lua files + 16 JSON translation dictionaries** | **0.21 MiB** |
| Vehicle/item/recipe definitions | **13 script files** | **0.16 MiB** |
| Selection art/metadata and small native definitions | Poster, icon, `mod.info`, tile definitions, sandbox/depth configuration | **3.45 MiB** |

The 88 models, 78 textures, two packs and 36 shaders are unchanged. They belong
to retained vehicles/tiles and shared rendering, rather than removable standalone
boat artwork. Development Blender masters, acquired art, historical evidence
and immutable `upstream/` are also retained outside this runtime ZIP.

There are **75 selectable design variants**: **62 furnished and 13 empty**.
That is 73 designs in the existing catalogue plus the two later Nomad home
designs, reduced from 105 selectable designs in the full package. These comprise ordinary sleeping/living
rooms, kitchens/washrooms, medical interiors, buses/security seating, empty shells
and the four fixed custom homes:

- Complete Repair Step-Van home, **3×8**.
- Ford Transcontinental home, **3×13**.
- Nomad compact home, **3×5**.
- Nomad large home, **3×8**.

The retained families include campers/RVs, vans/Step-Vans, enclosed trucks,
ambulances, ATA/school/double-decker buses, SWAT vehicles, containers, moving and
semi trailers. The 37 pools retain **925 physical slot identities** before
quarantine and exact-role constraints; this is not a claim of concurrent
simulation or uniform available capacity for every vehicle script.

For every filename, byte length and hash, see the
[complete package inventory](evidence/slim-build-20261106/files.tsv).

## Build and verification

```sh
PYTHONDONTWRITEBYTECODE=1 python3 scripts/build-slim.py --output .local/slim-build-NEW
PYTHONDONTWRITEBYTECODE=1 python3 scripts/verify-slim.py .local/slim-build-NEW
PYTHONDONTWRITEBYTECODE=1 ./scripts/validate.sh
```

The builder refuses an existing output and only writes inside ignored `.local/`.
It copies the current full payload into the new package, removes only the two
named registration files, builds a separate policy, crops the boat regions and
edits exact cargo footprints. It compacts unused tile-palette entries in changed
cells and retains native square/room IDs. No Java tooling or Python dependency
ships. The ZIP also includes original attribution and fresh-world instructions.

The independent verifier uses its own map decoder: **1,573,734 unrelated squares**
in changed cells retain exact tiles and room references, shared-cell native
metadata and chunk spans remain exact, all cargo targets match approved empty
templates, and every other runtime file retains its source hash. It also checks
ZIP contents/hashes, parses all 50 shipped Lua files and loads declarations
against host event stubs to confirm **37 pools / 148 aliases** with available
allocations.

The focused regression covers all-Z cropping, exact unaffected squares and native
IDs, palette compaction, missing-floor rejection, the 166 same-size fallbacks and
unchanged living/fixed/quarantined slots. Full validation passes: upstream hashes,
52 full-repair Lua files, 16 dictionaries, **28 Lua and 30 Python host specs**.
Two independent builds produced byte-identical manifests and ZIP archives; the
temporary duplicate build was removed after verification.
See the [verification receipt](evidence/slim-build-20261106/verification.json).

**Native gameplay acceptance is pending.** No game was launched. A disposable
fresh-world check should cover cargo-to-empty entry/exit, a retained furnished
room, fixed homes, map-cell edges, power and save/reload. The normal preview sync
still deploys the full repair; it is not a slim-package installer.
