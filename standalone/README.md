# Nomad Wheels for Build 42.23

This is the single-player rewrite for new worlds. The private repository still
contains the running fork. Both have mod ID `NomadWheels` and map ID
`vehicle_interior_basements`, so Doe Valley Departure can find the map without
a change to that challenge. Never load the two implementations together.

## Build and test

Run from the repository root on the development Mac.

1. Run `python3 -B standalone/check.py` for the standalone host suite.
2. Run `python3 -B standalone/check.py --mods "$HOME/Zomboid/mods"` to include Knox Deck and ZomBoy.
3. For an offline Deck delivery, run `python3 -B standalone/stage.py`. This repeats
   the checks, sends a ZIP over SSH and verifies the archive and current install.

Each build goes under `.local/nomad/<manifest digest>/NomadWheels/`.
The archive goes to `/home/deck/PZ-Instances/LivingWorld-42.23/Staging/NomadWheels/`
with its SHA-256 prefix as the filename. Staging never extracts the ZIP, changes
the launch command, modifies a save or selects a mod. The root preview scripts
deploy the old fork and must stay out of this workflow.

## What's included

- A new room registry, durable vehicle tickets, single-player travel, two sandbox
  options, a world context menu and a controller prompt guard for 42.23.0.
  Only standing at a usable rear door is implemented. Both the context menu
  and Knox Deck recheck the selected vehicle immediately before entry.
- The public NomadWheelsAPI v2 name and transition channel. Each read produces
  a fresh snapshot. Battery readings require a loaded vehicle. There is no
  interior battery drain or generator simulation yet. Generator identification
  is not advertised. The terminal event `exit_failed` means both journeys failed.
- 178 exact script IDs, 37 designs and 25 independent slots per group. These
  numbers count registrations and generated data, not playable vehicles tested.
  The double-decker has one floor in this prototype. The slot limit is permanent
  per group and new worlds do not import historical assignments.
- 35 new designs use left and right furniture rows in `vehicles.json`. Read
  from the entrance toward the rear. A dot leaves the tile clear. L puts a red
  lamp on a crate, C a crate, F a fridge, A a locker, T a table, W a counter,
  S a sink, Bb a bed and MM a mattress. The middle aisle stays clear.
  Each design has a different native crate loot table. Complete Repair and
  Ford use the custom layouts and inventories described below.

## Source boundaries

The builder packages only `standalone/src` plus generated files. It uses our
existing PZBY and LOTH/LOTP writers as development tools. It reads the two
project-authored furniture manifests in `tools/stepvan-interior` and
`tools/ford-interior`. The Complete Repair and Ford supply modules, optional
armory presets and their tests were adapted from the project's earlier custom
work. The vehicle script names are compatibility identifiers from the working
installation. Artwork and tile packs from the archived mod are excluded.
The generated rooms use vanilla sprite names and no bundled sprite images.

The archive manifest is used for rejection checks. An exact hash comparison
cannot establish independent authorship of modified material. Preserve the
private source history and review provenance before publication. Keep the
root fork, reference trees, tests, tooling and evidence out of Workshop content.

## Before replacing Living World

1. Load a disposable 42.23 world with this package alone. Check the map chain,
   basement placement, wall seams, lights, mattress interactions and inventories.
   Check the red lamp's actual emitted color in the game.
2. Exercise Doe Valley Departure with its Complete Repair van. Verify the B1
   landing, six crates, bed, radio, cabinet, return location and stock after reload.
   Exercise the Ford C1 entry and cabinet separately.
3. Test remaining access routes, including seated entry and vehicles without a
   conventional rear hatch. Test a blocked exterior return, a failed load, a
   second vehicle of the same model, and quitting inside. Check the native
   controller and mouse paths, icons, ZomBoy radar and power behavior.
4. Finish power and safe placement, then repeat in a separate Deck test profile
   at 1280×800. Keep Living World on its current build during testing.
5. Review the final asset inventory and prepare original Workshop artwork and
   listing copy based on tested coverage. Only the validated standalone output
   is a candidate for release. No Workshop item is created by these scripts.
