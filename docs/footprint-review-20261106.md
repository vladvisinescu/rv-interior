# Code, assets and room-footprint review — 6 November 2026

## Recommendation

**Reduce generated map background coverage before removing useful furnished rooms.**
The current payload is **136.75 MiB**; maps are **83.63 MiB (61.2%)**. The four
new dedicated home pools occupy **27.70 MiB**, of which **24.56 MiB is their 32
black background halo cell triplets**. Those cells have a purpose: hiding
surrounding terrain. They are an optimization target requiring a native visual
prototype, not an approved deletion list.

The earlier pruning already retired 43 designs without removing the 25 physical
room slots per pool. Removing more furniture themes alone will produce limited
size savings. Decide whether the goal is fewer themes, fewer supported vehicle
families, or a genuinely smaller installation; these are different changes.

No payload, original asset, game, save, enabled-mod list or deployment changed.
This review adds documentation, a read-only audit tool and its measured output.

## Evidence and method

- [Machine-readable inventory](evidence/footprint-review-20261106/inventory.json):
  logical file sizes, SHA-256 duplicate groups, original-path comparisons,
  canonical/alias registrations, decoded map-cell records and unclaimed regions.
- [Read-only audit tool](../tools/audit-footprint.py): run
  `PYTHONDONTWRITEBYTECODE=1 python3 tools/audit-footprint.py > /tmp/rv-footprint.json`.
  It loads registration declarations against host-Lua event stubs and decodes
  all 124 native map cells. It does not launch or contact PZ or inspect saves.
- [Detailed code findings](code-structure-review-20261106.md), with source locations.
- Local primary sources: immutable [original](../UPSTREAM.md), current payload,
  native map builders, manifests, specifications and runtime source. No external
  source claims or live game-performance measurements are used.

Sizes below use MiB = 1,048,576 bytes. Allocated APFS space, compressed transfer
size, texture memory, startup time and FPS are separate measurements.

## Structure versus original RV Interior 1.4.14

| Area | Original main mod | Current fork | Assessment |
| --- | ---: | ---: | --- |
| Main/runtime package | 60.16 MiB | 136.75 MiB including `42/` | Growth is primarily new vehicle art and dedicated maps |
| Compiled map cells | 40 B41 | 124 B42 | 88 converted cells plus 36 authored cells; cell counts are not comparable room counts |
| Runtime Lua | 38 files, 2,222 lines | 52 files, 4,089 lines | 24 original Lua files remain byte-identical |
| Lua source bytes | 98,281 | 193,690 | Code deletion has negligible disk leverage |
| Canonical room pools | 34 main; 3 additional optional vanilla-addon pools | 39 pools, 150 aliases | Aliases share room pools; they do not add maps |

The fork preserves `client/`, `server/`, `shared/`, runtime namespaces and the
original registration-file organization. `common/` contains shared payload;
`42/` contains B42 metadata/art. `upstream/` is an immutable reference, and
`tools/`, `tests/`, `art/`, `docs/` and ignored `.local/` are development material.
Only `common/` and `42/` are copied by [the deployment script](../scripts/sync-previews.sh).
Deleting source scenes or review screenshots therefore saves workstation space,
not installed-mod space. `.local/` currently reports roughly 11 GiB allocated;
it contains source masters and required pipeline inputs, so it is not a cache
deletion candidate. The earlier [selective cleanup receipt](export-cleanup-20261031.md)
records the retained-source boundary.

At original media paths, 28 files are identical, 17 changed and 134 absent;
616 current paths are additions. These numbers include expected map conversion
and TXT-to-JSON translation changes. An absent original path is not proof of
deleted functionality or dead content. Original attribution remains required.

## Where the installed bytes are

| Category | MiB | Priority |
| --- | ---: | --- |
| Interior maps | 83.63 | Highest potential; preserve room identity and background behavior |
| Vehicle/UI textures | 27.06 | Real deduplication and resolution opportunities |
| Vehicle models | 20.54 | All model stems have runtime text references; no orphan model identified |
| B42 poster/icon/metadata | 3.44 | Poster alone is 3.44 MiB at 2560×1440 |
| Tile texture packs | 1.52 | Small legacy-pack candidate; retain the active pack |
| Lua, translations, scripts, shaders, tile definitions | 0.56 | Maintainability/correctness matter more than size |

### 1. Authored map halos: large, intentional duplication

