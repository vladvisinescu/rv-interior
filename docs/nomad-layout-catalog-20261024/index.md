# Nomad Wheels / RV Interior layout catalogue — 2026-10-24

Private compiled-map research. Original RV Interior 1.4.14: **Maxwelt and RobRendell**; see [upstream attribution](../../UPSTREAM.md). No gameplay layout, save, enabled-mod list, Git index or deployment was changed by this catalogue.

**37 current pools / 172 exact script registrations; 143 globally unique interior templates, 140 occurring in current pools.** Two additional pools are vanilla-addon references with no current registration. A shared theme is drawn once, while every pool and physical slot remains listed. “Current” means available through the working registration if that exact vehicle exists; it does not claim every legacy vehicle mod is installed.

**Floor size means enclosed floor tiles, including furniture footprints**, not free walking area. The double-decker has two 24-tile floors. The yacht has 32 tiles in a 4×9 bounding box. The shared semi currently has 18 compiled tiles plus a 21-tile empty runtime extension; original drawings show 18.

Open [the searchable visual catalogue](catalog.html), or browse by floor size below. All image cards are single-column plans sized for phone viewing. Full cell sprites, native labels and flags appear in the catalogue, JSON and per-size documents.

## Giving feedback

Use the large **L-number** on an image, plus a cell such as **A2** when relevant. The **P-number** identifies a vehicle pool when a layout has several uses. Examples: “L033: remove from P33 / G10”; “L031: keep empty”; “L106: move A2 locker”. IDs are recorded in `layout-ids.json` and remain fixed across follow-up catalogue refreshes; new layouts receive new IDs. No layout changes are applied by this catalogue.

## Browse by floor size

| Interior floor tiles | Unique drawings | Current drawings | Contact sheets |
| --- | ---: | ---: | --- |
| 4 | 3 | 3 | [4-tile diagrams](size-04.md) |
| 6 | 15 | 12 | [6-tile diagrams](size-06.md) |
| 8 | 18 | 18 | [8-tile diagrams](size-08.md) |
| 9 | 3 | 3 | [9-tile diagrams](size-09.md) |
| 10 | 6 | 6 | [10-tile diagrams](size-10.md) |
| 12 | 17 | 17 | [12-tile diagrams](size-12.md) |
| 15 | 4 | 4 | [15-tile diagrams](size-15.md) |
| 18 | 33 | 33 | [18-tile diagrams](size-18.md) |
| 21 | 6 | 6 | [21-tile diagrams](size-21.md) |
| 24 | 1 | 1 | [24-tile diagrams](size-24.md) |
| 27 | 17 | 17 | [27-tile diagrams](size-27.md) |
| 32 | 2 | 2 | [32-tile diagrams](size-32.md) |
| 33 | 6 | 6 | [33-tile diagrams](size-33.md) |
| 39 | 8 | 8 | [39-tile diagrams](size-39.md) |
| 48 | 4 | 4 | [48-tile diagrams](size-48.md) |

## Pool and vehicle index

Theme counts are unique within each pool. Original slot lists and current slot lists are separate. Links on every script identity point to its exact literal registration; loop call lines are also recorded in the JSON. Multiple aliases do not create more room templates.

### P01 — Base.ATAArmyBus

Status: current; original themes 3; current themes 3.

