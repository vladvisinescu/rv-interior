# Original Chevy Step-Van interior variants — 2026-10-24

The original shared Chevy Step-Van pool contained **six unique 2×4 interiors**,
repeated across its 25 physical room slots. The labels below describe the
compiled furniture; they are not upstream menu names. The currently customized
Complete Repair vehicle is fixed to its separate **3×8 Nomad Wheels home**, so
these six old themes are not currently randomized for that exact vehicle.
Other shared Chevy aliases use the curated version of this original pool. SWAT has a separate
registration and pool; it is not included as a layout choice for the stock
Chevy/Expanded vehicle here.

## Approved pruning — 2026-10-24

The user removed catalogue choices **02 — Cardboard-box storage** and
**03 — Trashed storage** from the shared Chevy pool. The contact sheet below
remains a historical catalogue of the six original choices. Current templates
retain **01 — Empty**, **04 — Oak double-bed room**, **05 — Cold storage** and
**06 — Bed + toaster counters**. Complete Repair's separate custom home and
the separate SWAT pool are unchanged.

All 25 original allocation slots, entry coordinates, room identities and native
metadata remain. The 16 rooms that already had a retained theme keep their
exact original tile arrays. The nine removed-theme rooms reuse retained original
templates, giving seven empty rooms and six each of the other three themes:

| Current theme | Current physical slots |
| --- | --- |
| Empty | 1, 2, 6, 13, 14, 20, 22 |
| Oak double-bed room | 3, 4, 10, 15, 19, 25 |
| Cold storage | 5, 8, 11, 17, 21, 24 |
| Bed + toaster counters | 7, 9, 12, 16, 18, 23 |

`tools/stepvan-interiors/selection.json` records these exact choices.
`scripts/curate-stepvan-interiors.py` patches only the 200 existing ground-floor
squares across converted cells `96_48` and `97_48`; it preserves
roofs, perimeters, other vehicle maps, all native square/room references and
header metadata. It changes nine room fingerprints and adds no runtime callback
or allocation whitelist. It does not edit saved chunks or relocate player cargo;
previously saved rooms can retain their previous furnishings.

`docs/stepvan-interiors-map.json` records the checksum overlay and metadata
hashes. Validation checks that overlay and reproducibility; a full native map
conversion reapplies this curation. The independent decoded-map regression
checks all 25 choices, the 7/6/6/6 split, exact preservation of the 16 retained
rooms, golden native metadata and square/room associations, and every tile
outside the 200-square target region. Native fresh-room acceptance remains a
separate in-game check; these are host/data results.

Only `world_96_48.lotpack` and `world_97_48.lotpack` change; their headers already
contain every required sprite and stay byte-identical. The regression also scans
the two neighboring converted cells `96_49` and `97_49` to verify unchanged tiles.
A clean pre-pruning baseline rebuild reproduces all four header/pack outputs,
and a second build produces identical bytes.

## Historical original choices

![All six original layouts](images/stepvan-interior-options-20261024.png)

| Layout | Original slots | Furnishings |
| --- | --- | --- |
| 01 — Empty | 1, 6, 13, 20, 22 | Bare floor; no furniture or storage. |
| 02 — Cardboard-box storage | 2, 8, 14, 18 | Three large boxes and two small cardboard boxes. |
| 03 — Trashed storage | 3, 9, 15, 17, 21 | Loose floor litter and one battered cardboard box. |
| 04 — Oak double-bed room | 4, 10, 19, 25 | A 2×2 oak double bed, wooden counter and two wall shelves. |
| 05 — Cold storage | 5, 11, 24 | Two-cell large fridge and two-cell popsicle freezer. |
| 06 — Bed + toaster counters | 7, 12, 16, 23 | Single bed, two wooden counters, toaster and two wall shelves. |

All six original rooms have eight floor tiles, versus 24 in our custom home.
A1 is the original Chevy entry coordinate. All row/column labels use the same
map-axis convention as the custom layout diagram, but the original room has
only columns A–B and rows 1–4. The current custom entry is C1.

