"""Offline sanity check for the source tree and optional v1.0.0 bundles."""
import ast
import csv
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text("utf-8-sig")


def rows(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def check(condition, label):
    if not condition:
        raise ValueError(label)


def main():
    for folder in ("Source", "tools"):
        for path in (ROOT / folder).rglob("*.py"):
            ast.parse(read(path), filename=str(path))
    for folder in ("Source", "Game", "GMod", "Textures"):
        for path in (ROOT / folder).rglob("*.json"):
            json.loads(read(path))
    sites = rows("Game/Metadata/sites.csv")
    cameras = rows("Game/Metadata/cameras.csv")
    places = json.loads(read("Game/Navigation/places.json"))
    check(len(sites) == 147 and sum(r["evidence"] == "P" for r in sites) == 8, "Site inventory")
    check(len({(r["blend"], r["frame"]) for r in cameras}) == len(cameras) == 178, "Cameras")
    check(len({p["id"] for p in places}) == len(places) == 45, "Destinations")
    check(len(list((ROOT / "GMod/nau_pukou/lua").rglob("*.lua"))) == 2, "Lua modules")
    for item in ("Source/SourceEngine/Daylight/gm_nau_pukou.vmf", "Explorer/src/project.godot",
                 "Explorer/src/main.tscn", "LICENSE", "NOTICE.md"):
        check((ROOT / item).is_file(), item)
    manifest = read("SHA256SUMS.txt").splitlines()
    check(len(manifest) == 4 and all(re.fullmatch(r"[0-9a-f]{64}  NAU-\w+\.zip", s)
                                     for s in manifest), "Release manifest")
    levels = json.loads(read("Game/levels.json"))
    check(len(levels) == 14, "Level index")
    if (ROOT / "Game/Campus.glb").exists():
        for info in levels.values():
            path = ROOT / "Game" / info["file"]
            check(path.stat().st_size == info["bytes"], path)
        print("14 GLB files match the index sizes")
    if (ROOT / "NAU_Pukou.blend").exists():
        for name in {r["blend"] for r in cameras}:
            check((ROOT / name).is_file(), name)
        print("All five Blender scenes found")
    if (ROOT / "Explorer/Campus").exists():
        for name in ("ZzBlue.jpg", "ZzRed.jpg"):
            badge = ROOT / "Explorer/Campus" / name
            check(badge.is_file(), name)
            source = ROOT / "Textures/Seals" / name
            if source.exists():
                check(badge.read_bytes() == source.read_bytes(), name)
        print("Runtime badges found")
    print("OK: sources, 147 sites, 178 cameras, 45 destinations, 14 levels")


if __name__ == "__main__":
    main()
