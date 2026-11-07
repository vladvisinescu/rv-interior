# Cortado vehicle development handoff

**Standalone package.** The current Cortado payload is under
[`packages/Cortado`](../packages/Cortado/README.md). RV Interior Repair
keeps the optional room integration. The pre-split promotion and fixture
recipes below describe the historical combined checkout.

Start here for new or resumed vehicle modeling, export, materials and native
verification in RVInteriorRepair. Consolidated 26 October 2026 from the Cortado
work. Apply the technical lessons to each vehicle's own approved design and
native contracts. Repository and sandbox `AGENTS.md` instructions still govern
scope, authorization, saves, deployment and attribution.

## Source relocation — 31 October 2026

External Cortado design workspaces and the earlier approved roof-rack master
now live under `art/history/cortado/`. See the
[consolidation record](development-consolidation-20261031.md) for exact old/new
paths, SHA-256 receipts and retained scope. Historical records retain their
original paths. Current hash-pinned `.local/` sources have not moved; use the
family's current manifest for exports. No runtime payload or save changed.

## Start a vehicle session

1. Inspect Git status and recent commits before writing. Other chats may share
   this checkout, Blender and the isolated game. Preserve their changes; stage
   only your work unless the user requests “push all.” Never reset shared work
   to recover a baseline.
