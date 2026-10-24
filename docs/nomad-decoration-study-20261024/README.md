# Nomad Wheels decoration recommendations — 2026-10-24

Recommendations for the custom Complete Repair Step-Van and Ford Transcontinental trailer. **Nothing has been placed or applied.** All numbered plans are schematic tile plans, not in-game screenshots. The catalog uses actual art extracted read-only from the isolated installed Build **42.21.0**, revision `4a0e9546ec`. Inventory icons are explicitly labeled; they are not renders of their 3D world models.

This study has its own directory. Extraction scripts, contact sheets and temporary research remain under ignored `.local/nomad-decor-research-20261024/`. It does not curate other interior variants.

**Later user direction, 2026-10-24:** the [living decoration guide](../decoration-design-guide.md) now records one red lamp with colored red light in every future interior design, shag carpet where appropriate, and mattresses for very small and selected small interiors. Those preferences supersede this initial study's optional grey lamp and plain green rug shortlist. The images below retain the original proposals; no decoration has been implemented here.

## Best small set

| Detail | Complete Repair Step-Van | Fixed Ford trailer |
| --- | --- | --- |
| Practical wall focal point | Small cork noteboard at **B1**, on the north wall; a compact landscape or square clock is an alternative | Cork noteboard, Riverside painting **or** square clock at **A2**, on the west wall |
| Soft floor accent | One muted green rug at **B7** | One muted green rug at **B12** |
| Lived-in utility detail | One notebook on **C3** crate; one mug **or** bowl on **C5** crate | One notebook **or** mug on **C5** crate |
| Optional extra light | One grey table lamp on **C6** emergency crate | One grey table lamp on **C7** crate |
| Optional bedroom art | Keep the already crowded bed/medicine side clear | Small Waterbeach Hills landscape on the west wall above **A12** bed |

Start with the wall focal point, rug and loose props. The lamp is optional: both rooms already have their native room switch. An orange tabletop plant can replace the mug/bowl for a softer look. These are alternatives, not a request to fill every available surface.

## Catalog

![Verified wall art and rugs](decor-native-wall-floor.png)

![Verified small props and lighting](decor-native-props-lighting.png)

## Placement plans

![Step-Van decoration plan](decor-stepvan-plan.png)

![Ford decoration plan](decor-ford-plan.png)

## Current layout baseline

The Step-Van source already contains the other chat's pending six-crate revision: **C1–C6 are six separate, unstacked wooden crates; C7–C8 are the bed; B1 is arrival and light switch; B1–B8 is the clear aisle.** A1 radio/table, A2 armory, A3 oven/upper cupboard, A4 sink/steel cabinet/upper cupboard, A5 fridge, A6 dispenser and A7–A8 wardrobe remain. Medicine stays above C7. The new [six-crate record](../stepvan-crates-20261024.md) supersedes the earlier stacked-crate and C1-arrival diagrams. This study makes no new claim about that revision's runtime acceptance.

Ford remains the exact current **3×13** source: arrival C1; armories A1/B1; bare wall A2; freezer A3–A4 with medicine above A3; steel pantry/upper A5; oven/upper A6; sink/steel/upper A7; fridge A8; three-crate stack A9; water A10; existing TV/table A11; bed A12–A13; crates C4–C7; radio/table C11; wardrobe C12–C13. **Five loose propane tanks already occupy B4** according to the current supplies handler. They remain untouched; neither proposed rug covers B4. No TV or chair is added.

## Native placement and visual limits

**Walls.** Prefer the visible north and west walls. South-facing (`Facing=S`) art mounts on a north wall; east-facing (`Facing=E`) art mounts on a west wall. The native facing lookup requires a real wall and uses neighboring squares for N/W-facing objects. Do not mirror an E sprite onto the opposite wall or assume the back of a clock is a second usable front.

Waterbeach Hills and Lighthouse are compact `WallOverlay` assets. The normal moveables path attaches their E/S art to the wall as a child sprite; it does not create another floor-standing object. It permits only one moveable overlay on that wall. This path has fewer furniture conflict checks than ordinary wall objects, so successful placement is not proof of visual clearance. Ford A12 is a plausible low-bed backdrop; tall wardrobes, armories, refrigerators and existing wall cupboards are poor backdrops. Keep Step C7 medicine fully visible. Do not layer a painting, board and clock on the same focal tile.

The cork board and clock are `IsHigh` ordinary `WallObject` assets. Native rules reject competing objects at the same facing/height and some furniture with `BlocksPlacement`. Ford A2 is genuinely bare. Step B1's light-switch definition has no `Facing`, so the inspected ordinary-wall check does not reject it on that basis; **sprite overlap, switch visibility and controller selection still require an in-game check**. If the decoration interferes, omit it. The board art is blank; it does not display a custom route map, working checklist or calendar. Clock art/name alone does not establish a working readable time display.

The gallery's appropriately named **Nomad Above The Gloom** is a two-tile set (`24/25` S, `99/100` E). Island Beach and Lakeside also have grid-part metadata. They are not single compact pictures and are excluded from this shortlist. Riverside `102` is a genuine single-tile E-facing gallery picture and fits the bare Ford A2 option.

**Rugs.** The selected dark doormat `floors_rugs_01_56`, muted green rug `floors_rugs_01_60` and grey shag `floors_rugs_02_6` are single-tile `MoveType=FloorRug` assets with no `solid`, `solidtrans` or `BlocksPlacement` flags. The native placement branch permits a rug on a floor, rejects another FloorRug on that square and inserts it above the structural floor. They therefore look suitable for preserving the aisle's collision clearance. Keep the existing wood floor and roof; do not substitute ordinary carpet floor tiles. Leave arrivals B1/C1 bare for readability. Grey shag is visually bulkier; the plain green rug is the most restrained choice. Actual rendering, footsteps, bed access and movement have not been exercised here.

