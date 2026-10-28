# Combined Nomad delivery — 27 October 2026

User authorization: integrate the latest interiors, bodywork and windshield bars,
test the combined build on the isolated Mac and sync all eight to the Deck when
ready. Scope remains compact/larger × Ivory/Forest × base/armored. No publishing.

## Current checkpoint

Promoted candidate: `.local/motorhome-integrated-20261027/payload-v4`, paired
with the already checked `.local/motorhome-interiors-20261027/stage-v5` rooms.
Run61 passed the complete combined warm/cold room and native exterior action
workflows, normally quit and restored its exact profile. Run64 passed all eight
native visual checks after the cab fracture contrast fix. The combined build is
now promoted into canonical common/42; full validation and Mac/Deck checksum
deployment passed. Run62/63 diagnostic colors are explicitly excluded from delivery.

Tour is closed, cleaned and explicitly released to the Cortado chat after Run64.
Fresh Run61/64 payload/preferences/list/source-world receipts are under
`.local/motorhome-interiors-20261027/runtime-run{61,64}/`. Never restore a
prior trial's backup over a subsequent owner's state. The live Blender gallery is unchanged and
clean; all authoring/export work used a separate background process.

## Source and integration

`stage-integrated.py` verifies the Run45/48 bodywork candidate and Run55 room
stage, then combines the original 32 fixed/leaf meshes with additive guards
derived from the pinned review-v3 gallery. `export-windshield-guards.py` evaluates
the existing small edge bevels without changing/saving that gallery. The four
base variants receive no guard geometry. Existing door pivots, clips, native
part IDs, physics, material atlases and room ownership contracts are preserved.

Each guard adds 5,176 evaluated triangles (952 before bevel evaluation), including
three intermediate horizontal bars. Guard faces use the existing graphite-steel
and zinc atlas tiles. Their secondary contact UV is explicitly `(-1,-1)`, so
they cannot sample unrelated baked shadows; no texture memory is added. Guards
belong to the fixed body and remain when glass or a cab leaf is removed. They
add no new protection, collision, crafting or removable-guard mechanic.

`append_guard_fbx.py` appends only new control points/corners to static fixed
meshes. Original ordered positions, winding, corner normals and both UV channels
are checked independently against immutable `7f1816e`, allowing only the prior
bounded DoorFit changes; all 24 rigged leaf files remain byte-identical to their
Run45 certificate. Guard corner signatures are separately pinned in
`tools/motorhome/windshield-guard-reference.json`. The old contact reference is
unchanged. Whole-source counts and per-part native costs are distinct fields.

All 34 actual bundled imports pass, including wheels; the largest fixed armored
mesh imports 61,848 vertices, below the 65,000 per-mesh guard. All 16 native glass
meshes/1,024 unique corners retain the actual B42 handedness contract, including
the omitted-handedness negative control. All 168 guard owners additionally pass
1,008 extrema-point comparisons through the same actual B42 importer flags,
including a separate omitted-handedness rejection. The native script parser and seven
corrupt controls pass. Five actual OpenGL shader programs and four corrupt
controls pass. A first sandboxed framebuffer attempt could not create an OpenGL
pixel format; the separate permitted macOS-context run passed. These are offline
checks, separate from the combined runtime evidence.

## Run58 pilot and native moveable identity

Run58 completed all eight warm room workflows/92 storage round trips and the
normal save/quit. Cold startup passed all eight exterior snapshots, and six full
room workflows passed before room 7's cargo comparison stopped in the debugger.
The actual same item ID `1905325514` changed from `Base.Mov_FlagUSALarge` to
`Base.location_military_knox_01_8`, condition 10, sprite
`location_military_knox_01_8`. The native generated item definition specifies
that sprite. Installed `Moveable.load` bytecode explicitly renames non-custom,
nonempty-sprite items to `module.worldSprite`; custom-item moveables are exempt.
This is observed engine behavior, not lost/replaced cargo or a mod migration.

The pilot remains failed/incomplete. It returned normally from room 7, normally
quit and restored its exact fresh payload/preferences/lists; source world stays
unchanged. [Portable pilot evidence](evidence/motorhome-integrated-20261027/run58-pilot/)
retains both transcripts, the native load method and cleanup. No baseline was
rewritten to turn that pilot into a pass.

New snapshots use that verified native load identity only for non-custom
moveables, retaining exact module, world sprite, item ID and condition. Other
types and custom-item moveables retain their full types. A read-only development
reflection field verifies the native `customItem` policy; one unattached native
Moveable prototype supplies its base-class field even for Radio subclasses.
It enters no inventory/world or save. Focused checks reject changed sprite/module
identity and preserve distinct non-moveable/custom item types. The fresh Run61
helper is frozen across both phases and also includes the ordinary native door/
guard inspection. Its inherited historical repair/loadout/startup is excluded.

Run60 was closed as a startup-only helper pilot: the added inspection listener
incorrectly started its readiness clock at Lua file load, allowing menu time to
exhaust it before world entry. No room workflow was attempted. Normal quit and
exact fresh cleanup passed. Run61 starts that clock on `OnGameStart`, reacquires
the currently loaded owned exterior fixtures before each inspection plan, and
freezes the final helper/inventory before launch. The native payload is unchanged.

PZ development MCP discovery found the static 1.2.0 catalog; live bridge tools
are unavailable in this chat. Native actions use the authorized isolated game's
guarded helper and computer use, without taking over/reconfiguring a bridge.

## Promotion workflow

