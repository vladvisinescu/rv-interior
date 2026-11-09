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


def encode_template(squares):
    """Encode the one-chunk, one-level subset of B42's native PZBY format."""
    assert all(0 <= x < 8 and 0 <= y < 8 for x, y in squares)
    palette = sorted({tile for tiles in squares.values() for tile in tiles})
    ids = {tile: i for i, tile in enumerate(palette)}
    data = bytearray(b"PZBY" + int32(1, len(palette)))
    for tile in palette:
        data.extend(tile.encode("ascii") + b"\n")
    data.extend(int32(1, 1, 1, 1))  # Chunk width, chunk height, levels, rooms.
    data.extend(ROOM_NAME.encode("ascii") + b"\n")
    data.extend(int32(0, 1, 0, 0, WIDTH, HEIGHT, 0))  # Room level, rectangle, zero meta objects.
    data.extend(int32(1, 1, 0))  # One building, containing only room zero.
    data.extend(struct.pack("<Q", len(data) + 8))
    data.extend(int32(-1, 64))  # No keep-existing-tile attributes.
    empty = 0
    for x in range(8):
        for y in range(8):
            tiles = squares.get((x, y))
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


def build(output, vehicle=False):
    local = (ROOT / ".local").resolve()
    output = output.resolve()
    if local != ROOT / ".local" or local not in output.parents or output.exists():
        raise ValueError("Use a new output directory under this checkout's .local/")
    encoder = load_script("native_cell", "build-ford-interior.py")
    squares = room_squares()
    if vehicle:
        # The hidden service generator needs an actual square beside the room.
        squares[3, 1] = [FLOOR]
    template = encode_template(squares)
    map_id = "vehicle_interior" if vehicle else MAP_ID
    surface = {}
    for ox, oy in SLOTS:
        for x in range(WIDTH):
            for y in range(HEIGHT):
                surface[ox + x, oy + y, 0] = [FLOOR]
    anchor = encoder.encode_cell(CELL, surface, [], ROOM_NAME)

    # Compare identical room count/footprints in the same cell, using the
    # existing static black-background technique without a neighboring halo.
    sparse_static = {}
    black_static = {(x, y, 0): [MASK] for x in range(256) for y in range(256)}
    rooms = []
    for ox, oy in SLOTS:
        rooms.append((ox, oy, WIDTH, HEIGHT))
        for (x, y), tiles in squares.items():
            sparse_static[ox + x, oy + y, 0] = tiles
            black_static[ox + x, oy + y, 0] = tiles if x < WIDTH and y < HEIGHT else [MASK, *tiles]
        for x in range(WIDTH):
            for y in range(HEIGHT):
                sparse_static[ox + x, oy + y, 1] = [FLOOR]
                black_static[ox + x, oy + y, 1] = [FLOOR]
    static_bytes = sum(map(len, encoder.encode_cell(CELL, black_static, rooms, ROOM_NAME).values()))
    sparse_bytes = sum(map(len, encoder.encode_cell(CELL, sparse_static, rooms, ROOM_NAME).values()))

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
        f'    {TEMPLATE} = {{width={4 if vehicle else 3}, height=4, stairx=0, stairy=0, stairDir="N"}},\n'
        "})\n"
        f'api:addSpawnLocations("{map_id}", {{\n'
        + "".join(f'    {{x={x}, y={y}, stairDir="N", choices={{"{TEMPLATE}"}}}},\n' for x, y in world_slots)
        + "})\n"
    )
    (media / "binmap").mkdir()
    (media / "binmap" / f"{TEMPLATE}.pzby").write_bytes(template)
    for name in ("rvinterior.tiles", "texturepacks/rvinterior2x.pack"):
        (media / name).parent.mkdir(exist_ok=True)
        shutil.copyfile(ROOT / "common/media" / name, media / name)
    slots_lua = "local slots = {" + ", ".join(f"{{x={x}, y={y}}}" for x, y in world_slots) + "}\n"
    fixtures = (("client", "probe-vehicle.lua"),) if vehicle else (
        ("client", "probe.lua"), ("server", "probe-server.lua")
    )
    for side, source in fixtures:
        fixture = media / f"lua/{side}/RVBasementProbe{side.capitalize()}.lua"
        fixture.parent.mkdir(parents=True)
        fixture.write_text(slots_lua + (HERE / source).read_text())
    if vehicle:
        stage_vehicle_runtime(media, world_slots[0])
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
        "layout": "Base.StepVan L015",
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


def stage_vehicle_runtime(media, entry):
    source = ROOT / "common/media"
    for path in (
        "lua/client/rvInteriorClient.lua",
        "lua/client/rvInteriorGeneratorVisuals.lua",
        "lua/server/rvInteriorServer.lua",
        "lua/shared/RVInterior_API.lua",
        "lua/shared/rvInteriorShared.lua",
        "sandbox-options.txt",
        "tileDepthTextureAssignments.txt",
    ):
        target = media / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / path, target)
    for path in ("lua/shared/Translate", "textures"):
        shutil.copytree(source / path, media / path)
    x, y = entry
    (media / "lua/server/RVBasementStepVan.lua").write_text(
        f'RVInterior.addInterior("Base.StepVan", {{{x}, {y}, -1}}, {{3, 1, 0}})\n'
        'RVInterior.canEnterFromBack("Base.StepVan", true)\n'
        'RVInteriorCuratedLayouts = {["Base.StepVan"] = {slots={"L015"}, blocked={}, restricted={}}}\n'
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--vehicle", action="store_true", help="Stage the isolated Step Van client fixture")
    args = parser.parse_args()
    build(args.output, vehicle=args.vehicle)
