# Motorhome graphics source review — 2026-10-25

Follow-up: the user approved the recessed-wheel Blender revision and it has now
been exported. The [latest native record](compact-camper-native-preview-2026-10-25.md)
separates its host checks from the earlier-stance runtime results. Dimensions
below retain the original proposal context; reflections and doors remain planned.

Code-only follow-up to the [native handoff](compact-camper-native-preview-2026-10-25.md).
These are proposed dimensions and implementation steps, not accepted geometry
or native results. No game access or live Blender control was used. Existing
body assets, wheel offsets, mass and saved fixtures remain unchanged.

## Wheel, chassis and arch review

`tools/motorhome/build-preview.py` currently places wheel centers at ±1.06 m,
with 0.26 m tire width, 0.365 m radius and hubs reaching another 0.18 m outward.
The main body is 2.15 m wide. A separate Blender review should try centers at
±0.84 m, with radius and width retained initially:

| Straight-wheel dimension | Current | Candidate |
| --- | ---: | ---: |
| Tire outer X | 1.190 m | 0.970 m |
| Tire recess behind main body | −0.115 m | 0.105 m |
| Hub outer X | 1.240 m | 1.020 m |
| Hub recess behind main body | −0.165 m | 0.055 m |

The current 1.78 m wide chassis would intersect those recessed tires. A 1.34 m
central chassis gives about 0.04 m clearance to a straight tire's inner wall,
but **does not clear the front steering sweep**. A conservative plan-view tire
rectangle at 0.9 rad has lateral half-extent
`0.13*cos(0.9) + 0.365*sin(0.9) ≈ 0.367 m`: the inner envelope reaches X≈0.473 m.
Front rail relief must therefore be substantially deeper around that axle, or
the tire/track proposal must change. This is an analytical envelope, not an
exact mesh intersection or suspension result. Inspect intermediate steering
angles, tread/hub geometry, full suspension travel and both signs of steering.
Add dark wheel-well backings only where they also clear those swept volumes.

Keep the side door's current longitudinal span 0.415–1.085 m and front arch's
start at 1.19 m: the nominal separation is 0.105 m before trim. Current exporter
assertions check longitudinal door/arch separation only. Add meaningful geometry
checks for actual chassis clearance, straight recess, steering sweep and native
wheel pivot alignment. Show the separate original Blender revision before any
native export. On acceptance, change exporter recentering and native physics
offsets together; preserve the tested outward rim orientation and base mass.

## Native glass, masks and damage

The installed game's `vehicle.frag` reflection block (lines 169–176) uses
`TextureReflectionA/B`, `ReflectionParam`, transformed normals and sphere-map
coordinates; `vehicle_static.vert` supplies transformed position. Active DAMN
also follows that native contract. Our `NW_CamperBody` shader currently has
neither reflection input: its smoky highlight is atlas detail.

An original reflection implementation should retain the renderer's active
`TextureRust` binding, native alpha, lamp enable matrices and existing lighting.
Author explicit glazing role aliases/masks so reflection, damage and uninstall
can distinguish cab sides, rear and windshield. The current exporter masks
lamp roles only. Budget aliases before adding them: current base bodies use 19
material tiles and armored bodies 27 of the 32-tile atlas. Native compile,
day/night appearance, camera dependence and lamp regressions require fresh game
access; host shader checks alone cannot establish them.

## Separate doors

The upper body is currently a continuous box. Animating its door seam would
expose solid body behind it. Cut real apertures, author original door meshes,
hinges/rig/actions and inner reveals, then connect native Open/Close/Closed/Opened
states. Keep native lock, install/remove and access behavior. The active KI5
door template demonstrates separate animated models; its window template
parents separate window models to doors. No model, texture, rig or shader code
from those references is incorporated by this review.

## Read-only references

- Game root: `/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents/Java/`;
  `media/shaders/vehicle.frag` and `vehicle_static.vert`.
- Tour mod root: `/Users/visinescu/Applications/PZ Testing/Sessions/RVInteriorRepairTour_20261021/UserData/mods/`.
- `Workshop_3614034284_85chevyStepVan/42.13/media/scripts/vehicles/`:
  `85chevyStepVan.txt` (wheel centers ±0.7778, radius 0.32, width 0.19),
  `template_STP85_tires.txt`, `template_STP85_doors.txt`, `template_STP85_windows.txt`.
- `Workshop_3171167894_damnlib/common/media/shaders/`:
  `damn_vehicle_shader.frag` and `damn_vehicle_shader_static.vert`.

The next graphics implementation is a separate wheel/chassis/arch Blender review.
Native Nomad initialization, all-four ordinary entry/driving/collision and lamp
electrical/night acceptance still need fresh game access. The larger model keeps
four physics wheels plus a static cosmetic rear pair; mapped interiors remain
separate unfinished work.

## Subsequent visual review follow-up

The final Run28 section in the [native notes](compact-camper-native-preview-2026-10-25.md)
supersedes the historical pending-status paragraphs above. The accepted compact
wheel export has native ordinary entry/exit, forward/reverse and braking evidence
on all four variants; full native steering/suspension clearance remains open.

Model refinement now takes priority over further mechanics. The compact detail
v2 and fresh larger detail v1 Blender reviews are awaiting feedback; neither
detail pass has been exported. The larger pass adds supported roof equipment,
removes exterior curtain slabs, restores door stripes and trim, adds mirror
panes and moves lower panels out of the door/tandem-arch openings. It preserves
the earlier larger wheel/chassis geometry, whose fit needs separate refinement.
See the final [review instructions](../tools/motorhome/README.md) for exact files,
rebuild commands and bounded actual-mesh evidence. Native reflections, damage,
door apertures/animation and new mapped interiors remain future work.

The subsequent finished-model and native-preview work supersedes that detail-stage
status. Both sizes now have hollow lined shells, real door/window apertures and
cab details, with reviewed Blender hinge poses. Eight closed-door native exterior
previews have been exported and loaded in the isolated Mac Tour session; the
windshield revision was accepted by the user. See the
[finished native record](finished-motorhomes-native-2026-10-25.md) for evidence
and limits. Native door animations, damage models, larger-vehicle mechanics
acceptance and new mapped interiors remain separate work.
