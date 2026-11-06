# Shared empty-room pools — 6 November 2026

## Delivered variant

[RVInteriorRepairSlimShared.zip](../.local/slim-shared-v1-20261106/RVInteriorRepairSlimShared.zip)
uses the separate selection ID **`RVInteriorRepairSlimShared`**. It is for a
**new world**, is not installed/deployed, and must not be enabled alongside any
other RV Interior version. Earlier full/slim packages and their saves remain
unchanged. This build does not migrate an earlier package's world.

The user authorized sharing empty rooms while keeping ordinary furnished designs
and fixed homes. Matching vehicle families now draw from the same finite set of
empty rooms. **Each allocated vehicle owns one distinct physical room**; the
shared pool is a free-room allocator, not a shared cargo/storage space.

## Capacity and retained content

Six footprints occur in several vehicle families. Each now has **25 shared empty
rooms per world**, rather than separate empty capacity reserved per family.

| Empty footprint | Previous empty rooms | Shared capacity | Existing physical banks reused |
| --- | ---: | ---: | --- |
| 2×3 | 28 | 25 | StepVan, Ford E150, short GMC |
| 2×4 | 39 | 25 | Chevrolet Step-Van and GMC G10 |
| 3×4 | 34 | 25 | Isuzu box truck |
| 3×6 | 82 | 25 | Container |
| 3×9 | 44 | 25 | Navistar box truck |
| 3×13 | 38 | 25 | Mega trailer |
| **Repeated footprints** | **265** | **150** | Nine existing native banks |

Seven footprints used by only one family retain their existing 74 empty rooms.
Total empty locations fall from **339 to 224**: **115 duplicate empty rooms
retired**. All **585 furnished room locations**, four fixed-home families and
the existing camper quarantine remain. There are **810 retained physical slot
identities**, including the one quarantined slot, across 37 canonical native
regions. The 75 design variants and 185 registered compatible vehicle identities
remain available. The allocator also accepts an external alias of a known pool;
an alias explicitly requiring that pool's empty design receives shared empties.
Unknown vehicle scripts still need a valid registration.

When a shared empty pool fills, compatible furnished choices remain available.
An empty-only vehicle gets the existing clear no-free-interiors response if its
25-room footprint pool is full. Allocation samples available compatible physical
rooms uniformly, so furnished layouts remain present but their random frequency
can differ from the previous per-family distribution.

## Measured footprint

| Measurement | First slim build | Shared-empty build |
| --- | ---: | ---: |
| Extracted runtime payload | 140,376,031 bytes / 133.87 MiB | **140,300,092 bytes / 133.80 MiB** |
| Map data | 84,687,865 bytes | **84,596,233 bytes** |
| Compiled B42 cells | 122 | **122** |
| Empty room locations | 339 | **224** |
| Shipped Lua files | 50 | **52** |

**Additional net saving: 75,939 bytes (74.16 KiB).** Maps shrink by 91,632 bytes;
the routing/data module offsets part of that saving. This is primarily an
allocation/layout consolidation, **not a major disk or FPS improvement**.
Retained rooms still require their cells and black background coverage. The
24.56 MiB of custom-home halos is unchanged. Repacking cells or trimming that
background is separate work and needs native visual checks.

All **88 FBX models**, **78 texture PNGs**, **two tile packs**, **36 shader files**,
**13 vehicle/item definition files** and **16 translation dictionaries** remain
unchanged. The archive is 50,646,861 bytes. Archive compression and extracted
size are different measurements; sharing does not promise a smaller ZIP.

## Ownership and runtime implementation

The new module owns compatible-room selection and stored-room validation behind
a small interface. Vehicle ModData now persists both `interiorPool` and
`interiorInstance`. The pair identifies the actual physical bank and room;
session vehicle IDs are not used as durable ownership keys. Server room records,
power, position updates, return authorization, client return matching, safehouse
checks and API snapshots all address that physical pair.

The server constructs candidates from the authoritative exact vehicle script,
ignores client-supplied room/theme fields, and samples only unclaimed records.
Candidate lists contain at most 49 entries and cannot retry indefinitely. A
stored room retains ownership across reload and bypasses fresh profession/theme
restrictions. A foreign footprint, invalid pool or retired physical slot is
rejected. Fixed/explicit furnished requirements retain their original rooms.

The builder reuses existing native empty-room locations without moving any
retained room. It removes each retired empty room's floor, roof and perimeter
tiles at all Z levels. Shared-cell header metadata and all unrelated square/room
references stay exact. Dormant native definitions are excluded from player-room
inference, generator identification/indexing and the legacy semi repair, so that
repair cannot rebuild retired empty rooms. Admin reset releases the actual bank;
renumbering cannot claim another owner's shared room.

These changes exist only in the generated package. `common/`, `42/`, immutable
`upstream/`, installed games, saves and enabled-mod lists are unchanged. The normal
preview-sync script still deploys the full repair, not this new variant.

## Reproduce and verify

```sh
PYTHONDONTWRITEBYTECODE=1 python3 scripts/build-slim.py --shared-empty-pools --output .local/shared-NEW
PYTHONDONTWRITEBYTECODE=1 python3 scripts/verify-slim.py .local/shared-NEW
PYTHONDONTWRITEBYTECODE=1 ./scripts/validate.sh
```

The build refuses an existing output and writes only under ignored `.local/`.
Source-drift assertions protect the package-only runtime integration. No new
engine APIs, Java runtime extensions or external dependencies are introduced.
The installed game's `LuaManager.GlobalObject.require` returns an object, and
`LuaManager.RunLuaInternal` caches loaded module return values in `loadedReturn`;
this source inspection supports the installer/data-module pattern used here.

The focused host regression exercises SP/MP dispatch, cross-family uniqueness,
pool exhaustion and furnished fallback, exact generator/power and return routing,
forged target rejection, read-only snapshots, reset isolation, plain-data reload,
saved role assignments, external empty-only aliases, delayed client ModData,
wrong/stale client replies, callback cleanup, and retired-room repair suppression.
The independent map verifier reconstructs donor selection separately and checks
every changed square, metadata block, chunk span, source asset and ZIP entry.
Full validation passes **28 Lua and 31 Python host specs**. The existing client
return and public-API suites also pass against the generated shared package.
Two builds produce byte-identical manifests and ZIP archives. The final ZIP's
SHA-256 is `b0fd77c13829a38a84eab8bce56e4722ef17fce4afb815fcda1da5db6f206cd8`.

Native gameplay acceptance is **pending**. No game was launched. Host fixtures
and binary equality are not proof of native streaming, save/reload, multiplayer
replication or visual behavior. A disposable native fresh-world check should use
two different vehicle families sharing an empty footprint, then verify independent
cargo, power, exit to the correct vehicle and reload, plus a furnished/fixed home.

Receipts: [verification](evidence/shared-empty-20261106/verification.json),
[shared groups and retired locations](evidence/shared-empty-20261106/pools.json),
[complete package file inventory](evidence/shared-empty-20261106/files.tsv).
