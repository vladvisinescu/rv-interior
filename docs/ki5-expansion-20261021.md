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
Those reference files remain unchanged. Native testing is pending the Mac unlock;
no native pass or Deck deployment is claimed by this host result.

The test world has been prepared without launching the game. Temporary Mac mod
selection, display settings and Continue selection were restored from verified
backups after the lock blocked launch. The diagnostic runner stays under ignored
`.local/`, outside the runtime payload. It is guarded to the named disposable
world and checks native definitions, locked rear rejection, room/floor streaming,
generator fuel, light toggles, cargo/part preservation, battery charge and return
to the original vehicle/seat. These are prepared checks, not completed results.
