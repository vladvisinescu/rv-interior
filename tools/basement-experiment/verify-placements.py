#!/usr/bin/env python3
"""Check the native Build 42.21 map_basements.bin from the disposable probe."""

import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import struct

from build import CELL, HEIGHT, ROOM_NAME, SLOTS, TEMPLATE, WIDTH, WORKSHOP_LAYOUT, WORKSHOP_ROOM, WORKSHOP_TEMPLATE


def verify(path, workshop=False):
    width, height = WIDTH, HEIGHT
    template, room_name = TEMPLATE, ROOM_NAME
    if workshop:
        width, height = json.loads(WORKSHOP_LAYOUT.read_text())["size"]
        template, room_name = WORKSHOP_TEMPLATE, WORKSHOP_ROOM
    data = path.read_bytes()
    source = BytesIO(data)

    def read(fmt):
        fmt = struct.Struct(">" + fmt)
        return fmt.unpack(source.read(fmt.size))

    def name():
        (length,) = read("H")
        # Game strings use Java modified UTF-8. Probe names are ASCII.
        return source.read(length)

    magic, world_version, save_version, count = read("4siii")
    assert (magic, world_version, save_version) == (b"BSMT", 249, 1)
    placements = []
    for _ in range(count):
        placement = read("iiihh")
        if name() == template.encode("ascii"):
            placements.append(placement)

    buildings = []
    (count,) = read("i")
    for building in range(count):
        (rooms,) = read("h")
        for _ in range(rooms):
            room = name()
            level, rect_count = read("bh")
            rectangles = [read("hhhh") for _ in range(rect_count)]
            if room == room_name.encode("ascii"):
                buildings.append((building, level, rectangles))

    destinations = [(CELL[0] * 256 + x, CELL[1] * 256 + y, -1, width, height) for x, y in SLOTS]
    assert sorted(placements) == sorted(destinations), placements
    assert len({index for index, _, _ in buildings}) == len(destinations), buildings
    assert sorted((z, rects) for _, z, rects in buildings) == sorted(
        (z, [(x, y, w, h)]) for x, y, z, w, h in destinations
    ), buildings
    assert not source.read(1), "Unparsed data"
    print(f"PASS {len(placements)} basement placements in independent native buildings")
    for x, y, z, w, h in placements:
        print(f"  {x}, {y}, {z}: {w} x {h}")
    print("SHA-256:", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("save_file", type=Path)
    parser.add_argument("--workshop", action="store_true", help="Check the 3x13 workshop placements")
    args = parser.parse_args()
    verify(args.save_file, workshop=args.workshop)
