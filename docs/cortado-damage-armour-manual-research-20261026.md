# Cortado damage armour and workshop manual research

Research checkpoint: 26 October 2026. Target: isolated Project Zomboid 42.21.0.
The user reports successful, enjoyable Cortado gameplay on the physical Steam
Deck. This report does not identify a particular colour/trim or certify MP.

KI5 is the requested benchmark for damage presentation, armour construction,
removable parts and vehicle manuals. This request is research only. The next
armour design belongs in a separate Blender revision before any native fitting.
No payload, Blender design, save, enabled-mod list or deployment changes form
part of this checkpoint.

Tracking: [damage and glass COD-116](https://piurel.atlassian.net/browse/COD-116),
[Blender armour COD-174](https://piurel.atlassian.net/browse/COD-174), and
[manual and fabrication COD-175](https://piurel.atlassian.net/browse/COD-175).
The implementation tasks remain To Do.

## Reference findings

The closest reference is KI5's ['85 Chevrolet Step-Van](https://steamcommunity.com/sharedfiles/filedetails/?id=3614034284).
Its author describes animated doors/windows, removable parts with world models,
craftable accessories and protective bumpers/window armour. The installed
42.13 source supplies concrete implementations; that DAMN Library's selected
42.20 Lua and common shaders supply the supporting machinery. References remain
read-only. Cortado should use original assets and implementation with supported
native contracts, without acquiring a DAMN dependency or copying protected code.

| Concern | KI5 reference | Current Cortado | Proposed direction |
| --- | --- | --- | --- |
| Damage appearance | Two shell damage textures and native damage-enable matrices | Custom satin shaders omit damage/uninstall uniforms | Original spatial damage artwork and native condition mapping |
| Breakable glazing | Separate glass models on native window parts | Glass shares the body or driver-door assembly and a common material role | Separate glass ownership and intact/damaged/smashed/removed states |
| Equipment | Inventory items map to named removable models | Equipped trim is largely fused into the exterior | Plan modular ownership before adding installable equipment |
| Protection | Explicit armour parts plus DAMN condition logic | Equipment is visual | Keep visual redesign separate from future protection mechanics |
| Manual | Literature item teaches named B42 craft recipes | No Cortado manual or body fabrication chain | One original family manual, recipes, matching items and install paths |

## Visible damage and glass

The requested appearance is usually called **damage states** or **damage
visuals**. Collision geometry controls contact; it does not by itself create
cracks, dents or missing glass. Cortado declares chassis dimensions and inherits
the native StepVan template. That template also includes `StepVanCollision`,
with `useChassisPhysicsCollision = false` and three physics boxes. A future
plough therefore needs an audit of the resolved collision shapes and scale;
changing `physicsChassisShape` alone is not proof of the final collision hull.
This is a research finding, not a demonstrated driving defect.

KI5's Step-Van binds `textureDamage1Shell`, `textureDamage2Shell` and overlay
textures. The common DAMN vehicle shader reads native `TextureDamage*Enables*`
and `TextureUninstall*` matrices and native mask zones. The installed vanilla
vehicle shader exposes the same categories. These are damage texture states,
not evidence of arbitrary real-time crash deformation. Vanilla's separate
`StepVanSmashed*` vehicle definitions are wreck variants; they do not establish
automatic deformation of a player's existing Cortado.

Cortado's `CortadoBody`, `CortadoSatinBody` and `CortadoDriverDoor` shaders
currently draw material/light/contact roles but do not consume those damage
or uninstall matrices. `textureRust` carries the established contact bake;
the mask RGB identifies materials and lamps, while alpha carries roughness.
The atlas shares material tiles across surfaces. Merely adding a crack texture
or changing the shader name would not provide spatial, part-specific damage
and could break the accepted finish, lighting and contact shading.

The implementation should first prove one native windshield and one body/door
damage zone in an isolated prototype. Give damage an explicit UV/part mapping
that coexists with the current two UV channels and material/lamp roles. Verify
actual engine bindings on both the static body and animated driver door before
propagating to all six definitions. Native part condition and installed-item
state remain authoritative; no independent persistent damage flags are needed.

The split front windshield should initially share the inherited `Windshield`
state across both visible halves. The inherited cab window parts are
`WindowFrontLeft` and `WindowFrontRight`, and rear glazing has `WindshieldRear`.
The living-side glass has no corresponding dedicated parts in the StepVan
template: independently breakable side panes require a deliberate part/migration
plan. Do not map all glass to one material-wide hide flag.

Separate glass from frames, wipers, armour and the door skins. Cab glass must
travel with its actual animated door. Smashed/removed glass must reveal a real
opening rather than another opaque pane or filler; intact living glazing keeps
its accepted smoked privacy finish. Removing a door must not leave its glass
floating. Reinstalling must restore native state and the right paint edition.
Passenger/rear articulation remains coordinated with [COD-114](https://piurel.atlassian.net/browse/COD-114).

After a successful prototype, author original scratches, creases/dent shading,
cracks and missing-pane treatment. Additional bent geometry may improve a
silhouette, but a supported condition-to-model mechanism must be proven before
promising dynamic dented meshes. Keep collision bounds and cosmetic damage
separate from vehicle identity, cargo, keys, battery and interior ownership.

## Armour design and shimmer

Read-only inspection of the saved Pewter Blender source found:

| Existing feature | Measured authoring geometry |
| --- | --- |
| Both living-side guards combined | 126 vertical wires and 22 horizontal wires |
| A side wire | Approximately 3.4 mm thick; vertical members are about 33.5 mm apart |
| Rear-door guard | 16 vertical and 12 horizontal wires, also about 3.4 mm thick |
| Radiator grille | 39 vertical and 15 horizontal mesh members |
| Reinforced front bumper | About 2.38 m wide, 0.26 m deep and 0.23 m high |

The side guard wires sit roughly 75 mm outside the outer glass bounds. Their
thin repeating pattern is a strong candidate for **aliasing/shimmer** or
**moiré** as it moves across pixels. **Z-fighting** instead means nearly
overlapping surfaces competing for the same depth. This spacing does not
establish coplanar wire/glass surfaces; other face overlaps still need a
separate audit. No physical Deck capture was inspected to settle the cause.

Recommended Blender brief for the three equipped colours:

* Replace the shallow front bar with a broad snow-plough-shaped blade: a
  shallow V or convincingly curved face, substantial end plates, a replaceable
  lower wear edge and visible triangulated supports attached to chassis rails.
  Test the V and curved silhouettes in ordinary working views before choosing.
* Use substantial lower-body plates, folded returns, gussets and readable
  mounting points. Preserve cab recognition, edition graphics and lamp access.
* Replace every fine protective lattice with coarse bars or solid louvred
  plates with large openings. Apply the same review to the rear guard and
  radiator/accessory grilles; keep functional vents readable. Start comparisons
  around 20–35 mm bars and 100–150 mm spacing, then tune by projected pixels.
  These are study dimensions, not approved manufacturing specifications.
* Preserve door pivots, mirror/wiper clearance, full steering/suspension
  envelopes, cooling openings, recovery access and usable rear/cab approaches.
  Review blade ground/approach clearance and its projection beyond the body.
* Keep each proposed assembly independently named and owned so later damage,
  removal and fabrication can operate without a second mesh redesign. Keep
  the bare stock bodies bare and retain the six script identities.

Compare the baseline and proposed shapes at 1280×800, several projected vehicle
sizes and oblique views. Blender views can reject overly fine patterns; they
cannot certify PZ's Deck filtering or moving-camera appearance. After later
native fitting, test at ordinary gameplay zoom while moving and stationary,
in day/night light, with several vehicles. Avoid relying on a global AA toggle
or replacing wire geometry with an equally fine alpha texture. Measure asset
cost and retain the established native vertex limits.

## One Cortado workshop manual

Use one original **Cortado Bodywork and Armour Manual** for Pewter, Sunbrew and
Critical Brew, including their stock counterparts. Colour is not a separate
mechanical curriculum. Proposed scope includes cab/rear doors, engine/service
panel, windshield/cab/rear glass, living panes when supported, front/rear
bumpers, plough, armour plates and guards, and any equipment made installable.
Engines, electronics and complete vehicles are outside this bodywork request.

KI5's Step-Van manual uses `ItemType = base:literature`, magazine tags and
`LearnedRecipes`. Its body recipes use B42 `craftRecipe`, `NeedToBeLearn`,
skill/tool requirements and named inventory outputs. Its magazine appears in
bookshop/magazine/mechanic loot and vehicle supplies. Some KI5 armour recipes
are ungated; Cortado should follow the user's requested complete manual scope
instead of reproducing that distinction.

Each proposed Cortado part needs a complete chain:

`manual → learned recipe → fabricated inventory item → compatible native part
slot → correct visible model → uninstall/reinstall and repair behaviour`.

Current Cortados inherit ordinary StepVan part items, while most equipment is
visual geometry. Adding recipes alone could produce unusable items. Map each
output to a retained native slot or a carefully introduced equipment slot;
test existing saved vehicles before changing accepted item types. Keep palette
selection on the vehicle instead of requiring six duplicate recipes. Define
tools, fuel/charge consumption, skills, salvage inputs, output condition and
repair costs from the selected native B42 definitions. Use original art for
the manual cover/icon and inventory/world representations where needed.

Fabrication knowledge and native installation requirements are separate gates.
The manual teaches the full fabrication list; it need not erase the existing
Mechanics prerequisites for installation. Avoid forcing a previously usable
saved vehicle to learn a new manual merely to continue routine maintenance.
Use supported loot tables for future unexplored loot; do not inject books into
the user's inventory or rewrite explored containers/saves during research.

## Implementation order and acceptance

1. Review a separate Blender armour study with the plough and coarse guards.
   Preserve the approved source and record part ownership and clearances.
2. Prove one original windshield/body damage path with native matrices and
   removable parts. Resolve atlas/mask/UV handling before full export.
3. Build the installable Cortado body/equipment inventory, then the complete
   manual/recipe/loot chain. Existing-save compatibility must be tested before
   adding persistent parts or replacing accepted part item types.
4. Test SP damage, smashing, removal, repair and reinstallation; save/reload and
   streamed reload; open-door/glass parenting; unlearned/learned recipes,
   missing tools/skills/materials and exact consumption. MP needs independent
   clients, reconnect and authoritative rejection of invalid mutations.
5. Physical Deck acceptance checks shimmer during motion, controller crafting
   and vehicle interaction at 1280×800, frame cost and plough collision/ground
   clearance. Preserve interior allocation, all cargo and battery state.

No game was launched for this research. PZ development MCP live tools are not
exposed in this chat; its static capability catalog was inspected without
starting a bridge or changing ownership. Source inspection and Blender
measurements are not native acceptance of the proposed systems.

Repository validation passed: upstream hashes verified, 50 Lua files and 15
translation tables parsed, 20 Lua and 21 Python host specs passed. The research
JSON files parse successfully. No preview synchronization applies to this
documentation-only checkpoint.

## Source locations

Read-only reference root: `/Users/visinescu/Applications/PZ Testing/`.

* KI5: `UserData/mods/Workshop_3614034284_85chevyStepVan/42.13/media/`,
  especially `scripts/vehicles/85chevyStepVan.txt`,
  `template_STP85_windshields.txt`, `template_STP85_windows.txt`,
  `template_STP85_armor.txt`, `85chevyStepVan_vehiclesitems.txt`,
  `85chevyStepVan_recipes.txt`; `lua/server/85chevyStepVan_server.lua`,
  `lua/client/85chevyStepVan_armor.lua` and the item/vehicle distro files.
* DAMN: `UserData/mods/Workshop_3171167894_damnlib/common/media/shaders/`
  and `42.20/media/lua/`, including `DAMN_Parts`, `DAMN_Armor_Shared`,
  `DAMN_Armor_Client`, server commands and compatibility fallbacks.
* Vanilla: `Game/PZ Testing.app/Contents/Java/media/`, especially
  `shaders/vehicle.frag`, `vehicle_common.frag.h`, `lua/server/Vehicles/Vehicles.lua`,
  `scripts/generated/items/literature.txt`,
  `scripts/generated/vehicles/vehicle_stepvan_template.txt`,
  `template_stepvan_collision.txt` and `burntAndSmashedVehicles/vehicle_stepvan_smashed.txt`.
* Working source: `common/media/scripts/vehicles/Cortado65*.txt`, Cortado
  shaders, `tools/cortado/export-approved-review.py`, `review_parts.py`,
  `six_variants.py` and `docs/cortado-six-variants-20261026.md`.
* Saved Blender baseline: `.local/cortado-pewter-study-20261026/Pewter-v2/Cortado_Pewter_REVIEW_20261026.blend`.
  It was clean on inspection and no geometry or saved source was changed.

The [measured Blender bounds](evidence/cortado-damage-armour-research-20261026/blender-measurements.json)
and [reference file hashes](evidence/cortado-damage-armour-research-20261026/source-hashes.json)
pin this research checkpoint without including third-party source files.
