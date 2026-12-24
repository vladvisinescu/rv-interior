# Nomad Wheels · independence audit

**Reviewed build** 1.0.3, candidate `e5612ea19dcd9e84`, private rewrite branch, Build 42.23. The 89-file game package has SHA-256 `70ebe3b3fd4ee6ae082cc9d720d70bf4f0ad0261b1a5cd262fe049f432c4eadb` when packed with the deployment manifest. The Workshop version changes only the mod metadata and adds a poster. Its preview and listing live outside Contents.

**Finding** The comparison found no copied upstream executable logic, room template, image, model, translation file or tile pack in the proposed payload. The rewrite has a documented relationship to the earlier repair project. It is inappropriate to call the project a clean-room recreation. All registered identifiers were checked against game or vehicle-author declarations. Technical checks cannot determine rights or substitute for permission.

## Evidence

| Area | Inspection and result |
| --- | --- |
| Archived files | Recomputed all 188 SHA-256 values against the private RV Interior 1.4.14 archive. Zero byte-identical files across the 89 candidate files. Checked the release art and metadata separately. |
| Source code | Compared 14 Lua files including three generated files against 41 archived Lua files. After stripping comments and whitespace the longest matching sequence was 19 tokens in a player XYZ lookup. With names and string literals masked, 26 tokens matched in ordinary list iteration. Reviewed the repeated vehicle names, getter calls, door interactions, chase checks and loops. These tests flag similarities for inspection and cannot rule out changes in structure or logic. |
| Runtime | The new room ticket ledger, paired-template placement, transition recovery journal and power accounting run without an upstream module. The package references the game APIs and vanilla distributions. Knox Deck, Zom-Boy and Doe Valley Departure work through optional public interfaces or map names. None of their modules ship. |
| Camper compatibility | The optional integration adds a container to the existing glovebox part on six KI5 camper definitions at boot. It references the installed pack’s storage access function by name. No vehicle files or callback implementations are included. |
| Two custom rooms | Ford's dedicated design began in `dd616af` and was revised through `5081077`. Complete Repair began in `b3cb24c` and the six-crate revision is `f31b57c`. Both room templates remain pinned in the build tests. |
| Project code carried forward | FordSupplies originated in `f7e85b8` and StepVanSupplies in `b3cb24c`. Neither module appears in the upstream archive. Both retain household supplies and leave the military lockers alone. Their similarity to the earlier private versions is 97.58% and 98.48% respectively by token sequence. |
| Generated rooms | Rebuilt all 37 PZBY files and compared them byte-for-byte to the candidate. Screened against the 139 distinct original layouts in the [private decoded catalogue](../../docs/nomad-layout-catalog-20261024/methodology.md). Tested floor-level sprite/position subsets on equal-size footprints with horizontal and vertical reflections, ignoring walls, floors and lights on the candidate side. No full match. The closest Ford result was six of 29 placements in mirrored L135, all ordinary crate sprites. Complete Repair had zero matches of 21. This screen does not detect every rotated, offset or re-skinned arrangement. |
| Older Ford builder | Its historical comment about reused art applies to the old map path. The standalone builder calls only the generic cell encoder from that script and the PZBY encoder from the basement experiment. Neither the old map build function nor its mask is used. Read the palettes from the 37 PZBY files and 11 LOTH headers. All 116 distinct names appear in the isolated 42.23 vanilla tile definitions. The generated roof packs use a vanilla street floor. No game textures are redistributed. |
| Artwork | The [cover](cover.png) is an original AI-assisted illustration made without a reference image. [Prompt and tool](cover-prompt.md). The same small export is used for preview and poster. Two separate schematic plates are drawn from the layout data. No archived poster, screenshots or historical map renders are included. |
| Release contents | Only the reviewed standalone runtime and generated maps plus poster and release metadata enter Contents. No repair source, private history, archive, logs, tests, authorship report, developer tools, Steam ID or old manifests enter it. |

## Compatibility data and remaining uncertainty

The registry retains historical group names to keep room assignments stable. Of 189 exact IDs, 97 also occur as literals in the upstream Lua, with a longest shared list of six names. Each has an independent declaration. No vehicle definitions, artwork, meshes or registration routines from those packs are distributed.

Of the original 92 unconfirmed names, 82 matched declarations directly. The remaining ten were obsolete or missing in Shark and Cytt's Kentucky Car Overhaul. Replaced them with five Chevrolet G30 variants, three branded F700 box trucks and two F700 armored vehicles from its 42.0 scripts. The Brinks and Transport variants use Patrol. These are substitutions, not a claim that Transport is a police model. Added three Base names declared by W900 for Build 42 alongside its older Rotators names.

During native testing the Kentucky overhaul replaced the vanilla Step Van. Its vehicle replacement table also names two police options. Registered the seven P30 variants and the Jefferson PD G30, assigning delivery models to Courier and police models to Tactical.

Totals are 29 vanilla, 130 with common or versioned Workshop declarations, six private Cortado variants and 24 found only in unversioned folders. Treat the last group as historical. The 1993 American Vehicle Pack includes early Build 42 definitions. Check each pack's own requirements before installation.

See the [vehicle-by-vehicle table](vehicles.md), [declaration scan](vehicle-sources.json) and [technical results](review.json). The scan checks text declarations in locally available versions. It does not evaluate Lua-generated vehicles, prove every vehicle is available for this build or establish playability.

## Credit and policy

[The Indie Stone's modding policy](https://projectzomboid.com/blog/modding-policy/) sections 1, 4 and 6 cover permissions, credit and distribution rights. [RV Interior](https://steamcommunity.com/sharedfiles/filedetails/?id=2822286426) credits Maxwelt44, RobRendell and AuD. The draft credits that history without implying endorsement or a permission grant. No new license is applied. Retain the private history and [upstream record](../../UPSTREAM.md). Do not publish the repository or the repair tree.
