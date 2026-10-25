# 65 Cortado Nightcap

Original authored Cortado assets, independent from the Nomad vehicle IDs and
Blender masters. User authorized native Mac integration on 2026-10-25, then
selected an existing furnished interior. Only the dark Nightcap is built.
Sunbrew and Critical Brew remain approved concepts.

The high-definition master stays in the independent Clark Cortez study:
`outputs/nightcap-hd-v003-wide-cab-windows/Cortado_Nightcap_HD.blend`.
The exporter pins its SHA-256 and never saves over it. No runtime asset points
to that workspace. The payload contains only original FBX meshes, RGBA PNG
atlases, shaders and supported native script/Lua definitions.

## Reproduce

Run Blender in the background with that approved master, then:

```
--python-exit-code 1 --python tools/cortado/export-nightcap.py -- FRESH_DIRECTORY
python3 tools/cortado/install-nightcap.py FRESH_DIRECTORY
./scripts/validate.sh
./scripts/sync-previews.sh --mac
```

The installed manifest records exact source and asset hashes, object reductions,
triangle and split-vertex counts, material roles and native model bounds.
Temporary export edits reduce bevels, remove sub-pixel optical flutes and cable
filaments, dissolve near-coplanar faces and share per-object UV projections.
The main silhouette, enlarged cab glazing, repaired corner structures, roof
contrast, decorations and rear spare remain. Four road wheels are separate
native rotating/steering models. The source front is -Y; export rotates it to
the tested +Y convention. Native script X is negated for wheel placement.

The vehicle is `Base.Cortado65Nightcap`, displayed as **65 Cortado Nightcap**.
It derives mechanics directly from vanilla StepVan, with its own dimensions,
axles, access areas and tow points. It does not inherit a Nomad template.
The StepVan-compatible base mass retains suspension headroom; it is gameplay
tuning rather than a claim about the real vehicle's curb weight.

Rear access shares the existing compact 2x4 furnished Scamp room pool, through
the normal RV Interior ownership/allocation and transition guards. Existing
allocations and furnishings are preserved. No custom layout or automatic room
retrofit is included. Only Nightcap is registered. There is no natural spawn
distribution yet: use the native debug vehicle spawner for this development
version, or the dedicated disposable-world smoke helper.

Roof solar, dish, winch and armor remain visible equipment without new power,
recovery or protection simulation. Native part installation, fuel, battery,
mechanics, seats and cargo use the existing vanilla mechanics. Door/window
geometry is closed and does not animate or disappear with native damage.
Custom destruction and animated door assets remain later production work.

`native-smoke.lua` is a development-only helper. Never place it in the shipped
payload. It checks one exact disposable world and has bounded callbacks; drive
sampling is opt-in and expires within 20 seconds. It never simulates input.
See `docs/cortado-nightcap-mac-20261025.md` for observed Mac results and limits.
