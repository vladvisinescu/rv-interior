# Cortado Nightcap polish — 2026-10-25

The user requested the original tall bookcase be replaced with a half fridge,
opaque rear windows, removal of the visible living-area mesh while keeping the
front cab, better driver positioning, and a softer appearance before Deck use.

## Changes

- Living side and rear-door glass now use opaque smoked glazing. Windshield and
  cab-door glass keep their original transparency. The exported full-length
  floor is clipped behind the cab. Exterior window barricades remain.
- Both native passenger models are visible. Inside offsets are ±0.56, 0.25,
  1.72; ordinary driver entry places the character behind the modeled wheel.
  Cab seats, dashboard and steering wheel remain. Exact hand contact across
  every animation and body type is not certified.
- Bright metal and ivory trim are toned down, the stepped diffuse contribution
  is reduced from 0.40 to 0.15, and sub-pixel silver solar bus wires are omitted.
  Solar panels retain their cells, frames and mounts. The separate HD Blender
  master is unchanged. The body now has 38,793 vertices, 27,335 faces, 71,887
  triangles and 39,980 split vertices; all meshes remain below 65,000.
- New Cortados select the existing L026 furnished compact theme, using eight
  existing shared Scamp slots. Existing room numbers are not reassigned. An
  exact-owner server hook replaces only the original bookcase sprite with the
  native east-facing Mini Fridge (20 fridge + 5 freezer capacity). Existing
  item objects transfer intact, with rollback on transfer failure. A version
  marker prevents rebuilding on repeated visits; player-replaced furniture is
  preserved. Neither shared map assets nor other camper furnishings change.
- Export installation now uses a canonical Cortado vehicle script and preserves
  independent Cortado shaders, so rebuilding cannot overwrite polish from a
  different vehicle's sources.

## Native evidence

Build 42.21.0 in isolated PZ RV Tour, disposable
`RVInteriorRepair_CortadoPolish_20261025_Run31`, cloned from the normally saved
Run30 fixture. No normal Mac game or production save was used. A fresh process
loaded the new mesh/shaders. The development helper did not spawn replacements.

The rear panes rendered opaque and the front cab remained visible. The driver
rendered behind the steering wheel after ordinary entry, with no head through
the roof. A short keyboard forward drive moved about 7.2 world units and
stopped; a bounded reverse/brake sample reached -26.86 km/h and returned to zero.
Headlights remained visibly illuminated. These are functional spot checks,
not a long-session handling or performance certification.

Guarded interior entry retained durable room 21 at (22501,12244,0). The half
fridge rendered in the former bookcase position with a clear aisle. Native
inspection found two containers: fridge 20 and freezer 5, both powered. The
fridge initially contained two transferred items. A test Bandage was added;
normal quit/reload retained all three items and the same fridge. The room
light stayed activated with electricity. Guarded exit returned to the saved
Cortado and its driver seat.

Room and exterior were visually reviewed at native 1280×800. Screen Filter =
Linear was tried through the installed game's supported API. That filter
affects scene sampling; it is not full MSAA/TAA. Asset changes reduce sources
of shimmer but cannot guarantee alias-free silhouettes at every game zoom.
No global graphics override ships in the mod.

Host validation passed: upstream hashes intact, 49 payload Lua sources and 15
translation tables parsed, 20 Lua and 12 Python specifications. Focused checks
exercise exact owner scope, item identity/rollback, repeat visits, allocation
themes, opaque rear versus transparent cab atlas pixels and asset hashes.
Native evidence and preference backups remain ignored under
`.local/cortado-polish-v2/`. Multiplayer furniture replication and physical Deck
controller/performance checks remain pending; no Deck game is launched by sync.

Natural spawning, animated/damage-swapped body doors/windows and functional
roof/winch/armor simulation remain outside this development version.

## Deployment

`./scripts/sync-previews.sh --all` completed successfully. Checksums match for
both common/ and 42/ in the main isolated Mac preview and the known Deck Proton
destination. The Mac default preview is disabled; the Deck default already had
RVInteriorRepair enabled. No enabled-mod list was changed and no Deck game was
launched. The Tour helper was removed after normal save/quit, and options.ini
and latestSave.ini were restored byte-for-byte from the pre-test backups.
