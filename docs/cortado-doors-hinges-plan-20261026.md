# Cortado working doors and hinges — implementation plan, 2026-10-26

Status: requested plan; no door geometry, gameplay rules, saved data or live
Blender scene changed by this document. Implement after the exterior shader
review, in small independently verifiable iterations. All three Cortado editions
share the same mechanical solution and retain their approved colors and closed
silhouette. Keep this work independent of other vehicle studies.

## Intended result

The driver cab door, passenger cab door and existing single rear entry door
should visibly swing around their modeled hinges. The leaves, handles, glass,
attached armor and moving hinge leaves must travel together. Fixed hinge leaves,
frame seals and door jambs remain on the body. An open door should reveal a real
aperture and finished inner faces. Native locks, keys, windows, installation,
vehicle entry and rear cargo/interior access remain authoritative.

A decorative hinge alone is insufficient. Acceptance requires working native
open/closed poses, motion, locked rejection, missing-door visibility and correct
pose after a full save/reload. Animated visual leaves do not establish new
swept collision or physical contacts; preserve the existing chassis until native
support for anything more is demonstrated.

## Verified starting point and engine support

Read-only inspection used the isolated installed Build 42.21.0 snapshot, under
`/Users/visinescu/Applications/PZ Testing/Game/PZ Testing.app/Contents/Java/`.
These are format/API observations, not native acceptance of a Cortado door rig.

| Evidence | Consequence for Cortado |
| --- | --- |
| `media/scripts/generated/vehicles/vehicle_stepvan_template.txt` supplies `DoorFrontLeft`, `DoorFrontRight` and `DoorRear`; `DoorRear` uses the `TruckBed` area. | Keep those exact native part IDs. Cortado currently inherits them through `template! = StepVan`. |
| `template_door.txt` supplies native door state, lock/key behavior, sounds and actor actions. Its `DoorRear` uses `Base.RearCarDoorDouble`. | The inherited item name does not require redesigning the approved visible single rear leaf into two doors. Retain part/item compatibility initially. |
| `vehicle_car_modern_martin_model.txt` declares separate `static = false` door meshes, including a bone attachment. Its vehicle script gives each door `Open`, `Close`, `Opened`, `Closed` animation blocks. | Native skeletal part animation is an available implementation pattern. Author original Cortado meshes/animation assets; do not copy vanilla or third-party assets. |
| In the Martin script, `Close` plays a closing clip; `Open` reverses it. `Closed`/`Opened` use the same clip with `animate = false` and the appropriate reverse flag. | Supply both resting poses as well as transitions. Do not rely on an animation callback to remember state. Rates and endpoints require Cortado testing. |
| `media/shaders/vehicle.vert` skins positions and normals with `MatrixPalette[60]`; weights/indices use locations 2/3 and UV uses location 4. | Cortado's existing static-only vertex shaders cannot simply be assigned to an animated mesh. A matching non-static Cortado shader is a prerequisite. |
| `VehicleDoor` public API exposes `isOpen`, `setOpen`, `isLocked`, `setLocked`, `isLockBroken`; bytecode saves/loads all three booleans. `setOpen` itself only assigns the boolean. | Use native saved state. Do not assume calling `setOpen` alone starts motion or reconciles the resting pose. |
| `BaseVehicle` exposes `playPartAnim`, `playActorAnim`, `canOpenDoor`, `canLockDoor`, `canUnlockDoor`, `getPassengerDoor`, `transmitPartDoor`. | Route through supported native actions; API presence alone does not prove animation replication or reload behavior. |
| Shared `Vehicles/TimedActions/ISOpenVehicleDoor.lua` and `ISCloseVehicleDoor.lua` play the part animation at start, then mutate/transmit native door state at completion. Both contain synchronization/interruption TODOs. | Test interruption, independent-client viewing and final-state reconciliation explicitly. Host/SP behavior is insufficient for MP certification. |

Project sources are `common/media/scripts/vehicles/Cortado65Nightcap.txt`, its
Sunbrew/Critical Brew equivalents, `tools/cortado/export-nightcap.py` and
`tools/cortado/native-assets.json`. The body manifest already names `Driver
separate cab door`, `Passenger separate cab door`, `Rear entry door`, hinge
barrels/leaves, cab-door glass, rear divided glass, rear armor and spare-wheel
parts. They are currently joined into the static body export. This makes a
semantic split possible, but names alone do not identify every moving face.

## Geometry and hinge specification

Create a new independently named working master derived from the approved master;
never overwrite the pinned Nightcap v003 file or the live scene. Record source
hashes and an assembly manifest before changing exports. Keep a closed-pose
comparison with the accepted mesh for every edition.

