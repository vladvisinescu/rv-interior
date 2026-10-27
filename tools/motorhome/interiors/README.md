# Original Nomad room prototypes

Offline stages only. Nothing here changes installed maps, allocated rooms or
enabled mods. Native walking, storage, sleep, red light/power, return, independent
room ownership and cold persistence remain pending under COD-117–119/122.

The compact room is 3×5 with a full makeshift mattress, military locker, supplies,
one red lamp on a utility crate and shag carpet. The larger room is 3×8 with a
full bed, wardrobe, supply crates, oven, sink, fridge/freezer, water, the same red
lamp and shag. Both preserve the whole central aisle and add no chairs or TV.
Lamp support/footprints come from the installed B42 tile definitions; its actual
native vertical placement and emitted light still require inspection.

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
