# Applied interior pruning — 2026-10-25

**Local implementation: 43 retired designs; 104-design logical library (89 furnished + 15 empty), with 103 currently selectable designs.** L148 is the unassigned 3×8 empty library alternative; both fixed custom homes keep all 25 furnished rooms. New empty references are L144–L150.

Original RV Interior 1.4.14 authors: **Maxwelt and RobRendell**; preserve upstream assets/credits and [UPSTREAM.md](../../UPSTREAM.md). This is a private repair fork.

## What changed

- Updated 232 selection slots: 231 template replacements plus one quarantined allocation, covering 4,250 checked target squares across original pool cells. Retired IDs no longer occur in fresh selectable slot plans. Already-retained slots keep their existing tile arrays.
- Each of the 35 non-fixed current pools has exactly one logical empty design available, sometimes repeated in several independent physical slots. All 15 footprint designs exist in the library, including the irregular yacht and both bus decks.
- Profession-only choices use exact authoritative vehicle script names. Examples: Spiffo dining stays with the Navistar Spiffo profile; distillery equipment with Knox/Scarlet distillery profiles; Isuzu electrical and refrigerated cargo stay with their matching variants; laundry racks stay with the laundry StepVan. Generic trade/utility cargo restrictions are explicit reviewed lists, not string/brand guesses at runtime.
- New allocation performs one bounded free-slot scan and one random choice. It preserves canonical ownership and accepts existing assignments unchanged. A client cannot request a different profession or theme through command fields.
- All 25 native identities remain in each original pool. Camper slot 20 is quarantined from fresh random allocation because its original entry lies outside its floor; its old map and existing saved identity are untouched. The other 24 slots remain available to fresh camper allocation.
- The current six-crate Complete Repair and Ford home compiled assets remain checksum-identical to their pre-pruning manifests. No room, cargo, power reserve, light state, save file or persistent assignment is migrated or deleted. Existing saved chunks may retain previous furnishing.

## Verification and remaining runtime work

`./scripts/validate.sh` passes: **48 Lua files, 15 translation dictionaries, 16 Lua specs and seven Python specs**. Upstream manifest entries are intact. The independent binary decoder verifies all target replacements, native header metadata, every square/room reference, complete chunk-level spans, all retained rooms, roofs, unrelated tiles, the yacht shape and both empty-bus decks/stairs. The builder is idempotent and `--check` reproduces the map manifest and Lua policy.

The allocator regression exercises role matching, spoofed client fields, bounded exhaustion with incompatible slots still free, repeated entry, existing incompatible assignments, the quarantined saved camper identity, fixed-home/external-pool behavior, and separate SP/MP host dispatch paths. These are host results; no new in-game allocation/walking/power/save/reload acceptance is claimed. Dense crate access and the many original furnished themes still need native checks.

## Coordination / deployment

At the user’s request, the active exterior/livery chat was inspected. This work leaves its exterior registration/assets, fixed-home sources, decoration work and shared compatibility document alone. No preview sync, Git staging, commit, push, game launch or game control was performed for this iteration. Those shared operations are deliberately deferred while the exterior chat is active.

## Pool selection after pruning

Each entry below is a distinct design ID. Compatible capacities can be lower than 25 when a pool reserves role-specific templates. Existing assignments are never rerolled to fit these rules.

