# Pruning review — choices only

Use the **L-number** on each image. Add a **P-number** when changing only one shared pool: for example, “remove L033 from P33 / G10”. Cell-specific feedback can say “L106, A2”. These catalogue IDs are fixed in `layout-ids.json`. The following suggestions do **not** apply any map, allocation or save change.

[All drawings by floor size and every exact vehicle registration](index.md) · [Visual browser](catalog.html)

## First investigate the displaced camper slot

**L030 / P29.T05 / slot 20** is the highest-priority technical finding. `Base.Trailercamperscamp` registers first entry `[22501,12004,0]`; its 60-tile grid therefore places slot 20 at **[22741,12184,0]**. Both original and converted maps instead put that slot's eight room-floor squares at **x=22742–22743, y=12192–12195**. No floor square exists at the registered entry. The room has the same furniture arrangement as the normal L027 hospital-bed/microwave/dispenser theme, but the entry-relative geometry differs; it has its own image ID to prevent hiding this defect during deduplication.

The immutable map source is [world_75_40.lotpack](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/maps/vehicle_interior/world_75_40.lotpack), with the corresponding working native floor in [world_88_47.lotpack](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/maps/vehicle_interior/world_88_47.lotpack). The exact registration source is [TrailercamperServerDeal.lua](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailercamperServerDeal.lua:3). Current aliases in that file include the two KI5 Scamp trailer aliases; see **P29** in the index for every script identity. The current entry guard can fail/recover when a floor is missing; this research did not allocate the bad slot in game. Recommend a separate repair review or an explicitly chosen template correction for **slot 20**, rather than rejecting every normal L027 room. No fix is applied here.

![L030 — displaced camper slot 20](images/L030.png)

## Strong shortlist: litter and weak cardboard themes

These are reasonable first choices if the aim is more usable starts with less decorative junk. This is a judgement from compiled contents, not a claim that litter sprites block walking. A theme with a bed or useful storage can still be deliberately kept for atmosphere.

| Reference | Current pool(s) | Why review it |
| --- | --- | --- |
| **L008** | P32 Ford E150; P34 short van | Six-cell littered room, battered box and torn posters; no conventional bed, cold storage or kitchen. |
| **L033** | P33 G10 | Eight-cell litter theme with one battered cardboard container. Already removed from P31 Chevy; still current in G10. |
| **L014 / L032 / L080 / L087** | P37 vanilla StepVan / P33 G10 / P10 F700 / P16 ISO container | Primarily cardboard storage. Keep the stronger crate/shelf/military-storage alternatives if cargo layouts are wanted. |
| **L040 / L053 / L078** | P26 moving trailer / P11 Isuzu / P10 F700 | Mostly floor litter, pallets or a rain barrel, with limited useful equipment. L078 is historical in P27 semi but current in F700. |
| **L083 / L085 / L117** | P15 short schoolbus / P14 schoolbus | Littered variants of existing seating plans. Clean seating versions remain available. L083 additionally has an unlabelled prop. |
| **L023 / L064 / L097** | P19 SWAT van / P18 SWAT truck / P20 SWAT W900 | Littered bench/locker variants; each pool has cleaner alternatives. These still have some useful storage. |
| **L110 / L115** | P12 Navistar box | Cardboard/litter or litter/rain-barrel starts with weak home facilities. |
| **L128 / L134** | P28 W900 / P25 Mega trailer | Large littered cargo rooms; much of the available footprint buys debris. |
| **L141** | P13 double-decker | Littered two-deck passenger layout; compare L140's cleaner equivalent. |
| **L028 / L002** | P29 camper / P30 semi sleeper | Lower-priority candidates: makeshift sleeping arrangements and litter, compared with better-equipped alternatives in the same pools. |

## Specialist props: review their purpose before keeping them

**L052** (P11 industrial machinery), **L112/L130** (P12/P28 distillery equipment), **L114** (P12 security terminals/blood-bank props), **L127** (P28 roadwork cargo), **L090** (P16 gold-themed props) and **L018** (P37 art/valuables cargo) are conspicuous thematic cargo layouts. Native definitions do not establish useful crafting, communication, medical or production functions just because the artwork resembles equipment. Several have no native inventory-container definition at all. They deserve manual review if the desired pool is practical living space.

Do not lump **L079/L113/L135** crate storage, **L088** metal shelves, **L089** military storage or **L054/L035** cold storage into the same category: their native container/appliance definitions provide a concrete storage purpose. Dense stacks can warrant a walking/loot-access test, but this pass does not prove an access failure.

## Bare starts: a separate preference

Bare templates are **L004, L013, L031, L041, L051, L077, L086, L111, L126 and L133**. Their floor sizes range from 6 to 39. They are useful as build-your-own shells and are easy to identify in the catalogue.

The user explicitly retained **L031** in the Chevy curation. Recommend keeping that choice unless changed deliberately. Removing all bare starts would be a different policy from removing trash/cardboard. If desired, a later choice can retain one bare shell per size or per pool; physical room identities must still be preserved.

## Retain as the practical baseline

- Current **P31 Chevy**: L031 empty, L034 oak bed, L035 cold storage, L036 bed/toaster. The toaster is native **Small Chrome Toaster**, not a microwave or oven. Distribution remains **7/6/6/6**.
- Current **P27 semi**: **L137 living quarters** (13 slots) and **L138 mixed furniture/appliances** (12 slots), both with the current empty runtime extension. L137 retains the furnishing of original P27.T07 / L081, while L138 retains original P27.T04 / L076; the additional floor makes the current plans distinct. The living theme has a bed/fridge but lacks a full kitchen; the mixed furniture theme has an oven/fridge but lacks a conventional bed and sink. Neither equals the custom Ford home.
- **L106 / P39 Complete Repair**: fixed custom **3×8** home. **L139 / P38 Ford**: fixed custom **3×13** home. Each repeats in 25 independent rooms. They are separate pools, not random upstream themes. The diagrams reflect the finalized `81aa21a` working state, including the Step-Van's A2 locker, A7–A8 wardrobe and C7–C8 bed/medicine position.
- Purposeful ambulance, camper, RV, yacht, military-storage and sleeper arrangements can be retained according to vehicle role. Missing a home kitchen alone does not make an ambulance or passenger bus defective.

## Boundaries of any later pruning

Changing fresh map templates does not erase furniture or cargo already saved in chunks. A later approved change should preserve all 25 identities and coordinates, use retained templates, and keep original/repair persistence contracts. The displaced camper slot needs particular care because its floor and entry disagree. All suggestions above remain unapplied pending the user's choices.
