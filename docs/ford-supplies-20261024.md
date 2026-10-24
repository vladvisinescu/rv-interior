# Ford trailer supplies — 2026-10-24

This records the Run13 inventory baseline. The later steel-kitchen layout moves
the armories to A1–B1, keeps all five ground tanks at B4, removes B9 crates and
adds C4–C7 crates; see [the current layout](ford-workshop-20261024.md).
The subsequent fridge revision puts the kitchen kit in the A5 wall cupboard
and medicine above the A3 freezer half. The item loadouts below remain unchanged.

The wall medicine cabinet uses native east-facing `fixtures_bathroom_01_29`
above the water dispenser at A10. Native inventory capacity is now 920 across
23 compartments; the dispenser's 15-litre fluid capacity remains separate.
No furniture positions or room allocation coordinates move in this revision.

## Requested inventories

The native Build 42.21.0 readout confirms every requested item exists and fits.
The complete item/count manifest is in `ford-supplies-20261024.json`.

| Container | Contents | Native load/capacity |
| --- | --- | --- |
| A9 bottom | 52 items: crowbar, claw/ball-peen/club hammers, sledgehammer, two screwdrivers, two propane torches, welding mask, wrenches, hacksaw, wood saw, pliers, file, metalworking tools, jack, lug wrench, tire pump, battery charger, hand axe, shovel, propane tank, 20 duct tapes, two wood glues, two ropes and two spare hacksaw blades | 59.9/60 |
| A9 middle | 25 boxes of nails, one hammer and one hacksaw | 52.5/60 |
| A9 top | All 24 beginner skill books (levels 1–2) together with 41 recipe magazines: electronics (including generators), mechanics, welding, cooking, farming, fishing, tailoring, smithing, armor, glassmaking, primitive tools, radio and herbalism | 44.5/60 |
| B9 bottom | Now empty; books moved into A9 top | 0/60 |
| A10 medicine cabinet | 52 items: 12 bandages, 12 sterilized bandages, two disinfectants, two alcohol wipes, ten cotton balls, tweezers, four suture needles, needle holder, scissors, two antibiotics, two painkillers, vitamins and two surgical gloves | 7.7/10 |
| C12 wardrobe | Two pairs of boots, two pairs of sneakers, five T-shirts, five hoodies and one green poncho | 15/25 |
| C13 wardrobe | Five jeans, two SWAT protective vests, two needles, five threads, scissors, ten leather strips, ten denim strips and ten ripped sheets | 21.02/25 |

“Level 1–2” means the beginner volume for each supported skill, not volumes 1
and 2: the second volume teaches levels 3–4. Skills without native skill books
have no book to add. The clothing repair kit consists of usable loose native
supplies. No substitute items or custom capacity/weight overrides are needed.
All three B9 crates are available for the player. The two military lockers
receive the optional Marz kits described below. A8's preparation counter contains
20 bowls, two cooking pots, two frying pans, two saucepans and six one-litre
bottles explicitly filled with clean water: 32 items at 23/50 capacity.
Five full native propane tanks lie across A4 (three) and B4 (two), with C4 clear.

## Optional armory

The user's latest local `ZomBoy_DebugKits.lua` was read as a preset reference;
Nomad Wheels never loads or calls ZomBoy. `rvInteriorFordArmory.lua` defines
matching AK-74, Glock 17, Benelli M4, CAR-15, M24 and M1903 loadouts. It detects
installed native Marz item definitions and omits unavailable kits. Guns of Marz
and Gunworks are optional; no copied third-party payload ships in this repository.

A3 receives AK-74/Glock/Benelli, B3 CAR-15/M24/M1903. Weapons include their
preset attachments, chambered rounds, full magazines and plain-data Gunworks
`AmmoList`/`MagazineType` records. The M24 retains its native built-in bipod;
CAR-15 retains Marz's integrated parts. Native item creation supplies those
built-in parts before the requested attachments are applied.

