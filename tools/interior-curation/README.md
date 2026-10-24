# Approved catalogue pruning

`selection.json` is the reviewed development source for the 2026-10-25 pruning.
It contains 35 curated original pools, two protected fixed-home pools, the 43
retired catalogue IDs, 15 logical empty footprint designs, exact template arrays,
25-slot plans and profession restrictions using exact registered script IDs.
Original RV Interior maps/assets remain credited to Maxwelt and RobRendell.

Apply/check without Java or the game:

```sh
python3 scripts/curate-interiors.py
python3 scripts/curate-interiors.py --check
./scripts/validate.sh
```

The builder changes only replaced slots in existing compiled B42 packs. Already
retained rooms remain byte-identical at the square level. Header palette entries
may be appended; native room/building metadata, square/room references, complete
chunk level spans, roofs, fixed homes and all non-target squares are preserved.
The golden `preservation` data was captured from the validated pre-pruning map
snapshot; do not regenerate it from a changed output to make a check pass.

The unified `docs/interior-curation-map.json` supersedes the two previous active
curation manifests while retaining them as baseline/provenance records. Full
conversion applies the original semi/Chevy overlays first, then this overlay.
No temporary Java tooling or development Python dependency ships in the mod.

`rvInteriorCuratedLayouts.lua` is generated plain Lua data. Shared lookup and the
server's bounded free-slot scan apply restrictions only to fresh allocations;
canonical pool names and persistent room numbers remain unchanged. Existing
assignments bypass the new restrictions. Unknown external pools and both fixed
homes retain their ordinary 25-room behavior. Exact script restrictions reduce
the compatible capacity for some profiles; exhaustion gets the existing clear
`serverNoFreeInteriors` response, never an incompatible fallback or endless roll.

The displaced camper allocation 20 remains physically untouched and keeps its
native identity. It is excluded only from new random assignments; saved claims
are not relocated, reset or erased. A tested migration/correction for that old
allocation is separate work. Other camper allocations retain their IDs 1–25.

Empty means no furniture, appliances, storage, seating, portable lamps or litter.
Shell structure, access, stairs, required wall switches and service machinery
outside the interior remain. The later explicit empty-shell request takes
precedence over adding decorative lamps/rugs to these empty alternatives; this
pruning does not retrofit the original furnished templates or the fixed homes.

The logical library has 104 designs: 89 furnished and 15 empty. 103 occur in
current selectable pools. L148, the new 3×8 empty shell, is library-only because
that footprint's current vehicle uses the explicitly fixed Complete Repair
home. It does not randomize that home. New empty IDs are L144–L150. The dated
original catalogue remains a historical review record; use the new applied
catalogue in `docs/interior-pruning-20261025/` for the current selection.
