"""Build the standalone SP candidate from an explicit set of source files."""
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import tempfile

from designs import fixtures, material

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUTPUT = ROOT / ".local" / "nomad"
MAP = "vehicle_interior_basements"  # Map identifier used by Doe Valley Departure.
# Only use our native file writers. Never import an old map, template or tile pack.
cell_bytes = runpy.run_path(str(ROOT / "scripts/build-ford-interior.py"))["encode_cell"]
template_bytes = runpy.run_path(str(ROOT / "tools/basement-experiment/build.py"))["encode_template"]
SPECIAL = {"repair": "stepvan-interior", "workshop": "ford-interior"}


def footprint(group):
    if group["key"] in SPECIAL:
        return 3, group["length"], 2 if group["key"] == "workshop" else 1
    plan = group["plan"]
    return len(plan[0]), len(plan), plan[0].index("@")


def grid(group):
    """Return cell, local origin and stride. Block numbers stay stable across reorders."""
    if group["key"] in SPECIAL:
        return tuple(group["cell"]), 4, 1, 60
    cell, quadrant = divmod(group["block"], 4)
    # Four quadrants, each holding one 5x5 family. Stay in reserved map cells.
    return (87 + cell // 7, 46 + cell % 7), 8 + 128*(quadrant % 2), 1 + 128*(quadrant // 2), 28


def interior(group):
    w, h, door = footprint(group)
    special = group["key"] in SPECIAL
    tiles = {}
    for y in range(h):
        floor = 42 if special else material(group, y)
        for x in range(w):
            stack = [f"floors_interior_tilesandwood_01_{floor}"]
            if x == 0 or y == 0:
                wall = 2 if not x and not y else (0 if not x else 1)
                stack.append("walls_interior_house_01_" + str(wall))
            tiles[x, y] = stack
        tiles[w, y] = ["walls_interior_house_01_0"]
    for x in range(w+1):
        tiles[x, h] = ["walls_interior_house_01_" + ("3" if x == w else "1")]
    if special:
        tiles[door, 0].append("lighting_indoor_01_0")
        layout = json.loads((ROOT / "tools" / SPECIAL[group["key"]] / "layout.json").read_text())
        assert layout["size"] == [w, h] and layout["entry"][:2] == [door, 0]
        cell, x, y, stride = grid(group)
        assert tuple(layout["cell"]) == cell and layout["origin"] == [x, y] and layout["stride"] == stride
        aisle = {(run["x"], run["y"] + step) for run in layout["clear_floor_runs"]
                 for step in range(run["length"])}
        assert (door, 0) in aisle
        for item in layout["furniture"]:
            assert (item["x"], item["y"]) not in aisle
            tiles[item["x"], item["y"]].append(item["sprite"])
    else:
        for location, stack in fixtures(group).items():
            tiles[location].extend(stack)
    return tiles


def generate(media):
    directory = media / "maps" / MAP
    directory.mkdir(parents=True)
    (media / "binmap").mkdir()
    (directory / "map.info").write_text("title=Nomad Wheels Interiors\nlots=Muldraugh, KY\nfixed2x=true\n")
    zones = ["objects = {"]
    groups = json.loads((HERE / "vehicles.json").read_text())
    ids, designs, reserved = set(), set(), set()
    roofs = {}
    locations, index = [], ["return {"]
    for g in groups:
        key = g["key"]
        w, h, door = footprint(g)
        cell, x0, y0, step = grid(g)
        cx, cy = cell
        assert g["id"] in g["scripts"]
        room = "nomad_" + key
        tiles = interior(g)
        signature = tuple(sorted((pos, tuple(stack)) for pos, stack in tiles.items()))
        assert signature not in designs
        designs.add(signature)
        data = template_bytes(tiles, w, h, room)
        (media / "binmap" / (room + ".pzby")).write_bytes(data)
        x, y = cx*256+x0, cy*256+y0
        # IsoGridSquare.isNoPower checks zones at z=0 even from a basement.
        zones.append(f'    {{name="",type="NoPower",x={x},y={y},z=0,width={4*step+w},height={4*step+h}}},')
        locations.append(f'place("{room}",{x},{y},{step},{w+1},{h+1})')
        roof = roofs.setdefault(cell, {})
        for n in range(25):
            ox, oy = x0+step*(n%5), y0+step*(n//5)
            assert 0 <= ox < ox+w < 256 and 0 <= oy < oy+h < 256
            for dx, dy in tiles:
                pos = (ox+dx, oy+dy, 0)
                assert (cell, pos) not in reserved, (room, n, pos)
                reserved.add((cell, pos))
                if dx < w and dy < h:
                    roof[pos] = ["floors_exterior_street_01_14"]
        for script in g["scripts"]:
            assert script not in ids
            ids.add(script)
        aliases = ",".join(json.dumps(s) for s in g["scripts"])
        index.append(f'    {{name="{g["id"]}",room="{room}",x={x},y={y},step={step},'
                     f'width={w},height={h},door={door},scripts={{{aliases}}}}},')
    assert len(roofs) == 11 and len(ids) == 178 and len(locations) == 37
    (directory / "objects.lua").write_text("\n".join(zones + ["}", ""]))
    for cell, roof in roofs.items():
        for filename, content in cell_bytes(cell, roof, [], "unused").items():
            (directory / filename).write_bytes(content)
    (media / "lua/shared/Nomad/Registry.lua").write_text("\n".join(index + ["}", ""]))
    # The game's basement loader evaluates this Lua once. Expand placements here
    # instead of storing 925 duplicate rows or coupling loading to a mod global.
    (directory / "basements.lua").write_text("\n".join([
        "local api = Basements.getAPIv1()",
        "local definitions, sites = {}, {}",
        "local function place(key, x, y, step, width, height)",
        '    definitions[key] = {width=width,height=height,stairx=0,stairy=0,stairDir="N"}',
        "    for row=0,4 do",
        "        for col=0,4 do",
        "            sites[#sites+1] = {x=x+col*step,y=y+row*step,",
        '                stairDir="N",choices={key}}',
        "        end",
        "    end",
        "end", *locations,
        f'api:addBasementDefinitions("{MAP}", definitions)',
        f'api:addSpawnLocations("{MAP}", sites)', ""]))
    return len(ids), len(locations)*25


def build():
    OUTPUT.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=OUTPUT) as tmp:
        package = Path(tmp) / "NomadWheels"
        assert not any(file.is_symlink() for file in (HERE/"src").rglob("*"))
        shutil.copytree(HERE / "src", package, ignore=shutil.ignore_patterns(".DS_Store"))
        ids, rooms = generate(package / "common/media")
        original = {f["sha256"] for f in json.loads((ROOT / "upstream/manifest.json").read_text())["files"]}
        manifest = {}
        for path in sorted(package.rglob("*")):
            if path.is_file():
                assert path.suffix in {".lua",".info",".json",".txt",".lotheader",".lotpack",".bin",".pzby"}, path
                data = path.read_bytes()
                digest = hashlib.sha256(data).hexdigest()
                assert digest not in original and b"rvinterior" not in data.lower(), path
                manifest[path.relative_to(package).as_posix()] = digest
        content = json.dumps(manifest, sort_keys=True, indent=2) + "\n"
        (Path(tmp) / "manifest.json").write_text(content)
        dest = OUTPUT / hashlib.sha256(content.encode()).hexdigest()[:16]
        if not dest.exists():
            Path(tmp).rename(dest)
        assert (dest / "manifest.json").read_text() == content
        actual = {p.relative_to(dest / "NomadWheels").as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in (dest / "NomadWheels").rglob("*") if p.is_file()}
        assert actual == manifest
        print(f"{ids} script IDs, {rooms} rooms, {len(manifest)} verified files")
        return dest

if __name__ == "__main__":
    print(build())