| Dedicated pool | Complete map set | Black-only halo cells | Vehicles affected by removing the pool |
| --- | ---: | ---: | --- |
| Ford Transcontinental home | 6.93 MiB / 9 cells | 8 | `Base.FordTranscontinentalTrailer` |
| Complete Repair home | 6.92 MiB / 9 cells | 8 | `Base.85chevyStepVanTheCompleteRepair` and its exact aliases |
| Nomad compact home | About 6.92 MiB / 9 cells | 8 | Four `Base.NWNomadCompact…` editions |
| Nomad large home | About 6.92 MiB / 9 cells | 8 | Four `Base.NWNomadMotorhome…` editions |
| **Total** | **27.70 MiB / 36 cells** | **32 / 24.56 MiB** | Four independent 25-room pools |

These are map-only costs, not each vehicle family's complete asset size. Removing
all four is not recommended; they include deliberately authored homes. The
Nomad pair's exact combined map cost is 14,515,538 bytes; the individual groups
and aliases are recorded in the manifests/inventory.

The common [cell encoder](../scripts/build-ford-interior.py) writes one real
black floor per ground square (`:26–27`, `:65–74`, `:78–114`); the
[Nomad builder](../tools/motorhome/interiors/build-maps.py:25) uses the same encoder
and full-cell halos (`:42–45`). Matching file hashes do not make their coordinate
paths interchangeable. Plain removal or symlinking is not a supported solution.

**Prototype:** on a disposable stage, retain the room/generator coordinates and
native room metadata while reducing black-floor coverage to a measured camera
envelope. Test outermost slots, maximum zoom, all camera directions, transition
loading, roof visibility, lighting and save/reload. Preserve full halos if terrain
leaks. Host geometry checks alone cannot establish visual equivalence.

### 2. Legacy map content with no bundled registration

Two original vanilla-addon pools are compiled into the shared map but have no
current bundled registration:

| Original region | Pool | Original registration |
| --- | --- | --- |
| `80_43` / world origin 24000,12900 | `Base.VanAmbulance` and `Base.SC_M1010Ambulance` | [Addon ambulance](../upstream/RV_Interior_Vanilla/media/lua/server/AmbulanceVanServerDeal.lua) |
| `81_43` / world origin 24300,12900 | `Base.Van` and eight aliases | [Addon van](../upstream/RV_Interior_Vanilla/media/lua/server/VanServerDeal.lua) |

The StepVan addon pool is intentionally active in the fork and must be retained.
Three other original regions (`82_42`, `82_43`, `82_44`) contain natural terrain,
not registered room pools. Source-region labels above are **300-tile B41 cells**;
current B42 filenames partition them into **256-tile cells**. Do not translate
this table directly into file deletion commands.

The audit conservatively finds 14 converted cells with no overlap between their
nonempty records and a registered pool's full legacy source region. Eleven have
no tile records at all; three are terrain fragments. Together their triplets
are only **734,992 bytes (0.70 MiB)**. This is a candidate inventory, not proof
that the engine has no boundary/streaming dependency. The two unused addon pools
share converted cell files with active source regions; their removal needs a
map rebuild rather than deleting every touched file. External registrations and
historical saves were not audited, so “not bundled” does not mean “never used.”

### 3. Asset cleanup: modest savings, specific dependencies

- **Duplicate textures:** 1,152,039 bytes (**1.10 MiB**) of extra copies are
  byte-identical across runtime texture paths. The two armored compact/large
  color-atlas pairs account for 939,479 bytes. They are referenced assets, not
  orphans. Consolidating requires changing all owning texture references, the
  corresponding source/export declarations and validators, while preserving
  UV layout and native mask/light behavior. Deduplicating PNGs is not a claim of
  reduced GPU memory until native resource sharing is verified.
- **Poster:** lossless PNG recompression is a low-risk trial on a staged copy;
  compare decoded pixels and dimensions. A smaller poster is an optional visual
  tradeoff. The current poster is 3,603,498 bytes, not a promised saving.
- **Six Cortado surface atlases:** total 15,955,428 bytes (**15.22 MiB**), each
  2048×2048. They carry shader material/contact information. Evaluate a lower
  resolution only with close native comparisons of panel seams, glass, grime
  and bodywork. No evidence establishes that these are safely redundant.
