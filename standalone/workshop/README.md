# Nomad Wheels 1.0.2 · single-player Workshop release

[Listing](workshop.txt) · [Change notes](change-notes.txt) · [Compatibility](vehicles.md) · [Independence audit](AUDIT.md)

The offline template stays private and ID-free. The local Steam submission folder retains the existing [Workshop item](https://steamcommunity.com/sharedfiles/filedetails/?id=3862525947). The preparation script does not submit updates. Use only the standalone build from the private rewrite branch.

## Reproduce locally

From the repository root on the development Mac, run the following.

1. Run `python3 -B standalone/vehicle_sources.py /private/tmp/nomad-vehicles.json` to refresh declaration evidence outside the checkout.
2. Run `python3 -B standalone/audit.py` to rebuild and print the source review. Compare to review.json and review all changes manually.
3. Run `python3 -B standalone/prepare_workshop.py` for an offline draft under .local/Workshop/NomadWheels. It tests the standalone build and checks the exact candidate hash and audit results.
4. For updates, stage in a fresh directory ending in `Workshop/NomadWheels`. Preserve the existing submission's ID and visibility. Compare all changed files before replacing the local submission. Avoid creating a second item.

Steam serves [item 3862525947](https://steamcommunity.com/sharedfiles/filedetails/?id=3862525947) publicly. Its 89 files total 733,133 bytes before compression. The downloaded Mac subscription matched the release folder byte for byte. The public page showed Subscribe, the current description and ten additional previews. No private source, debug helper or test saves are in the package.

## Mac single-player checks

Four disposable Build 42.23 worlds yielded 20 completed entry/exit cycles across 15 distinct script names during development. These checks used native spawned vehicles, the mod API and transition notifications. They exercise game code with a test harness. They do not measure manual input or verify all 189 models.

| Stage | Observed |
| --- | --- |
| 1.0.1 baseline | Two vanilla Step Vans claimed slots 1 and 2. Each returned to the exterior. |
| First registry update | Vanilla Step Van, Complete Repair, Chevy Step Van, armored F700, Flying Cloud 22 and Scamp 13 completed trips. The B700 school bus and F700 box truck were incorrectly rejected for slight idle drift. |
| Native stop check | The B700 and box truck passed at roughly 0.12 km/h with the engine reporting stopped. G30 Mail, Brinks, Mac Tools, Flying Cloud and Complete Repair also passed. Kentucky Car Overhaul substituted a P30 for the vanilla Step Van, exposing a missing registration. |
| Published files | The replaced Step Van and a second P30 used distinct rooms. P30 SWAT, G30 Jefferson PD and P30 Mail completed entry and exit. |

Project Zomboid logged a glovebox exception while spawning camper trailers through addVehicleDebug, along with asset and map warnings. Both camper trips completed. No Nomad Wheels transition failures appeared in the captured logs. Test ordinary trailer spawns, tow power, flat batteries and blocked returns separately. The player previously confirmed a reload inside a van and tested the earlier private subscription on the regular Deck. Living World remains separate.

## Gallery

The [ten screenshots](gallery/) show the standalone rooms in a Mac debug sandbox. The survivor carries a lantern. The images were resized and JPEG encoded for the measured Steam storage quota. The cover and two schematic plates are separate. The 256 px preview doubles as poster.png. Additional previews stay outside Contents.

Use the existing gallery when updating the listing. Query its current count before attaching more images.
