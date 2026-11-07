# Motorhome handoff — 28 October 2026

**7 November hold.** The compact and larger Nomad motorhomes are parked.
Preserve the integrated eight-variant build and the separate
[front/rear plating preview](nomad-end-plating-review-20261030.md) for any
future resumption. The open acceptance work listed below is parked with them.

Scope: compact + larger Nomads, ivory/forest, base/armored (eight). COD-97 and
COD-123 remain In Progress. User now requests exclusive focus on these two
families, substantial reviewable chunks, and Mac-only runtime testing.

**Current integration:** the user explicitly requests combining the latest rooms,
bodywork and windshield guards, testing on Mac, then syncing all eight to Deck.
[Combined record and pilot evidence](motorhome-integrated-20261027.md).
Promoted body: `.local/motorhome-integrated-20261027/payload-v4`; paired rooms:
`.local/motorhome-interiors-20261027/stage-v5`. All 34 actual native imports,
guard/source conservation, native glass/guard coordinates, parser and OpenGL
checks pass. Export/validation tooling checkpoint `10d6146` is pushed; final
integration commit/deployment receipt follows in the combined record.

Tour is **closed, cleaned and explicitly released to the Cortado chat** after
Run64. Combined Run61 passed both complete eight-room warm/cold phases (184
ordinary storage round trips), 48 door actions and 24 original-item glass
removal/refits. Final Run64 independently reviewed all eight native daylight
front/side views, native cab conditions 12/45, and four fixed three-crossbar guards.
Run58 is an interrupted cold pilot exposing verified native Moveable type
normalization; Run60 is a startup-only helper timer pilot. Both normally quit and
exactly restored fresh backups. Run61 fixes snapshot identity and timer ownership,
and includes separate native door/guard removal/refit inspection. Run62/63
diagnostics isolated pale cab albedo versus pale fracture tone; a cab-only darker
fracture now passes actual-atlas GPU probes and rejects the old tone. Diagnostic
colors never enter delivery. Canonical common/42 now contains the combined build;
full validation/checksum sync passed on Mac and Deck (52 Lua files, 16 translation
tables, 23 Lua/28 Python specs). Mac stays disabled and Deck enabled; neither
list changed, and no Deck game launched. Blender's clean review-v3 gallery is
preserved. Latest fresh cleanup/session:
`.local/motorhome-interiors-20261027/runtime-run64/`. Never restore an earlier
backup over a subsequent owner's state. Physical controller, driving/night,
Sleep, performance and independent MP acceptance remain separate open scopes.

## Preserved future roadmap — proposal, 28 October