- **Legacy `rvinterior.pack`:** 363,550 bytes (**0.35 MiB**); active metadata
  names `pack=rvinterior2x`. This is a plausible old-resolution asset candidate,
  but verify native pack loading and standalone packaging before removing it.
  Keep both original copies under `upstream/` untouched.
- **`Cortado_Neutral.png`:** only 250 bytes and no runtime byte-string reference
  found. The installer explicitly asserts its existence, and the asset manifest
  includes it. Remove or reclassify only alongside that tooling contract; its
  size is immaterial.
- **False orphan examples:** `Item_CortadoBodyworkManual.png` is resolved from
  `Icon = CortadoBodyworkManual`; `_static.vert` files use shader naming
  conventions. A missing full filename in Lua is insufficient deletion evidence.

Black-background record duplication dominates map bytes. The audit also counts
street-underlay tile IDs underneath black masks; those are a research lead, not
automatically redundant tiles. Underlying terrain can supply engine properties
that the black render mask does not. Do not strip all additional masked tiles:
some are walls and other meaningful geometry.

## Code findings and realistic performance work

See the [ranked source review](code-structure-review-20261106.md) for evidence.

1. **Confirmed inherited bug:** `addVehicleDeleteGeneratorOffset` checks a
   singular field and writes its plural counterpart. A second call overwrites
   the first cleanup coordinate. Current bundled callers each register once.
   Correct the guard with a focused behavioral regression in the next code iteration.
2. **Strongest CPU candidate:** the 1.5-second transition protection callback
   scans all loaded zombies each tick. It also scans once after removing itself
   on expiry and lacks a nil-square guard. Preserve the protection; add lifecycle
   ownership/guards and measure before changing cadence or search strategy.
3. **Hourly power:** already bounded to one vehicle every 11 ticks, with a
   non-overlap guard. Profile generator refresh/record writes and duplicate
   trailer-room visits before caching or deduplicating work within a pass.
4. **Structure:** keep the current client/server/shared boundaries. Small private
   transition-job and pure energy-accounting modules would improve maintenance;
   broad renaming/reorganization would add save/API risk without size benefit.
5. **Preserve live contracts:** public APIs, string-resolved callbacks, ownership
   migrations, generator cleanup and one-time supply ledgers are not proven dead.

No FPS, memory, startup or streaming speedup is established. The stored
[earlier timing investigation](performance-20261021.md) is explicitly not a
controlled enabled/disabled benchmark.

## Choosing rooms to remove

The existing [applied room gallery](interior-pruning-20261025/inline-view.html)
contains 103 selectable logical designs and one library-only empty alternative,
after retiring 43 earlier designs. It covers the 25 October catalogue; the two
later Nomad home pools are additional. It is a schematic catalogue, not an
in-game screenshot or current native acceptance result.

Choose **design IDs (L-numbers)** to reduce variety, or **canonical vehicle pool
names** to remove a family. Good preference groups to review are boats, ATA buses,
double-decker/school buses, SWAT/armored interiors, specialized cargo and duplicate
van layouts. The inventory lists all 39 pools and their exact alias consumers.
No group is presumed unwanted merely because its vehicle mod may be optional.

For existing saves, keep canonical pool/instance identities, coordinates, room
metadata, power and cargo; retire new allocations first. Existing assignments
must remain readable and enterable. That compatibility approach preserves old
map coverage, so it may offer little installed-size reduction.

For substantial removal, define an explicitly separate fresh-world/slim package
or produce a tested migration before deleting allocated rooms. Do not change
`interiorSquare` from 5 globally: it participates in the persisted room-number
to coordinate calculation. Reducing only the allocation list also leaves map
bytes on disk. A packaging split must keep common tile assets, exact registrations,
public APIs and checksum manifests coherent without co-enabling conflicting
copies of the original and repair mod.

## Validation and next iteration

`PYTHONDONTWRITEBYTECODE=1 ./scripts/validate.sh` passed: upstream hashes,
52 Lua sources, 16 translation dictionaries, 28 Lua specs and 29 Python specs.
The read-only audit decoded every cell and confirmed 39 canonical pools plus
150 aliases. No native boot, multiplayer test, deployment or room deletion ran.

Recommended sequence: select unwanted families/designs; trial lossless poster
compression and explicit texture sharing; prototype smaller map halos in a
disposable stage; then rebuild selected room content with checksums and native
entry/exit, slot-edge and save/reload evidence before deployment. The inherited
offset bug and zombie callback hardening are separate small code iterations.
