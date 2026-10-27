# Nomad Wheels — living decoration and interior design guide

Updated: **2026-10-27**. Scope: decoration exploration across this mod's interiors, including future new or revised layouts. This is the continuing record of the user's preferences, design ideas, asset findings and unresolved placement work. Keep it current as decisions are made; retain dated catalogs as historical evidence.

## Standing user preferences

| Element | Design rule | Placement intent |
| --- | --- | --- |
| Lamp | Include **one red-variant lamp in every interior we design**. Its emitted light must be **colored red**, as well as using the preferred red lamp appearance. | Reserve a suitable native placement in the design. Keep entries, circulation, storage faces, appliances and existing light controls usable. A room switch alone does not satisfy the lamp preference. |
| Carpet | Include **shag carpet wherever appropriate**. | Prefer a modest accent suited to the room, especially beside sleeping space. Preserve the structural floor, arrival readability and normal access. Record a reason where shag is unsuitable rather than forcing it into every square. |
| Sleeping surface | Use **mattresses in very small interiors**, and in **some suitable small interiors**. | Favor a simple, low-profile sleeping corner. Choose case by case for small rooms; no numerical size cutoff or exact mattress variant has been selected. Verify the full native footprint and accessible Rest/Sleep position. |

These are user directions from 2026-10-24. They supersede the initial catalog's **optional grey lamp** and **plain green rug as first choice**. They do not mean every room needs the same art, clutter or furniture arrangement. Shag color is still open; the previously shown grey shag is a verified candidate, not a universal color decision.

## Exploration and implementation status

This chat now covers broader mod decoration exploration. Research, comparisons, labeled plans and this guide may continue. No decoration has been applied by this exploration. Recording a design preference is not a request to retrofit every existing room or change saves, fixed layouts, enabled mods or preview installations. Apply changes through a concrete layout implementation task when requested.

Preserve current furniture, aisles, arrival points, container access and appliance function in decoration-only proposals. Do not add chairs or TVs. Ford's existing TV remains part of its fixed baseline. A mattress preference for future small designs does not replace either current custom home's blue bed during this research.

## Verified native candidates and limits

Findings refer to the isolated installed **Project Zomboid Build 42.21.0**. Static asset and code inspection is separate from in-game acceptance.

- **Red lamp:** `lighting_indoor_01_10`, native Red Lamp, `Facing=S`, `IsTableTop`, `IsSurfaceOffset`, `Surface=34`, `LightRadius=6`. Its installed sprite properties specify `lightR=181`, `lightG=45`, `lightB=70`: a native red-tinted light definition. Related red sprites `_34`, `_42` and `_50` exist; use the native appropriate variant rather than assuming these are different facings. Verify actual emitted color, power, switch access and persistence in-game. The installed `Base.LightBulbRed` item also exists with color 255/0/0; choosing a bulb or initialization method is implementation work, not yet a decision.
- **Existing crate surfaces:** wooden `carpentry_01_16` crates have `IsTable` and `Surface=32`. A crate top remains a candidate for the required lamp. Native tabletop placement cannot share a square already marked `IsTableTop`, including either current HAM-radio table. The existing surface-offset calculation must be preserved.
- **Shag carpet:** `floors_rugs_02_6` is the verified Grey Shag Carpet, a single-tile `MoveType=FloorRug` with no `solid`, `solidtrans` or `BlocksPlacement` flags. Native rug placement preserves the floor and rejects another FloorRug on the same square. Other shag colors exist; choose their appearance in later room-specific exploration. Visual layering and normal walking/bed access remain runtime checks.
- **Makeshift mattress:** `carpentry_02_76/77` form the east-facing two-part mattress (`SpriteGridPos=0,0` and `1,0`); `_79/78` form the south-facing pair (`0,0` and `0,1`). These have `CustomItem=Base.Mattress`, `IsLow`, `Surface=5` and the `bed` flag. This is **two occupied tiles**, not a one-tile sleeping shortcut. A low visual profile does not by itself prove a smaller floor footprint or equivalent bed comfort. Do not omit half of the native asset to force it into a very small room.

Sources: installed `media/newtiledefinitions.tiles` and its text export, plus the Noiseworks patch; `media/scripts/generated/items/normal.txt` for the red bulb; `media/lua/shared/Moveables/ISMoveableSpriteProps.lua` for placement and native light construction; `media/lua/shared/TimedActions/ISLightActions.lua` for the native bulb action. Installed game root: `/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents/Java`. No game was launched or controlled for these findings.

