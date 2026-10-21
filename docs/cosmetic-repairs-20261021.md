# Window depth and camper placeholder storage — 2026-10-21

## Changes

`f_rvinterior1_2` now uses the installed B42.21 west-wall depth preset
`preset_depthmaps_01_4`. The B700 room's west windows previously used billboard
depth, drawing over the blue privacy divider and beige improvised curtains.
Only this demonstrated sprite is changed. The other window sprites and custom
panels require their own evidence; no maps, artwork or object flags are changed.
This extends the common-media assignment used for the two decorative north-door
panels described in `double-door-rendering-20261021.md`.

Optional KI5 Flying Cloud22, Scamp13 and Bambi16 definitions now put a false
storage-access test on their existing FakeSeat container. The copied KI5 42.20
C22, S13 and B16 templates put `test = DAMN.ContainerAccess.NoStorage` inside the
part's lua block, while native B42 `BaseVehicle.canAccessContainer` reads the
container's `luaTest`. Their unaffected S16 and AIR templates already use the
container block. Exposing the placeholder made the inventory tooltip look up
`IGUI_VehiclePartFakeSeat`.

The repair uses the native additive `VehicleScript:Load` fragment at OnGameBoot,
with a callback in RVInterior's own namespace. It skips absent vehicle scripts
and absent placeholder parts. It preserves the placeholder part/passenger and
the normal seat, bed, floor and cabinet definitions; it adds no DAMN dependency
or new item translation. Third-party installed files remain read-only.

## Native checks

Tests use the isolated Mac B42.21 Tour app and a new disposable clone named
`RVInteriorRepair_Cosmetics_20261021`; the original tour world is untouched.
Enabled IDs: damnlib, 85chevyStepVan, 87fordB700, KI5campers, RVInteriorRepair
and the temporary RVCosmeticFixture. The original RV Interior and unrelated
projects are disabled. Temporary helpers and raw evidence stay under ignored
`.local/`.

- Compared original and corrected west-window depth in the same B700 room25.
  Corrected glass sits behind the blue divider and both beige curtains, open
  and closed. Live comparison required invalidating each affected 8x8 render
  chunk; invalidating only the player's chunk left stale windows farther north.
- Both beige objects remain native IsoCurtains. Closed state uses sprite
  `fixtures_windows_curtains_01_16` and TestVision reports Blocked; open uses
  `_20` and NoEffect. Native ISOpenCloseCurtain action completion toggled both.
  The earlier queued walking action could not reach through furniture and is
  not counted as a full interaction-path pass.
- A live Cloud script-fragment experiment changed FakeSeat access from true to
  false. Native inventory buttons then contained the four seats, two beds,
  floor and three cabinets, with no FakeSeat. Part/passenger counts, selected
  real FrontB seat and cargo item types/IDs were unchanged.
- A fresh app launch with the shipping OnGameBoot correction passed native
  FakeSeat rejection on Cloud22, Scamp13 and Bambi16, while respectively 10,
  8 and 8 real containers stayed accessible from a real passenger seat.
- A Cloud round trip retained its real FrontB passenger slot1, all cargo item
  types/IDs (including bandages placed in floor storage), part/passenger counts,
  room11 and battery charge 0.6499999761581421. Ordinary native entry and return
  positions differed by less than 0.01 tile. No body protrusion was reproduced
  in this view; vehicle-model offsets remain unchanged and the original report
  is not declared resolved for every seat, pose or viewing angle.

The first acceptance helper used the obsolete getUsedDelta battery method and
stopped before the round trip; only its corrected getCurrentUsesFloat run is
counted. Debug-spawning Scamp13 also logged a native addKeyToGloveBox null-container
exception; its vehicle was created and subsequent access checks passed. These
fixture diagnostics are retained in the raw log and are not represented as a
clean gameplay or spawning certification.

## Military B700 rear-door comparison

DoorRear contains Base.87fordB700RearDoor2 at condition100. A controlled
comparison on the same loaded bus, with both the native door flag and its
Closed/Opened resting animation set, showed the closed door and the same door
swung out beside the open doorway. The part/model is present in both states;
no missing-door defect was reproduced. The fixture restored the closed state
and animation before returning to the interior. This does not establish the
state during the original user report, or certify the full timed-action path.

A first flag-only comparison is excluded: native ISOpenVehicleDoor:start runs
playPartAnim separately from complete's setOpen. That preliminary experiment
therefore could not establish visual open/closed behavior. No B700 vehicle
scripts or models are changed in this iteration.

## Final restart and deployment

After retiring the temporary helper and removing its enabled entry only from
the disposable clone, a complete app restart preserved the corrected glass
behind both blue panels and both closed beige curtains. Ordinary keyboard
movement worked. No live depth assignment or cache-invalidating helper ran in
that launch. A manual console attempt to hide the debug window failed; that
console-command diagnostic is distinct from the rendering acceptance.

The app was closed normally. The backed-up options.ini and latestSave.ini were
restored byte-for-byte. The original tour save and all default enabled-mod lists
were not edited. `scripts/sync-previews.sh --mac` passed validation and payload
checksum comparison, with the main Mac preview still disabled. Tour payload file
checksums also match canonical common/ and 42/ (a directory timestamp differs).
Deck deployment remains deferred; no Deck game was launched.

Selected native log markers from the corrected acceptance run:

```text
SHIPPING_CONTAINER_PASS Trailer54FlyingCloud22 10
SHIPPING_CONTAINER_PASS Trailer87Scamp13 8
SHIPPING_CONTAINER_PASS Trailer61Bambi16 8
ROUNDTRIP_PASS 10847.998046875 9970.8291015625 0 11 0.6499999761581421
```

Full logs: ignored `.local/cosmetic-shipping-acceptance-console.txt`,
`cosmetic-visual-final-console.txt` and `cosmetic-helper-free-console.txt`.
Screenshots: ignored `.local/cosmetic-b700-helper-free-final.png` and
`cosmetic-b700-door-animated-{closed,open}.png`.

## Limits

These are single-player results on the installed optional-mod versions.
Controller curtain reach, independent-client multiplayer and Deck rendering
remain separate checks. The existing multiplayer speed-check blocker is recorded
in `network-20261021.md`. Fractional teleport placement is not changed by this
cosmetic iteration. Other custom window sprites have no new depth assignment.

## Steam Deck synchronization — 2026-10-22

The user requested the deferred Deck update. SSH reached the existing steamdeck
alias and found no Project Zomboid client/server process. From clean gameplay
commit `d00194c`, `scripts/sync-previews.sh --deck` passed full host validation,
verified the known Steam/Proton paths, copied both complete common/ and 42/
payloads and passed checksum comparison. This includes the previous double-door
and solo-exit/legacy-room fixes as well as this cosmetic iteration.

The Deck default list already enables RVInteriorRepair; it was left unchanged.
No saves were edited and no game was launched. Development Java prototypes are
outside the two payload directories and were not deployed. This closes the
pending deployment, while Deck in-game rendering/controller checks and separate
multiplayer verification remain pending.