The bed-and-toaster layout has a native **Small Chrome Toaster**
(`appliances_cooking_01_32`), not a microwave or a full oven. The double-bed
layout uses the four-tile Large Oak bed. Its two shelf tiles sit above the bed's
A-side tiles. Cardboard storage contains three 25-capacity boxes and two
10-capacity small cardboard boxes; the trashed room has floor litter plus one
10-capacity battered cardboard box. Cold storage has a two-cell Large Fridge
and a two-cell Popsicle Freezer. Artwork/content is not an assertion that every
container is already filled or that every action has been retested in this
cataloguing pass.

## Current custom home for comparison

![Current 3×8 home](images/stepvan-interior-options-current-20261024.png)

The reference shows the separately approved revision, not another original
random variant. The dated pruning above applies only to the original shared pool.

## Exact compiled furniture

The following lists all non-floor/wall/light furniture and floor-litter tiles.
`carpentry_02_68` is a native Crafted Wall Shelves object. The two overlapping
entries at a counter or bed tile are intentional overhead/desktop furnishings.

### 01 — Empty

Slots: 1, 6, 13, 20, 22.

No furniture.

### 02 — Cardboard-box storage

Slots: 2, 8, 14, 18.

- A2: `trashcontainers_01_24`.
- A3: `furniture_storage_02_16`.
- B3: `trashcontainers_01_25`.
- A4: `furniture_storage_02_18`.
- B4: `furniture_storage_02_19`.

### 03 — Trashed storage

Slots: 3, 9, 15, 17, 21.

- A1: `trash_01_16`.
- A2: `trash_01_4`.
- B2: `trash_01_5`.
- A3: `trashcontainers_01_26`.
- B3: `trash_01_8`.
- A4: `trash_01_6`.

### 04 — Oak double-bed room

Slots: 4, 10, 19, 25.

- A2: `fixtures_counters_01_11`.
- A3: `furniture_bedding_01_53`, `carpentry_02_68`.
- B3: `furniture_bedding_01_55`.
- A4: `furniture_bedding_01_52`, `carpentry_02_68`.
- B4: `furniture_bedding_01_54`.

### 05 — Cold storage

Slots: 5, 11, 24.

- A2: `appliances_refrigeration_01_17`.
- A3: `appliances_refrigeration_01_16`.
- A4: `appliances_refrigeration_01_38`.
- B4: `appliances_refrigeration_01_39`.

### 06 — Bed + toaster counters

Slots: 7, 12, 16, 23.

- A2: `fixtures_counters_01_11`, `carpentry_02_68`, `appliances_cooking_01_32`.
- A3: `fixtures_counters_01_11`, `carpentry_02_68`.
- A4: `furniture_bedding_01_32`.
- B4: `furniture_bedding_01_33`.

## Primary sources and verification

- Immutable original: `upstream/RV_Interior/media/maps/vehicle_interior/82_41.lotheader`
  and `world_82_41.lotpack`.
- Original shared pool: `common/media/lua/server/VanChevyServerDeal.lua` registers
  first entry 24600,12300, with 60-tile spacing and the existing 25-slot grid.
- Working native B42 cells: `96_48`, `96_49`, `97_48`, `97_49`.
- Native installed tile-definition properties verified the actual appliance,
  cardboard-container, shelf and bedding names. The diagnostic property extracts
  remain ignored under `.local/`.

Before pruning, the catalogue independently decoded all 200 original ground-floor
squares, then compared their non-structural furniture arrays against all 200
working B42 squares. They matched. Deduplication of the original eight-square tile
fingerprints yields exactly the six groups listed above. Decorative door/mask
repairs do not change that furniture comparison. No game was launched or
controlled for this catalogue/pruning work. The dated pruning changes only the
specified working map templates; no original map or save was modified.

Original RV Interior authors: **Maxwelt and RobRendell**; retain their attribution
and the upstream credits documented in `UPSTREAM.md`. These diagrams are private
comparison plans derived from compiled map data, with no new license claim over
upstream material. KI5's vehicle liveries are outside this interior catalogue.


Fresh native curation samples also passed in disposable
`RVInteriorRepair_StepVanFreshPool_20261024_Run23`: slots2/3/8/9 loaded as
empty/oak-bed/cold-storage/bed-toaster respectively, with no rubbish or cardboard
objects. Only four sample chunk caches in this separate clone were reset;
existing saves were preserved. See [native evidence](stepvan-swap-native-20261024.txt).