Current canonical: [Base.ATAArmyBus](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/ATAArmyBusServerDeal.lua:1). First entry `[23101, 12006, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: none.

Original canonical: [Base.ATAArmyBus](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/ATAArmyBusServerDeal.lua:1). First entry `[23101, 12006, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: none.

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P01.T01 / [L067](catalog.html#L067) | Military locker + bar seating | 1, 4, 7, 9, 10, 11, 13, 15, 16, 19, 20, 23 | 1, 4, 7, 9, 10, 11, 13, 15, 16, 19, 20, 23 |
| P01.T02 / [L068](catalog.html#L068) | Plain bar seating | 2, 3, 6, 8, 17, 21 | 2, 3, 6, 8, 17, 21 |
| P01.T03 / [L069](catalog.html#L069) | Military storage + reduced seating | 5, 12, 14, 18, 22, 24, 25 | 5, 12, 14, 18, 22, 24, 25 |

### P02 — Base.ATAPrisonBus

Status: current; original themes 3; current themes 3.

Current canonical: [Base.ATAPrisonBus](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/ATAPrisonBusServerDeal.lua:1). First entry `[22801, 12606, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: none.

Original canonical: [Base.ATAPrisonBus](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/ATAPrisonBusServerDeal.lua:1). First entry `[22801, 12606, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: none.

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P02.T01 / [L070](catalog.html#L070) | Custody seats + crate / locker | 1, 4, 14, 18, 22, 25 | 1, 4, 14, 18, 22, 25 |
| P02.T02 / [L071](catalog.html#L071) | Custody seats + locker | 2, 5, 6, 9, 12, 19, 23 | 2, 5, 6, 9, 12, 19, 23 |
| P02.T03 / [L072](catalog.html#L072) | Custody seats | 3, 7, 8, 10, 11, 13, 15, 16, 17, 20, 21, 24 | 3, 7, 8, 10, 11, 13, 15, 16, 17, 20, 21, 24 |

### P03 — Base.ATASchoolBus

Status: current; original themes 4; current themes 4.

Current canonical: [Base.ATASchoolBus](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/ATASchoolBusServerDeal.lua:1). First entry `[22501, 12606, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: none.

Original canonical: [Base.ATASchoolBus](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/ATASchoolBusServerDeal.lua:1). First entry `[22501, 12606, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: none.

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P03.T01 / [L073](catalog.html#L073) | Dining bus | 1, 3, 9, 12, 24 | 1, 3, 9, 12, 24 |
| P03.T02 / [L068](catalog.html#L068) | Plain bar seating | 2, 5, 8, 10, 13, 16, 17, 19, 21 | 2, 5, 8, 10, 13, 16, 17, 19, 21 |
| P03.T03 / [L074](catalog.html#L074) | Bar seating + plush | 4, 7, 14, 15, 23 | 4, 7, 14, 15, 23 |
| P03.T04 / [L075](catalog.html#L075) | Curtained utility bus | 6, 11, 18, 20, 22, 25 | 6, 11, 18, 20, 22, 25 |

### P04 — Base.93c10boxambulance

Status: current; original themes 4; current themes 4.

Current canonical: [Base.93c10boxambulance](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/AmbulanceBoxServerDeal.lua:1). First entry `[24001, 12000, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.87gmcc7000ambulance](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/AmbulanceBoxServerDeal.lua:7), [Base.93frieghtlignerambulance](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/AmbulanceBoxServerDeal.lua:8), [Base.93frieghtlignerambulancefire](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/AmbulanceBoxServerDeal.lua:9).

Original canonical: [Base.93c10boxambulance](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/AmbulanceBoxServerDeal.lua:1). First entry `[24001, 12000, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: [Base.87gmcc7000ambulance](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/AmbulanceBoxServerDeal.lua:7), [Base.93frieghtlignerambulance](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/AmbulanceBoxServerDeal.lua:8), [Base.93frieghtlignerambulancefire](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/AmbulanceBoxServerDeal.lua:9).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P04.T01 / [L046](catalog.html#L046) | Large medical bed + sink | 1, 5, 7, 8, 11, 15, 19, 20, 22, 23 | 1, 5, 7, 8, 11, 15, 19, 20, 22, 23 |
| P04.T02 / [L047](catalog.html#L047) | Hospital bed + theatre seats | 2, 9, 13, 17, 24 | 2, 9, 13, 17, 24 |
| P04.T03 / [L048](catalog.html#L048) | Patient chairs + bloodbag | 3, 6, 12, 18, 21 | 3, 6, 12, 18, 21 |
| P04.T04 / [L049](catalog.html#L049) | Medical desk + bed + radio | 4, 10, 14, 16, 25 | 4, 10, 14, 16, 25 |

### P05 — Base.93c10vanambulance

Status: current; original themes 3; current themes 3.

Current canonical: [Base.93c10vanambulance](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/AmbulanceC10ServerDeal.lua:1). First entry `[24000, 12600, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.97bushAmbulance](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/AmbulanceC10ServerDeal.lua:7).

Original canonical: [Base.93c10vanambulance](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/AmbulanceC10ServerDeal.lua:1). First entry `[24000, 12600, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: [Base.97bushAmbulance](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/AmbulanceC10ServerDeal.lua:7).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P05.T01 / [L019](catalog.html#L019) | Patient chairs + scale | 1, 6, 12, 18, 21 | 1, 6, 12, 18, 21 |
| P05.T02 / [L020](catalog.html#L020) | Medical bed + sink | 2, 4, 9, 10, 13, 15, 16, 20, 22, 24 | 2, 4, 9, 10, 13, 15, 16, 20, 22, 24 |
| P05.T03 / [L021](catalog.html#L021) | Patient chairs + medical desk | 3, 5, 7, 8, 11, 14, 17, 19, 23, 25 | 3, 5, 7, 8, 11, 14, 17, 19, 23, 25 |

### P06 — Base.86econolineambulance

Status: current; original themes 3; current themes 3.

Current canonical: [Base.86econolineambulance](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/AmbulanceEconolineServerDeal.lua:1). First entry `[24001, 12300, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.80f350ambulance](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/AmbulanceEconolineServerDeal.lua:7).

Original canonical: [Base.86econolineambulance](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/AmbulanceEconolineServerDeal.lua:1). First entry `[24001, 12300, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: [Base.80f350ambulance](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/AmbulanceEconolineServerDeal.lua:7).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P06.T01 / [L037](catalog.html#L037) | Large medical bed + sink | 1, 4, 8, 10, 13, 14, 16, 17, 21, 23 | 1, 4, 8, 10, 13, 14, 16, 17, 21, 23 |
| P06.T02 / [L038](catalog.html#L038) | Hospital bed + drawers | 2, 5, 6, 7, 11, 15, 18, 20, 24, 25 | 2, 5, 6, 7, 11, 15, 18, 20, 24, 25 |
| P06.T03 / [L039](catalog.html#L039) | Medical bed + counters | 3, 9, 12, 19, 22 | 3, 9, 12, 19, 22 |

### P07 — Base.BoatMotor

Status: current; original themes 3; current themes 3.

Current canonical: [Base.BoatMotor](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BoatMotorServerDeal.lua:1). First entry `[23101, 12907, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.BoatMotor_Ground](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BoatMotorServerDeal.lua:7).

Original canonical: [Base.BoatMotor](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BoatMotorServerDeal.lua:1). First entry `[23101, 12907, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: [Base.BoatMotor_Ground](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BoatMotorServerDeal.lua:7).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P07.T01 / [L107](catalog.html#L107) | Beds + bathroom + TV | 1, 3, 6, 10, 11, 14, 17, 19, 23, 24 | 1, 3, 6, 10, 11, 14, 17, 19, 23, 24 |
| P07.T02 / [L108](catalog.html#L108) | Lounge + kitchenette + shower | 2, 5, 9, 12, 15, 18, 21, 22 | 2, 5, 9, 12, 15, 18, 21, 22 |
| P07.T03 / [L109](catalog.html#L109) | Bed + office / radio | 4, 7, 8, 13, 16, 20, 25 | 4, 7, 8, 13, 16, 20, 25 |

### P08 — Base.BoatSailingYacht

Status: current; original themes 2; current themes 2.

Current canonical: [Base.BoatSailingYacht](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BoatSailingYachtServerDeal.lua:1). First entry `[22502, 13208, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.BoatSailingYacht_Ground](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BoatSailingYachtServerDeal.lua:9).

Original canonical: [Base.BoatSailingYacht](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BoatSailingYachtServerDeal.lua:1). First entry `[22502, 13208, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: [Base.BoatSailingYacht_Ground](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BoatSailingYachtServerDeal.lua:9).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P08.T01 / [L124](catalog.html#L124) | Yacht home + lounge | 1, 4, 5, 7, 10, 11, 13, 15, 18, 19, 22, 23, 25 | 1, 4, 5, 7, 10, 11, 13, 15, 18, 19, 22, 23, 25 |
| P08.T02 / [L125](catalog.html#L125) | Yacht home + office | 2, 3, 6, 8, 9, 12, 14, 16, 17, 20, 21, 24 | 2, 3, 6, 8, 9, 12, 14, 16, 17, 20, 21, 24 |

### P09 — Base.86bounder

Status: current; original themes 6; current themes 6.

Current canonical: [Base.86bounder](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BounderServerDeal.lua:1). First entry `[22501, 12306, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: none.

Original canonical: [Base.86bounder](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BounderServerDeal.lua:1). First entry `[22501, 12306, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: none.

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P09.T01 / [L100](catalog.html#L100) | Blue bed + kitchenette | 1, 7, 9, 19, 24 | 1, 7, 9, 19, 24 |
| P09.T02 / [L101](catalog.html#L101) | Twin simple beds + trailer kitchen | 2, 6, 11, 15, 18 | 2, 6, 11, 15, 18 |
| P09.T03 / [L102](catalog.html#L102) | Bunks + kitchenette | 3, 4, 12, 13, 20, 22 | 3, 4, 12, 13, 20, 22 |
| P09.T04 / [L103](catalog.html#L103) | Fancy bed + full washroom | 5, 10, 14, 16, 17, 21 | 5, 10, 14, 16, 17, 21 |
| P09.T05 / [L104](catalog.html#L104) | Twin beds + kitchen + plush | 8, 25 | 8, 25 |
| P09.T06 / [L105](catalog.html#L105) | Makeshift barrel / crate kitchen | 23 | 23 |

### P10 — Base.f700box

Status: current; original themes 7; current themes 7.

Current canonical: [Base.f700box](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BoxF700ServerDeal.lua:1). First entry `[23401, 12900, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.87macktruckbox](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BoxF700ServerDeal.lua:7), [Base.93fl70box](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BoxF700ServerDeal.lua:8), [Base.SC_FordF700BoxTruck](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BoxF700ServerDeal.lua:9), [Base.SC_FordF700GigaMart](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BoxF700ServerDeal.lua:10), [Base.SC_FordF700Greenes](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BoxF700ServerDeal.lua:11), [Base.SC_FordF700MacTools](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BoxF700ServerDeal.lua:12), [Base.87fordF700box](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BoxF700ServerDeal.lua:21).

Original canonical: [Base.f700box](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BoxF700ServerDeal.lua:1). First entry `[23401, 12900, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: [Base.87macktruckbox](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BoxF700ServerDeal.lua:7), [Base.93fl70box](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BoxF700ServerDeal.lua:8), [Base.SC_FordF700BoxTruck](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BoxF700ServerDeal.lua:9), [Base.SC_FordF700GigaMart](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BoxF700ServerDeal.lua:10), [Base.SC_FordF700Greenes](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BoxF700ServerDeal.lua:11), [Base.SC_FordF700MacTools](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BoxF700ServerDeal.lua:12).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P10.T01 / [L076](catalog.html#L076) | Mixed furniture + appliances | 1, 8, 19, 22 | 1, 8, 19, 22 |
| P10.T02 / [L077](catalog.html#L077) | Empty | 2, 6, 14, 17, 24 | 2, 6, 14, 17, 24 |
| P10.T03 / [L078](catalog.html#L078) | Litter + pallets | 3, 9, 11, 16 | 3, 9, 11, 16 |
| P10.T04 / [L079](catalog.html#L079) | Crates + small bins | 4, 12, 18, 25 | 4, 12, 18, 25 |
| P10.T05 / [L080](catalog.html#L080) | Cardboard storage | 5, 13, 21 | 5, 13, 21 |
| P10.T06 / [L081](catalog.html#L081) | Living quarters | 7, 15, 23 | 7, 15, 23 |
| P10.T07 / [L082](catalog.html#L082) | Building materials | 10, 20 | 10, 20 |

### P11 — Base.isuzubox

Status: current; original themes 5; current themes 5.

Current canonical: [Base.isuzubox](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BoxIsuzuServerDeal.lua:1). First entry `[23701, 12300, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.isuzuboxelec](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BoxIsuzuServerDeal.lua:7), [Base.isuzuboxfood](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BoxIsuzuServerDeal.lua:8), [Base.ATA_Luton](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BoxIsuzuServerDeal.lua:9).

Original canonical: [Base.isuzubox](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BoxIsuzuServerDeal.lua:1). First entry `[23701, 12300, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: [Base.isuzuboxelec](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BoxIsuzuServerDeal.lua:7), [Base.isuzuboxfood](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BoxIsuzuServerDeal.lua:8), [Base.ATA_Luton](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BoxIsuzuServerDeal.lua:9).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P11.T01 / [L050](catalog.html#L050) | Mixed crates / baskets | 1, 8, 12, 20, 22 | 1, 8, 12, 20, 22 |
| P11.T02 / [L051](catalog.html#L051) | Empty | 2, 6, 14, 18, 24 | 2, 6, 14, 18, 24 |
| P11.T03 / [L052](catalog.html#L052) | Unlabelled industrial machinery | 3, 9, 15, 19, 25 | 3, 9, 15, 19, 25 |
| P11.T04 / [L053](catalog.html#L053) | Litter + torn posters | 4, 10, 11, 17, 23 | 4, 10, 11, 17, 23 |
| P11.T05 / [L054](catalog.html#L054) | Industrial cold storage | 5, 7, 13, 16, 21 | 5, 7, 13, 16, 21 |

### P12 — Base.88navistarbox

Status: current; original themes 7; current themes 7.

Current canonical: [Base.88navistarbox](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BoxNavistarServerDeal.lua:1). First entry `[23401, 12600, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.88navistarboxknoxdistillery](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BoxNavistarServerDeal.lua:7), [Base.88navistarboxlectromax](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BoxNavistarServerDeal.lua:8), [Base.88navistarboxmail](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BoxNavistarServerDeal.lua:9), [Base.88navistarboxspiffo](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BoxNavistarServerDeal.lua:10).

Original canonical: [Base.88navistarbox](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BoxNavistarServerDeal.lua:1). First entry `[23401, 12600, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: [Base.88navistarboxknoxdistillery](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BoxNavistarServerDeal.lua:7), [Base.88navistarboxlectromax](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BoxNavistarServerDeal.lua:8), [Base.88navistarboxmail](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BoxNavistarServerDeal.lua:9), [Base.88navistarboxspiffo](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BoxNavistarServerDeal.lua:10).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P12.T01 / [L110](catalog.html#L110) | Cardboard + litter | 1, 10, 13, 17, 23 | 1, 10, 13, 17, 23 |
| P12.T02 / [L111](catalog.html#L111) | Empty | 2, 8, 11, 19, 24 | 2, 8, 11, 19, 24 |
| P12.T03 / [L112](catalog.html#L112) | Unlabelled distillery equipment | 3, 14, 16 | 3, 14, 16 |
| P12.T04 / [L113](catalog.html#L113) | Crate storage | 4, 9, 25 | 4, 9, 25 |
| P12.T05 / [L114](catalog.html#L114) | Terminals + blood-bank props | 5, 15, 22 | 5, 15, 22 |
| P12.T06 / [L115](catalog.html#L115) | Litter + rain barrel | 6, 7, 18, 21 | 6, 7, 18, 21 |
| P12.T07 / [L116](catalog.html#L116) | Spiffo dining cargo | 12, 20 | 12, 20 |

### P13 — Base.DoubleDeckerBus

Status: current; original themes 4; current themes 4.

Current canonical: [Base.DoubleDeckerBus](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BusDoubleDeckerServerDeal.lua:1). First entry `[24302, 12007, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: none.

Original canonical: [Base.DoubleDeckerBus](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BusDoubleDeckerServerDeal.lua:1). First entry `[24302, 12007, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: none.

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P13.T01 / [L140](catalog.html#L140) | Passenger seating, two decks | 1, 3, 6, 9, 14, 16, 17, 18, 23 | 1, 3, 6, 9, 14, 16, 17, 18, 23 |
| P13.T02 / [L141](catalog.html#L141) | Littered passenger seating | 2, 7, 8, 11, 12, 19, 21 | 2, 7, 8, 11, 12, 19, 21 |
| P13.T03 / [L142](catalog.html#L142) | Seating + unlabelled overlays | 4, 10, 15, 20, 22, 25 | 4, 10, 15, 20, 22, 25 |
| P13.T04 / [L143](catalog.html#L143) | Extra passenger seating | 5, 13, 24 | 5, 13, 24 |

### P14 — Base.schoolbus

Status: current; original themes 3; current themes 3.

Current canonical: [Base.schoolbus](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BusSchoolServerDeal.lua:1). First entry `[22801, 12010, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.prisonbus_jefferson](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BusSchoolServerDeal.lua:7), [Base.prisonbus_meade](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BusSchoolServerDeal.lua:8), [Base.87rtsbus](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BusSchoolServerDeal.lua:9), [Base.87fordB700military](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BusSchoolServerDeal.lua:10), [Base.87fordB700prison](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BusSchoolServerDeal.lua:11), [Base.87fordB700school](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BusSchoolServerDeal.lua:12).

Original canonical: [Base.schoolbus](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BusSchoolServerDeal.lua:1). First entry `[22801, 12010, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: [Base.prisonbus_jefferson](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BusSchoolServerDeal.lua:7), [Base.prisonbus_meade](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BusSchoolServerDeal.lua:8), [Base.87rtsbus](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BusSchoolServerDeal.lua:9), [Base.87fordB700military](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BusSchoolServerDeal.lua:10), [Base.87fordB700prison](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BusSchoolServerDeal.lua:11), [Base.87fordB700school](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BusSchoolServerDeal.lua:12).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P14.T01 / [L117](catalog.html#L117) | Littered bar seating + plush | 1, 3, 4, 8, 12, 19, 22 | 1, 3, 4, 8, 12, 19, 22 |
| P14.T02 / [L118](catalog.html#L118) | Plain bar seating | 2, 5, 7, 9, 10, 11, 14, 15, 16, 18, 20, 21, 23, 24 | 2, 5, 7, 9, 10, 11, 14, 15, 16, 18, 20, 21, 23, 24 |
| P14.T03 / [L119](catalog.html#L119) | Curtained utility + microwave | 6, 13, 17, 25 | 6, 13, 17, 25 |

### P15 — Base.schoolbusshort

Status: current; original themes 4; current themes 4.

Current canonical: [Base.schoolbusshort](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BusSchoolshortServerDeal.lua:1). First entry `[23101, 12306, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.87rtsbusshort](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/BusSchoolshortServerDeal.lua:6).

Original canonical: [Base.schoolbusshort](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BusSchoolshortServerDeal.lua:1). First entry `[23101, 12306, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: [Base.87rtsbusshort](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/BusSchoolshortServerDeal.lua:6).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P15.T01 / [L083](catalog.html#L083) | Seating + unlabelled prop / litter | 1, 9, 11, 12, 20, 24 | 1, 9, 11, 12, 20, 24 |
| P15.T02 / [L084](catalog.html#L084) | Seating + battered box | 2, 7, 18, 23 | 2, 7, 18, 23 |
| P15.T03 / [L068](catalog.html#L068) | Plain bar seating | 3, 6, 8, 13, 14, 15, 17, 19, 21, 25 | 3, 6, 8, 13, 14, 15, 17, 19, 21, 25 |
| P15.T04 / [L085](catalog.html#L085) | Littered bar seating | 4, 5, 10, 16, 22 | 4, 5, 10, 16, 22 |

### P16 — Base.isoContainer2

Status: current; original themes 5; current themes 5.

Current canonical: [Base.isoContainer2](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/ContainerServerDeal.lua:1). First entry `[24001, 13200, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.isoContainer4](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/ContainerServerDeal.lua:7).

Original canonical: [Base.isoContainer2](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/ContainerServerDeal.lua:1). First entry `[24001, 13200, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: [Base.isoContainer4](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/ContainerServerDeal.lua:7).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P16.T01 / [L086](catalog.html#L086) | Empty | 1, 3, 4, 6, 8, 10, 11, 13, 17, 18, 21, 23 | 1, 3, 4, 6, 8, 10, 11, 13, 17, 18, 21, 23 |
| P16.T02 / [L087](catalog.html#L087) | Cardboard storage | 2, 7, 14, 16, 22 | 2, 7, 14, 16, 22 |
| P16.T03 / [L088](catalog.html#L088) | Metal shelving | 5, 12, 20 | 5, 12, 20 |
| P16.T04 / [L089](catalog.html#L089) | Military storage | 9, 15, 19, 24 | 9, 15, 19, 24 |
| P16.T05 / [L090](catalog.html#L090) | Gold-themed props | 25 | 25 |

### P17 — Base.86econolinerv

Status: current; original themes 5; current themes 5.

Current canonical: [Base.86econolinerv](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/EconolineServerDeal.lua:1). First entry `[22801, 12306, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: none.

Original canonical: [Base.86econolinerv](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/EconolineServerDeal.lua:1). First entry `[22801, 12306, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: none.

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P17.T01 / [L091](catalog.html#L091) | Double bed + full kitchen | 1, 4, 7, 14, 16 | 1, 4, 7, 14, 16 |
| P17.T02 / [L092](catalog.html#L092) | Dinette + microwave kitchen | 2, 6, 15, 18, 19 | 2, 6, 15, 18, 19 |
| P17.T03 / [L093](catalog.html#L093) | Trailer dinette + oven | 3, 5, 8, 12, 21, 23 | 3, 5, 8, 12, 21, 23 |
| P17.T04 / [L094](catalog.html#L094) | Lounge + oven kitchen | 9, 10, 11, 13, 22 | 9, 10, 11, 13, 22 |
| P17.T05 / [L095](catalog.html#L095) | Fancy bed + microwave kitchen | 17, 20, 24, 25 | 17, 20, 24, 25 |

### P18 — Base.87macktruckswat

Status: current; original themes 4; current themes 4.

Current canonical: [Base.87macktruckswat](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/SwatTruckServerDeal.lua:1). First entry `[23701, 12900, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.93FL70swat](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/SwatTruckServerDeal.lua:6), [Base.87fordF700bank](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/SwatTruckServerDeal.lua:14), [Base.87fordF700swat](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/SwatTruckServerDeal.lua:16).

Original canonical: [Base.87macktruckswat](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/SwatTruckServerDeal.lua:1). First entry `[23701, 12900, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: [Base.93FL70swat](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/SwatTruckServerDeal.lua:6).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P18.T01 / [L063](catalog.html#L063) | Bench seats + crate / chest | 1, 8, 11, 18, 23, 24 | 1, 8, 11, 18, 23, 24 |
| P18.T02 / [L064](catalog.html#L064) | Littered benches + lockers | 2, 6, 13, 20, 22 | 2, 6, 13, 20, 22 |
| P18.T03 / [L065](catalog.html#L065) | Bench seats only | 3, 5, 7, 9, 12, 16, 19, 21 | 3, 5, 7, 9, 12, 16, 19, 21 |
| P18.T04 / [L066](catalog.html#L066) | Lockers + benches + crate | 4, 10, 14, 15, 17, 25 | 4, 10, 14, 15, 17, 25 |

### P19 — Base.chevystepvanswat

Status: current; original themes 4; current themes 4.

Current canonical: [Base.chevystepvanswat](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/SwatVanServerDeal.lua:1). First entry `[23700, 13200, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.97bushmaster](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/SwatVanServerDeal.lua:7), [Base.85chevyStepVanSWAT](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/SwatVanServerDeal.lua:16).

Original canonical: [Base.chevystepvanswat](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/SwatVanServerDeal.lua:1). First entry `[23700, 13200, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: [Base.97bushmaster](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/SwatVanServerDeal.lua:7).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P19.T01 / [L022](catalog.html#L022) | Benches + mixed lockers | 1, 3, 4, 8, 14, 20, 25 | 1, 3, 4, 8, 14, 20, 25 |
| P19.T02 / [L023](catalog.html#L023) | Littered benches + chest | 2, 7, 15, 17, 23 | 2, 7, 15, 17, 23 |
| P19.T03 / [L024](catalog.html#L024) | Security monitors + HAM desk | 5, 9, 13, 16, 22 | 5, 9, 13, 16, 22 |
| P19.T04 / [L025](catalog.html#L025) | Benches + military locker | 6, 10, 11, 12, 18, 19, 21, 24 | 6, 10, 11, 12, 18, 19, 21, 24 |

### P20 — Base.88W900swat

Status: current; original themes 4; current themes 4.

Current canonical: [Base.88W900swat](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/SwatW900ServerDeal.lua:1). First entry `[23701, 12600, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.88w900firedept](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/SwatW900ServerDeal.lua:6).

Original canonical: [Base.88W900swat](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/SwatW900ServerDeal.lua:1). First entry `[23701, 12600, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: [Base.88w900firedept](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/SwatW900ServerDeal.lua:6).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P20.T01 / [L096](catalog.html#L096) | Benches + military lockers | 1, 8, 15, 17, 19, 23 | 1, 8, 15, 17, 19, 23 |
| P20.T02 / [L097](catalog.html#L097) | Littered benches + locker | 2, 5, 10, 12, 18, 21 | 2, 5, 10, 12, 18, 21 |
| P20.T03 / [L098](catalog.html#L098) | Benches + crate / chest / lockers | 3, 6, 7, 14, 20, 24, 25 | 3, 6, 7, 14, 20, 24, 25 |
| P20.T04 / [L099](catalog.html#L099) | Benches + metal lockers / counters | 4, 9, 11, 13, 16, 22 | 4, 9, 11, 13, 16, 22 |

### P21 — Base.TrailerHomeExplorer

Status: current; original themes 3; current themes 3.

Current canonical: [Base.TrailerHomeExplorer](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailerHomeExplorerServerDeal.lua:1). First entry `[22501, 12904, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.Trailer54FlyingCloud22](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailerHomeExplorerServerDeal.lua:28).

Original canonical: [Base.TrailerHomeExplorer](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/TrailerHomeExplorerServerDeal.lua:1). First entry `[22501, 12904, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: none.

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P21.T01 / [L055](catalog.html#L055) | Bed + oven / microwave / toilet | 1, 3, 4, 6, 10, 11, 13, 15, 16, 20, 22 | 1, 3, 4, 6, 10, 11, 13, 15, 16, 20, 22 |
| P21.T02 / [L056](catalog.html#L056) | Bed + toaster / toilet | 2, 7, 8, 14, 17, 19, 23, 24, 25 | 2, 7, 8, 14, 17, 19, 23, 24, 25 |
| P21.T03 / [L057](catalog.html#L057) | Bed + microwave / toilet | 5, 9, 12, 18, 21 | 5, 9, 12, 18, 21 |

### P22 — Base.TrailerHomeHartman

Status: current; original themes 2; current themes 2.

Current canonical: [Base.TrailerHomeHartman](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailerHomeHartmanServerDeal.lua:1). First entry `[22801, 12904, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.Trailer61Airflyte](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailerHomeHartmanServerDeal.lua:28), [Base.Trailer61Astrodome](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailerHomeHartmanServerDeal.lua:29).

Original canonical: [Base.TrailerHomeHartman](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/TrailerHomeHartmanServerDeal.lua:1). First entry `[22801, 12904, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: none.

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P22.T01 / [L058](catalog.html#L058) | Hospital bed + full kitchen / TV | 1, 3, 5, 6, 7, 10, 12, 13, 17, 20, 21, 23, 24 | 1, 3, 5, 6, 7, 10, 12, 13, 17, 20, 21, 23, 24 |
| P22.T02 / [L059](catalog.html#L059) | Hospital bed + military storage | 2, 4, 8, 9, 11, 14, 15, 16, 18, 19, 22, 25 | 2, 4, 8, 9, 11, 14, 15, 16, 18, 19, 22, 25 |

### P23 — Base.TrailerHome

Status: current; original themes 3; current themes 3.

Current canonical: [Base.TrailerHome](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailerHomeServerDeal.lua:1). First entry `[23101, 12604, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.Trailer61Bambi16](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailerHomeServerDeal.lua:28).

Original canonical: [Base.TrailerHome](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/TrailerHomeServerDeal.lua:1). First entry `[23101, 12604, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: none.

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P23.T01 / [L060](catalog.html#L060) | Crafted bed + full kitchen / TV | 1, 5, 8, 12, 15, 16, 20, 21, 22, 24 | 1, 5, 8, 12, 15, 16, 20, 21, 22, 24 |
| P23.T02 / [L061](catalog.html#L061) | Blue bed + full kitchen / TV | 2, 3, 7, 10, 13, 17, 18, 23, 25 | 2, 3, 7, 10, 13, 17, 18, 23, 25 |
| P23.T03 / [L062](catalog.html#L062) | Simple bed + sink / cardboard | 4, 6, 9, 11, 14, 19 | 4, 6, 9, 11, 14, 19 |

### P24 — Base.TrailerM128van

Status: current; original themes 4; current themes 4.

Current canonical: [Base.TrailerM128van](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailerM128ServerDeal.lua:1). First entry `[22801, 13201, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.TrailerM129van](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailerM128ServerDeal.lua:7).

Original canonical: [Base.TrailerM128van](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/TrailerM128ServerDeal.lua:1). First entry `[22801, 13201, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: [Base.TrailerM129van](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/TrailerM128ServerDeal.lua:7).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P24.T01 / [L120](catalog.html#L120) | Locker / military cargo | 1, 2, 7, 14, 19, 20, 22, 23 | 1, 2, 7, 14, 19, 20, 22, 23 |
| P24.T02 / [L121](catalog.html#L121) | Bunks + sink / mini fridge | 3, 10, 11, 18, 24 | 3, 10, 11, 18, 24 |
| P24.T03 / [L122](catalog.html#L122) | Mess hall + oven | 4, 6, 13, 15, 17, 21 | 4, 6, 13, 15, 17, 21 |
| P24.T04 / [L123](catalog.html#L123) | Utility / clothes / crates | 5, 8, 9, 12, 16, 25 | 5, 8, 9, 12, 16, 25 |

### P25 — Base.TrailerTSMega

Status: current; original themes 5; current themes 5.

Current canonical: [Base.TrailerTSMega](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailerMegaServerDeal.lua:1). First entry `[23101, 13200, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: none.

Original canonical: [Base.TrailerTSMega](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/TrailerMegaServerDeal.lua:1). First entry `[23101, 13200, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: none.

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P25.T01 / [L132](catalog.html#L132) | Makeshift mattress + anvil / barrels | 1, 8, 12, 16, 24 | 1, 8, 12, 16, 24 |
| P25.T02 / [L133](catalog.html#L133) | Empty | 2, 6, 11, 20, 21 | 2, 6, 11, 20, 21 |
| P25.T03 / [L134](catalog.html#L134) | Litter + pallets | 3, 10, 13, 19, 22 | 3, 10, 13, 19, 22 |
| P25.T04 / [L135](catalog.html#L135) | Dense crate storage | 4, 9, 15, 17, 25 | 4, 9, 15, 17, 25 |
| P25.T05 / [L136](catalog.html#L136) | Barrel cargo | 5, 7, 14, 18, 23 | 5, 7, 14, 18, 23 |

### P26 — Base.Trailermovingbig

Status: current; original themes 6; current themes 6.

Current canonical: [Base.Trailermovingbig](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailerMovingServerDeal.lua:1). First entry `[23700, 12000, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: none.

Original canonical: [Base.Trailermovingbig](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/TrailerMovingServerDeal.lua:1). First entry `[23700, 12000, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: none.

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P26.T01 / [L040](catalog.html#L040) | Litter + rain barrel | 1, 8, 15, 23 | 1, 8, 15, 23 |
| P26.T02 / [L041](catalog.html#L041) | Empty | 2, 6, 13, 19, 22 | 2, 6, 13, 19, 22 |
| P26.T03 / [L042](catalog.html#L042) | Bed + oven / fridge / washer | 3, 14, 17, 24 | 3, 14, 17, 24 |
| P26.T04 / [L043](catalog.html#L043) | Bedroom furniture cargo | 4, 10, 21 | 4, 10, 21 |
| P26.T05 / [L044](catalog.html#L044) | Wardrobe / washer cargo | 5, 9, 12, 18, 25 | 5, 9, 12, 18, 25 |
| P26.T06 / [L045](catalog.html#L045) | Lounge / oven cargo | 7, 11, 16, 20 | 7, 11, 16, 20 |

### P27 — Base.Trailersemi

Status: current; original themes 7; current themes 2.

Current canonical: [Base.Trailersemi](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailerSemiServerDeal.lua:1). First entry `[23401, 13200, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.TrailerM747lowbed](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailerSemiServerDeal.lua:7), [Rotators.SemiTruckBox](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailerSemiServerDeal.lua:8).

Original canonical: [Base.Trailersemi](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/TrailerSemiServerDeal.lua:1). First entry `[23401, 13200, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: [Base.TrailerM747lowbed](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/TrailerSemiServerDeal.lua:7), [Rotators.SemiTruckBox](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/TrailerSemiServerDeal.lua:8).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P27.T01 / [L077](catalog.html#L077) | Empty | 1, 7, 14, 23 | — |
| P27.T02 / [L078](catalog.html#L078) | Litter + pallets | 2, 9, 16, 20 | — |
| P27.T03 / [L079](catalog.html#L079) | Crates + small bins | 3, 13, 25 | — |
| P27.T04 / [L076](catalog.html#L076) | Mixed furniture + appliances | 4, 6, 22 | — |
| P27.T05 / [L082](catalog.html#L082) | Building materials | 5, 17, 21 | — |
| P27.T06 / [L080](catalog.html#L080) | Cardboard storage | 8, 11, 15, 18 | — |
| P27.T07 / [L081](catalog.html#L081) | Living quarters | 10, 12, 19, 24 | — |
| P27.C01 / [L137](catalog.html#L137) | Living quarters + empty extension | — | 1, 3, 7, 9, 10, 12, 13, 15, 17, 19, 20, 23, 24 |
| P27.C02 / [L138](catalog.html#L138) | Mixed furniture + empty extension | — | 2, 4, 5, 6, 8, 11, 14, 16, 18, 21, 22, 25 |

### P28 — Base.88w900

Status: current; original themes 6; current themes 6.

Current canonical: [Base.88w900](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailerW900ServerDeal.lua:1). First entry `[23401, 12300, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.88w900fossoil](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailerW900ServerDeal.lua:7), [Base.88w900massgenfacvo](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailerW900ServerDeal.lua:8), [Base.88w900scarletdist](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailerW900ServerDeal.lua:9), [Rotators.SemiTrailerVan](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailerW900ServerDeal.lua:10).

Original canonical: [Base.88w900](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/TrailerW900ServerDeal.lua:1). First entry `[23401, 12300, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: [Base.88w900fossoil](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/TrailerW900ServerDeal.lua:7), [Base.88w900massgenfacvo](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/TrailerW900ServerDeal.lua:8), [Base.88w900scarletdist](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/TrailerW900ServerDeal.lua:9), [Rotators.SemiTrailerVan](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/TrailerW900ServerDeal.lua:10).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P28.T01 / [L126](catalog.html#L126) | Empty | 1, 7, 14, 18, 22, 24 | 1, 7, 14, 18, 22, 24 |
| P28.T02 / [L127](catalog.html#L127) | Roadwork cargo | 2, 9, 13 | 2, 9, 13 |
| P28.T03 / [L128](catalog.html#L128) | Litter + rain barrels | 3, 12, 15, 23 | 3, 12, 15, 23 |
| P28.T04 / [L129](catalog.html#L129) | Produce crates / baskets | 4, 8, 16, 21, 25 | 4, 8, 16, 21, 25 |
| P28.T05 / [L130](catalog.html#L130) | Unlabelled distillery equipment | 5, 10, 17 | 5, 10, 17 |
| P28.T06 / [L131](catalog.html#L131) | Office cubicles / desks | 6, 11, 19, 20 | 6, 11, 19, 20 |

### P29 — Base.Trailercamperscamp

Status: current; original themes 5; current themes 5.

Current canonical: [Base.Trailercamperscamp](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailercamperServerDeal.lua:1). First entry `[22501, 12004, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.Trailer87Scamp13](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailercamperServerDeal.lua:28), [Base.Trailer87Scamp16](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailercamperServerDeal.lua:29).

Original canonical: [Base.Trailercamperscamp](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/TrailercamperServerDeal.lua:1). First entry `[22501, 12004, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: none.

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P29.T01 / [L026](catalog.html#L026) | Bed + trailer kitchenette | 1, 5, 9, 13, 15, 21, 23, 24 | 1, 5, 9, 13, 15, 21, 23, 24 |
| P29.T02 / [L027](catalog.html#L027) | Hospital bed + microwave / water | 2, 10, 16, 25 | 2, 10, 16, 25 |
| P29.T03 / [L028](catalog.html#L028) | Mattress + litter / antique TV | 3, 4, 8, 11, 12, 14, 19 | 3, 4, 8, 11, 12, 14, 19 |
| P29.T04 / [L029](catalog.html#L029) | Simple bed + sink / antique TV | 6, 7, 17, 18, 22 | 6, 7, 17, 18, 22 |
| P29.T05 / [L030](catalog.html#L030) | Hospital bed + water: displaced slot 20 | 20 | 20 |

### P30 — Rotators.SemiTruck

Status: current; original themes 3; current themes 3.

Current canonical: [Rotators.SemiTruck](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TruckSemiServerDeal.lua:1). First entry `[23401, 12001, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.ATAPetyarbuiltSleeper](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TruckSemiServerDeal.lua:6), [Base.ATAPetyarbuiltSleeperLong](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TruckSemiServerDeal.lua:7).

Original canonical: [Rotators.SemiTruck](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/TruckSemiServerDeal.lua:1). First entry `[23401, 12001, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: [Base.ATAPetyarbuiltSleeper](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/TruckSemiServerDeal.lua:6), [Base.ATAPetyarbuiltSleeperLong](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/TruckSemiServerDeal.lua:7).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P30.T01 / [L001](catalog.html#L001) | Simple sleeper + mini fridge | 1, 4, 7, 8, 11, 15, 18, 20, 23, 24 | 1, 4, 7, 8, 11, 15, 18, 20, 23, 24 |
| P30.T02 / [L002](catalog.html#L002) | Crafted sleeper + litter | 2, 6, 12, 16, 22 | 2, 6, 12, 16, 22 |
| P30.T03 / [L003](catalog.html#L003) | Hospital sleeper + mini fridge | 3, 5, 9, 10, 13, 14, 17, 19, 21, 25 | 3, 5, 9, 10, 13, 14, 17, 19, 21, 25 |

### P31 — Base.chevystepvan

Status: current; original themes 6; current themes 4.

Current canonical: [Base.chevystepvan](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:1). First entry `[24600, 12300, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.93vandura](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:7), [Base.93vanduraKnoxDisti](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:8), [Base.93vanduraScarlet](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:9), [Base.93vandurafossoil](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:10), [Base.93vanduramassgenfacvo](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:11), [Base.93vanduraspiffo](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:12), [Base.85chevyStepVan](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:22), [Base.85chevyStepVanBlacksmith](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:23), [Base.85chevyStepVanButchers](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:24), [Base.85chevyStepVanCitrusWave](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:25), [Base.85chevyStepVanDelirosPlonkies](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:26), [Base.85chevyStepVanFlorist](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:27), [Base.85chevyStepVanGenuine](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:28), [Base.85chevyStepVanHerald](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:29), [Base.85chevyStepVanJorgensen](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:30), [Base.85chevyStepVanLibrary](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:31), [Base.85chevyStepVanLvAirportCatering](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:32), [Base.85chevyStepVanLvMotorshop](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:33), [Base.85chevyStepVanMarineBites](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:34), [Base.85chevyStepVanMasonry](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:35), [Base.85chevyStepVanMrHuangsLaundry](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:36), [Base.85chevyStepVanPostal](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:37), [Base.85chevyStepVanPropane](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:38), [Base.85chevyStepVanRandys](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:39), [Base.85chevyStepVanScarletOak](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:40), [Base.85chevyStepVanSeHospitality](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:41), [Base.85chevyStepVanSePaintingServices](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:42), [Base.85chevyStepVanSmartCut](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:43), [Base.85chevyStepVanSunBallz](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:44), [Base.85chevyStepVanTimelessGlass](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:45), [Base.85chevyStepVanUsLogistics](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:46), [Base.85chevyStepVanZippeeMarket](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:47).

Original canonical: [Base.chevystepvan](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanChevyServerDeal.lua:1). First entry `[24600, 12300, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: [Base.93vandura](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanChevyServerDeal.lua:7), [Base.93vanduraKnoxDisti](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanChevyServerDeal.lua:8), [Base.93vanduraScarlet](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanChevyServerDeal.lua:9), [Base.93vandurafossoil](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanChevyServerDeal.lua:10), [Base.93vanduramassgenfacvo](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanChevyServerDeal.lua:11), [Base.93vanduraspiffo](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanChevyServerDeal.lua:12).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P31.T01 / [L031](catalog.html#L031) | Empty | 1, 6, 13, 20, 22 | 1, 2, 6, 13, 14, 20, 22 |
| P31.T02 / [L032](catalog.html#L032) | Cardboard storage | 2, 8, 14, 18 | — |
| P31.T03 / [L033](catalog.html#L033) | Litter + battered box | 3, 9, 15, 17, 21 | — |
| P31.T04 / [L034](catalog.html#L034) | Oak double-bed room | 4, 10, 19, 25 | 3, 4, 10, 15, 19, 25 |
| P31.T05 / [L035](catalog.html#L035) | Cold storage | 5, 11, 24 | 5, 8, 11, 17, 21, 24 |
| P31.T06 / [L036](catalog.html#L036) | Bed + toaster counters | 7, 12, 16, 23 | 7, 9, 12, 16, 18, 23 |

### P32 — Base.86fordE150

Status: current; original themes 6; current themes 6.

Current canonical: [Base.86fordE150](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanFordServerDeal.lua:1). First entry `[24300, 12300, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.86fordE150dnd](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanFordServerDeal.lua:7), [Base.86fordE150mm](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanFordServerDeal.lua:8), [Base.86fordE150pd](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanFordServerDeal.lua:9), [Base.86fordE150slide](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanFordServerDeal.lua:10), [Base.86econoline](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanFordServerDeal.lua:11), [Base.86econolineflorist](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanFordServerDeal.lua:12), [Base.SC_FordF700ArmoredBank](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanFordServerDeal.lua:13), [Base.SC_FordF700ArmoredPolice](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanFordServerDeal.lua:14).

Original canonical: [Base.86fordE150](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanFordServerDeal.lua:1). First entry `[24300, 12300, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: [Base.86fordE150dnd](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanFordServerDeal.lua:7), [Base.86fordE150mm](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanFordServerDeal.lua:8), [Base.86fordE150pd](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanFordServerDeal.lua:9), [Base.86fordE150slide](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanFordServerDeal.lua:10), [Base.86econoline](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanFordServerDeal.lua:11), [Base.86econolineflorist](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanFordServerDeal.lua:12), [Base.SC_FordF700ArmoredBank](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanFordServerDeal.lua:13), [Base.SC_FordF700ArmoredPolice](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanFordServerDeal.lua:14).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P32.T01 / [L004](catalog.html#L004) | Empty | 1, 8, 15, 18, 23 | 1, 8, 15, 18, 23 |
| P32.T02 / [L005](catalog.html#L005) | Two makeshift mattresses | 2, 14, 20, 22 | 2, 14, 20, 22 |
| P32.T03 / [L006](catalog.html#L006) | Bed + trailer fridge / cupboards | 3, 10, 12, 24 | 3, 10, 12, 24 |
| P32.T04 / [L007](catalog.html#L007) | Bench seats only | 4, 6, 11, 17 | 4, 6, 11, 17 |
| P32.T05 / [L008](catalog.html#L008) | Litter + battered box | 5, 7, 13, 16, 19, 21 | 5, 7, 13, 16, 19, 21 |
| P32.T06 / [L009](catalog.html#L009) | Security desk / monitors | 9, 25 | 9, 25 |

### P33 — Base.93G10van

Status: current; original themes 6; current themes 6.

Current canonical: [Base.93G10van](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanG10ServerDeal.lua:1). First entry `[24600, 12000, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.93G10KnoxDisti](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanG10ServerDeal.lua:7), [Base.93G10Scarlet](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanG10ServerDeal.lua:8), [Base.93G10fossoil](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanG10ServerDeal.lua:9), [Base.93G10massgenfacvo](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanG10ServerDeal.lua:10), [Base.93G10vanlectromax](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanG10ServerDeal.lua:11), [Base.86fordE150long](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanG10ServerDeal.lua:12), [Base.83gmcG1500lwb](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanG10ServerDeal.lua:21), [Base.83gmcG1500aTeam](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanG10ServerDeal.lua:23).

Original canonical: [Base.93G10van](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanG10ServerDeal.lua:1). First entry `[24600, 12000, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: [Base.93G10KnoxDisti](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanG10ServerDeal.lua:7), [Base.93G10Scarlet](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanG10ServerDeal.lua:8), [Base.93G10fossoil](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanG10ServerDeal.lua:9), [Base.93G10massgenfacvo](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanG10ServerDeal.lua:10), [Base.93G10vanlectromax](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanG10ServerDeal.lua:11), [Base.86fordE150long](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanG10ServerDeal.lua:12).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P33.T01 / [L033](catalog.html#L033) | Litter + battered box | 1, 8, 15, 16, 22 | 1, 8, 15, 16, 22 |
| P33.T02 / [L031](catalog.html#L031) | Empty | 2, 6, 13, 19, 23 | 2, 6, 13, 19, 23 |
| P33.T03 / [L032](catalog.html#L032) | Cardboard storage | 3, 7, 11, 21 | 3, 7, 11, 21 |
| P33.T04 / [L034](catalog.html#L034) | Oak double-bed room | 4, 10, 17 | 4, 10, 17 |
| P33.T05 / [L036](catalog.html#L036) | Bed + toaster counters | 5, 9, 14, 20, 25 | 5, 9, 14, 20, 25 |
| P33.T06 / [L035](catalog.html#L035) | Cold storage | 12, 18, 24 | 12, 18, 24 |

### P34 — Base.93vandurashort

Status: current; original themes 6; current themes 6.

Current canonical: [Base.93vandurashort](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanShortServerDeal.lua:1). First entry `[24300, 12600, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.93c10vanshortlectromax](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanShortServerDeal.lua:7), [Base.93vandurashortspiffo](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanShortServerDeal.lua:8), [Base.87gmcarmouredcar](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanShortServerDeal.lua:9), [Base.ATA_VanDeRumba](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanShortServerDeal.lua:10), [Base.SC_G30BoxVan](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanShortServerDeal.lua:11), [Base.SC_G30Mail](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanShortServerDeal.lua:12), [Base.SC_G30McCoy](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanShortServerDeal.lua:13), [Base.SC_G30VanNormal](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanShortServerDeal.lua:14), [Base.SC_G30VanWindowless](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanShortServerDeal.lua:15).

Original canonical: [Base.93vandurashort](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanShortServerDeal.lua:1). First entry `[24300, 12600, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Original shared identities: [Base.93c10vanshortlectromax](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanShortServerDeal.lua:7), [Base.93vandurashortspiffo](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanShortServerDeal.lua:8), [Base.87gmcarmouredcar](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanShortServerDeal.lua:9), [Base.ATA_VanDeRumba](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanShortServerDeal.lua:10), [Base.SC_G30BoxVan](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanShortServerDeal.lua:11), [Base.SC_G30Mail](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanShortServerDeal.lua:12), [Base.SC_G30McCoy](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanShortServerDeal.lua:13), [Base.SC_G30VanNormal](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanShortServerDeal.lua:14), [Base.SC_G30VanWindowless](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior/media/lua/server/VanShortServerDeal.lua:15).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P34.T01 / [L005](catalog.html#L005) | Two makeshift mattresses | 1, 9, 19 | 1, 9, 19 |
| P34.T02 / [L004](catalog.html#L004) | Empty | 2, 8, 14, 16, 17, 21 | 2, 8, 14, 16, 17, 21 |
| P34.T03 / [L007](catalog.html#L007) | Bench seats only | 3, 7, 11, 18, 24 | 3, 7, 11, 18, 24 |
| P34.T04 / [L006](catalog.html#L006) | Bed + trailer fridge / cupboards | 4, 10, 15, 23 | 4, 10, 15, 23 |
| P34.T05 / [L008](catalog.html#L008) | Litter + battered box | 5, 6, 12, 20, 22 | 5, 6, 12, 20, 22 |
| P34.T06 / [L009](catalog.html#L009) | Security desk / monitors | 13, 25 | 13, 25 |

### P35 — Base.VanAmbulance

Status: reference addon only; original themes 3; current themes 0.

Addon canonical: [Base.VanAmbulance](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior_Vanilla/media/lua/server/AmbulanceVanServerDeal.lua:1). First entry `[24000, 12900, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Addon shared identities: [Base.SC_M1010Ambulance](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior_Vanilla/media/lua/server/AmbulanceVanServerDeal.lua:7).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P35.T01 / [L010](catalog.html#L010) | Medical bed + medicine / drawers | 1, 4, 7, 8, 11, 13, 17, 20, 21, 24 | — |
| P35.T02 / [L011](catalog.html#L011) | Medical stool + medicine / drawers | 2, 5, 6, 10, 14, 15, 18, 19, 23, 25 | — |
| P35.T03 / [L012](catalog.html#L012) | Hospital bed + medicine / drawers | 3, 9, 12, 16, 22 | — |

### P36 — Base.Van

Status: reference addon only; original themes 6; current themes 0.

Addon canonical: [Base.Van](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior_Vanilla/media/lua/server/VanServerDeal.lua:1). First entry `[24300, 12900, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Addon shared identities: [Base.VanRadio](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior_Vanilla/media/lua/server/VanServerDeal.lua:7), [Base.Radio_3N](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior_Vanilla/media/lua/server/VanServerDeal.lua:8), [Base.VanSpecial](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior_Vanilla/media/lua/server/VanServerDeal.lua:9), [Base.VanSpiffo](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior_Vanilla/media/lua/server/VanServerDeal.lua:10), [Base.Van_KnoxDisti](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior_Vanilla/media/lua/server/VanServerDeal.lua:11), [Base.Van_LectroMax](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior_Vanilla/media/lua/server/VanServerDeal.lua:12), [Base.Van_MassGenFac](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior_Vanilla/media/lua/server/VanServerDeal.lua:13), [Base.Van_Transit](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior_Vanilla/media/lua/server/VanServerDeal.lua:14).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P36.T01 / [L008](catalog.html#L008) | Litter + battered box | 1, 8, 12, 20, 22 | — |
| P36.T02 / [L004](catalog.html#L004) | Empty | 2, 10, 14, 17, 21 | — |
| P36.T03 / [L005](catalog.html#L005) | Two makeshift mattresses | 3, 9, 15, 23 | — |
| P36.T04 / [L007](catalog.html#L007) | Bench seats only | 4, 6, 16, 19 | — |
| P36.T05 / [L006](catalog.html#L006) | Bed + trailer fridge / cupboards | 5, 7, 13, 18, 24 | — |
| P36.T06 / [L009](catalog.html#L009) | Security desk / monitors | 11, 25 | — |

### P37 — Base.StepVan

Status: current; original themes 6; current themes 6.

Current canonical: [Base.StepVan](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:3). First entry `[24300, 13200, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: [Base.StepVanMail](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:10), [Base.StepVanAirportCatering](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:11), [Base.StepVan_Blacksmith](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:12), [Base.StepVan_Butchers](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:13), [Base.StepVan_Cereal](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:14), [Base.StepVan_Citr8](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:15), [Base.StepVan_CompleteRepairShop](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:16), [Base.StepVan_Florist](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:17), [Base.StepVan_Genuine_Beer](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:18), [Base.StepVan_Glass](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:19), [Base.StepVan_Heralds](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:20), [Base.StepVan_HuangsLaundry](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:21), [Base.StepVan_Jorgensen](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:22), [Base.StepVan_LouisvilleMotorShop](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:23), [Base.StepVan_LouisvilleSWAT](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:24), [Base.StepVan_MarineBites](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:25), [Base.StepVan_Masonry](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:26), [Base.StepVan_Mechanic](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:27), [Base.StepVan_MobileLibrary](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:28), [Base.StepVan_Plonkies](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:29), [Base.StepVan_Propane](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:30), [Base.StepVan_RandisPlants](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:31), [Base.StepVan_Scarlet](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:32), [Base.StepVan_SmartKut](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:33), [Base.StepVan_SouthEasternHosp](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:34), [Base.StepVan_SouthEasternPaint](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:35), [Base.StepVan_USL](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:36), [Base.StepVan_Zippee](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanStepServerDeal.lua:37).

Addon canonical: [Base.StepVan](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior_Vanilla/media/lua/server/VanStepServerDeal.lua:1). First entry `[24300, 13200, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Addon shared identities: [Base.StepVanMail](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior_Vanilla/media/lua/server/VanStepServerDeal.lua:7), [Base.StepVan_Heralds](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior_Vanilla/media/lua/server/VanStepServerDeal.lua:8), [Base.StepVan_Scarlet](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior_Vanilla/media/lua/server/VanStepServerDeal.lua:9), [Base.Trailermovingmedium](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior_Vanilla/media/lua/server/VanStepServerDeal.lua:10), [Base.moveurself](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior_Vanilla/media/lua/server/VanStepServerDeal.lua:11), [Base.TwinkiesVan](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior_Vanilla/media/lua/server/VanStepServerDeal.lua:12), [Base.SC_StepVanP30BunnyBread](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior_Vanilla/media/lua/server/VanStepServerDeal.lua:13), [Base.SC_StepVanP30ParkRanger](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior_Vanilla/media/lua/server/VanStepServerDeal.lua:14), [Base.SC_StepVanP30Police](/Users/visinescu/Zomboid/mods/RVInteriorRepair/upstream/RV_Interior_Vanilla/media/lua/server/VanStepServerDeal.lua:15).

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P37.T01 / [L013](catalog.html#L013) | Empty | 1, 8, 14, 17, 24 | 1, 8, 14, 17, 24 |
| P37.T02 / [L014](catalog.html#L014) | Cardboard storage | 2, 9, 18, 22 | 2, 9, 18, 22 |
| P37.T03 / [L015](catalog.html#L015) | Blue-bed bedroom | 3, 6, 12, 23 | 3, 6, 12, 23 |
| P37.T04 / [L016](catalog.html#L016) | Dining / TV cargo | 4, 10, 16, 20 | 4, 10, 16, 20 |
| P37.T05 / [L017](catalog.html#L017) | Clothes-rack storage | 5, 7, 11, 15, 19, 21 | 5, 7, 11, 15, 19, 21 |
| P37.T06 / [L018](catalog.html#L018) | Art / valuables cargo | 13, 25 | 13, 25 |

### P38 — Base.FordTranscontinentalTrailer

Status: current; original themes 0; current themes 1.

Current canonical: [Base.FordTranscontinentalTrailer](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/TrailerSemiServerDeal.lua:19). First entry `[25606, 13825, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: none.

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P38.C01 / [L139](catalog.html#L139) | Custom Ford home | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25 |

### P39 — Base.85chevyStepVanTheCompleteRepair

Status: current; original themes 0; current themes 1.

Current canonical: [Base.85chevyStepVanTheCompleteRepair](/Users/visinescu/Zomboid/mods/RVInteriorRepair/common/media/lua/server/VanChevyServerDeal.lua:56). First entry `[26374, 13825, 0]`; slots 1–25 use `x += ((slot−1)%5)×60`, `y += floor((slot−1)/5)×60`.

Current shared identities: none.

| Theme / layout | Description | Original slots | Current slots |
| --- | --- | --- | --- |
| P39.C01 / [L106](catalog.html#L106) | Custom Complete Repair home | — | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25 |