The user asked to retain the release ideas discussed in chat so they are not
lost. These are assistant recommendations informed by repository facts, not a
previously agreed Jira backlog or new implementation/publication authorization.
Also recorded in [COD-123 comment 10833](https://piurel.atlassian.net/browse/COD-123?focusedCommentId=10833).
The delivered integration remains `65f82f3`; current pending acceptance is the
Sleep/driving/night/controller/performance/independent MP scope above.

After those acceptance gates, the proposed sequence is:

1. Fix findings from the user's Deck playtest and remaining Mac/MP checks, then
   retest affected behavior.
2. Agree normal gameplay availability. The eight Nomads currently have no natural
   spawn distribution. Choose locations, rarity, starting condition and typical
   loot before implementation.
3. Review the complete player experience: names, mechanics menus, translations,
   controller prompts, installation instructions and save compatibility.
4. Assemble a private release candidate (a frozen build expected to be ready for
   players); verify clean installation, upgrade and rollback with disposable data
   and backups, and consider a small player feedback round.
5. When separately authorized, review retained upstream material/attribution and
   prepare Workshop screenshots, description, compatibility notes and known
   limitations. Existing no-publishing/public-release restrictions still apply.
6. After any eventual release, prioritize player-reported fixes before more
   vehicles or optional features.

Preserve the distinction between confirmed engine behavior, pending runtime
acceptance and proposed future work. Create implementation tickets when the
relevant scope and design decisions are agreed.

**Earlier dated checkpoints follow; their installed/pending/session statements
describe those earlier deliveries. The current integration above supersedes them.**

Latest work: [native bodywork/glazing and new room prototypes](motorhome-bodywork-prototype-20261027.md).
Run48 passes ordinary part/lock/replacement/cold workflows for eight 37-part
Nomads. Native individual removal exposed and then verified a B42 import-Z
correction; cab fracture contrast remains open. No canonical promotion.
Latest: [completed Run55 native room acceptance](motorhome-interiors-native-20261027.md).
All eight pass complete warm and cold workflows: 184 storage round trips,
native bed Rest/get-up, red lamp/oven actions, powered larger fridge/freezer,
distinct room/key ownership, actual contents/parts/cargo/power and sixteen owned
native returns. Ten unrelated pools/twelve existing records stay unchanged.
Exact native placement is checked at completion; a separate safe-floor guard
bounds later settling to one tile (observed maximum 0.328149). Eleven evidence
negative controls pass; Run51–54 failures remain explicit historical pilots.
All runs normally quit and restored their exact fresh Tour snapshots/preferences.
Run55's helper is removed, lists/source save unchanged; Tour is closed and
explicitly released to the Cortado chat. Coordinate before any new runtime use.
New room/bodywork assets are temporary candidates; no canonical promotion.
The user reauthorized Deck sync: the current canonical common/42 payload passed
full validation and checksum deployment, preserving the enabled state. No Deck
game was launched. The Mac awake assertion expires at 02:00 Madrid on 28 October.

User review owns live Blender: [windshield bars on all four armored Nomads](motorhome-windshield-bars-20261027.md).
Open file: `.local/motorhome-windshield-bars-20261027/review-v3/Nomad_All_Eight_Windshield_Bars.blend`.
All eight remain together: compacts in front, larger Nomads behind. New coarse
wraparound steel guards, now with three additional horizontal bars each, are
additive on the four armored variants; the four
base models and all original geometry/materials/poses stay unchanged. Evaluated
glass/wipers and 608 cab-door poses clear the guards. The source gallery and
both DoorFit masters remain preserved. This is a Blender-only visual candidate;
native export/ownership/protection are pending, with no deployment for this change.
Leave the revised gallery open for the user; coordinate before replacing it.
The [earlier unguarded gallery](motorhome-gallery-20261027.md) remains retained.

Next cab diagnostic is prepared, not installed or natively tested:
`.local/motorhome-bodywork-20261027/payload-gpu-diagnostic-v1/`. Only the two
fixed-body fragment programs differ from frozen v8. Glass shows actual moderate
state in red, severe in green and absolute crack-coordinate Y in blue, with
diagnostic alpha 1. Offline Mac compile/link confirms active TextureRust and both
damage matrices for each size; this proves no native visual result or design
acceptance. Obtain a fresh coordinated Tour reservation before a diagnostic run.

Earlier tested prototype: [door fit, self-contact and native Run45](motorhome-door-fit-20261027.md).
It remains separate from the installed payload. Installed rendering checkpoint:
[contact shading and Run44 evidence](motorhome-contact-20261027.md),
following [shell/cab refinement](motorhome-refinement-20261027.md).
All eight installed body FBXs use the measured native profile: two-segment
1.5–2 mm returns and three-segment existing cab contours, with exact evaluated
corner normals. Preserve the higher-detail editable masters separately:

* Compact: `.local/motorhome-refinement-20261026/compact-v4/Nomad_compact_ShellCab_v1.blend`,
  SHA `cdbeface4f29ed4059a8b3c5540692312ee789c257f828fc0fae96242a3327b2`.
* Larger: `.local/motorhome-refinement-20261026/large-v4/Nomad_large_ShellCab_v1.blend`,
  SHA `2ddb1326ef867f9471deb15db852c9e6bca5c88cbc4badb989a9714425fe5de6`.

The frozen original finished masters remain intact: compact finish v3
(`ecad29cb…`) and larger finish v4 (`d36df76b…`). Pre-contact stages are
`.local/motorhome-refinement-20261026/{compact,large}-export-v3/`.
The full-detail export failed the native vertex guard; do not install that pilot.
Use the explicit `--refinement-native-lod` and both export/native certificates.
Installed manifest: `tools/motorhome/finished-native-assets.json`; complete
semantic owner spans: `tools/motorhome/owners/`. Palette/glass/lamp PNGs, role-mask
RGB, vehicle IDs/scripts, physical wheels and furnished cab identity remain unchanged.
The earlier [Run42 lighting correction](motorhome-cortado-transfer-20261026.md)
continues unchanged. Preserve native rust and transparent glazing contracts.

Checks: source raw geometry, parents/roles/pivots, frame 1/40 poses, untouched
evaluated geometry/normals, evaluated apertures, paint pairs and baseline-relative
bounds pass. Three deliberate source defects are rejected per size. Independent
binary-FBX comparison passes every retained position, winding, exact normal,
primary UV and owner span, with five corrupt controls per size. Actual B42 import
passes all eight bodies plus two wheels; contact adds one secondary UV channel.
Largest body is now 58,706 imported vertices, below the 65,000 guard.
Complete vehicle native geometry is 25,260–34,148 triangles including four road
wheels. Mask alpha changes without adding texture memory; frame cost has not been measured.

Contact stages: `.local/motorhome-contact-20261027/{compact,large}-v1/`.
32-sample CPU bakes use an 18 cm opaque contact radius. Existing 1024² role-mask
alpha carries a mirrored chart, UV2 samples it, and the shader limits response
to ambient 0.58–1.00. Glass/mirrors, lamp lenses and thin solar layers are
excluded. Native rust/UV0 and RGB lamp/optical roles remain intact. No new sampler
or texture: eight bodies still total 96 MiB decoded RGBA8 before driver/mipmap
overhead. Seam additions cost 696/707/711/708 native vertices per compact
base/armored and larger base/armored respectively. Preserve the immutable
`contact-reference.json` pinned to `788c7bc`; complete decoded FBX data except
the added UV layer/declaration must match. Both stage and actual bundled-import
certificates gate installation. Offscreen tests cover contact, lamps, direct
lights, glass and rust with a pre-contact shader negative control.

Disposable Mac Run44: all eight plus two pre-contact armored references spawned
with 35 parts and were inspected at settled noon. Compact Ivory and larger Ivory
were checked at settled midnight with headlamps off/on: 14 settled scene records.
Ordinary screenshots/results are in `docs/evidence/motorhome-contact-20261027/`;
the preceding shell/cab Run43 remains separately recorded. These are bounded visual
checks, not driving/door/damage, all-variant night, performance, controller or MP
acceptance. Existing solar speckle, native vegetation/pole occlusion and baseline
sandbox map/tile warnings remain. No scenery was removed to improve the images.

Normal save/quit and process closure are confirmed. Fresh exact pretrial Tour
common/42 payload and options/latestSave were restored, helper removed, lists
unchanged; temporary reference assets are removed. Run44 and raw backups remain
under `.local/motorhome-contact-20261027/runtime/`. Standard Mac preview deployment
passed checksum verification with the preview disabled and lists unchanged; this
is distinct from temporary Tour restoration. Live Blender is shared with another
chat; this Nomad chunk used background processes and did not switch its scene.
PZ MCP is not exposed here; static capability discovery is not live readiness.

The requested Deck sync of that rendering prototype succeeded and preserved
its enabled state. The later no-Deck direction was superseded for synchronization
by the current explicit request recorded above; runtime testing remains Mac-only.
Jira native images 10056/10057 and caption 10670 belong to Run42;
new Run43/44 evidence has its own dated record. No publishing is authorized.

Latest editable door-fit masters (not the older installed ShellCab sources):

* Compact `.local/motorhome-door-fit-20261027/compact-v1/Nomad_compact_DoorFit_v1.blend`,
  SHA `7f82e64dd79d924d1cdc659e592ebbebf1d731eea75c4ba4f064c251f1caffca`.
* Larger `.local/motorhome-door-fit-20261027/large-v1/Nomad_large_DoorFit_v1.blend`,
  SHA `741e257ed087353b593299147d83889c2ec35808b120be89da489bd7784ab347`.

Current rigs: `.local/motorhome-door-fit-20261027/{compact,large}-rig-v2/`.
Self-contact stages: `compact-self-contact-v1/` and `large-self-contact-v3/` under
the same root. They supersede the uncorrected [earlier staging experiment](motorhome-door-prototype-20261027.md).
Every-degree sweeps now clear steps/thresholds/armored rear bumpers at all 1,864
poses. Preserve explicitly reported hinge/trim/seal mating contacts. All eight
fixed/three-leaf assemblies preserve their bounded-fit source corners/normals/UVs;
24 rigs and all 32 bundled imports pass, with corruption controls. Preserve the
family-specific clip names and each family's own original pivots/angles.

Run45 native Open/Close passes all three parts on all eight variants; ordinary
driver entry/exit passes on compact/larger Ivory. Normal quit and full application
restart retain both saved-open drivers; close/locked rejection/unlocked reopening
pass. This is 56 warm + six cold steps, not complete damage/driving acceptance.
Rear base/armored views and both size side openings are recorded in the dated
evidence. The temporary Tour payload/preferences were restored exactly, helper
removed and lists unchanged. No standard payload promotion or Deck access.

Next: native windows/damage/part removal and interruption checks; then an
assembly-aware installed manifest/host contract and Mac-only deployment. Keep the
current 35 mm wheel gap, 55 mm recess, door/arch, cargo and spare clearances as
baselines. Wheel refinement needs a separate finished-wheel stage/binding to
preserve legacy NWBlockCamper. Broader shell/wheel/cab/equipment detail, mapped
interiors, driving/suspension, performance and independent-client MP remain open.
Do not close COD-113–116/122.
