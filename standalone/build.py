"""Build the standalone SP candidate from an explicit set of source files."""
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUTPUT = ROOT / ".local" / "nomad"
MAP = "vehicle_interior_basements"  # Map identifier used by Doe Valley Departure.
# Only use our native file writers. Never import an old map, template or tile pack.
cell_bytes = runpy.run_path(str(ROOT / "scripts/build-ford-interior.py"))["encode_cell"]
template_bytes = runpy.run_path(str(ROOT / "tools/basement-experiment/build.py"))["encode_template"]
SPECIAL = {"repair": "stepvan-interior", "workshop": "ford-interior"}
FURNITURE = {
    ".": [], "L": ["carpentry_01_16", "lighting_indoor_01_10"],
    "C": ["carpentry_01_16"], "A": ["location_military_generic_01_23"],
    "F": ["appliances_refrigeration_01_13"], "T": ["furniture_tables_high_01_16"],
    "S": ["fixtures_counters_01_35", "fixtures_sinks_01_8"],
    "W": ["fixtures_counters_01_35"],
    "B": ["furniture_bedding_01_77"], "b": ["furniture_bedding_01_76"],
}

def interior(group):
    h = group["length"]
    bank = group.get("banks")
    door = 2 if group["key"] == "workshop" else 1
    tiles = {}
    for y in range(h):
        for x in range(3):
            stack = ["floors_interior_tilesandwood_01_42"]
            if x == 0 or y == 0:
                wall = 2 if not x and not y else (0 if not x else 1)
                stack.append("walls_interior_house_01_" + str(wall))
            if (x, y) == (door, 0):
                stack.append("lighting_indoor_01_0")
            if bank and x == 1 and y == h - 2:
                stack.append("floors_rugs_02_6")
            tiles[x, y] = stack
        tiles[3, y] = ["walls_interior_house_01_0"]
    for x in range(4):
        tiles[x, h] = ["walls_interior_house_01_" + ("3" if x == 3 else "1")]
    if bank:
        assert len(bank)==2 and bank[0].startswith("L") and "".join(bank).count("L")==1
        assert bank[1].endswith(("Bb", "MM"))
        for x, row in zip((0, 2), bank):
            assert len(row) == h and "M" not in row.replace("MM", "")
            for y, code in enumerate(row):
                if code == "M":
                    tiles[x, y].append("carpentry_02_79" if y == 0 or row[y-1] != "M" else "carpentry_02_78")
                else:
                    tiles[x, y].extend(FURNITURE[code])
    else:
        layout = json.loads((ROOT / "tools" / SPECIAL[group["key"]] / "layout.json").read_text())
        assert layout["size"] == [3,h] and layout["entry"][:2] == [door,0]
        assert layout["cell"] == group["cell"] and layout["origin"] == [4,1]
        aisle = {(run["x"], run["y"] + step) for run in layout["clear_floor_runs"]
                 for step in range(run["length"])}
        assert (door, 0) in aisle
        for item in layout["furniture"]:
            assert (item["x"], item["y"]) not in aisle
            tiles[item["x"], item["y"]].append(item["sprite"])
    return tiles

def generate(media):
    directory = media / "maps" / MAP
    directory.mkdir(parents=True)
    (media / "binmap").mkdir()
    (directory / "map.info").write_text("title=Nomad Wheels Interiors\nlots=Muldraugh, KY\nfixed2x=true\n")
    (directory / "objects.lua").write_text("objects = {}\n")
    groups = json.loads((HERE / "vehicles.json").read_text())
    ids, cells, designs = set(), set(), set()
    definitions, locations, index = [], [], ["return {"]
    for g in groups:
        key, h = g["key"], g["length"]
        cx, cy = g["cell"]
        assert (cx,cy) not in cells and g["id"] in g["scripts"]
        cells.add((cx,cy))
        room = "nomad_" + key
        tiles = interior(g)
        signature = tuple(sorted((pos, tuple(stack)) for pos, stack in tiles.items()))
        assert signature not in designs
        designs.add(signature)
        data = template_bytes(tiles, 3, h, room)
        (media / "binmap" / (room + ".pzby")).write_bytes(data)
        definitions.append(f'    {room} = {{width=4,height={h+1},stairx=0,stairy=0,stairDir="N"}},')
        roofs = {}
        for n in range(25):
            ox, oy = 4 + 60*(n%5), 1 + 60*(n//5)
            locations.append(f'    {{x={cx*256+ox},y={cy*256+oy},stairDir="N",choices={{"{room}"}}}},')
            for x in range(ox,ox+3):
                for y in range(oy,oy+h):
                    roofs[x,y,0] = ["floors_exterior_street_01_14"]
        for filename, content in cell_bytes((cx,cy), roofs, [], room).items():
            (directory / filename).write_bytes(content)
        for script in g["scripts"]:
            assert script not in ids
            ids.add(script)
        aliases = ",".join(json.dumps(s) for s in g["scripts"])
        index.append(f'    {{name="{g["id"]}",room="{room}",cx={cx},cy={cy},height={h},door={2 if key == "workshop" else 1},scripts={{{aliases}}}}},')
    assert len(cells) == 37 and len(ids) == 178 and len(locations) == 925
    (media / "lua/shared/Nomad/Registry.lua").write_text("\n".join(index + ["}", ""]))
    (directory / "basements.lua").write_text("\n".join([
        "local api = Basements.getAPIv1()", f'api:addBasementDefinitions("{MAP}", {{',
        *definitions, "})", f'api:addSpawnLocations("{MAP}", {{', *locations, "})", ""]))
    return len(ids), len(locations)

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
