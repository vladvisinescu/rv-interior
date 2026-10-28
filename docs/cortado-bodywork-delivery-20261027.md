# Cortado bodywork, damage and manual — 27 October 2026

Latest continuation: [Run56 glass readability and collision audit](cortado-glass-readability-20261027.md).
The user later woke the Deck and authorized the complete checksum-verified
delivery; the sleeping-Deck statements below describe the earlier checkpoint.

Follow-up: [the importer-handedness audit](cortado-glazing-handedness-20261027.md)
found and corrected a fixed-body damage/glazing coordinate defect in this
checkpoint. Stronger actual-import/GPU tests and Run50's 24 controlled native
pane cases now pass; see the linked record for visual scope and delivery.
The Run47 evidence below retains its original, qualified scope.

The six Cortado identities now ship native removable bodywork, visible wear and
breakable glazing, plus one original workshop manual. The approved tall plough,
coarse guards, folded armour and five smaller roof lamps on two supports remain
on all three equipped colours. The corresponding stock vehicles keep their bare
designs. This is a private Mac-verified delivery; the user explicitly deferred
the sleeping Deck. No Workshop publication or enabled-list change is authorized.

![Existing native Sunbrew review](evidence/cortado-bodywork-native-20261027/sunbrew-native-day.png)

## Installed behavior

The ordinary native condition/uninstall matrices drive progressive scuffs,
scratches and cracked glass. Destroyed or removed windshield, rear glazing, cab
and living-area windows reveal their apertures. Each animated leaf selects its
own window and door condition. Scene light, contact shading, mirrors, vehicle
fading and native lamp banks retain their existing roles.

Both cab leaves and the rear leaf use native animations. Their models, service
panels, front assembly, rear bumper and equipped fixed armour bind to actual
vehicle parts. Normal removal hides the appropriate model; installation uses
the real inventory item. Existing heavy vanilla bodywork remains accepted.
Native `created` flags preserve missing parts across reload; no recurring Lua
respawn or ownership migration is added.

`Base.CortadoBodyworkManual` teaches eleven native fabrication recipes:

| Output | Native destination |
| --- | --- |
| Front door | Both cab doors |
| Rear entry door | Rear door |
| Service-panel set | Engine cover |
| Split windshield | Windshield |
| Rear glazing | Rear windshield |
| Cab window | Both cab windows |
| Living-area window | Both living windows |
| Plain front bumper | Stock front assembly |
| Snowplough | Equipped front assembly |
| Rear bumper | All six vehicles |
| Armour/guard kit | Equipped fixed armour |

Recipes require learned knowledge, skills, materials and usable tools. Seven
native metal repair definitions consume sheet metal and torch uses; broken
glazing is replaced. Existing Basic/Intermediate Mechanics fitting knowledge is
preserved. Future procedural loot adds the manual once to existing vanilla
magazine/book/mechanic tables; already generated containers are not modified.
The original cover, inventory icon, atlas and small world model have no KI5/DAMN
asset or runtime dependency. KI5's installed Step-Van was a read-only pattern
reference; current B42 vanilla files supplied the native APIs and formats.

## Native acceptance

Disposable isolated Mac SP world:
`RVInteriorRepair_CortadoBodywork_20261027_Run47`, Build 42.21.0. Normal game and
production saves were untouched. [Evidence and qualifications](evidence/cortado-bodywork-native-20261027/README.md)
separate real actions, controlled condition changes, art fixtures and failed
diagnostic pilots.

- Normal 1800-duration reading taught eleven previously unknown recipes. One
  complete normal 900-duration front-door craft and ten duration-only shortened
  native crafts produced real full-condition outputs with exact consumed inputs.
  Unknown knowledge and missing skill/tool/material/fuel controls were rejected.
- Thirteen equipped slots passed normal fitting with fabricated items, including
  duplicate door/window outputs for sibling slots. The stock front bumper also
  passed actual fabrication, native removal and fitting. All three leaves passed
  ordinary open/close actions; the moving rear leaf/aperture was inspected.
- A normal repair restored the same crafted front-door item from 45 to 100,
  consuming one metal sheet and four torch uses. Native `Fixing.Load` catches the
  B42 `=`/qualified-type rules, including three deliberately broken definitions.
- Full application quit/restart preserved thirteen part records, fourteen cargo
  item identities/conditions, the key, battery and eleven learned recipes. A
  removed plough and destroyed cab window stayed missing; normal fitting restored
  fabricated replacements. Recorded room ownership was unassigned.
- All six identities passed exact driver-seat entry, normal exit, locks, window
  state, missing/restored door rendering and final close/open checks. Accepted
  segments contain 38 equipped and 41 stock/return steps. Fence/unloaded-square
  pilots are excluded; stock checks use one clearance-checked disposable pad.
- All three equipped colours passed six native electrical cases each: on, off,
  left bulb removed, right removed, empty battery, restored. Existing screenshots
  document approved colour/stock appearance and the original manual at correct
  world size.

These are native SP results. Damage appearance was tested with controlled native
conditions; this record does not claim a new collision-protection hull, dented
mesh deformation, occupied-interior persistence, multiplayer, Deck/controller or
new driving/performance acceptance. Bumper/fixed-armour wear follows the native
collision sector beneath it, rather than a custom part-condition matrix cell.
Earlier driving/play reports apply to their recorded builds.