| Assembly | Fixed body components | Moving components | Initial motion target, to measure |
| --- | --- | --- | --- |
| Driver cab | Door jamb, body-side hinge leaves, frame/weather seal, sill and surrounding pillar. | Door skin and inner card, handle/lock, door-side hinge leaves, door glass/trim and any guard actually mounted to the leaf. | Outward about its existing vertical hinge line; start with a 65–75° maximum and choose the final limit from clearance evidence. |
| Passenger cab | Equivalent opposite-side frame and body hinge leaves. | Equivalent leaf assembly. | Mirrored outward motion, with its own verified axis/sign; do not reuse driver rotation blindly. |
| Rear entry | Rear frame, body-side hinge leaves and fixed rear equipment. | Existing rear leaf, latch/handle, divided opaque privacy glass, leaf-mounted armor, guard and moving hinge leaves. | Outward about the existing rear hinge line; initially test 80–90°, then constrain to the measured safe sweep. |

Measure each pivot from the actual barrel centerline, with its local axis along
the pin. Store pivot position, axis, closed transform, opening sign and final
angle in the export manifest. Do not guess coordinates from object origins:
this exporter already documents unreliable primitive origins on some meshes.
Evaluate transformed vertices/bounds in the derived scene. Keep one consistent
scale and apply the same source-front/export rotation to mesh, bind pose and
animation; verify native script X handedness separately.

Split the current exterior into a fixed shell and three rigidly weighted door
assemblies. Each leaf can be weighted 1.0 to its own hinge bone, with a stable
root/bind pose; no bending or flexible skinning is needed. Split hinge hardware
by physical attachment: one knuckle set stays fixed and the other turns. Keep
the pin/barrel visually coaxial throughout the sweep. Use existing details at
game zoom before adding polygons. Cap thin door edges and give door cards and
jambs finished inner faces so opening does not expose backface holes.

Cut genuine cab/rear apertures out of the fixed shell and remove duplicate
closed-door/window/armor faces. Keep structural pillars and the cab sill. An
open leaf must not uncover a second painted door or a continuous fixed wall.
The living room remains a separate walkable map: finish the rear threshold and
visible shell lining without inventing a furnished exterior-room mesh or
pretending the teleported room is rendered inside the vehicle.

Inspect the rear spare and its mounting structure before choosing the rear
angle. If a mount is actually attached to the rear leaf, it must move with that
leaf; if it is fixed to the body, check the door's full sweep around it. Do not
silently move the accepted spare, ladder, tow attachment, generator tray or
armor to make the animation fit. If the approved design cannot clear them,
produce a measured interference view and propose a limited door stop or a
separate carrier mechanism for review. A carrier mechanism is additional scope,
not a hidden prerequisite assumed to exist already.

Sample sweeps at least every 5° and at all endpoints against cab mirrors,
front/side armor, pillar corners, tires, rear spare, bumper, ladder, tow hardware,
roof/side racks and nearby decoration. Require no intersection between parts
that should be separate; retain plausible hinge/seal gaps. Measure player exit
and rear interaction clearance in native scene separately from mesh clearance.
Clearance against world walls/vehicles is a native behavior check, not a promise
of dynamic door collision.

## Native assets, shading and state

1. Prototype only the driver leaf in a disposable Cortado development definition.
   Export original rig/clip data and verify how B42 discovers the animation in
   the FBX/animation asset pipeline. The Martin script proves supported clip
   references; it does not prove a new Blender export loads correctly. Use
   namespaced Cortado clip names to avoid engine/global collisions.
2. Add a non-static vertex variant for the Cortado door shader, matching native
   skinning attribute locations and matrix upload convention. Skin normals and
   positions together, preserve target depth, UV/mask roles, cab alpha and the
   refined native light/lamp response. A hinge turn must rotate its highlight
   and face shading as well as its silhouette. Verify that native per-part
   texture/uniform uploads work for this shader before building the other leaves.
3. Bind each accepted leaf to `model Default` on its existing native door part,
   with `Open`, `Close`, `Opened`, `Closed` clips/poses. Retain template lock
   sounds/actor actions, then tune sound timing and player alignment only where
   native observations require it. Avoid a general per-frame Lua animator.
4. Make rendering a view of the authoritative part state. Native actions and
   lock/key decisions own mutation. Saved open/locked/missing state determines
   the initial visible pose before interaction, including streamed reloads.
   If an engine gap requires reconciliation, implement an exact-Cortado bounded
   event-driven fix, with explicit interruption cleanup and no durable userdata.
5. Repeat the proven architecture for the other cab leaf and the single rear
   leaf. Use the same geometry/rig/clip contract for all three colors; retain
   edition material/UV bindings and shared road-wheel atlas slots.

