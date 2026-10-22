# Validation scope

## Host checks

`./scripts/validate.sh` verifies immutable upstream and converted-map hashes,
parses 40 working Lua files and 14 JSON translation dictionaries, checks deployment
script syntax, and runs eight Lua specs plus one Python save-setup spec. These
checks do not load maps, validate the
Java bridge, reproduce Kahlua, or verify multiplayer.

## Native checks — partial single-player pass

Dated results are recorded in docs/native-20261020.md. The original map load
failure is resolved by conversion. The school-bus slice now passes native V entry,
visible custom room loading, save/reload inside, translated Exit/return, room light
operation and controlled battery-to-generator-to-battery synchronization. Two buses
receive different rooms. This does not certify every case below.

Standard, Library Expanded and SWAT KI5 Step-Vans also passed native round trips;
the other supported Expanded identities are registration/template checks. The
existing-save repair passed map-chain preparation/reload, fresh room streaming,
generator creation and energy-preserving recreation, save/reload inside and
correct-van return with preserved battery charge. See
docs/existing-save-20261021.md and its selected native log for exact scope.

Both GMC vans, all three enclosed F700 trucks and all six Campers! trailers
also passed native Mac room/power/light/cargo/ownership and vehicle/seat return.
See docs/ki5-expansion-20261021.md for the exact native fixture controls and limits.
The follow-up review findings and local multiplayer proposal are recorded in
docs/review-20261021.md. Follow-up repairs and their host/native limits are
recorded in docs/review-fixes-20261021.md.

Built-in interior storage passed a further native Mac sample of 25 compartments
in Scamp 16, Bambi 16, Astrodome, Flying Cloud 22 and F700 box-truck rooms.
Vanilla item transfers, exit/re-entry and a complete application save/reload
preserved the markers and original item types/counts. See
docs/container-checks-20261021.md for exact compartments, fixture corrections
and the separate appliance/controller/MP limits. No gameplay change was needed.

Autotsar School, Prison and Army buses from the subscribed B42 pack also passed
native Mac single-player armour and roof-storage persistence, full application
restart, tuning removal/reinstallation and interior round trips. No payload
change was necessary. See docs/autotsar-buses-20261021.md for exact pack versions,
fixture controls, evidence, cleanup and separate crafting/controller/MP limits.

Use a disposable world in PZ Testing, with only the required vehicle pack and
this repair fork enabled. Keep the original RV Interior disabled. The optional
vanilla addon is not active yet.

Step-Van cargo-box wall clipping now passes a fresh native Mac launch after
selecting the bundled 2x texture pack explicitly. See
box-rendering-20261021.md for the reproduction, isolated final change and scope.

B700 west-window/curtain depth and optional camper placeholder storage now have
focused native checks in `cosmetic-repairs-20261021.md`, including a Cloud
round trip preserving real seats, cargo, ownership and charge.

Ford Transcontinental enclosed-trailer rear radial, locked refusal, native
round trip and repeated entry now pass the isolated Mac check in
`transcontinental-20261022.md`. Deck payload synchronization is verified;
Deck runtime/controller and independent-client MP checks remain separate.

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
