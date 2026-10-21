# Autotsar Bus B42 — 2026-10-21

The subscribed B42 bus pack uses the three exact script IDs already registered
by upstream RV Interior. No new alias, room pool or gameplay patch is required.
Native single-player verification uses repair payload `d03fba3` (gameplay
`b4006d8`) in the isolated Mac Build 42.21.0 installation.

## References and fixture

- [Autotsar Bus B42](https://steamcommunity.com/sharedfiles/filedetails/?id=3402812859),
  `ATA_Bus` version 1.4, selected `common/` and `42.13/`.
- [Tsar's Common Library B42](https://steamcommunity.com/sharedfiles/filedetails/?id=3402491515),
  `tsarslib` version 3.32, selected `common/` and `42.17/`.

Both Workshop downloads were copied unchanged into independent test-mod
directories. All 93 bus files and 589 library files matched their source SHA-256
hashes. The full parity manifest is retained under ignored `.local/`.

World: `RVInteriorRepair_Autotsar_20261021`, cloned from a disposable RV fixture.
Enabled mods: `damnlib`, `85chevyStepVan`, `tsarslib`, `ATA_Bus`,
`RVInteriorRepair`. Save Manager and original RV Interior are absent. Testing
does not modify the normal installation, Workshop sources or production saves.

| Exact vehicle script | Existing room entry | Selected upgrades |
| --- | --- | ---: |
| `Base.ATASchoolBus` | 22501, 12606, 0 | 10 |
| `Base.ATAPrisonBus` | 22801, 12606, 0 | 9 |
| `Base.ATAArmyBus` | 23101, 12006, 0 | 10 |

The selected upgrades are the spiked front plough, driver-door protection,
rear-door protection, both rear wheel guards, front window protection, left
window protection, right window protection where defined, roof rack and roof
toolbox. The prison profile correctly omits a separate right-window upgrade
and uses its light left-window protection option. This is a representative
combination, not every tuning variant.

## Native checks

Each case installs these upgrades through the unmodified Tsar timed actions
and server-side completion handlers. Both real roof containers appear in the
native loot panel and pass put/take/replace of a marked Hammer through vanilla
inventory handlers: rack capacity 200, toolbox capacity 40.

A pre-entry control moves the character 300 tiles away and back, then compares
all installed item types, tuning model selections and cargo type/counts before
any RV transition. The native vehicle radial retains its RV entry callback
after the Tsar wrappers run. Guarded entry loads the assigned furnished room,
checks its floor and room, verifies generator activation at 6.5 litres from a
65-percent bus battery and toggles its real light switch. Guarded exit returns
to the same marked bus in driver seat 0. Full parts/model/cargo snapshots,
unique roof markers, room ownership and battery charge remain stable.

All three also passed a full application quit/save and new-process reload.
The same marked buses, assigned rooms, all installed models, both roof markers
and full parts/cargo snapshots survived. Each bus's spiked plough was then
removed and reinstalled through the native Tsar timed actions; full snapshots
matched again. A second guarded interior round trip per bus preserved the same
state and 65-percent battery. Final native result: `RVATA ALL_PASS 3`.

Selected native lines and complete-console hashes are recorded in
`autotsar-buses-native-20261021.txt`. The full consoles, temporary runner, file
parity manifest and screenshots remain under ignored `.local/`.

## Diagnostic corrections and limits

The prison bus's generated trunk loot initially contains `Base.Mov_RoadCone`.
Its first native serialization reports the same moveable by its world sprite,
`Base.street_decoration_01_26`. The installed vanilla item script declares that
sprite for the road cone. This was the only snapshot difference and occurred
in the control before RV entry. The fixture records that exact conversion,
then repeats the unload control with strict snapshot equality before entry.
No gameplay code or loot was changed to hide the difference.

Setup uses a protected debug character, instant timed actions and the native
mechanics cheat; material eligibility, skill requirements, recipes and normal
crafting duration are not certified. An initial fixture underestimated legacy
BlowTorch drainable units and logged shortage warnings despite debug-mode
installation succeeding. Later fixture setup oversupplies complete debug
materials. These checks verify installed upgrades and their persistence, not
survival-mode crafting costs. No third-party code was modified.

This run does not certify driving/collision protection, all upgrade variants,
controller gestures or multiplayer. Deck testing and synchronization remain
deferred while the Deck is off.

## Cleanup and deployment

The temporary probe was removed from source and the isolated repair snapshot.
The clean payload passes all five Lua and one Python host specs, syntax and
translation parsing, immutable upstream and converted-map hashes. Both Mac
payload directories have verified checksum parity; the preview is disabled
again. The application is closed, and options, latest-save selection and the
default mod list were restored byte-for-byte from the pre-test backup. Bus and
library source/copy hashes were rechecked unchanged after the run.

This iteration changes documentation only. No new vehicle-pack dependency is
added to the repair. Deck deployment was intentionally deferred and no enabled
mod lists or gameplay saves on the Deck were changed.
