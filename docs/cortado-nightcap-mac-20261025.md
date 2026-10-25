# 65 Cortado Nightcap — first playable Mac version

User approved the repaired v003 Blender master and requested Mac integration,
then chose an existing furnished RV interior. The master remains in its separate
study, unchanged. Only the faded-purple Nightcap is implemented.

`Base.Cortado65Nightcap` has original body and separate driver/passenger wheel
meshes, original paint atlas, independent Cortado shaders, native StepVan-based
mechanics and correctly sized axles/access areas. The body has 39,137 vertices,
27,547 polygons, 72,359 triangles and 40,324 split vertices. Each handed wheel
has fewer than 4,000 vertices and 7,000 triangles. All native meshes remain below
the 16-bit vertex ceiling. Exact hashes and reductions are recorded in
`tools/cortado/native-assets.json`.

The normal RV Interior registry shares the compact **2x4 furnished Scamp pool**
for this exact vehicle script, with rear access enabled and independent durable
vehicle ownership. Existing room layouts/allocations are preserved. This is the
user-selected existing interior, rather than a new Cortado-specific layout.

## Observed native checks

Build 42.21.0, isolated **PZ RV Tour**, disposable world
`RVInteriorRepair_Cortado_20261025_Run30`, cloned from the existing disposable
Run29. No production save or normal Mac game was used. No enabled-mod list was
changed. No Deck deployment occurred.

- Native model, optical glazing, mirrors, enlarged cab windows, repaired corners,
  roof gear and paint rendered visibly. Road wheels align and rotate separately.
- Native script initialized 35 parts, four wheels and two passenger slots.
  Both direct seat-slot checks and ordinary keyboard driver entry passed.
- Fuel, battery, engine start and ordinary movement worked. Bounded native
  samples recorded reverse down to **-26.88 km/h**, forward up to **16.39 km/h**,
  and a complete stop after the normal brake input. This is a short functional
  check, not a full handling/performance certification.
- Headlight control reported on and visible lenses illuminated.
- Normal guarded RV Interior entry loaded the furnished compact home. Native
  room tiles and electricity were present; movement was not blocked.
- At the user's request, the existing light switch was turned on using the
  vanilla timed-action path. The kitchenette, bed and storage became visible.
- Normal interior exit returned the player safely to the driver seat.
- Normal quit/reload retained the same Cortado, cargo item and durable interior
  assignment **21**. Automatic fixture spawning was disabled before reload,
  preventing replacement of the saved test vehicle. Re-entry returned to the
  same room, and its light remained on with electricity available.

The initial diagnostic tried to list the vehicle on its creation tick, before
the native loaded-vehicle list included it. This test-helper race was corrected
by retaining the created object. No vehicle payload change was needed. A CUA
input call also timed out; reconnecting recovered the existing game window.

Evidence remains ignored in `.local/cortado-nightcap-v1/`: export stages,
validation/sync logs, console capture, session details and preference backup.
The development helper is kept outside the shipped payload.

## Validation and deployment

`./scripts/validate.sh` passed: upstream hashes intact, 48 payload Lua sources and
15 translation tables parsed; **19 Lua and 12 Python host specs** passed. Focused
Cortado specs cover independent asset IDs, asset hashes/PNG CRCs, handed wheel
bounds, split-vertex limits, glass/mirror/lamp roles and actual interior registry
coordinates. Development Lua parsed with `/opt/homebrew/bin/luac`; exporter and
installer Python parsed without requiring a global cache write.

`./scripts/sync-previews.sh --mac` verified exact main sandbox `common/` and
`42/` snapshots. Its default preview remains disabled. The separate Tour snapshot
was also checksum-verified and used its existing enabled mod selection.

## Current limits

This is the first playable development version. It has no natural spawn rule
yet; spawn `Base.Cortado65Nightcap` with the debug vehicle spawner. Body doors and
windows remain closed visual geometry rather than native animated/damage-swapped
parts. Roof solar/dish/winch and exterior armor have no added functional bonuses.
Long-session handling, towing, controller gameplay and multiplayer have not been
certified. The orange Sunbrew and hobby Critical Brew are not installed variants.