2. Read [COD-97](https://piurel.atlassian.net/browse/COD-97), the relevant child
   issue and latest comments, then the current family manifest and handoff.
   [COD-123](https://piurel.atlassian.net/browse/COD-123) covers broader refinement.
   Dated descriptions can lag comments; confirm delivery against committed
   assets/evidence. Read the topic records below as needed, rather than loading
   every historical Cortado document.
3. Locate the latest approved editable `.blend`, source hash/certificate,
   installed asset manifest, builder/exporter, protected geometry and outstanding
   acceptance. Files under ignored `.local/` may exist only on this Mac: verify
   them before relying on a path. A builder is not guaranteed to recreate later
   hand edits. Preserve frozen masters and derive fresh revisions/output folders.
4. Discover the live tools and inspect their state. Choose useful offline work
   when the game/bridge is unavailable. Record what is observed now separately
   from a dated handoff's window, world, connection or cleanup state.
5. Inventory the selected model's parts, apertures, pivots, wheel/physics bounds,
   material roles and costs before changes. Transfer proven techniques, then
   validate them on this family's assets. Keep design and gameplay scope explicit.

For compact/larger vehicles, begin with [the current family handoff](motorhome-handoff.md),
then [the motorhome build notes](../tools/motorhome/README.md) and
[refinement plan](cod-123-model-refinement-plan.md). Their family-specific
checkpoints can advance independently of this Cortado reference.

## Mac, Blender and MCP workflow

**Blender.** The tested installation is
`/Applications/Blender.app/Contents/MacOS/Blender` (5.1.2 at this checkpoint).
Discover the current Blender MCP schema/capabilities, inspect the active file,
scene and unsaved state before any live mutation, and preserve unrelated work.
The live MCP's safe-mode filesystem restrictions can differ from background
Python; inspect an error rather than assuming `open`, `pathlib` or arbitrary
file loading is allowed. Use separate background Blender processes for pinned
source inspection, exports and CPU Cycles bakes. The Cortado baker explicitly
refuses live use. Never save an export/bake operation over the approved master.
For repeated contact queries during scene edits, copy evaluated geometry into
world-space `BVHTree` snapshots before mutations and clear temporary meshes.
A retained evaluated-object ray-cast handle crashed Blender 5.1.2 after material
edits in the [T2 finish pass](vw-t2-development-handoff-20261028.md); stable copied
surface trees passed the same contact work.

A background operation normally has this shape; use the family's documented
arguments and a fresh output directory:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background /absolute/source.blend \
  --python-exit-code 1 --python /absolute/family-exporter.py -- /absolute/fresh-stage
```

**PZ development MCP.** Use the installed `$pz-dev-mcp` skill at
`/Users/visinescu/.agents/skills/pz-dev-mcp/SKILL.md`. Resolve its symlink and
follow its capability/resource and cross-session ownership guidance. With live
reads available, require ready/responsive status and the exact authorized
singleplayer disposable world; use the current epoch and newly listed handles.
Relist on stale handles and reacquire world status after reload. Loaded-only,
truncated results never prove durable absence. Handles are not persistent IDs.

If live tools are absent, the skill documents the checkout-local
`.venv/bin/python -m pz_dev_mcp.capabilities` static catalog. That command does
not start a server/game or establish live readiness. At this checkpoint the
catalog offers bounded reads/preview/history, not fixture creation, screenshots,
automatic reload or live scenario assertions; rediscover before future use.
The one live stdio owner/one-shot agent cannot be taken over by another chat.
Do not replace profiles, kill an owner, expose tokens, change configuration or
rebuild the active bridge just to obtain access. The agent endpoint is not an
MCP HTTP URL. This optional Mac tooling is not a gameplay dependency or a Deck/
Blender control channel. [Bridge feedback](pz-dev-mcp-cortado-feedback-20261026.md)
records requested additions, not implemented capabilities.

**Game and input.** Read `/Users/visinescu/Applications/PZ Testing/AGENTS.md`
before runtime work. The standard isolated preview and the separate PZ RV Tour
session have different cachedirs/payloads; determine which exact app/process is
running before copying or launching. Never launch a duplicate game to solve
focus. A readable accessibility window may still be off the active Space;
`noWindowsAvailable` does not establish missing OS permissions. Activating the
already-running isolated Tour through Finder restored input in one tested case.
A locked Mac needs user unlock. A second monitor alone does not prove focus or
input readiness. Observe native responses: very short key events can be missed
by polling, and long debug-console commands can be truncated/rejected. Prefer
bounded, exact-world-guarded development helpers for repeatable sequences.

## Geometry, FBX and native import

A correct Blender view and valid raw FBX arrays do not prove engine import.
Use the actual isolated game's bundled importer and compare original corners.

* Cortado's `ByVertice/IndexToDirect` normals were silently dropped by bundled
  Assimp; the native mesh then used constant `(0,1,0)` normals and looked flat.
  `tools/cortado/fbx_normals.py` re-encodes the same corner vectors as
  `ByPolygonVertex/Direct`, preserving geometry/UVs. Do not regenerate normals
  or invent axis fixes to compensate. Other encodings may work: the motorhome
  family's indexed polygon-corner normals pass. Diagnose each export first.
* Cortado's static FBX is Y-up, ten mesh units/metre, with its own origin offset;
  this is a family convention, not a universal transform for other models.
  Verify body, rigid leaf, normals, wheel handedness and script scale together.
* Match the actual game's FBX postprocessing flags before using source XYZ in
  procedural shaders. B42 `FileTask_LoadMesh` includes `MAKE_LEFT_HANDED`, reversing
  source Z. Nomad individual-pane testing exposed wrong glazing ownership when
  raw Assimp defaults/source-space probes concealed that difference. Recover
  source coordinates only for the procedural classifier; preserve rendered
  positions, normal transforms and poses. `tools/motorhome/check-native-glazing.py`
  checks the actual flags/corners, and its shader harness rejects omitted Z
  recovery. See [the Nomad bodywork record](motorhome-bodywork-prototype-20261027.md).
* Keep each model below the established 65,000 imported/split-vertex guard.
  UV/material/hard-normal seams increase native vertices. Count evaluated
  triangles, native vertices, complete vehicle cost including repeated wheels,
  atlas sizes and decoded memory separately. An atlas alias count is not a
  draw-call count. Cortado's explicit 100k triangle guard is not a new family-wide
  performance budget. Preserve native limits when simplifying tiny bevels,
  lettering and tread; retain editable high-detail masters.
* Preserve semantic owner-to-face correspondence through reduction, baking and
  export. Independent checks should compare positions, normals, winding and
  both UV channels, cover each retained face once, and exercise meaningful
  corruption controls. Capture a new immutable reference only after independent
  checks; do not overwrite an old reference to make a changed model pass.
* Check attachments against the actual curved body and swept parts. Overlapping
  boxes alone can miss a floating ladder foot. Cortado checks wall contact and
  connected shoe/standoff/collar/rail volumes, including a deliberate detached
  mount. Retain roof crown/bevel profiles and read them at gameplay scale.
* A ray hit on the right object does not prove contact with the intended surface.
  The T2's sloping glazing could catch downward roof-foot probes. Require the
  hit face's semantic region (solid roof versus glass), align pads to the contact
  normal, and check fitted hardware against new guards through their motion.
  [T2 v8 evidence](evidence/vw-t2-blender-20261028/v8/validation.json) records the
  rejected contact pilot and corrected solid-roof anchors.

Evidence/tools: [normal repair](cortado-native-normals-20261026.md),
[export record](cortado-approved-export-20261026.md),
[ladder/roof checks](cortado-details-20261026.md),
`tools/cortado/check-review-export.py`, `check-review-native.py` and
`review_contract.py`. The native checker uses the existing SHA-pinned compiler
and bundled runtime/Jassimp; generated Java/classes stay ignored and never ship.

## Textures, shaders and readable form

* Verify actual native sampler/uniform bindings on the target renderer. On the
  tested Mac OpenGL21/reflections-off path, skybox units 8/9 are not bound and
  custom shader names do not get vanilla's automatic `_noreflect` substitution.
  A harness that supplies every sampler can hide this defect. Preserve required
  active bindings and test missing-feature paths against the real engine.
* Native ambient is already scene illumination; this vehicle path supplies no
  directional sun uniform. Use supported ambient/local lights and the verified
  normal/light transforms. Preserve light switches, masks, tint, vehicle fade,
  glass/window state and any existing rust/damage contracts. Orthographic view
  direction must not come from projected position. Bounded hemisphere exposure
  and local highlights are approximations, not PBR or dynamic reflections.
* Give paint, metal, rubber/cloth, optics and lamps deliberate roles. A dark roof
  can hide good geometry: diagnose normals and illumination first, then tune
  palette/value contrast with user feedback. Numeric colors and opacity choices
  from one design are not universal prescriptions.
* Cortado keeps primary color/material/lamp UVs plus an independent secondary
  contact chart. Bake on disposable meshes and transfer by face/vertex identity;
  do not silently repack approved UV0. Small fittings can occlude without receiving
  unique charts; `(-1,-1)` marks unbaked receivers. Thin glass/solar layers are
  excluded from contact response to avoid self-occlusion noise.
* Its chart occupies half of a mirrored 2048-square texture to tolerate native
  V flipping. The contact term affects ambient only; direct lights/emission stay
  independent. One RGBA8 2048-square image is 16 MiB decoded before mipmaps/driver
  overhead, regardless of PNG size. Budget chart seams and memory before adding
  it to another family.
* Reusing `textureRust` for Cortado contact data was possible because its prior
  rust was neutral. Other vehicles may use native rust already. Damage, uninstall,
  material and lamp masks need an explicit coexistence plan; swapping shader
  names or adding a texture does not establish part-specific damage behavior.
  Preserve reserved atlas slots when sharing handed wheel meshes across colors.
* Distinguish thin repetitive geometry aliasing/moiré from nearly coplanar
  z-fighting. Judge guards/grilles at 1280×800 and ordinary zoom, including motion;
  more fine geometry or an equally fine alpha pattern can preserve the problem.

Evidence/tools: [shader constraints](cortado-exterior-shaders-20261026.md),
[material/contact pass](cortado-realism-20261026.md),
[damage/armour research](cortado-damage-armour-manual-research-20261026.md),
`tools/cortado/check-shaders.py`, `finish_materials.py`, `surface_bake.py` and
`tests/cortado_*_spec.py`. Read-only KI5/vanilla investigation informs supported
contracts; it does not authorize copying third-party meshes, artwork or code.

## Doors, enclosure and gameplay identity

Native part state can change while a fused static door stays visually closed.
Author explicit fixed/moving ownership, preserve leaf-mounted glass/handles/
mirrors and split crossing trim by actual provenance. Derive each model's pivot,
opening direction and sweep; Cortado's names, transforms and 70-degree clip do
not transfer automatically. Verify closed recovery, intermediate clearances,
entry aperture, rigid weights/bone hierarchy, normal rotation and missing/open
window behavior. Geometry sweeps are not actor/physics tests.

Retain native part IDs, locks, keys, sounds, item condition and timed actions.
Avoid a separate persistent door state or recurring Lua animation when native
animation bindings suffice. Removing a door/glass must not leave a ghost pane,
mirror or filler. Test normal Open/Close, entry/exit, locked rejection/recovery,
window/item removal and save/full-process reload separately. A staged passenger/
rear rig with a valid clip is not an installed native part binding.

An exterior needs a real floor, wheel/footwell liners, firewall and inner
backing when a door opens. Removing decorative cab contents can expose holes;
retaining only a narrow sill does not close them. Separately, vanilla Step Van
and Cortado both showed foreground vegetation over opaque surfaces at a shared
fixture. This supports a native draw-order limitation; it does not prove every
reported hole is engine behavior. Inspect enclosure/materials first, and do not
remove world vegetation to make the evidence look clean.

Protect saved script IDs, `rvInterior`/`rvInteriorMod`, inventory, battery, keys
and room ownership. A display repaint can retain the durable ID. Exterior cab
art is distinct from the walkable mapped interior. The tested larger motorhome
uses four physical wheels plus a cosmetic extra pair; six drawn wheels do not
establish six-wheel physics. Check loaded mass, suspension/steering envelopes,
resolved collision templates and ordinary driving independently of visual fit.

For actual crash-damage acceptance, explicitly verify the disposable driver is
**not in god mode**. In B42.21 `BaseVehicle.isDriverGodMode()` reads the driver
(including towing), and `addDamageFront/Rear` return before damage in that mode.
Run66 first observed contact without damage for this reason. Its corrected grey
impact with god mode off reduced native engine-cover/windshield/lamp conditions.
The native visual damage matrix activates below 60 condition (severe below 40),
so a 99-condition pane should not be presented as a visible-crack acceptance.
Spawn directions can include a small yaw offset: measure the actual native
forward vector before aligning a contact fixture. See the
[Run66 impact record](cortado-impact-20261028.md) for pilot exclusions and scope.

Evidence: [driver contract](cortado-driver-door-20261026.md),
[enclosure and rejected hinge covers](cortado-concealed-cab-20261026.md),
[native actions/scope](cortado-approved-game-check-20261026.md) and
[motorhome baseline limits](finished-motorhomes-native-2026-10-25.md).

## Verification, delivery and durable handoffs

Use the family-specific builder/checker arguments; older prototype commands and
READMEs can select an obsolete source. Cortado's current entry point is
`tools/cortado/export-approved-review.py`; current revision/source/reference pins
are selected by `review_contract.py` and the asset manifests. Its compatible
installer excludes optional development meshes. These scripts contain family
names/owner policies and are references to adapt, not generic motorhome installers.

Keep the evidence levels separate: source checks, independent exported-file
checks, actual bundled import/script parsing, offscreen shader tests, native
visual/actions/persistence, measured performance, and physical Deck/controller/
independent-client MP. A parser pass does not resolve templates or exercise
physics. A 60 FPS-capped sample near 16.7 ms does not establish spare GPU capacity;
record settings, warmup, repetitions, sample distribution and desktop interruptions.

Run `./scripts/validate.sh` and meaningful focused checks. For payload changes,
follow the repository's `./scripts/sync-previews.sh` workflow; use its exact Mac/
Deck destinations and checksum verification. Docs-only edits require no payload
sync. Do not change enabled lists, launch Deck, edit upstream/Workshop/normal
installation, or touch gameplay saves as part of deployment. Existing task
permissions and the repository instructions govern authorized runtime work.

Native Mac tests use named disposable worlds and backed-up preferences/selection.
Record helper ownership, timeouts and cleanup before starting. Normally exit and
confirm saving/process closure before restoring only the exact temporary payload
and preferences. Preserve intervening user changes; an old demo backup is not
permission to revert later play/display choices. Remove helper handlers/files and
reference assets, verify payload parity, and report explicit demo handoffs with
remaining cleanup obligations. Never assume another chat's active fixture is yours.

Keep Jira updated with source/commit links, ordinary workflow images, what passed
and remaining scope. Record latest source hashes/paths, installed revision,
reproduction/check commands, exact native coverage, deployment and cleanup in a
short family handoff. Maintain this shared guide when a verified reusable lesson
changes; keep transient window/world state in the dated family record.

## Cortado checkpoint and choices that stay specific

**7 November model closeout.** The three equipped trims now use their original
reinforced front bumpers. The visible plough and the collision experiment are
retired. Start with the [bumper closeout](cortado-bumper-closeout-20261107.md)
for the current masters, native contract and legacy item policy. The checkpoints
below retain the scope of their original runs.

The latest installed Cortado checkpoint is the
[27 October bodywork/damage/manual delivery](cortado-bodywork-delivery-20261027.md):
six stable equipped/stock IDs, 45 removable native meshes, all three animated
leaves, native condition/broken-glass visuals and one eleven-recipe manual.
Run47 verifies actual learning/crafting/fitting/repair/cold state and all six
driver-seat/access cases. The Mac preview was synced with its enabled list
unchanged; the user explicitly deferred the sleeping Deck. Earlier records below
are historical. Preserve their approved Blender design and immutable references.

The [Run50 coordinate correction](cortado-glazing-handedness-20261027.md) supersedes
Run47's raw/source-space glazing checks. It uses B42's actual handedness flags,
all 1,200 imported glass corners and 24 controlled native pane-state cases on grey
equipped/stock, with selected front/rear visual corroboration. It changes only
procedural damage coordinates; full side-pane readability remains qualified.

The [Run56 glass-readability pass](cortado-glass-readability-20261027.md) widens
the original crack artwork with derivative coverage, retains every native selector,
and verifies clear living apertures when both opposing panes are removed. Its
resolved chassis/plough comparison is tracked separately in COD-185; no new
protective hull or real-time dent deformation is implied. The earlier sleeping
Deck deferral ended with the user's explicit 27 October sync authorization.

The [Run65 collision study](cortado-collision-20261028.md) verifies that three
equipped static-box candidates load with unchanged non-physics scripts, then
observes grey plough removal/restoration on Mac. Both scripted boxes remain
when the item is removed. The candidate is not promoted. `scriptReloaded()` is
also unsuitable for ordinary fitting: the installed implementation breaks
constraints and clears fitted items. The user chose on 28 October to keep the
plough removable and defer the extra collider. Preserve the shipped chassis;
COD-185 is Backlog and does not block the accepted removable-plough delivery.

The [Run68 stronger-impact follow-up](cortado-crash-visuals-20261028.md) verifies
three ordinary-input impacts on grey equipped: windshield 100→81→64→43, with
actual visible cracks at 43. The actual mechanics UI's Smash Window action then
destroyed the windshield and cleared its aperture while retaining guard bars.
Crash-produced cracking and action-produced destruction are separate claims.
Item IDs and damage states remain continuous across impacts and controlled
alignment setup. The plough overlap is explicit native evidence of COD-185's
deferred collider. Failed Run67 live-reload setup is excluded; use a fresh world,
native grave console and idempotent callbacks instead of hot-reloading a helper.
Both runs quit normally and restored exact snapshots; no payload/Deck change.

On 28 October, the user confirmed physical Deck testing and accepted Cortado
driving feel ("they feel good to drive so far"). Tick off user Deck driving
acceptance; do not request another drive test as an outstanding gate. The user
explicitly deferred multiplayer testing for another time. These decisions do
not imply an exhaustive controller-menu or measured performance test suite.

For the current Blender armour/plough and roof-light work, read the
[Cortado armour handoff](cortado-armour-handoff.md). Its latest source and
acceptance scope are separate from the installed six-variant payload below.

The six-variant delivery at `4da7e8a` is the committed baseline documented in
[six-variant delivery](cortado-six-variants-20261026.md): Pewter, Sunbrew and Critical
Brew, each equipped/stock. Pewter keeps the internal Nightcap ID. Fitted ladder,
clean front seams and cab enclosure remain on equipped bodies; stock removes
added equipment. Native importer/parser and full host checks passed; Mac/Deck
payload checksums matched. Earlier action/cold-reload runs describe their exact
builds. Later [damage/armour/manual research](cortado-damage-armour-manual-research-20261026.md)
records a user report of enjoyable Deck play without a specific trim or MP claim;
its proposed systems are not delivered features. Check later commits/Jira before
assuming this checkpoint is current.

Cortado's opaque glazing, omitted decorative cab furniture, hidden front hinges,
Pewter paint, frame removal and six-trim policy were specific user choices.
Preserve other families' approved transparency, furnished cabs, graphics,
accessories, colors and variant counts. Appearance alone does not supply gameplay
systems. Cortado's later native bodywork/manual implementation is explicit; it
does not establish new armour protection, solar power or a mapped room.

## 28 October native acceptance additions

[Run69 occupied-room/loot audit](cortado-owned-room-loot-20261028.md) records
qualified cold persistence of every original item/part, native first-load
freezer/glovebox additions, an unresolved black room view, and an eight-site
negative manual-loot sample. Read its qualifications before calling it accepted.

B42 `OnFillContainer` can receive either a physical `ItemContainer` or an
`ItemPickerJava$ItemPickerContainer` loot definition as its third argument.
The latter can throw even when probing an unknown method, so use native
`instanceof(value, "ItemContainer")` before `getParent` or room-target tests.
The bundled `doRollItemInternal` branches at lines 1405/1416 establish the
distinction; the native getter `ItemPickerJava.getItemContainer(room, container,
proceduralName, false)` supplies a real definition for diagnostic event replay.
The native map returned by `getItemPickerContainers()` does not expose `:get`
to Lua in this installed build. A helper that scans only empty/unexplored
containers misses stock the engine already populated during streaming; read
existing inventories separately, without resetting/rerolling or injecting loot.


[Run70 normal-light and settled restart follow-up](cortado-light-loot-20261028.md)
resolves Run69’s black room: the actual switch was off, with power available;
ordinary toggle lit the room. A full occupied cold restart passed exact state
for nine initialized containers/35 items and the switch, followed by ordinary
return preserving 40 part records, three cargo items, key and usable battery.
Native parsed definitions include the manual at the KI5 reference weights in
all five intended distributions. A bounded read-only sample of 12 candidate
bookstore footprints (257 containers/932 items) found no natural manual; do not
rewrite that as discovery or change rarity to force acceptance. Physical Deck
manual/mechanics controller UI remains separate; MP and extra plough collision
stay deferred. Both boots quit normally with exact cleanup and no payload change.

Native console input truncates near 255 characters even when text is delivered
in short chunks. Split longer diagnostics into short definitions. Read-only
`getClassFieldVal(definition, itemsField)` converts the Java loot item array to
a Lua table; item `itemName`/`chance` fields can then be read by the same debug
reflection API without invoking fill or roll. Preserve runtime ownership before
any native launch and do not replay historical preparation/cleanup over another
session’s work.


## T2 offline asset lessons (29 October 2026)

The separate [T2 coding handoff](vw-t2-coding-handoff-20261028.md) records file-only
source/native evidence, without gameplay acceptance. Preserve semantic face
attributes (source owner and UV-region IDs) through dissolve, cuts and joining;
nearest 3D-point classification can assign floors/fenders to moving doors.
Evaluate each scene with its own dependency graph before snapshotting transforms.
Triangulate new cut/return geometry before setting custom corner normals. The
actual bundled static/skinned loader applies `1-v`: T2 FBX preflips V while PNGs
and Blender stay standard UV, proven against 2,304 source corners plus a bad-UV
control. Direct source corner-normal repair after FBX export prevents custom
normal quantization from causing native normal-layer loss. These conventions
need explicit source/native checks when reusing the pipeline for another model.

## Blender UV data handles (3 November 2026)

Reacquire mesh CustomData layers by name after edit/object mode switches, for
example `game_uv = obj.data.uv_layers['GameUV']` after smart-project. In the
[T2 petrol/beige rebuild](../../CamperVanUI/docs/t2-petrol-beige-20261103.md),
Blender 5.1.2 rebuilt the layer storage and a retained UV RNA handle aliased an
unrelated float attribute. Its apparent negative UV coordinates were a stale
handle, while the actual named chart remained within [0,1]. Keep the strict UV
guard; reacquire the layer instead of relaxing validation or changing geometry.
