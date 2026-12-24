"""North-first tile plans. Directions point from the fixture into clear floor."""
from collections import deque

# Each variant is a stock Build 42 sprite. A facing is chosen only if reachable.
def faces(sheet, east, west, south, north):
    return {d: sheet + "_" + str(index)
            for d, index in zip("EWSN", (east, west, south, north))}


COUNTER = faces("fixtures_counters_01", 35, 39, 37, 33)
TABLE = "furniture_tables_high_01_16"
LAMP = "lighting_indoor_01_10"
CRATE = "carpentry_01_16"
STACKS = {
    "L": (CRATE, LAMP), "l": (TABLE, LAMP), "C": (CRATE,), "T": (TABLE,),
    "A": (COUNTER, "location_community_medical_01_88"),  # North wall first aid
    "S": (COUNTER, faces("fixtures_sinks_01", 8, 10, 9, 11)),
    "I": (faces("fixtures_sinks_01", 32, 34, 33, 35),),
    "U": (COUNTER, faces("appliances_cooking_01", 29, 30, 28, 31)),
    "O": (faces("appliances_cooking_01", 12, 14, 13, 15),),
    "Z": (faces("fixtures_bathroom_02", 5, 14, 4, 15),),
    "F": (faces("appliances_refrigeration_01", 13, 15, 12, 14),),
    "f": (faces("appliances_refrigeration_01", 24, 26, 25, 27),),
    "Y": (faces("appliances_refrigeration_01", 49, 51, 48, 50),),
    "V": (faces("location_business_office_generic_01", 48, 56, 49, 57),),
    "z": (faces("appliances_laundry_01", 5, 7, 4, 6),),
    "t": (COUNTER,),
    "D": (faces("location_business_office_generic_01", 17, 25, 16, 24),),
    "Q": (faces("furniture_shelving_01", 41, 42, 40, 43),),
    "X": (faces("location_business_machinery_01", 33, 35, 32, 34),),
    "K": (faces("location_military_generic_01", 23, 31, 22, 30),),
    "J": (faces("constructedobjects_01", 47, 45, 46, 44),),
    "N": ("location_military_generic_01_0",),
    "R": (TABLE, faces("appliances_com_01", 9, 11, 8, 10)),
    "E": (TABLE, faces("appliances_com_01", 73, 75, 72, 74)),
    "a": (faces("recreational_01", 17, 18, 16, 19),),
    "P": (TABLE, "vegetation_indoor_01_2"),
    "p": (TABLE, "vegetation_indoor_01_6"),
}
# SpriteGridPos order is significant. Row/column pairs are single objects.
PAIRS = {
    "B": ("furniture_bedding_01", (77, 76), (10, 11)),
    "G": ("furniture_bedding_01", (57, 56), (58, 59)),
    "H": ("furniture_bedding_01", (65, 64), (66, 67)),
    "M": ("carpentry_02", (79, 78), (76, 77)),
    "W": ("location_business_machinery_01", (19, 18), (16, 17)),
}
DIRECTIONS = {"E": (1, 0), "W": (-1, 0), "S": (0, 1), "N": (0, -1)}


def neighbors(point):
    x, y = point
    return {face: (x+dx, y+dy) for face, (dx, dy) in DIRECTIONS.items()}


def fixtures(group):
    rows = group["plan"]
    grid = {(x, y): code for y, row in enumerate(rows) for x, code in enumerate(row)}
    label = group["key"]
    assert all(len(row) == len(rows[0]) for row in rows), label
    symbols = "".join(rows)
    assert symbols.count("@") == 1 and "@" in rows[0], label
    assert symbols.count("~") == 1 and symbols.count("L")+symbols.count("l") == 1, label
    assert "L" in symbols or "C" in symbols, label
    assert any(code in symbols for code in "BMGH"), label
    if "rearRow" in group:
        assert 1 < group["rearRow"] <= len(rows), label
    walk = {p for p, code in grid.items() if code in ".@~"}
    entry = (rows[0].index("@"), 0)
    todo, seen = deque([entry]), {entry}
    while todo:
        for tile in neighbors(todo.popleft()).values():
            if tile in walk and tile not in seen:
                todo.append(tile)
                seen.add(tile)
    assert seen == walk, (label, "unreachable floor", walk - seen)
    pieces = {entry: ["lighting_indoor_01_0"]}
    for point, code in grid.items():
        if code == "~":
            pieces[point] = ["floors_rugs_02_" + str(group["rug"])]
        if point in walk or point in pieces:
            continue
        x, y = point
        sides = neighbors(point)
        if code in PAIRS:
            matches = [p for p in sides.values() if grid.get(p) == code]
            assert len(matches) == 1, (label, point, "invalid footprint")
            other = matches[0]
            assert other not in pieces and sum(grid.get(p) == code for p in neighbors(other).values()) == 1
            sheet, vertical, horizontal = PAIRS[code]
            upright = x == other[0]
            order = vertical if upright else horizontal
            if code == "W":
                assert upright and any(all(neighbors(p)[d] in walk for p in (point, other))
                                       for d in "EW"), (label, "bench face")
                if sides["E"] not in walk:
                    order = (23, 22)
            else:
                assert any(p in walk for part in (point, other)
                           for p in neighbors(part).values()), (label, "bed access")
            for pos, index in zip((point, other), order):
                pieces[pos] = [f"{sheet}_{index}"]
        else:
            assert code in STACKS, (label, point, code)
            assert code != "A" or (y == 0 and sides["S"] in walk), (label, "first aid reach")
            # Prefer the room interior on the long sides, then the end faces.
            order = "SEWN" if code == "A" else ("WESN" if x else "EWSN")
            direction = next((d for d in order if sides[d] in walk), None)
            assert direction, (label, "no access", point)
            pieces[point] = [s[direction] if isinstance(s, dict) else s for s in STACKS[code]]
    return pieces


def material(group, row):
    return group["rearFloor"] if row+1 >= group.get("rearRow", 100) else group["floor"]
