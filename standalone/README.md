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

- A room registry, durable vehicle tickets, single-player travel, two sandbox
  options, world and vehicle radial actions, and a controller prompt guard.
  Entry checks the usable hatch or side door, a passenger access area or a
  doorless trailer's cargo area. From a seat the vehicle wheel first runs the
  normal dismount action. The car, seat exit, player, hazards and locks are
  checked again before the room is claimed. A cancelled exit leaves you outside
  or in your seat. Knox Deck can capture the same action on its vehicle wheel.
- A blocked landing tries a clear adjacent tile without crossing a wall, door,
  room boundary or window. If that fails, travel retries the origin. A saved
  transition is replayed only against its room ticket. An ordinary save inside
  keeps its position. A missing vehicle allows return to the last safe parking
  spot after a short wait. The terminal event exit_failed means both trips failed.
- NomadWheelsAPI v2 provides vehicle readings, occupied room reserve and transition
  events. The mod creates no generator object and advertises no generator identity.
- 189 exact script IDs, 37 designs and 25 independent slots per group. These
  numbers count registrations and generated data, not playable vehicles tested.
  The double-decker has one floor in this prototype. The slot limit is permanent
  per group and new worlds do not import historical assignments.
- 35 new rooms use 16 footprints, from a 2×3 cab sleeper to a 5×13 warehouse.
  Each design has a different native crate loot table. Complete Repair and
  Ford use the custom layouts and inventories described below.

## Battery and appliances

The player's vehicle supplies the room. A trailer without a battery part
uses the tow vehicle. An empty battery slot supplies nothing. Each block has
a NoPower zone at surface level because 42.23 checks mains exclusions there
even for basement tiles. Only the occupied room's chunks receive a temporary
power position in the reserved margin. Exit or death removes that position.
Validate native lighting, appliance operation and neighbouring rooms in game.

Once per game minute, read each loaded appliance's native generator load
and debit elapsed world time against the room reserve. A steady 0.1 load
uses a full battery in 24 game hours. This is an initial balance choice.
No load means no drain. Simulation pauses outside and while the game is closed.
On return, subtract usage from the current charge of the same battery item.
The vehicle session ID is a lookup hint. The permanent ticket must match.
If the vehicle is absent, retry on the next entry. If the battery is still
absent or different then, drop the old draw to protect the replacement.

## Layout authoring

Read each plan in `vehicles.json` from north to south. Use one character per
tile. The entry and switch (`@`) go on the north wall. A dot leaves the tile
clear and `~` places walkable shag carpet. The floor index is for the game's
interior floor tileset. Optional rearRow (one-based) changes to rearFloor.
The build flood-fills the open floor, checks fixture access, points directional
items into the aisle and verifies paired footprints. The palette lives in
`designs.py`. Add new symbols there and check their native tile properties.

| Use | Symbols |
| --- | --- |
| Sleep | MM mattress, BB bed, GG stretcher, HH hospital bed |
| Workshop | WW workbench, X rolling tool cabinet, J metal crate |
| Storage | C crate, N military crate, K locker, Q oak shelves, D file cabinet |
| Lighting | L red lamp on a crate, l red lamp on a table |
| Kitchen | S sink, I industrial sink, U microwave, O oven, F fridge, f mini fridge, Y freezer, V water dispenser, t counter |
| Other | T table, A first aid counter, E computer, R ham radio, Z chemical toilet, z washer, P flowers, p orange plant, a arcade |

## Size and placement

Each family reuses one basement template for 25 distinct locations. The 35
new groups occupy nine surface cells, up to four stable numbered blocks per
cell. Each block contains a 5×5 grid at 28-tile intervals. Do not renumber
blocks. The two fixed designs retain their dedicated cells and 60-tile spacing.
The map load script expands one row per family into the full spawn table.
No shell is shared at the same coordinates. Build and room indexing tests
check for overlaps, empty borders, independent claims and incorrect landings.

The positions changed from the first prototype. Start a fresh test world.
Check for light or sound leaking between nearby basements, nearby roofs
appearing during cutaways and power reaching another vehicle in-game.
The access checks model floor space and facing, not native interaction rules.
Confirm paired objects, workbench use, appliances, light color and both
directions of travel before considering an active installation.

## Source boundaries

The builder packages only `standalone/src` plus generated files. It uses our
existing PZBY and LOTH/LOTP writers as development tools. It reads the two
project-authored furniture manifests in `tools/stepvan-interior` and
`tools/ford-interior`. The Complete Repair and Ford supply modules
and their tests were adapted from the project's earlier custom
work. The vehicle script names are compatibility identifiers from the working
installation. Artwork and tile packs from the archived mod are excluded.
The generated rooms use vanilla sprite names and no bundled sprite images.
The military lockers in both homes stay empty for storage. Scenario mods can
provision them independently using the game’s first-loot event.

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
3. Test seated entry, side doors and trailers without a rear hatch. Test a blocked exterior return, a failed load, a
   second vehicle of the same model, and quitting inside. Check the native
   controller and mouse paths, icons, ZomBoy radar and power behavior.
4. Compare appliance draw against the battery after exit, repeat with
   a towed trailer and a flat battery, then test in a separate Deck profile
   at 1280×800. Keep Living World on its current build during testing.
5. Review the final asset inventory and prepare original Workshop artwork and
   listing copy based on tested coverage. Only the validated standalone output
   is a candidate for release. No Workshop item is created by these scripts.
