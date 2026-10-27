# Original Nomad room prototypes

Staged prototypes, not canonical map promotion. The explicit disposable Mac
Run55 trial passes all eight native walking/storage/Rest/light/power/return and
warm/cold identity/content checks. Actual Sleep, controller and independent MP
remain separate under COD-117–119/122; see the dated native record below.

The compact room is 3×5 with a full makeshift mattress, military locker, supplies,
one red lamp on a utility crate and shag carpet. The larger room is 3×8 with a
full bed, wardrobe, supply crates, oven, sink, fridge/freezer, water, the same red
lamp and shag. Both preserve the whole central aisle and add no chairs or TV.
Lamp support/footprints come from the installed B42 tile definitions; Run55
confirms native offset −2 and emitted RGB181/255,45/255,70/255 on all eight.

Create a fresh ignored stage, then check it:

```sh
python3 tools/motorhome/interiors/check-layouts.py
python3 tools/motorhome/interiors/build-maps.py .local/nomad-rooms-fresh
python3 tools/motorhome/interiors/check-maps.py .local/nomad-rooms-fresh
/opt/homebrew/bin/lua tools/motorhome/interiors/check-registration.lua .local/nomad-rooms-fresh
```

The existing B42 cell encoder writes two independent 25-room pools and their
black halos (54 map files), plus one deferred registration for exactly eight
Nomad IDs. It refuses existing cell collisions. Repeated registration rejects
coordinate/generator/alias remaps and preserves prior allocations and cargo.
The independent binary reader rejects blocked aisles, missing roofs, incomplete
beds and unsupported lamps. These host checks do not establish native acceptance.

The development-only `prepare-runtime.py` / `native-trial.lua` pair prepares a
new Run51 clone of the already disposable Run48 world. Obtain the other chat's
explicit Tour cleanup handoff first. The preparer refuses a running Tour or
existing trial, verifies candidate hashes, takes fresh exact payload/preferences
backups, and changes no enabled lists. It combines the room stage with the
37-part bodywork candidate; neither is promoted to the main payload.

In the isolated game, `NWNomadLiving.enter(1)` requests ordinary rear entry into
the first owned compact fixture. `NWNomadLiving.runRoom()` checks its actual
native enclosure/objects, full aisle, normal storage transfers, bed Rest, lamp
toggle and, for larger rooms, oven toggle. `NWNomadLiving.exit()` requests the
normal return and compares the exterior parts, cargo and keys. `all()` runs the
same sequence on all eight. Fixture positioning, god mode/unlimited carry and
temporary pencils for empty-container transfers are explicit setup; no room
furniture, stock, allocation or generator is injected by the trial helper.

After all eight return, normal save/quit and a full application restart are
required. Cold startup compares saved exterior state and assignments; repeat
`all()` to check saved room cargo and native access. Existing unrelated pool
records are compared, and their actual baseline count is logged so an empty
baseline cannot be presented as saved-world migration acceptance. MP and
physical-controller checks remain separate. Lamp height/color assertions and
native Rest may expose prototype defects; no pass is assumed in advance.
The native mattress Rest fallback sits on the ground with the selected bed
bound; the checker accepts that actual engine path as well as furniture Rest.
It does not claim a Sleep test.

Run `prepare-runtime.py cleanup` only after normal quit. It refuses intervening
payload or enabled-list changes, retains raw evidence and the disposable world,
and restores the exact fresh Tour snapshot/preferences. It never launches the
game or accesses the normal installation or Deck.
Optional run numbers, for example `prepare ROOM_STAGE BODY_STAGE 52` and
`cleanup 52`, retain earlier pilots and use independent fresh backups/worlds.
Run51's partial pilot and current ownership are documented in
[`docs/motorhome-interiors-native-20261027.md`](../../../docs/motorhome-interiors-native-20261027.md).

`check-runtime.py SESSION HELPER_USED WARM_CONSOLE COLD_CONSOLE OUTPUT_RECEIPT`
checks the actual frozen native logs after both normal quits. It requires all
eight distinct owners, every normal native action, all seven compact and sixteen
larger storage roles (92 round trips per phase), native lamp RGB/height, normal
returns, cold exterior proof and unchanged room/key identities. The helper itself
asserts saved room/exterior item identity, contents and unrelated allocation
preservation before emitting completion. The checker rejects failed/incomplete
pilots and a warm transcript reused as cold evidence. Its negative check rejects
the actual failed Run51–54 pilots. Complete Run55 warm/cold evidence passes,
along with eleven meaningful evidence corruption/missing-phase controls.
Return proof waits for the actual `exited` API event and verifies the owned
vehicle's exact native rear or side-exit tile at that event, then a safe settled
floor within one tile of the event position. Both coordinates are logged and
checked. This bounded later observation is distinct from the exact native
placement proof: Run53/54 showed collision settling across tile boundaries.
The existing side fallback is valid; a rear-only distance assertion was rejected
by the Run52 pilot. Failed pilots remain separate from complete acceptance.
