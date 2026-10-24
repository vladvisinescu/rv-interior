# Step-Van survival interior — proposal, 2026-10-24

**Approved by the user on 2026-10-24 and implemented in the working payload.
Native acceptance is tracked in [the implementation record](stepvan-home-20261024.md).
The image retains its original approval-mockup labels as design history. No TV or chairs.**

## Selected variant

**'85 Chevrolet Step-Van Expanded — The Complete Repair**
(`Base.85chevyStepVanTheCompleteRepair`). Its repair-van livery suits a compact
mobile survival/workshop home. The installed 42.20 vehicle declaration copies
`85chevyStepVanStock`; the livery itself is not evidence of extra armour,
mechanical performance or a larger body. Existing repair-fork registration
already recognizes this exact script and uses rear entry.

Read-only primary references:

- Isolated testing copy:
  `Workshop_3614034284_85chevyStepVanExpanded/42.20/media/scripts/vehicles/professionVehicles_85chevyStepVanExpanded.txt`,
  vehicle declaration at line 137, copying `85chevyStepVanStock` and selecting
  `Vehicles_85chevyStepVanExpanded_Shell_theCompleteRepair`.
- Its adjacent `template_85chevyStepVanStock.txt`: same stock vehicle template
  used by the other Expanded liveries.
- `common/media/lua/server/VanChevyServerDeal.lua`: exact registered alias,
  shared Chevy pool, rear-only entry.
- Immutable original map `upstream/RV_Interior/media/maps/vehicle_interior/82_41.*`:
  decoded all 25 Chevy slots at 24600,12300 with a 60-tile stride. Each currently
  has a 2×4 interior floor footprint (eight tiles). The native converted first
  room in `96_48.lotheader` confirms the matching 2×4 rectangle.

## Proposed size and layout

**3×8 = 24 floor tiles**, compared with the Ford's 3×13 = 39. This is a deliberate
interior-map expansion, not a claim about scale inside the exterior vehicle
model. The approved implementation gives this exact variant a dedicated pool;
other Step-Van liveries retain their current rooms. See the implementation record
for host checks and the separately recorded native acceptance.

Rows run from the rear entry at row 1 toward the cab-facing bulkhead at row 8.
Columns A–C match the cell-label convention used for the Ford. B1–B8 remains
completely clear, with C1 connecting the rear entry to that aisle.

| Cells | Proposed furniture | Access |
| --- | --- | --- |
| A1–A2 | Lengthwise two-cell popsicle freezer | B1–B2 |
| Wall above A1 | Medicine cabinet | B1 |
| A3 | Electric oven and steel wall cupboard | B3 |
| A4 | Steel sink cabinet and wall cupboard | B4 |
| A5 | Fridge/freezer, clear wall above tall artwork | B5 |
| A6 | Water dispenser | B6 |
| A7–A8 | Two-cell single bed, pillow toward cab-facing bulkhead | B7–B8 |
| C1 | Clear rear entry and reachable light switch | B1 |
| C2 | One military armory locker | B2 |
| C3 | Three-high wooden tool-crate stack | B3 |
| C4 | Steel pantry cabinet plus matching wall cupboard; clear prep surface | B4 |
| C5 | Small utility table with military radio | B5 |
| C6 | Emergency crate: stocked backpack, extinguisher, flashlights and batteries | B6 |
| C7–C8 | Two-cell wardrobe | B7–B8 |

The plan uses the native footprints already explored for the Ford, retaining
normal capacities. It avoids hanging a cupboard over the tall fridge. All
cabinet fronts and both sides of the bedroom open onto B; no table blocks the
bed. C3's stack gives 180 native capacity, C6's crate 60, C2's locker 50,
C4's floor/wall pair 100 and the wardrobe pair 50, before kitchen/cold storage.
These are planning quantities, not a native runtime acceptance claim.

The compact workshop consists of the tool stack and pantry prep surface, rather
than a permanent bench consuming two cells. Actual sprite orientations, vertical
artwork, device placement, normal transfers, walking, bed access, power and
save/reload require isolated native acceptance of the approved implementation.

![Step-Van survival proposal](images/stepvan-survival-proposal-20261024.png)