| Pool | Current distinct designs | Slot distribution | Profession-restricted designs |
| --- | --- | --- | --- |
| P01 / Base.ATAArmyBus | L077, L068, L067, L069 | L077: 1, L068: 6, L067: 11, L069: 7 | None |
| P02 / Base.ATAPrisonBus | L077, L071 | L077: 12, L071: 13 | None |
| P03 / Base.ATASchoolBus | L073, L068, L077, L075 | L073: 5, L068: 9, L077: 5, L075: 6 | None |
| P04 / Base.93c10boxambulance | L051, L047, L048, L049, L046 | L051: 1, L047: 5, L048: 5, L049: 5, L046: 9 | None |
| P05 / Base.93c10vanambulance | L019, L031, L021, L020 | L019: 5, L031: 1, L021: 10, L020: 9 | None |
| P06 / Base.86econolineambulance | L145, L038, L039, L037 | L145: 1, L038: 10, L039: 5, L037: 9 | None |
| P07 / Base.BoatMotor | L111, L108, L107, L109 | L111: 1, L108: 8, L107: 9, L109: 7 | None |
| P08 / Base.BoatSailingYacht | L149, L125, L124 | L149: 1, L125: 12, L124: 12 | None |
| P09 / Base.86bounder | L100, L101, L102, L103, L147 | L100: 5, L101: 5, L102: 6, L103: 6, L147: 3 | None |
| P10 / Base.f700box | L076, L077, L082, L079, L081 | L076: 5, L077: 5, L082: 5, L079: 5, L081: 5 | L082 |
| P11 / Base.isuzubox | L050, L051, L052, L054 | L050: 7, L051: 6, L052: 6, L054: 6 | L052, L054 |
| P12 / Base.88navistarbox | L116, L111, L112, L113 | L116: 6, L111: 6, L112: 7, L113: 6 | L112, L116 |
| P13 / Base.DoubleDeckerBus | L140, L150 | L140: 13, L150: 12 | None |
| P14 / Base.schoolbus | L111, L118, L119 | L111: 5, L118: 14, L119: 6 | L119 |
| P15 / Base.schoolbusshort | L077, L068 | L077: 12, L068: 13 | None |
| P16 / Base.isoContainer2 | L077, L088, L089 | L077: 8, L088: 9, L089: 8 | None |
| P17 / Base.86econolinerv | L091, L092, L077, L093, L094, L095 | L091: 5, L092: 5, L077: 1, L093: 5, L094: 5, L095: 4 | None |
| P18 / Base.87macktruckswat | L063, L146, L066 | L063: 9, L146: 8, L066: 8 | None |
| P19 / Base.chevystepvanswat | L022, L031, L024 | L022: 9, L031: 8, L024: 8 | None |
| P20 / Base.88W900swat | L096, L077, L098, L099 | L096: 6, L077: 6, L098: 7, L099: 6 | None |
| P21 / Base.TrailerHomeExplorer | L051, L056, L055, L057 | L051: 1, L056: 9, L055: 10, L057: 5 | None |
| P22 / Base.TrailerHomeHartman | L051, L059, L058 | L051: 1, L059: 12, L058: 12 | None |
| P23 / Base.TrailerHome | L060, L061, L051 | L060: 10, L061: 9, L051: 6 | None |
| P24 / Base.TrailerM128van | L111, L120, L121, L122, L123 | L111: 1, L120: 7, L121: 5, L122: 6, L123: 6 | None |
| P25 / Base.TrailerTSMega | L135, L133, L136 | L135: 9, L133: 8, L136: 8 | None |
| P26 / Base.Trailermovingbig | L043, L041, L042, L044, L045 | L043: 5, L041: 5, L042: 5, L044: 5, L045: 5 | None |
| P27 / Base.Trailersemi | L133, L138, L137 | L133: 1, L138: 12, L137: 12 | None |
| P28 / Base.88w900 | L126, L127, L129, L130 | L126: 6, L127: 7, L129: 6, L130: 6 | L127, L129, L130 |
| P29 / Base.Trailercamperscamp | L026, L027, L031, L029 | L026: 8, L027: 6, L031: 5, L029: 5; slot 20 quarantined | None |
| P30 / Rotators.SemiTruck | L001, L144, L003 | L001: 10, L144: 5, L003: 10 | None |
| P31 / Base.chevystepvan | L031, L034, L035, L036 | L031: 7, L034: 6, L035: 6, L036: 6 | None |
| P32 / Base.86fordE150 | L004, L009, L006, L007 | L004: 6, L009: 6, L006: 7, L007: 6 | L007, L009 |
| P33 / Base.93G10van | L034, L031, L035, L036 | L034: 7, L031: 6, L035: 6, L036: 6 | None |
| P34 / Base.93vandurashort | L009, L004, L007, L006 | L009: 6, L004: 6, L007: 7, L006: 6 | L007, L009 |
| P37 / Base.StepVan | L004, L015, L017 | L004: 8, L015: 9, L017: 8 | L017 |
| P38 / Base.FordTranscontinentalTrailer | L139 (fixed) | 25 unchanged | None |
| P39 / Base.85chevyStepVanTheCompleteRepair | L106 (fixed) | 25 unchanged | None |

## Review

Use the L-number buttons in the applied catalogue. Select a pool to show its actual empty-room entry and structure; the shared logical empty design keeps the same ID across compatible pools. The historical research images and original proposal remain unchanged. L106’s applied image is refreshed from the compiled six-crate home, not the earlier pre-crate drawing.

[Applied catalogue data](catalog.json) · [Historical proposal](../nomad-layout-catalog-20261024/pruning-proposal-v1-20261024.md) · [Development selection source](../../tools/interior-curation/selection.json) · [Native checksum manifest](../interior-curation-map.json)

## Integration update — 2026-10-25

The main session reviewed the complete pending changes for the user's explicit
commit-and-push-all request. The combined validator passes with 48 Lua files,
15 translation dictionaries, 16 Lua specs and seven Python specs. The payload
was checksum-synced to the standard isolated Mac preview, without changing its
enabled-mod list. The active Tour session remains on the separately verified
Nomad exterior snapshot. Pruning native acceptance remains pending.

The Deck deliberately retains the verified exterior snapshot `4ce55a6` while
the user is playing it. This broader pruning was not copied into a running
Deck session. A later deployment must run the normal checksum sync after that
session ends; pushing Git changes does not update the installed Deck payload.