Each kit receives its preset's ammunition and three loaded spare magazines where
applicable. Spare boxes of every available caliber are reserved before filling
remaining capacity with extra loaded CAR-15 magazines and further ammo boxes.
The initial native loads are 49.89/50 at A3 (78 items) and 49.8835/50 at B3
(110 items). Between them: six weapons; 13 spare loaded 150-round CAR-15 magazines;
four spare loaded 100-round AK drums; five spare loaded 17-round Glock magazines;
14 boxes each of 5.45×39 and 5.56×45; 12 boxes of 9×19; 11 boxes each of
buckshot and 7.62×51; ten boxes of .30-06; four HE boxes; 24 loose buckshot shells;
and 30 loose rounds each of 7.62×51 and .30-06. Inserted magazines and chambered
rounds are additional. All supplied calibers receive more boxes than the original
presets. The remaining capacity in either locker is below the lightest matching ammo box's weight.
Exact item identities and totals are in the JSON manifest.
The stocking budget keeps a .01-weight reserve in each military locker because
native `ItemContainer.hasRoomFor` rounds the weight remaining in the locker
before adding the returned item. A native diagnostic caught a CAR-15 return
rejection at a nominal 49.99948 total (41.38598 remaining rounds to 41.39).
A focused host regression covers that case; this changes stocking only, never
the furniture's capacity or native transfer rules. Gunworks normally restores extended-magazine capacity when the stored
gun is equipped; a serialized gun's default native maximum alone does not describe
its attached magazine or its saved rounds.

## One-time stocking

The authored Ford rooms use the distinct native room name `rvfordhome`. Their
loot table inherits the ordinary living-room distribution, with empty native
roll tables for crates, medicine, wardrobes, military lockers and counters. The
server/SP `OnFillContainer` handler supplies nine exact native targets per room. It uses physical
crate offsets 0/32/64 because B42 normalizes all three crate sprites to `_16`.

A plain global ModData ledger keys each claim by permanent room coordinates
and inventory role. Opening a container again, removing items, reloading, or
replacing a container does not grant another kit. Existing cargo is never
cleared or topped up. Other rooms and vehicle pools do not receive these kits.
Every addition checks the container's actual contents weight against its native
capacity; useful spare duct tape fills the remaining tool-crate capacity with
a bounded loop. No polling, refill timer, or client mutation command is added. The native
`LoadGridsquare` event adds the two exact ground propane groups once, using the
same permanent-coordinate ledger. Picking up the tanks never respawns them.

## Exterior background

The Ford room grid nearly fills native cell 100,54, placing some rooms against
its edges. The previous black ground stopped at those edges, exposing generated
grass outside. Eight empty black native neighbor cells now surround it. They
have no buildings, rooms or zombie density. The original room coordinates,
converted upstream cells and upstream reference assets remain unchanged.

## Verification

Host validation passes: 45 Lua files, 14 translation dictionaries, 13 Lua specs
and three Python specs. Coverage includes exact stock targets, client exclusion,
independent room claims, no duplication after removal/reload/replacement,
preservation of existing cargo, bounded capacity handling and all eight black
map cells. The .01 reserve regression covers the native rounded-return failure.

Native Build 42.21.0 single-player acceptance passed in disposable world
`RVInteriorRepair_FordWorkshop_20261024_Run13`:

- Native first-loot stock contained all requested items and all 24 beginner
  books, with no missing items, preset-capacity failures or overfilled containers.
- All six Marz weapons retained their requested attachments, full rounds,
  chamber state and ammunition lists. Normal timed equip restored the AK-74
  to 100/100 and CAR-15 to 150/150. Both returned successfully to their lockers.
- Native walking reached the side aisle and bedside passage; normal loot UI
  exposed all nine stocked compartments. Timed withdrawal/return passed for
  each, and replaying the fill callback after withdrawal did not replenish it.
- Every stocked item's rounded return-weight calculation fit its container.
- Six bottles held one litre each of clean water. The five ground tanks were
  present in the intended 3+2 split and repeated load events did not duplicate them.
- A full process restart preserved all 476 contained starter items, their
  exact type/count inventories and five ground tanks. All nine compartments
  remained accessible; saved room ownership and exterior cargo were preserved.
- Correct trailer return/reentry, hidden-generator power and north-edge black
  background checks passed. Resting on the relocated, reversed bed passed.

Selected readouts and action results are in `ford-supplies-native-20261024.txt`.
The temporary acceptance helper was removed from the isolated payload after
completion. No helper or Java binary ships. Screenshots are in `docs/images/`.
The Mac preview and tour payload are checksum synchronized; the normal/default
mod lists and gameplay saves were not changed. Only the disposable new test
world selects the independently copied Marz/Gunworks reference mods. After the
user explicitly requested Deck deployment, its exact Proton common/ and 42/
payloads were also checksum synchronized. No Deck game was launched and no
enabled-mod lists were changed. Multiplayer was not retested in this pass.

Final screenshots: [overview](images/ford-finished-trailer-20261024.png),
[A3 armory](images/ford-armory-a-20261024.png), and
[B3 armory](images/ford-armory-b-20261024.png). Gunworks recalculates attachment
statistics on equip, so post-reload displayed locker weights can differ from
the initial stocking readout; exact saved item counts and loaded rounds passed.
