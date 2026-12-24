"""Validate the exact staged tree. Optionally exercise installed consumer sources."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from build import HERE, build

def check(mods=None):
    stage = build()
    root = stage / "NomadWheels"
    # Check the offline evidence snapshot independently of installed Workshop packs.
    sources = json.loads((HERE/"workshop/vehicle-sources.json").read_text())
    registered = {name for row in json.loads((HERE/"vehicles.json").read_text()) for name in row["scripts"]}
    assert registered == set(sources) and all(sources.values()), "Missing or stale vehicle declarations"
    # The two established homes must keep their exact furniture stacks.
    for key, sha in {
        "repair": "11fba7421b5167a14ed0a24bbf5f8ba2986246a6ae842c632922b96c4c6899d3",
        "workshop": "220ac7b3f21762cf8bfcb452b06a40fa6c0795e12a690da191ffb1a61757031a",
    }.items():
        template = root/"common/media/binmap"/f"nomad_{key}.pzby"
        assert hashlib.sha256(template.read_bytes()).hexdigest() == sha, key
    subprocess.run(["python3", "-B", "-m", "unittest", "discover", "-s", "tests",
                    "-p", "*_spec.py"], cwd=HERE, check=True)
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
