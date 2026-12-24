"""Validate the exact staged tree. Optionally exercise installed consumer sources."""
import argparse
import json
from pathlib import Path
import subprocess
from build import HERE, build

def check(mods=None):
    stage = build()
    root = stage / "NomadWheels"
    for file in sorted(root.rglob("*.lua")):
        subprocess.run(["/opt/homebrew/bin/luac", "-p", file], check=True)
    for file in root.rglob("*.json"):
        assert isinstance(json.loads(file.read_text()),dict)
    for test in sorted((HERE/"tests").glob("*_spec.lua")):
        cmd = ["/opt/homebrew/bin/lua", "-e", "unpack=unpack or table.unpack", test]
        if mods and test.name=="travel_spec.lua":
            cmd.append(mods)
        subprocess.run(cmd, check=True, cwd=root)
    return stage

if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mods", type=Path)
    print(check(parser.parse_args().mods))