Cab glass travels with its parent door. Preserve visible driver/passenger and
front transparency; rear privacy glazing stays opaque. Native smashed/missing
windows must remove the corresponding glass, while their frame and door remain.
A lowered cab window needs its own supported native motion/visibility mapping;
it must not be faked by hiding the complete door. Verify those paths before
claiming working window animation. Removing a door should hide its moving
hardware and glass as appropriate without leaving a ghost leaf in the fixed
shell. Reinstalling restores the correct native state and color. Low condition
must not imply an invented detached-door physics feature. Damage shells and
window effects need authored Cortado mappings, since the present static atlas
shader does not implement the complete vanilla damage/uninstall mask system.

## Rear room access and persistence boundaries

Preserve `Base.Cortado65Nightcap`, `Base.Cortado65Sunbrew`,
`Base.Cortado65CriticalBrew`, their existing part IDs, cargo container identities,
keys, condition, native battery and fuel, durable room ownership and all stored
items. Keep the existing L026 allocation and lossless half-fridge finish. No
new room, allocation reset or saved-world furniture migration belongs here.

Current RV Interior guards authorize rear access by the native usable rear part
and trunk lock; they do **not** require its door to be visibly open. Preserve
that rule initially. Do not silently make opening the leaf a new gameplay
requirement or make an animation endpoint a teleport permission check. If the
normal entry action should open the rear leaf for presentation, it must use a
native authorized action and revalidate vehicle identity, proximity, occupancy,
movement, locks and safehouse access at the server mutation/transition boundary.
Cancellation or animation failure must leave the existing bounded room-return
and recovery path usable. Do not force-close a door left open by the player.

Reuse existing native state rather than adding an independent `doorOpen` ModData
flag. Do not key any persistent rig/ownership state solely by session vehicle ID.
Start with fixture copies of existing Cortados to verify changed script/model
bindings can load native parts unchanged; a migration is unnecessary only after
that test passes. If new persistent parts become unavoidable, stop that approach
and document a tested migration before using it in an existing save.

## Reviewable sequence and acceptance

| Iteration | Deliverable and gate |
| --- | --- |
| 1. Inventory and sweep | Derived master, exact fixed/moving object manifest, measured pivots and sweep interference renders. Closed geometry/colors agree with all approved editions. No runtime payload replacement yet. |
| 2. One native cab door | One original animated driver door, compatible non-static shader, real aperture and correct two resting poses. Native opening/closing, locked rejection and missing/reinstalled door work in a fresh isolated world. |
| 3. Complete articulation | Passenger and rear assemblies, correct rear spare/armor clearance, window ownership and finished inner faces. Normal seat entry/exit and rear cargo/room interaction remain usable. |
| 4. Persistence and failures | Full-process save/reload while each door is open/closed/locked; stream unload/reload; missing/broken windows, damaged/missing/reinstalled doors; cancel/interrupt/rapid repeat; no stuck pose, callback leak or stranded player. Compare room, cargo and fridge item identities/counts before/after. |
| 5. Independent clients | Server plus two clients observe endpoints and motion, reconnect and late join. Reject spoofed/wrong-vehicle/distant/locked/moving interaction at authoritative boundaries. Native timed-action TODOs make this a separate acceptance gate. |
| 6. Physical Deck | Check mouse/controller radial actions, readability at 1280×800, normal gameplay transitions and frame cost with several Cortados. Checksum deployment is distinct from this user's physical Deck test; never launch the Deck game automatically. |

Host checks should validate semantic assembly ownership, no fixed-shell duplicate
leaf, pivot/axis/scale consistency, bounded mesh limits, sampled sweep clearance,
asset hashes, shared UV slots and unchanged vehicle/part/room identity. Add a
focused behavioral regression only for any new Lua reconciliation or authority
logic. Compile/link and execute animated vertex shaders with translated native
syntax, including a non-identity bone transform and correctly rotated normals.
Host calculations/rendered design images are not native results.

Run `./scripts/validate.sh` for each meaningful payload iteration, followed by
`./scripts/sync-previews.sh` after native prototype isolation is resolved. Keep
experimental definitions in the isolated Mac sandbox until accepted; deployed
payloads use the established Mac/Deck destinations and never change enabled-mod
lists automatically. Inspect remote changes and commit/push validated iterations
to private `origin/main`. Record host, isolated Mac, independent-client MP and
physical Deck results separately.

Unresolved until prototyped: Blender-to-B42 clip discovery and bind-pose scale;
Cortado non-static shader uploads; final hinge coordinates/angles; rear spare
sweep; window lowering and damage mapping; animation reconciliation after
interruption, streaming and independent-client updates. None is certified by the
native API/script inspection above.