`install-integrated.py` requires the exact combined warm/cold room receipt,
fresh successful cleanup, native import hashes, parser check and independent
source-conservation checks before writing this repository. It copies only the
two checked candidates, updates the assembly-aware installed manifest and adds
the two original 25-room pools/54 map files to the complete map inventory.
`build-maps.py --check` independently reproduces installed maps and registration,
checks native footprints/roof/aisles and rejects pool remaps. Existing converted
maps, other pool coordinates and persisted allocation data remain unchanged.

Deployment uses `scripts/sync-previews.sh`, with exact common/42 checksum parity,
unchanged enabled lists and no Deck game launch. Record actual deployment and
commit evidence here after success. Cab-fracture visual acceptance, actual Sleep,
driving/night/performance, physical controller and independent MP are distinct
from successful storage/Rest/return and host checks.

## Combined native evidence — Run61

Both complete eight-fixture phases passed: 92 ordinary storage round trips per
phase (184 total), powered refrigeration, enclosure/roof/aisles, native two-tile
bed access and Rest/get-up, red emitted light and normal lamp/oven restoration.
All eight cold exterior snapshots and sixteen owned returns passed, including
exact original keys/items/conditions/cargo/battery and native completion points.
Ten unrelated pools/twelve persisted records remained unchanged. Native
non-custom moveable type canonicalization was observed without changing item ID.
See [room receipt](evidence/motorhome-integrated-20261027/native-warm-cold.json)
and [exterior receipt](evidence/motorhome-integrated-20261027/native-exterior-actions.json).

All 48 ordinary native door open/close actions passed across eight variants.
All four armored fixtures passed removal/refit of three cab windows (24 actions),
returning and consuming the exact same original item IDs. Actual native frames
show fixed guards and three intermediate crossbars surviving missing cab glass.
The Run61 cleanup receipt confirms normal quit, exact fresh payload/preferences,
unchanged enabled lists and unchanged source world; development helper removed.

Cab-front fractures remain a visual gate: living pane fractures and body wear
are readable, while cab-front fractures are not. Run62's bounded RGB diagnostic
confirmed actual native severe damage selection and expected vertical crack
coordinates. It normally quit and restored its exact fresh profile. Run63 checks
horizontal coordinates, actual fracture coverage and any rust overwrite. These
are development diagnostics only, never accepted or deployable variants.

## Cab contrast correction and Run64 visual revalidation

Run63 confirmed the actual procedural fracture field on the front and side cab
panes, with zero rust overwrite and expected horizontal coordinates. Inspection
of the approved atlas found cab RGB approximately 165–183/184–203/186–204 with
alpha 140/255: the former fracture tone (0.77/0.80/0.81) nearly matched this pale
surface. Dark synthetic glass probes had concealed that contrast regression.
The correction uses a 0.30/0.34/0.35 cab fracture tone only. Healthy cab glass,
living panes, lights, alpha, textures, normals and design geometry stay exact.
Actual pale material probes now require visible contrast through native 0.55
alpha; replacing the cab tone with the former one must fail. All five GL programs
and five corrupt controls pass. Both diagnostics normally quit and restored their
own exact fresh profiles; neither diagnostic is deliverable.

Final candidate v4 differs from Run61 in exactly five fragment files; all 32
meshes, masks, native scripts, vertex programs and all 55 room-stage files are
byte-identical. `check-integrated-visual.py` binds eight explicitly reviewed F10
native frames, actual conditions 12/45, exact final candidate hashes, GPU checks
and normal-quit/cleanup to that bounded delta. All eight daylight front/side
views pass, including visible three-horizontal-bar guards on the four armored
models and preserved approved exterior identity. A mistyped interactive view
command hit the console debugger once; it was resumed and the verified command
succeeded. This was a console command error, not a mod/helper workflow failure;
the raw log and extracted error are retained. No `NWBODY FAIL` occurred.

[Final visual receipt](evidence/motorhome-integrated-20261027/native-visual-revalidation.json)
and [Run64 cleanup](evidence/motorhome-integrated-20261027/run64-cleanup.json)
are separate from the unchanged Run61 mechanics/rooms receipt. The promotion
installer permits only this checked fragment delta; mesh/map/script changes
cannot reuse it. It also refuses diagnostic manifests. The combined payload was
promoted after these checks; final host/deployment results follow below.

## Deployment and final checkpoint — 28 October

`./scripts/sync-previews.sh --all` completed successfully. Upstream hashes remain
verifiable; 52 Lua files and 16 translation tables parsed; 23 Lua and 28 Python
host specs pass, including installed assembly conservation, 34 native-normal
meshes, source-derived guard corruption checks, atlas/contact checks, and exact
reproduction of the new room maps/registration. This host result is separate
from the actual Run61 and Run64 game evidence above.

The complete common/42 payload has checksum parity at the established isolated
Mac preview and exact Deck Proton destination. Mac preview remains disabled;
Deck preview remains enabled. Neither enabled list changed, and deployment
launched no game. [Deployment receipt](evidence/motorhome-integrated-20261027/deployment.json)
records all 106 combined candidate files and the full validation/sync transcript.

All eight latest exterior assemblies and native interiors are delivered. The
four armored exteriors include fixed guards with three intermediate horizontal
bars. The unchanged, clean review-v3 Blender gallery remains open: eight visible
variant collections, compacts in front/larger behind, overview plus two detail
cameras. Actual F10 progress frames remain ignored local artifacts for chat review.
Tour is closed, exactly restored and explicitly released to the Cortado chat.

The requested integration/test/sync iteration is complete. COD-97/123 remain
In Progress for their broader scope: actual Sleep, driving/night matrix,
physical controller, performance and independent multiplayer acceptance. No
Workshop publication or gameplay-save migration is implied or authorized.