**Crate tops and small props.** Existing wooden crates are `IsTable`/`IsLow` with `Surface=32`; there is no need for another shelf or counter. `Base.MugWhite`, `Base.Notebook`, `Base.Bowl` and `Base.Soap2` have verified item definitions, `WorldStaticModel` entries, model definitions and installed FBX meshes. The catalog shows their inventory icons. Native 3D placement chooses a surface height from the actual objects and supports sub-tile position/rotation; placing an item inside the crate inventory does not display it on top. Stage at most one small grouping with the front edge and crate interaction visible. This is no proposal for extra item grants or container-capacity changes.

A soap bar or dishcloth at the sink edge could add a useful household detail, but it is a conditional choice: Step A4 and Ford A7 have overlapping counter/sink/upper objects, so the native surface selector must be inspected to avoid a floating prop or a covered basin. Default to crate tops. Do not decorate the oven, freezer lids, fridge, full-height wardrobes, medicine cabinet or either HAM table.

**Lighting.** Grey `lighting_indoor_01_9` and blue `lighting_indoor_01_12` are native tabletop lights (`IsTableTop`, `IsSurfaceOffset`, `Surface=34`, `LightRadius=6`, `lightswitch`). A crate has surface 32, so the normal tabletop code calculates a **−2** surface offset. This is a native placement detail, not an arbitrary visual offset to apply everywhere. The normal placement path creates a real light object and copies its native settings. A texture-only decoration would not establish functional lighting. Electricity, bulb/battery settings, vehicle power behavior and save/reload still need runtime verification.

A native tabletop lamp cannot share a square already marked `IsTableTop`: this excludes Step **A1** and Ford **C11**, which already hold their HAM radios. The small orange plant is also a tabletop object; it should replace another tabletop choice. Loose world-item props use a separate 3D placement path but can still visually crowd a lamp. No floor lamp is recommended because it adds a standing object to the available circulation space.

**Curtains.** Both builders create solid interior walls without window frames. Blue curtains `fixtures_windows_curtains_01_28–31` are `MoveType=WindowObject`; the native placement branch requires a `WindowFrame` in the correct facing and rejects conflicting curtains. They are therefore **excluded under the current fixed layouts**. A curtain sprite on a solid wall would not establish native window privacy or a functioning bed divider. Hospital/military curtains are not treated as freely hanging fabric to stretch across the aisle. Adding windows or partitions would be a separate layout change.

## Sources and verification

- Project [AGENTS.md](../../AGENTS.md), [UPSTREAM.md](../../UPSTREAM.md), [compatibility](../compatibility.md), [six-crate Step-Van](../stepvan-crates-20261024.md), [previous Step-Van revision](../stepvan-swap-20261024.md), [current Ford layout](../ford-workshop-20261024.md), [Ford radio/survival additions](../ford-survival-20261024.md). Earlier same-day documents contain superseded coordinates; the current JSON and handlers govern these plans.
- [Step-Van layout](../../tools/stepvan-interior/layout.json), [Ford layout](../../tools/ford-interior/layout.json), both builders and the current Ford supplies handler were read only. The plans check their furniture-cell sets and preserve every occupied tile. Full layout snapshots are embedded in [verified-assets.json](verified-assets.json).
- Installed isolated game root: `/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents/Java`. Art came from `media/texturepacks/Tiles2x.pack`, `Tiles2x.floor.pack` and `UI2.pack`. All 395 pages parsed to their exact end offsets; crops were checked against atlas bounds. The installation manifest identifies Build 42.21.0 revision `4a0e9546ec`.
- Independently parsed the actual binary `newtiledefinitions.tiles`, `tiledefinitions_erosion.tiles` and `tiledefinitions_noiseworks.patch.tiles`, merging patch properties. All **17 selected map sprites** exactly match the corresponding installed text-export properties. [Static verification](static-verification.json) records complete parses, single-tile/collision checks and matching layout snapshots; [asset evidence](verified-assets.json) records exact properties, atlas locations and source SHA-256 hashes.
- Native placement rules: `media/lua/shared/Moveables/ISMoveableSpriteProps.lua`, especially tabletop checks around line 1752, WallObject around 1782, WallOverlay 1859, FloorRug 1872, WindowObject 1897, overlay attachment 2100, native lights 2325 and facing lookup 2651. Loose props use `media/lua/server/BuildingObjects/ISPlace3DItemCursor.lua`, surface selection around line 224. Item/model definitions and world meshes were also verified from this installation.
- `./scripts/validate.sh` passed: upstream hashes verified; **46 Lua files, 14 translations, 14 Lua specs and 6 Python specs**. This is a host/source check of the concurrent project state, not decoration runtime acceptance. No gameplay code or tests were added for this study.

No gameplay payload/layout, enabled-mod list, preview destination or save was edited by this research. No game was launched or controlled, no sync ran, and no commit or push was made. Other chats continued changing their own files during research; this study did not alter them. Any later implementation would still need visual/collision and normal interaction checks, SP save/reload and separate MP/Deck/controller verification.

Original RV Interior: **Maxwelt and RobRendell**, with retained upstream credits described in UPSTREAM.md. Game artwork is existing Project Zomboid material used for this private local comparison; no new license or public publishing permission is asserted.
