#!/usr/bin/env python3
"""Convert the reviewed static interiors to native Build 42 basement assets."""
import argparse
from collections import defaultdict
from functools import lru_cache
import hashlib
import importlib.util
from io import BytesIO
import json
from pathlib import Path
import struct
import subprocess

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "tools/static-map/vehicle_interior"
MEDIA = ROOT / "common/media"
MAP_ID = "vehicle_interior_basements"
MASK = "f_rvinterior1_0"
SERVICE_FLOOR = "floors_exterior_street_01_14"
NORTH_PANELS = {f"f_rvinterior2_{index}" for index in range(43, 56)}
FIXED = {
    "Base.FordTranscontinentalTrailer": "ford-interior",
    "Base.85chevyStepVanTheCompleteRepair": "stepvan-interior",
}


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


codec = load_module("static_cell", "scripts/curate-semi-interiors.py")
anchor = load_module("anchor_cell", "scripts/build-ford-interior.py")
template = load_module("basement_template", "tools/basement-experiment/build.py")


def registry():
    # Load registration data with no gameplay event handlers or game process.
    code = [
        "package.path='common/media/lua/shared/?.lua;'..package.path",
        "Events=setmetatable({}, {__index=function() return {Add=function() end} end})",
        "require 'rvInteriorShared'",
        "dofile('common/media/lua/shared/rvInteriorCuratedLayouts.lua')",
    ]
    declarations = sorted((MEDIA / "lua/server").glob("*ServerDeal.lua"))
    code.extend(f"dofile({json.dumps(str(path))})" for path in declarations)
    code.extend([
        "print(RVInterior.interiorStride, RVInterior.interiorSquare)",
        """for name, params in pairs(RVInterior.interior) do
            if params.entryPoint then
                print('pool', name, table.concat(params.entryPoint, ','))
            end
        end""",
        """for name in pairs(RVInterior.interior) do
            for _, slot in ipairs(RVInterior.getInteriorAllocationSlots(name)) do
                print('slot', RVInterior.getVehicleName(name), slot)
            end
        end""",
    ])
    result = subprocess.run(["/opt/homebrew/bin/lua", "-"], input="\n".join(code),
                            cwd=ROOT, capture_output=True, text=True, check=True)
    geometry, *rows = result.stdout.splitlines()
    stride, grid = map(int, geometry.split())
    pools, slots = {}, defaultdict(set)
    for row in rows:
        kind, name, value = row.split("\t")
        if kind == "slot":
            slots[name].add(int(value))
        else:
            pools[name] = tuple(map(int, value.split(",")))
    assert pools.keys() == slots.keys()
    return stride, grid, pools, slots


@lru_cache(maxsize=None)
def cell(cx, cy):
    stem = f"{cx}_{cy}"
    header = STATIC / f"{stem}.lotheader"
    if not header.exists():
        return (), {}, ()
    palette, metadata = codec.palette_header(header.read_bytes(), True)
    raw = (STATIC / f"world_{stem}.lotpack").read_bytes()
    assert raw[:12] == b"LOTP\x01\0\0\0\x08\0\0\0"
    return palette, dict(codec.chunks(raw, True)), read_rooms(metadata, cx, cy)


def read_rooms(metadata, cx, cy):
    stream = BytesIO(metadata)

    def integers(count=1):
        return struct.unpack("<" + "i" * count, stream.read(4 * count))

    assert integers(2) == (8, 8)
    integers(2)  # Lowest and highest map level.
    rooms = []
    for _ in range(integers()[0]):
        name = stream.readline().decode("ascii").rstrip("\n")
        level, count = integers(2)
        rectangles = []
        for _ in range(count):
            x, y, width, height = integers(4)
            rectangles.append((cx * 256 + x, cy * 256 + y, width, height))
        objects = []
        for _ in range(integers()[0]):
            kind, x, y = integers(3)
            objects.append((kind, cx * 256 + x, cy * 256 + y))
        rooms.append((name, level, tuple(rectangles), tuple(objects)))
    return rooms


