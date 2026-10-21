# Installed KI5 compatibility review — 2026-10-20

Read-only inventory of the normal Mac Steam Workshop downloads. No Workshop,
vanilla or copied third-party files were edited. Selected payloads are the highest
installed version no later than the 42.21 target, plus common/. Legacy root media
and older version directories were excluded. 23 metadata entries matched KI5;
19 contain vehicle definitions, with 127 declarations including burnt variants.
Texture addons and that DAMN Library are not additional vehicle families.
Exact names and source-relative paths are in installed-ki5-20261020.json.
That inventory records registrations before this Step-Van repair.

## Step-Van result

The user's latest Deck save contains Base.85chevyStepVan. This is KI5's standard
'85 Chevrolet Step-Van, not a generic vehicle-category match. It was absent from
upstream RV Interior's registration list, which only recognized the older
Base.chevystepvan and Base.chevystepvanswat names.

Added 28 explicit aliases: standard plus 26 Expanded variants use the existing
Chevy room pool; SWAT uses the separate SWAT room pool. All Expanded declarations
copy 85chevyStepVanStock. Native seats, trunk, battery, cargo and mod data stay in
the original vehicle. No new map, dependency or vehicle-script replacement.
The existing limit remains 25 allocated rooms per canonical pool, shared with
its pre-existing aliases. Future names are not matched by a broad wildcard.

Use the unlocked rear door: stand close to it, face the van and open V. The
original RV rule does not offer interior entry from its cab seats. Rear entry
returns the player outside at the rear; seated bus entry returns to a seat.

Mac native checks used the existing disposable converted-map world, with damnlib,
87fordB700, 85chevyStepVan, 85chevyStepVanexpanded and RVInteriorRepair. The selected
Mac sandbox vehicle payloads matched the normal installed copies byte-for-byte
(34 base files at 42.13 and 12 Expanded files at 42.20).

- Base.85chevyStepVan: actual rear V-menu entry; real floor/room and electricity;
  return outside by the same vehicle.
- Base.85chevyStepVanLibrary: locked rear rejected before allocation; unlocked
  rear command accepted, real floor/room and electricity; return to its position.
- Base.85chevyStepVanSWAT: rear entry, separate SWAT room, real floor/room and
  electricity; return to its position.
- Native ScriptManager loads all 28 exact Step-Van definitions: 27 have two
  passengers and SWAT has ten. This verifies definition availability, not 28
  separate gameplay round trips. The 26 Expanded variants share the inspected
  stock template; Library is the runtime representative.
- Four host specs pass, including exact alias/pool checks and rejecting unknown
  future names. Native probes are retained in native-stepvan-20261020.log.

Console-only probe errors came from dropped input characters, a redundant entry
request retaining a now-unloaded test vehicle ID, and expecting a seat after
rear entry. These were corrected; they were not mod-callback crashes. Original
lock and missing-vehicle rejection remained active. No production save was used
for Mac runtime testing. Original sandbox preferences restored after testing.

## Other installed families

| Installed pack / exact models | Current state or next step |
| --- | --- |
| '87 Ford B700/F700: school, prison, military buses | All three already registered to school-bus rooms. School bus passed the dated Mac slice; prison/military still need native checks. |
| '87 F700 box, bank and SWAT trucks | Exact registrations added on 2026-10-21; rear-access profiles checked against installed scripts. All three passed Mac room/power/cargo/return checks; Deck pending. |
| '97 Bushmaster and Bushmaster ambulance | Both names already registered, to SWAT and ambulance rooms. Native B42 testing pending. |
| Oshkosh M128/M129 van trailers | Already registered. Towing battery source and rear-access behavior need native testing. |
| Oshkosh M747 lowbed | Upstream already aliases it to a semi-trailer interior. This open-bed mapping is questionable; do not call it a verified living space. |
| '83 GMC G1500 LWB and A-Team van | Both exact registrations added on 2026-10-21 to the compact G10 van room. Both passed Mac room/power/cargo/return checks; Deck pending. |
| Campers!: Flying Cloud 22, Astrodome, Scamp 16, Airflyte, Scamp 13, Bambi 16 | All six exact registrations added on 2026-10-21 to existing furnished camper/caravan pools. Native seats/furniture/batteries retained; all six passed Mac room/power/cargo/seat-return checks; Deck pending. |
| Trailers!: three cargo, three utility and livestock | None registered. Enclosed cargo trailers are candidates; open utility trailers need a separate design decision. |
| '76 K-series and Expanded | None registered. Most pickups/open beds are unsuitable for an automatic walkable-room alias. Inspect individual enclosed bodies before proposing any. Camper Van UI's existing support does not imply RV Interior support. |
| MAN KAT1, AM General M998/M101A3, Defender | Unregistered. Inspect enclosed shelter/body variants; do not attach rooms to open cargo beds or small cars by default. |
| Shelby, Camaro, Mustang, Chevelle/El Camino, Firebird, Porsche | Unregistered. No walkable-interior recommendation for these sports cars/pickups. |

The GMC vans, enclosed F700 trucks and Campers! trailers now have host-validated
registrations and Mac round trips; see ki5-expansion-20261021.md for exact
coverage and remaining checks.
The other candidates above remain unimplemented. No new third-party dependency
was added.
