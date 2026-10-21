# KI5 enclosed-vehicle expansion — 2026-10-21

Adds 11 exact vehicle identities from three optional installed KI5 packs. The
registrations reuse existing RV Interior map pools and introduce no dependency,
vehicle script replacement, new room map or persistent-data migration.

| Pack / vehicles | Existing room pool | Access |
| --- | --- | --- |
| '83 GMC G-Series Vans: G1500 LWB and A-Team | `Base.93G10van` (compact empty van) | Unlocked rear cargo door |
| '87 Ford B700/F700 Trucks: F700 box | `Base.f700box` (larger box-truck room) | Unlocked rear cargo door |
| Same pack: F700 bank and SWAT | `Base.87macktruckswat` (armored truck room) | Unlocked rear cargo door |
| Campers!: Scamp 13 and Scamp 16 | `Base.Trailercamperscamp` (compact furnished camper) | Native camper seat, then RV interior option |
| Campers!: Bambi 16 | `Base.TrailerHome` (furnished caravan) | Native camper seat, then RV interior option |
| Campers!: Airflyte and Astrodome | `Base.TrailerHomeHartman` (furnished caravan) | Native camper seat, then RV interior option |
| Campers!: Flying Cloud 22 | `Base.TrailerHomeExplorer` (furnished caravan) | Native camper seat, then RV interior option |

The installed 42.20 scripts were inspected for passenger layouts, body dimensions,
door templates, cargo access areas and battery parts. Campers! uses a side
`DoorFrontRight` and native seat/bed templates, including a fake seat in two
models. The original RV seated-entry path is retained: it returns to the actual
entry seat. Exterior cargo-door access is enabled only for the five new vans and
trucks. The native camper furniture, storage, doors and battery remain available.
The walkable map is an additional RV room; its containers do not mirror native
vehicle storage automatically.

Each alias shares its pool's existing 25-room allocation limit. Individual
vehicles still receive independent persisted room instances. GMC variants share
one pool, bank/SWAT share another, and the two Scamps and two Shastas respectively
share their stated pools. No broad prefix matching includes future models or
open trailers. Existing upstream vehicles keep their previous access settings.

The Campers! battery has a visible native Battery part. Existing RV power rules
prefer that battery even while hitched; a towing vehicle's battery remains the
fallback for trailers with an absent/hidden battery. Focused host checks cover
both choices and verify that camper power use does not drain the tow battery.

## Verification

Host checks pass: five Lua specs and one Python spec, Lua/translation syntax,
upstream hashes and converted-map hashes. Additional cases cover exact optional
profiles, unchanged canonical pools, distinct room coordinates, preserved existing
ownership/native mod data, and rejection of unrelated/uninspected identities.

The isolated Mac copies match all selected `common/` and `42.20/` files in the
installed Workshop references: 111 GMC files, 282 Ford files and 231 camper files.
Those reference files remain unchanged.

## Native Mac result

All 11 identities passed in the isolated 42.21.0 game in disposable world
`RVInteriorRepair_KI5Expansion_20261021_Run5`, using payload commit `b239d12`.
The runner recorded `RVKI5 ALL PASS 11` after these checks for every vehicle:

- Native script availability and a real native battery.
- A separate unload/reload control before RV entry, then stable part/container
  snapshots and a marker item. Debug-created KI5 parts must finish initializing
  before recording the baseline; the GMC can randomize its front bumper.
- Rejection at a locked rear door, followed by unlocked rear entry, for both GMCs
  and all three F700s. No relaxed access or authoritative-check changes were needed.
- Camper entry from installed native seat 1, skipping the fake passenger slot,
  and return to that same seat for all six trailers.
- Loaded room and floor, expected canonical room ownership, active generator at
  6.5 litres for a 65-percent battery, and a working native room light toggle.
- Return after exterior unloading, with unchanged persisted room instance, test
  marker data, installed part types, container contents and battery charge
  (`0.6499999761581421`, within floating-point tolerance).

The native fixture follows a unique persisted marker after unloading: the game
reuses session vehicle IDs. The diagnostic is not part of either runtime payload.
Earlier fixture failures involved placement at fences, premature asynchronous
checks, newly spawned vehicles unloading before initialization, and duplicate
markers from earlier test runs; they are not recorded as successful checks.
The completed run also contains native debug-spawn warnings about trailer
GloveBox key placement and missing reference-world vegetation tiles. These are
not an error-free full-game/modpack certification.

The Flying Cloud room was then inspected visually, walked around with keyboard
input, and exited using the actual mouse context-menu Exit option. Its furnished
room, lighting and return were visible. The automated round trips invoked the
same exported guarded entry/exit requests as the native menus; they do not prove
controller gestures or every vehicle's menu appearance.

Evidence is retained under ignored `.local/`: `ki5-native-results.json`,
`ki5-native-run5-console-final.txt` and `ki5-flying-cloud-room-20261021.png`.
The original captured console SHA-256 is recorded in the JSON. The temporary
runner was removed, the clean Mac payload checksum-verified, and all three test
preferences restored byte-for-byte. The screen saver returned to its original
10-minute setting; password settings were not changed.

Deck synchronization was attempted after native success but its known SSH
address timed out. No Deck payload or selection changes were made by that
attempt. The new aliases are ready for deployment when the Deck is reachable.

Still separate: native hitched/towed behavior, longer-term battery drain,
save/reload inside each new profile, full/changed return seats, controller input,
co-op and independent multiplayer clients. Host coverage of tow-battery priority
is not a native towing test. The user's Deck confirmation remains limited to the
previous standard Step-Van.