@lru_cache(maxsize=None)
def chunk(wx, wy):
    palette, chunks, _ = cell(wx // 32, wy // 32)
    raw = chunks.get(wx % 32 * 32 + wy % 32, b"")
    return {index: tuple(palette[i] for i in ids) for index, _, ids in codec.records(raw)}


def tiles_at(x, y, z):
    return chunk(x // 8, y // 8).get(z * 64 + x % 8 * 8 + y % 8, ())


def room_records(x, y, width, height):
    # Room rectangles can be clipped by the legacy cell boundary.
    rooms = set()
    for cx in range((x - width) // 256, (x + width) // 256 + 1):
        for cy in range((y - height) // 256, (y + height) // 256 + 1):
            for name, level, rectangles, objects in cell(cx, cy)[2]:
                if any(x <= rx < x + width and y <= ry < y + height for rx, ry, _, _ in rectangles):
                    rooms.add((name, level, rectangles, objects))
    return sorted(rooms, key=lambda room: (room[1], room[2], room[0], room[3]))


def expand_semi(squares, rooms, x, y, width, height):
    """Bake the existing B42 repair into new chunks, including enclosure and roof footprint."""
    assert width == 3 and height == 13
    name, level, rectangles, objects = rooms[0]
    assert len(rooms) == 1 and rectangles == ((x, y, 3, 6),)
    rooms[0] = name, level, ((x, y, width, height),), objects
    old_south = {"f_rvinterior1_41", "f_rvinterior1_43", "overlay_grime_wall_01_1", "overlay_grime_wall_01_3"}
    for dx in range(width + 1):
        pos = (x + dx, y + 6, 0)
        squares[pos] = tuple(tile for tile in squares.get(pos, ()) if tile not in old_south)
    for dy in range(6, height):
        for dx in range(width):
            pos = (x + dx, y + dy, 0)
            wall = ("f_rvinterior1_60",) if dx == 0 else ()
            squares[pos] = ("floors_interior_tilesandwood_01_42", *wall)
        squares[x + width, y + dy, 0] = ("f_rvinterior1_40", "overlay_grime_wall_01_0")
    for dx in range(width + 1):
        corner = dx == width
        squares[x + dx, y + height, 0] = (
            "f_rvinterior1_43" if corner else "f_rvinterior1_41",
            "overlay_grime_wall_01_3" if corner else "overlay_grime_wall_01_1",
        )


def build_slot(name, x, y, width, height, entry):
    rooms = room_records(x, y, width, height)
    assert rooms and all(x <= rx and rx + w <= x + width and y <= ry and ry + h <= y + height
                         for _, _, rects, _ in rooms for rx, ry, w, h in rects), (name, x, y, rooms)
    levels = max(level for _, level, _, _ in rooms) + 1
    assert levels in (1, 2)
    squares = {}
    roof = {}
    for dx in range(width + 1):
        for dy in range(height + 1):
            for z in range(levels):
                original = tiles_at(x + dx, y + dy, z)
                stack = tuple(t for t in original if t != MASK and t not in NORTH_PANELS
                              and not (MASK in original and t.startswith("blends_street_")))
                if stack:
                    squares[x + dx, y + dy, z] = stack
            stack = tiles_at(x + dx, y + dy, levels)
            if stack:
                roof[x + dx, y + dy] = stack
    if name == "Base.Trailersemi":
        expand_semi(squares, rooms, x, y, width, height)
    ex, ey = entry
    assert squares.get((ex, ey, 0)), (name, entry, "entry tile missing")
    assert any(rx <= ex < rx + w and ry <= ey < ry + h
               for _, z, rects, _ in rooms if z == 0 for rx, ry, w, h in rects), (name, entry, rooms)
    for _, _, rects, _ in rooms:
        for rx, ry, w, h in rects:
            for tx in range(rx, rx + w):
                for ty in range(ry, ry + h):
                    roof.setdefault((tx, ty), (SERVICE_FLOOR,))
    # The engine uses the building bounds plus one tile for chunk stamping.
    # Put the hidden generator on the east wall's exterior tile, on its own
    # floor. The old pad could lie outside every chunk the basement stamps.
    gx, gy = x + width, ey
    position = (gx, gy, 0)
    squares[position] = (SERVICE_FLOOR, *squares.get(position, ()))
    roof.setdefault((gx, gy), (SERVICE_FLOOR,))
    local_squares = {(tx - x, ty - y, z): tiles for (tx, ty, z), tiles in squares.items() if tiles}
    # The legacy converter emitted cell-origin placeholders for some meta
    # objects. Preserve objects belonging to the room, not those placeholders.
    local_rooms = [(label, z, [(rx - x, ry - y, w, h) for rx, ry, w, h in rects],
                    [(kind, tx - x, ty - y) for kind, tx, ty in objects
                     if any(rx <= tx < rx + w and ry <= ty < ry + h for rx, ry, w, h in rects)])
                   for label, z, rects, objects in rooms]
    bounds = (max(tx for tx, _, _ in local_squares) + 1, max(ty for _, ty, _ in local_squares) + 1)
    return levels, bounds, template.encode_building(local_squares, local_rooms, levels), roof


def build():
    stride, grid, registry_pools, slots = registry()
    plans = json.loads((ROOT / "tools/interior-curation/selection.json").read_text())["pools"]
    assert {pool["vehicle"] for pool in plans} == registry_pools.keys()
    files, definitions, spawns, roofs, floors, offsets = {}, {}, [], defaultdict(dict), {}, {}
    for pool in sorted(plans, key=lambda row: row["vehicle"]):
        name = pool["vehicle"]
        ex, ey, ez = registry_pools[name]
        assert ez == 0
        if pool.get("fixed"):
            layout = json.loads((ROOT / "tools" / FIXED[name] / "layout.json").read_text())
            assert (layout["stride"], layout["grid"]) == (stride, grid)
            assert (ex, ey) == tuple(c * 256 + o + e for c, o, e in
                                     zip(layout["cell"], layout["origin"], layout["entry"]))
            assert slots[name] == set(range(1, grid * grid + 1))
        else:
            layout = pool
            assert (ex, ey, ez) == tuple(pool["origin"])
            assert slots[name] == {i for i, design in enumerate(pool["slots"], 1) if design}
        dx, dy = layout["entry"][:2]
        width, height = layout["size"]
        offsets[name] = width - dx
        for slot in sorted(slots[name]):
            sx = ex + (slot - 1) % grid * stride
            sy = ey + (slot - 1) // grid * stride
            x, y = sx - dx, sy - dy
            levels, bounds, data, roof = build_slot(name, x, y, width, height, (sx, sy))
            if name in floors:
                assert floors[name] == -levels
            floors[name] = -levels
            # Deduplicate byte-identical templates across slots and vehicle pools.
            key = "rvi_b_" + hashlib.sha256(data).hexdigest()[:16]
            files[f"binmap/{key}.pzby"] = data
            definitions[key] = bounds
            spawns.append((x, y, key))
            roofs[x // 256, y // 256]  # The spawn cell must belong to this map.
            for (tx, ty), tiles in roof.items():
                cell_roof = roofs[tx // 256, ty // 256]
                position = (tx % 256, ty % 256, 0)
                assert position not in cell_roof, (name, tx, ty, "overlapping roof")
                cell_roof[position] = tiles
            # Stamp the generator/wall squares even across a native cell boundary.
            for tx in (x, x + bounds[0] - 1):
                for ty in (y, y + bounds[1] - 1):
                    roofs[tx // 256, ty // 256]
    assert len({(x, y) for x, y, _ in spawns}) == len(spawns)
    map_path = f"maps/{MAP_ID}/"
    for cell_id, squares in sorted(roofs.items()):
        for filename, data in anchor.encode_cell(cell_id, squares, [], "unused").items():
            files[map_path + filename] = data
    files[map_path + "map.info"] = b"title=Nomad Wheels Interiors\nlots=Muldraugh, KY\nfixed2x=true\n"
    files[map_path + "description.txt"] = b"Nomad Wheels basement interiors. Select when starting a new world.\n"
    files[map_path + "objects.lua"] = b"objects = {}\n"
    registrations = ["-- Generated by scripts/build-basements.py.", "local api = Basements.getAPIv1()",
                     f'api:addBasementDefinitions("{MAP_ID}", {{']
    registrations.extend(f'    {key} = {{width={w}, height={h}, stairx=0, stairy=0, stairDir="N"}},'
                         for key, (w, h) in sorted(definitions.items()))
    registrations.extend(["})", f'api:addSpawnLocations("{MAP_ID}", {{'])
    registrations.extend(f'    {{x={x}, y={y}, stairDir="N", choices={{"{key}"}}}},' for x, y, key in spawns)
    files[map_path + "basements.lua"] = "\n".join(registrations + ["})", ""]).encode("ascii")
    runtime = ["-- Generated by scripts/build-basements.py.",
               f'RVInteriorBasementMap = "{MAP_ID}"', "RVInteriorBasementFloors = {"]
    runtime.extend(f'    ["{name}"] = {z},' for name, z in sorted(floors.items()))
    runtime.extend(["}", "RVInteriorBasementGeneratorOffsets = {"])
    runtime.extend(f'    ["{name}"] = {{{offset}, 0, 0}},' for name, offset in sorted(offsets.items()))
    files["lua/shared/rvInteriorBasementLocations.lua"] = "\n".join(runtime + ["}", ""]).encode("ascii")
    return files, dict(pools=len(plans), slots=len(spawns), templates=len(definitions), cells=len(roofs),
                       bytes=sum(map(len, files.values())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the shipped assets byte-for-byte")
    args = parser.parse_args()
    files, stats = build()
    generated = {p.relative_to(MEDIA).as_posix() for p in (MEDIA / "maps" / MAP_ID).glob("*")}
    generated |= {p.relative_to(MEDIA).as_posix() for p in (MEDIA / "binmap").glob("rvi_b_*.pzby")}
    wanted = {path for path in files if not path.startswith("lua/")}
    if args.check:
        assert generated == wanted, "Basement file inventory differs"
        for path, data in files.items():
            assert (MEDIA / path).read_bytes() == data, f"Basement asset differs: {path}"
    else:
        for path in sorted(generated - wanted):
            (MEDIA / path).unlink()
        for path, data in files.items():
            target = MEDIA / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    print("Basement catalogue:", json.dumps(stats, sort_keys=True))


if __name__ == "__main__":
    main()
