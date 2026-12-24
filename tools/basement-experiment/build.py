#!/usr/bin/env python3
"""Build an isolated Build 42.21 basement probe under ignored .local/."""

import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import struct


ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
MOD_ID = "RVInteriorBasementProbe"
MAP_ID = "rv_basement_probe"
TEMPLATE = "rvi_probe_stepvan_l015"
CELL = (100, 55)
SLOTS = ((56, 56), (168, 168))
ROOM_NAME = "rvi_probe_stepvan"
WIDTH, HEIGHT = 2, 3
WORKSHOP_LAYOUT = ROOT / "tools/ford-interior/layout.json"
WORKSHOP_ROOM = "rvi_probe_workshop"
WORKSHOP_TEMPLATE = "rvi_probe_workshop_3x13"
IRREGULAR_RECTS = ((0, 0, 6, 4), (0, 4, 3, 9))
FLOOR = "floors_exterior_street_01_14"
MASK = "f_rvinterior1_0"


def load_script(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def int32(*values):
    return struct.pack("<" + "i" * len(values), *values)


def room_squares():
    selection = json.loads((ROOT / "tools/interior-curation/selection.json").read_text())
    stepvan = next(pool for pool in selection["pools"] if pool["vehicle"] == "Base.StepVan")
    assert stepvan["size"] == [WIDTH, HEIGHT] and stepvan["entry"] == [0, 0, 0]
    squares = {}
    for tile in stepvan["templates"]["L015"]:
        assert tile["z"] == 0 and not tile["runtime_extension"]
        squares[tile["x"], tile["y"]] = tile["tiles"]
    assert len(squares) == WIDTH * HEIGHT
    # These are the east/south enclosure tiles of the shipped Step Van pool.
    # The surface street underlay and black mask are omitted in the template.
    for y in range(HEIGHT):
        squares[WIDTH, y] = ["f_rvinterior1_40", "overlay_grime_wall_01_0"]
    for x in range(WIDTH):
        squares[x, HEIGHT] = ["f_rvinterior1_41", "walls_detailing_01_14", "overlay_grime_wall_01_1"]
    squares[WIDTH, HEIGHT] = ["f_rvinterior1_43", "overlay_grime_wall_01_3"]
    return squares


def workshop_squares(layout):
    codec = load_script("native_cell_reader", "curate-semi-interiors.py")
    map_root = ROOT / "tools/static-map/vehicle_interior"
    stem = "_".join(map(str, layout["cell"]))
    palette, _ = codec.palette_header((map_root / f"{stem}.lotheader").read_bytes(), True)
    ox, oy = layout["origin"]
    width, height = layout["size"]
    squares = {}
    for chunk, data in codec.chunks((map_root / f"world_{stem}.lotpack").read_bytes(), True):
        for index, _, ids in codec.records(data):
            x = chunk // 32 * 8 + index // 8 % 8 - ox
            y = chunk % 32 * 8 + index % 8 - oy
            if index < 64 and 0 <= x <= width and 0 <= y <= height:
                squares[x, y] = [palette[i] for i in ids if palette[i] != MASK]
    assert len(squares) == (width + 1) * (height + 1) and all(squares.values())
    return squares


def encode_template(squares, width=WIDTH, height=HEIGHT, room_name=ROOM_NAME, rectangles=None):
    rectangles = rectangles or ((0, 0, width, height),)
    return encode_building({(x, y, 0): tiles for (x, y), tiles in squares.items()},
                           [(room_name, 0, rectangles, ())], 1)


def encode_building(squares, rooms, levels):
    """Encode a B42 PZBY building with local room rectangles and tile stacks."""
    chunks_x = max(x for x, _, _ in squares) // 8 + 1
    chunks_y = max(y for _, y, _ in squares) // 8 + 1
    palette = sorted({tile for tiles in squares.values() for tile in tiles})
    ids = {tile: i for i, tile in enumerate(palette)}
    data = bytearray(b"PZBY" + int32(1, len(palette)))
    for tile in palette:
        data.extend(tile.encode("ascii") + b"\n")
    data.extend(int32(chunks_x, chunks_y, levels, len(rooms)))
    for name, level, rectangles, objects in rooms:
        data.extend(name.encode("ascii") + b"\n")
        data.extend(int32(level, len(rectangles)))
        for rectangle in rectangles:
            data.extend(int32(*rectangle))
        data.extend(int32(len(objects)))
        for obj in objects:
            data.extend(int32(*obj))
    data.extend(int32(1, len(rooms), *range(len(rooms))))
    offsets = len(data)
    data.extend(bytes(chunks_x * chunks_y * 8))
    for cy in range(chunks_y):
        for cx in range(chunks_x):
            struct.pack_into("<Q", data, offsets + (cy * chunks_x + cx) * 8, len(data))
            data.extend(int32(-1, levels * 64))  # No keep-existing-tile attributes.
            empty = 0
            for z in range(levels):
                for x in range(cx * 8, (cx + 1) * 8):
                    for y in range(cy * 8, (cy + 1) * 8):
                        tiles = squares.get((x, y, z))
                        if tiles is None:
                            empty += 1
                            continue
                        if empty:
                            data.extend(int32(-1, empty))
                            empty = 0
                        data.extend(int32(len(tiles) + 1, *(ids[tile] for tile in tiles)))
            if empty:
                data.extend(int32(-1, empty))
    return bytes(data)


def build(output, vehicle=False, workshop=False, irregular=False):
    local = (ROOT / ".local").resolve()
    output = output.resolve()
    if local != ROOT / ".local" or local not in output.parents or output.exists():
        raise ValueError("Use a new output directory under this checkout's .local/")
    encoder = load_script("native_cell", "build-ford-interior.py")
    width, height = WIDTH, HEIGHT
    room_name, template_name = ROOM_NAME, TEMPLATE
    layout_name, entry = "Base.StepVan L015", (0, 0)
    cabinet = (1, 2, "furniture_storage_01_9")
    if workshop or irregular:
        assert vehicle
        layout = json.loads(WORKSHOP_LAYOUT.read_text())
        width, height = layout["size"]
        entry = tuple(layout["entry"])
        room_name, template_name = WORKSHOP_ROOM, WORKSHOP_TEMPLATE
        layout_name = "Ford 3x13 workshop"
        cabinet = (0, 0, "location_military_generic_01_22")
        squares = workshop_squares(layout)
    else:
        squares = room_squares()
    rectangles = ((0, 0, width, height),)
    if irregular:
        room_name, template_name = "rvi_probe_irregular", "rvi_probe_irregular_l"
        layout_name, width = "L-shaped workshop", 6
        rectangles = IRREGULAR_RECTS
        # Widen the workshop's first four rows to form the second leg.
        floor = squares[2, 1][0]
        for x in range(3, 6):
            for y in range(4):
                squares[x, y] = [floor, "f_rvinterior1_61"] if y == 0 else [floor]
            squares.setdefault((x, 4), []).append("f_rvinterior1_41")
        squares[3, 4] = ["f_rvinterior1_43"]
        for y in range(4):
            squares[6, y] = ["f_rvinterior1_40"]
        squares[6, 4] = ["f_rvinterior1_43"]
    generator = (width + 1, 1)
    if vehicle:
        # The hidden service generator needs an actual square beside the room.
        squares[generator] = [FLOOR]
    template = encode_template(squares, width, height, room_name, rectangles)
    map_id = "vehicle_interior" if vehicle else MAP_ID
    surface = {}
    for ox, oy in SLOTS:
        for rx, ry, rw, rh in rectangles:
            for x in range(rx, rx + rw):
                for y in range(ry, ry + rh):
                    surface[ox + x, oy + y, 0] = [FLOOR]
    anchor = encoder.encode_cell(CELL, surface, [], room_name)

    # Compare identical room count/footprints in the same cell, using the
    # existing static black-background technique without a neighboring halo.
    sparse_static = {}
    black_static = {(x, y, 0): [MASK] for x in range(256) for y in range(256)}
    rooms = []
    for ox, oy in SLOTS:
        rooms.append((ox, oy, width, height))
        for (x, y), tiles in squares.items():
            sparse_static[ox + x, oy + y, 0] = tiles
            black_static[ox + x, oy + y, 0] = tiles if x < width and y < height else [MASK, *tiles]
        for x in range(width):
            for y in range(height):
                sparse_static[ox + x, oy + y, 1] = [FLOOR]
                black_static[ox + x, oy + y, 1] = [FLOOR]
    static_bytes = sum(map(len, encoder.encode_cell(CELL, black_static, rooms, room_name).values()))
    sparse_bytes = sum(map(len, encoder.encode_cell(CELL, sparse_static, rooms, room_name).values()))

    cache = output / "cache"
    package = cache / "mods" / MOD_ID
    media = package / "common/media"
    map_root = media / "maps" / map_id
    map_root.mkdir(parents=True)
    for name, data in anchor.items():
        (map_root / name).write_bytes(data)
    (map_root / "map.info").write_text("title=RV Basement Probe\nlots=Muldraugh, KY\nfixed2x=true\n")
    (map_root / "description.txt").write_text("Disposable RV Interior Repair basement fixture.\n")
    (map_root / "objects.lua").write_text("objects = {}\n")
    world_slots = [(CELL[0] * 256 + x, CELL[1] * 256 + y) for x, y in SLOTS]
    (map_root / "basements.lua").write_text(
        "local api = Basements.getAPIv1()\n"
        f'api:addBasementDefinitions("{map_id}", {{\n'
        f'    {template_name} = {{width={width + (2 if vehicle else 1)}, height={height + 1}, stairx=0, stairy=0, stairDir="N"}},\n'
        "})\n"
        f'api:addSpawnLocations("{map_id}", {{\n'
        + "".join(f'    {{x={x}, y={y}, stairDir="N", choices={{"{template_name}"}}}},\n' for x, y in world_slots)
        + "})\n"
    )
    (media / "binmap").mkdir()
    (media / "binmap" / f"{template_name}.pzby").write_bytes(template)
    for name in ("rvinterior.tiles", "texturepacks/rvinterior2x.pack"):
        (media / name).parent.mkdir(exist_ok=True)
        shutil.copyfile(ROOT / "common/media" / name, media / name)
    slots_lua = "local slots = {" + ", ".join(f"{{x={x}, y={y}}}" for x, y in world_slots) + "}\n"
    if vehicle:
        world = "RVBasementIrregularProbe" if irregular else (
            "RVBasementWorkshopProbe" if workshop else "RVBasementVehicleProbe"
        )
        slots_lua += (
            f'local fixture = {{world="{world}", room="{room_name}", width={width}, height={height}, '
            f'entryX={entry[0]}, entryY={entry[1]}, genX={generator[0]}, genY={generator[1]}, '
            f'cabinetX={cabinet[0]}, cabinetY={cabinet[1]}, cabinetSprite="{cabinet[2]}", '
            f'zoomTour={str(workshop).lower()}, irregular={str(irregular).lower()}}}\n'
        )
    fixtures = (("client", "probe-vehicle.lua"),) if vehicle else (
        ("client", "probe.lua"), ("server", "probe-server.lua")
    )
    for side, source in fixtures:
        fixture = media / f"lua/{side}/RVBasementProbe{side.capitalize()}.lua"
        fixture.parent.mkdir(parents=True)
        fixture.write_text(slots_lua + (HERE / source).read_text())
    if vehicle:
        stage_vehicle_runtime(media, world_slots[0], entry, generator)
    version = package / "42"
    version.mkdir()
    (version / "mod.info").write_text(
        f"name=RV Basement Probe\nid={MOD_ID}\n"
        "description=Disposable RV Interior Repair 1.4.14 layout probe (Maxwelt and RobRendell).\n"
        "pack=rvinterior2x\ntiledef=rvinterior 446\nversionMin=42.21.0\n"
    )
    (cache / "mods/default.txt").write_text(
        f"VERSION = 1,\nmods\n{{\n    mod = {MOD_ID},\n}}\nmaps\n{{\n}}\n"
    )
    if vehicle:
        # This is a new, dedicated cache with an explicit Build 42 mod list.
        # Keep the engine's one-time B41-to-B42 reset from clearing that list.
        (cache / "mods/reset-mods-42_00.txt").write_text("Fresh B42 experiment cache.\n")
    anchor_bytes = sum(map(len, anchor.values()))
    report = {
        "layout": layout_name,
        "destinations": [[x, y, -1] for x, y in world_slots],
        "static_black_cell_bytes": static_bytes,
        "static_sparse_cell_bytes": sparse_bytes,
        "basement_anchor_cell_bytes": anchor_bytes,
        "basement_template_bytes": len(template),
        "basement_registration_bytes": (map_root / "basements.lua").stat().st_size,
    }
    result = json.dumps(report, indent=2) + "\n"
    (output / "sizes.json").write_text(result)
    print(result, end="")


def stage_vehicle_runtime(media, origin, entry, generator):
    source = ROOT / "common/media"
    for path in (
        "lua/client/rvInteriorClient.lua",
        "lua/client/rvInteriorGeneratorVisuals.lua",
        "lua/server/rvInteriorServer.lua",
        "lua/shared/NomadWheels_API.lua",
        "lua/shared/rvInteriorShared.lua",
        "sandbox-options.txt",
        "tileDepthTextureAssignments.txt",
    ):
        target = media / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / path, target)
    for path in ("lua/shared/Translate", "textures"):
        shutil.copytree(source / path, media / path)
    x, y = (start + offset for start, offset in zip(origin, entry))
    dx, dy = (pad - offset for pad, offset in zip(generator, entry))
    (media / "lua/server/RVBasementStepVan.lua").write_text(
        f'RVInterior.addInterior("Base.StepVan", {{{x}, {y}, -1}}, {{{dx}, {dy}, 0}})\n'
        'RVInterior.canEnterFromBack("Base.StepVan", true)\n'
        'RVInteriorCuratedLayouts = {["Base.StepVan"] = {slots={"L015"}, blocked={}, restricted={}}}\n'
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--vehicle", action="store_true", help="Stage the isolated Step Van client fixture")
    parser.add_argument("--workshop", action="store_true", help="Stage the 3x13 workshop zoom fixture")
    parser.add_argument("--irregular", action="store_true", help="Stage a one-run L-shaped workshop fixture")
    args = parser.parse_args()
    build(args.output, vehicle=args.vehicle or args.workshop or args.irregular,
          workshop=args.workshop, irregular=args.irregular)