## Preservation and checks

The earlier six-variant and armour references remain immutable. A separate
`bodywork-v1-reference.json` overlays actual geometry for 45 meshes, including
eighteen rigid door rigs. Every original closed-assembly face is accounted for;
static corners remain exact and existing skeletal exports retain their checked
position/normal/UV tolerances. No approved design or shared wheel was rebuilt.

| Trim | Native meshes | Total triangles | Largest mesh split vertices |
| --- | ---: | ---: | ---: |
| Grey equipped | 8 | 95,000 | 48,024 |
| Sunbrew equipped | 8 | 94,988 | 48,017 |
| Critical Brew equipped | 8 | 95,084 | 50,359 |
| Grey stock | 7 | 39,114 | 18,089 |
| Sunbrew stock | 7 | 39,102 | 18,080 |
| Critical Brew stock | 7 | 40,638 | 21,152 |

Manifests retain their historical source-object inventory under `assets` and
record actual separated costs under `bodywork_assets`. All shipped file hashes
are updated. The complete previous vehicle mechanical prefix is independently
pinned: base mass, chassis, suspension inheritance, wheels, seats and entry offsets
are preserved. Stock omissions, optical texels, atlas slots, roof shape, floor
enclosure, lamp positions/masks and all part corner data remain checked.

All 45 meshes pass the bundled importer. All nine damage programs pass actual
offscreen OpenGL execution, window-isolation and existing light/contact/fade
checks; wrong window cells and vehicle-long roof-stripe projection are rejected.
The manual importer check includes script scale and rejects the oversized pilot.
Full validation passed: 51 Lua files, 16 translation tables, 21 Lua specs and
27 Python specs, plus original upstream hashes.

Rebuild tools use pinned custom pre-bodywork scripts/shaders under
`tools/cortado/sources-before-bodywork/`, so promotion does not make builders
consume their own transformed output. Script and shader rebuilds are byte
identical to the accepted stages. Vehicle masters and complete exports remain
at the pinned local paths in the armour/six-variant handoffs. Fresh outputs are
required; never overwrite an approved `.blend` or frozen reference.

## Delivery and continuation

The source promotion uses 79 assets/scripts from `parts-v3`, `payload-v9`,
`shaders-v6`, `manual-art` and `manual-world-v2` beneath
`.local/cortado-bodywork-20261027/`. Seventy-eight retain their exact native-tested
bytes. The only post-native change removes two generic window-label overrides
from `IG_UI.json`, restoring vanilla wording on unrelated vehicles; its exact
dictionary diff and regression check are recorded. Runtime scripts, geometry,
shaders, manual learning and recipes remain byte-identical to Run47.
Development helpers and Java never ship.
The owned Tour app quit normally; its exact original preferences and enabled
lists were preserved, helpers removed and canonical payload verified at cleanup.
The shared Tour was explicitly handed back to the Nomad chat after cleanup.
The two-label followup happened after that handoff and did not touch its session.

Mac preview sync is recorded separately in the evidence receipt. The Deck has
not been contacted since the user deferred it. The former six-file grey-only
sync now refuses a bodywork revision before transport, because it would omit
required part models and scripts. A later authorized Deck delivery must use the
complete payload and must not launch the game or change enabled lists.

The temporary Mac keep-awake assertion expires at 14:00 Europe/Madrid on
27 October. Authentication preferences were not changed.

Track feature review in [COD-174](https://piurel.atlassian.net/browse/COD-174),
[COD-175](https://piurel.atlassian.net/browse/COD-175), and the Cortado portion of
[COD-116](https://piurel.atlassian.net/browse/COD-116). Broader family acceptance
and MP/controller work remain separate.

## 28 October: occupied-room and native loot follow-up

[Run69 evidence and qualifications](cortado-owned-room-loot-20261028.md) confirm
that an occupied cold restart retained the same assigned room, all 29 original
room items, 40 vehicle parts, two cargo items, key and usable battery/power.
Strict whole-container checks encountered native freezer/glovebox additions;
the qualified audit is not a clean full-suite or interior-rendering pass.

Eight candidate shop/post footprints yielded no natural manual, leaving that
acceptance open. A real B42 nested-container event crashed the shared supply
hooks; both now reject nonphysical loot definitions before calling `getParent`.
Host regressions and a native event replay cover this fix. Deck driving feel
remains user-accepted; controller manual/mechanics UI remains separate, and
multiplayer is explicitly deferred.


## 28 October: lighting resolved and exact occupied restart

[Run70](cortado-light-loot-20261028.md) resolves the black room with its ordinary
light switch, then passes exact occupied cold-restart/return checks for the
initialized room and marked Cortado. All five manual distributions are verified
in native parsed loot at KI5’s reference weights. The bounded natural shelf
sample remains negative (257 containers/932 items); no loot was injected or
rerolled. Host validation passes 27 Lua/28 Python specs. Exact sandbox cleanup
and runtime-release notifications are complete. No gameplay payload changed;
`e7adfa3` remains the latest Deck checksum delivery. Physical Deck controller UI
acceptance remains separate, with multiplayer and extra plough collision deferred.
