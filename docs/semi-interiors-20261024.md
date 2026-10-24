# Curated shared semi-trailer interiors — 2026-10-24

The user selected the original living-quarters and mixed furniture/appliance
layouts for the shared `Base.Trailersemi` pool. The Ford Transcontinental stays
fixed to its independent custom home; its registration, allocations and map are
not changed by this curation. The shared aliases (`Base.TrailerM747lowbed` and
`Rotators.SemiTruckBox`) continue using the same canonical semi pool.

The original seven themes are descriptive groups, not upstream menu names.
Empty, cardboard-box, crates/bins, building-material and trashed themes are
removed from newly loaded shared-pool map templates. All 25 allocation slots
remain available: 13 living quarters and 12 mixed furniture/appliance rooms.
The seven slots that already had a retained theme keep their exact original
tiles: living quarters at 10, 12, 19 and 24; mixed furniture at 4, 6 and 22.
Remaining slots alternate the retained themes, giving the balanced 13/12 split.

## Source and preservation

`tools/semi-interiors/selection.json` records all 25 choices. The development
builder `scripts/curate-semi-interiors.py` reads the two exact original 3×6
templates from immutable `upstream/RV_Interior/media/maps/vehicle_interior/78_44`.
It changes only the existing 450 ground-floor squares in the semi grid beginning
at 23400,13200 with 60-tile spacing. It does not change roof tiles, the original
external perimeters, any other vehicle's tiles, or saved-world files.

The existing B42 room/building/light/zombie metadata is retained byte-for-byte
after each header's palette. Room order, native identities, rectangle coordinates
and generator offsets are unchanged. Only `92_52.lotheader` needs additional art
identifiers; other header files remain byte-identical. Four existing LOTP packs
change. Their unchanged chunk payloads are copied; changed chunks preserve native
room references and all non-target tiles. The existing runtime semi expansion
still supplies the additional seven rows, producing the same 3×13 rooms as before.

There is no allocation whitelist or reduction in room capacity, no new runtime
event/callback, and no destructive furniture repair. Previously saved chunks and
their player cargo are not rewritten; they can retain their previous furnishing.
Neither `rvInterior` nor `rvInteriorMod` persistence is changed. Upstream files
and the baseline `docs/map-conversion.json` conversion record remain unchanged.

`docs/semi-interiors-map.json` is a checksum overlay for the eight original
header/pack paths and records the original metadata-body hashes. Validation
checks this overlay instead of pretending these files still match the untouched
conversion. A full `scripts/convert-map.py --install` rebuild reapplies curation
after conversion; the builder is idempotent and supports `--check`.

## Verification

`tests/semi_interiors_map_spec.py` independently decodes the source B41 and
working B42 maps. It verifies all 25 final room fingerprints are one of the two
original templates, their 13/12 distribution, exact preservation of the seven
retained original slots, original metadata-body hashes, and every non-target
tile across all four affected cells. The ordinary validator also verifies
reproducible curation, all converted/authored checksums and the immutable upstream
manifest. Host validation passed with 45 Lua sources, 14 translations, 13 Lua
specs and four Python specs at this iteration. A separate clean-baseline
rebuild in a temporary directory reproduces all eight header/pack outputs and
the curation manifest byte-for-byte; a second check is idempotent.

Native Mac Build 42.21 checks passed in disposable Run19. Fresh shared rooms 1
and 2 loaded the living/mixed furniture, respectively, with 39 floor and roof
squares and their original native room IDs (14355614654267408 and
14355614654267413). The living room has two bedding sections and eight
containers; mixed has no bedding and five containers. The separate Ford room
and original player allocation were preserved on return. The test's initial
sofa-as-bed classification was corrected before the passing retry; selected
native evidence is recorded with the Ford survival checks. Saved-world content
preservation follows from not modifying saves; no migration is installed.

## Preview deployment

`./scripts/sync-previews.sh` passed with 46 Lua files, 14 translation tables,
14 Lua specs and five Python specs. Both common/42 payloads match checksums in
the isolated Mac preview and exact Deck Proton destination. Mac default remains
disabled and Deck default remains enabled; neither list changed, and deployment
launched no game. Deck/controller runtime and independent-client MP are separate
from the isolated Mac SP results.