## Current custom homes — next design proposals

These are candidate locations to refine, not applied changes:

| Interior | Required red lamp candidate | Shag candidate | Other retained ideas |
| --- | --- | --- | --- |
| Complete Repair Step-Van, 3×8 | **C6 crate top**, replacing the earlier optional grey-lamp proposal | **B7**, replacing the plain green rug proposal if native layering and access remain suitable | Cork board or compact landscape at B1 north wall; notebook on C3; mug/bowl or small plant on C5. Preserve six unstacked crates C1–C6, bed/medicine C7–C8 and B1 arrival. |
| Ford Transcontinental, 3×13 | **C7 crate top**, replacing the earlier optional grey-lamp proposal | **B12**, replacing the plain green rug proposal if suitable | Cork board, Riverside painting or clock at A2; optional compact landscape above A12; notebook/mug on C5. Preserve the fixed furniture, C1 arrival, radio C11 and all five existing B4 propane tanks. |

Curtains remain unsuitable for these two current layouts: neither has window frames, while native window-curtain placement requires one. Keep large multi-tile pictures, tall floor decor and new partitions out of the circulation space. Do not mistake an inventory icon, a plan or a wall-texture overlay for a verified functional world object.

## Exploration queue

1. Show the red lamp and shag together in room-specific proposals; assess color, amount of carpet and clutter restraint.
2. Compare native mattress appearances, pair orientations, bed properties and access for very small and suitable small layouts. Coordinate with the separate interior-variant catalog; do not prune or edit its layouts here.
3. Develop a small set of fitting wall art, useful loose props and survival-home details for each retained interior theme. Keep some rooms sparse rather than filling every surface.
4. For any later implementation, verify the functional red light, rendered carpet, full mattress pair, movement and normal interactions, then save/reload. Keep SP, MP and Deck/controller results distinct.

## Vehicle concept queue — exterior prototypes and interior planning

**2026-10-25 current checkpoint:** the compact side project has progressed to an original exterior model, using a deliberately blocky Hymer Mobil 520-inspired shape rather than a faithful Cortez replica. Its two palettes are ivory/orange and dark faded forest green with an ivory roof. Each has a civilian base and armored/equipped version. The user requested Blender feedback before game work, then approved continuing with “looks good go on” and requested the larger variants and side quest too. The compact four-variant exterior prototype is now undergoing isolated Mac testing: native spawning and direct driver-seat entry/exit passed, and the body paint, wraparound windshield and outward steel rims now render in the game. Ordinary entry, driving, collision and all-angle acceptance remain pending; this is an exterior prototype. Armor and roof equipment are visual details without armor/power bonuses; the smaller mapped interior, mattress, cabinet, red lamp and shag remain unimplemented. See [review status and reproduction](../tools/motorhome/README.md).

The fixed compact review is `.local/motorhome-review-20261025-v3/Nomad_Block_Camper_Review.blend`; the separate larger four-variant, tandem-rear-wheel review is `.local/motorhome-large-review-20261025-v3/Nomad_Large_Motorhome_Review.blend`. Entry doors were moved clear of the front wheel arches on both sizes after the user's overlap feedback, and the windshield faces point outward for native rendering. The larger vehicle remains a Blender review, with no native export yet. The initial planning notes below retain the design intent; the current checkpoint records the subsequent implementation authorization.

