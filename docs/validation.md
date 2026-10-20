# Validation scope

## Host checks

`./scripts/validate.sh` verifies immutable upstream hashes, parses working Lua
with the Mac Homebrew compiler, checks deployment-script syntax and runs focused
Lua regression specs when present. These checks do not load maps, validate the
Java bridge, reproduce Kahlua, or verify multiplayer.

## Native checks — gameplay pending

The first native smoke run is recorded in docs/native-20261020.md: menu/world
startup succeeded, original interior map metadata loading failed.

Use a disposable world in PZ Testing, with only the required vehicle pack and
this repair fork enabled. Keep the original RV Interior disabled. The optional
vanilla addon is not active yet.

- Main-menu mod discovery and correct custom tile/map loading.
- V radial preserves existing entries; keyboard/mouse and controller paths.
- Enter and return beside the same vehicle without errors or trapped players.
- Cancel/repeat operations and failed map/vehicle loading clean up callbacks.
- Save/reload inside and outside; independent rooms for distinct vehicles.
- Occupied/missing original seat, locked rear door, movement and towing.
- Native battery drain/charging and unloaded generator accounting.
- Sink plumbing, roof water and interior item preservation.
- 1280x800 focus/readability and close/back returns input to gameplay.
- Separate MP server validation, safehouses, reconnects and split-screen.

Do not mark a case passed from syntax checks or mocks. Record date, exact game
build, enabled mods, vehicle script, steps, result and relevant log excerpt.
