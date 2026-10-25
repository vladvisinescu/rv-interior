# Finished motorhome native exterior preview — 2026-10-25

The user requested the finished models in the isolated Mac game after the 3D
review. This adds eight separate manual-preview vehicle definitions: compact
and larger, ivory/orange and forest, base and armored. The earlier
`NWBlockCamper*` assets and IDs remain available unchanged. No population spawn
distribution, room registration, saved-world migration or new interior map is
included.

## Export

`tools/motorhome/export-finished-native.py` exports frame 1 of the certified
finished Blender reviews. It requires matching SHA-256 wheel and finished-model
certificates. Nested cab/rear door transforms are flattened in model space;
comparison-grid offsets are excluded. The source reviews remain unchanged.

Source SHA-256:

- Compact: `ecad29cb37357541ad595c033749cb5d07f09c9a12a01f009141f66ccffa0459`
- Larger: `d36df76b5e063abe8db473bfe2dca7520760b88b8899ebd2c481bb94e27bd323`

The native bodies contain 8,480–13,693 vertices and 7,046–11,188 polygons, with
24–34 atlas materials. The 1024-square RGBA atlases have padded 128-by-64 tiles
in their upper halves and matching vertically mirrored lower halves for native
FBX UV handedness. Zero-area modifier faces are counted and bounded before
export. The staged installer verifies each output hash before copying assets
into this repository; it never installs into a game directory.

The original body shader is extended with separate optical/mirror mask values,
native environment reflection bindings and atlas alpha. Glass, mirrors and
the six native lamp zones have independent masks. Native light/battery controls
remain engine-owned. The cab and living windows use translucent glazing rather
than Blender refraction. Actual alpha/depth behavior requires visual native
verification. The installed B42.21 renderer enables source-alpha blending for
vehicle draws; that alone is not visual acceptance.

## Preview limits

Doors are visually closed. Blender hinge poses are not exported as native
opening/closing animations. No native breakable-window geometry is supplied.
Equipment and armor remain visual, including solar panels. Passenger figures
remain hidden, as in the prior compact prototype.

Both sizes use four physics wheels and the existing tested wheel assets. The
larger vehicle's rearmost pair is included in the body as cosmetic geometry;
it does not steer, rotate, compress or provide additional physics contacts.
Its front contact is at 1.9588 m and the forward rear contact at −1.534 m.
The 1.18 longitudinal factor also updates seat/interaction areas, attachments,
shadow and chassis length. Vanilla Step-Van-derived mechanics and suspension
remain development placeholders, not load-capacity certification.

## Checks and isolated deployment

`tests/finished_motorhome_assets_spec.py` checks all installed bytes/hashes,
PNG CRCs and decoded glass/opaque/mask pixels, mesh budgets/bounds, UV padding,
four physics contacts and separated lamp roles. Full host validation passes:
48 Lua files and 15 translation tables parsed; 18 Lua and 11 Python specs.
Upstream byte hashes remain intact.

Mac-only synchronization verifies both payloads in the disabled main isolated
preview. Enabled-mod lists and the Steam Deck are unchanged. The separate Tour
session uses a fresh disposable clone named
`RVInteriorRepair_FinishedMotorhomes_20261025_Run29`, sourced from the normally
saved Run28. Current Tour preferences are freshly backed up before preparation.
Only this mod's common/42 snapshots and a bounded, world-guarded development
helper are installed. The helper is never part of the runtime payload.

Runtime evidence and cleanup are recorded in
`.local/motorhome-native-finished-20261025-v1/`. Native results are added after
the corresponding observations; host checks do not establish native behavior.

## Native observations

The first Run29 launch reached the intended world, but its inherited pause
state exhausted the setup helper's wall-clock timeout before staging. The
helper was changed to start its timer on the first tick, expose a deliberate
retry and remove any prior tick callback before retrying. The retry spawned all
eight definitions, each with 35 native parts, four wheels, two passenger slots,
battery, rear door and cargo. Direct driver-seat enter/exit checks passed for
all eight. These direct calls do not certify ordinary door animations or driving.

The first visual review showed overly faint windshields. The user reported
that they looked invisible while accepting the rest of the appearance. Revision
2 raises cab glazing alpha from 0.28 to 0.55, living glazing from 0.36 to 0.62,
restores the atlas tint strength and increases native reflection contribution.
After normal game shutdown, the revised snapshot was installed with verified
checksums and the same disposable Run29 was reopened. All eight native
fixture/seat checks passed again; no finished-model shader/load exception was
observed. The larger armored paintjob pair was moved to the clear road edge for
review. Other fixtures are visual comparisons and some sit on the verge;
their terrain placement is not a collision test.

Both larger paintjobs, both compact paintjobs, and base/armored styles were
visually inspected in the running game. The hollow cab, glass tint, dashboard,
seats, wipers, trim, roof equipment and detailed spare render. The user confirmed
the revised windshields are fine. This is daytime appearance acceptance; native
reflection response across camera/day/night changes, damage, animated doors,
ordinary entry/driving and full suspension clearance for these new IDs remain
separate checks. Older compact driving evidence does not certify the new IDs.

At the user's explicit request the Tour game remains open for inspection,
paused beside the larger armored pair. The setup tick callback has completed
and removed itself. The development helper is removed from disk after staging;
its already-loaded manual view function remains usable during this process.
Current Tour preferences remain backed up in the local evidence directory;
restoration is deferred until the user closes this preview. No automatic
future run or background game control is scheduled. The disabled main Mac
snapshot matches the revised source; Deck and normal gameplay installations
remain untouched.