- **Main concept:** an original Blender-modelled motorhome, targeting the current custom Step-Van's 3×8 gameplay room. The user suggested an additional rear wheel pair; the current Blender review includes three axles. Native wheel support and the final interior layout remain unverified. Main-concept inspirations retained at the user's request on 2026-10-25:
  - **Compact 1970s Winnebago Brave:** the starting direction for its boxy vintage motorhome character. [1972 brochure](https://media.rvusa.com/library/72Bravebro.pdf).
  - **Travco 210 / 220:** an additional idea for its rounded vintage camper shape. [History and visual references](https://tincantourists.com/wiki/travco/).
  - **1973 GMC MotorHome:** an additional idea for its low, rounded body and tandem rear wheels. [Original brochure scans](https://www.bdub.net/publications/1973%20GMC%20Motorhome/1973_GMC.htm).
- **Separate side quest requested 2026-10-25: 1965 Clark Cortez.** Retain this as an additional vehicle project in this session, alongside the main motorhome concept. User reference: [1965 Clark Cortez restoration and specifications](https://soulofaseeker.com/our-1965-clark-cortez/). The intended character is a compact vehicle for quick local zombie “clean-ups” and getting away, with a smaller interior than the custom Step-Van home. Explore a mattress sleeping spot and a small weapon cabinet; exact room dimensions, cabinet asset and loadout are not selected. Preserve a clear entry/exit route and usable mattress/cabinet access, include the required red lamp, and consider shag where it fits. This is a design role, not a claim of verified speed, handling or armour. The additional rear wheel pair belongs to the main concept discussion and has not been requested for the Cortez. Subsequent user feedback moved this side quest toward the blocky Hymer-inspired compact prototype described above; its smaller interior remains queued.

## Decision history and references

- **2026-10-24 — initial study:** [verified art catalog, two fixed-layout plans and placement limits](nomad-decoration-study-20261024/README.md). Its pictured grey/blue lamps and green-rug shortlist are historical alternatives; the standing preferences above now govern future designs.
- **2026-10-24 — user direction:** one red lamp with colored light in every designed interior; shag where appropriate; mattresses for very small and selected small interiors; continue this chat as a broader mod decoration exploration and keep a living document.
- **2026-10-25 — user direction:** remember the 1965 Clark Cortez as a separate side quest: a smaller cleanup-and-getaway camper, potentially furnished with a mattress and small weapon cabinet. Preserve the larger Brave-inspired motorhome as the main concept under discussion.
- **2026-10-25 — main-concept additions:** retain the Travco 210/220 and 1973 GMC MotorHome as additional inspirations alongside the compact Brave; no final exterior selected.
- **2026-10-27 — external model preferences:** retain Lionsharp Studios' GMC Motorhome as the preferred larger-space candidate and TheoClarke's VW T2 as a small-camper candidate for a proposed **2×2 interior**. The GMC room size remains open and the T2 layout needs fit/access checks. Continue exploring detailed camping equipment and tank/APC armour ideas. See the [dated model shortlist and source links](free-model-shortlist-20261027.md). These are additional candidates; existing approved Nomad/Cortado designs and fixed interiors remain unchanged.
- **2026-10-27 — roof equipment and military details:** consider every camping asset in the linked shortlist for roof cargo or mounted equipment, including a folded/stowed chair. Retain the FT-17 textures as the preferred material reference. Prioritize antennas and other small accessories from the Centurion and Osório for later adaptation; exact parts, mounts and material dependencies need source inspection. Roof arrangements remain proposals rather than installed layouts.
- **2026-10-27 — approved armour study direction:** pair M113-style broad panels with FT-17-style visible fasteners. The shortlist's preview study records access-cover rims, lamp hoods, rivet/bolt rows, edge wear, substantial supports and strapped stowage as details to explore. Preserve each vehicle's shape, paint identity, moving parts and clearances in any later model revision.
- **2026-10-27 — expanded asset research:** retain the [hardware and material candidates](survival-hardware-materials-20261027.md) for antennas, a generator, satellite dishes, survival equipment and wheels. The user's texture request covers materials in general across the mod, separately from wheel models. These remain review candidates rather than selected replacements or installed features.
- **2026-10-27 — selected hardware and finishes:** compact EmrysRyan antenna; Poly Haven medical box on the vehicle side, tentatively toward the rear; PaperDiCE R15 wheel; blue painted steel for some armour parts; retain coarse rust for later wear; explore heavy fabric for an awning; matte rubber for some details. Exact vehicle assignment, side/placement and native fitting remain open. The [latest shortlist choices and additional dish options](survival-hardware-materials-20261027.md) supersede the earlier all-candidate status for these selected sources; no dish is selected yet.
- **2026-10-27 — window protection and plow research:** while reviewing dishes, the user requests more sources for barricaded windows, bars and a plow. Retain the [guard, cover, boarded-window and blade references](window-protection-plow-references-20261027.md), with source costs, inspected previews and exclusions. No protection treatment or plow source is selected by this research request.

Keep original RV Interior attribution to Maxwelt and RobRendell and the additional credits in [UPSTREAM.md](../UPSTREAM.md). This guide applies to Nomad Wheels / RVInteriorRepair and does not introduce rules or dependencies for the user's other projects.
