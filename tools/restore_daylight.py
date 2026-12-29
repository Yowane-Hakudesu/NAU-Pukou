"""Fetch and verify the Daylight assets in a fresh checkout (Python 3.10+)."""
import argparse
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from fetch_assets import ROOT, sha256

BASE = "https://github.com/Yowane-Hakudesu/NAU-Pukou/releases/download/v2.1.0/"
DAY = ROOT / "Source/SourceEngine/Daylight"
FILES = {"game": ["GMod"], "hammer": ["GMod", "Hammer"],
         "inputs": ["Inputs"], "foundation": ["Foundation"], "gallery": ["Gallery"]}


def restore(path, expected):
    if sha256(path) != expected:
        raise ValueError(f"Checksum mismatch: {path}")
    with zipfile.ZipFile(path) as z:
        for info in z.infolist():
            name = PurePosixPath(info.filename)
            if not name.parts or info.is_dir() or name.parts[0] == "Licenses":
                continue
            if str(name) == "资料与精度.md":
                name = PurePosixPath("docs/gallery-notes.md")
            dest = ROOT / name
            if (name.is_absolute() or ".." in name.parts or ":" in info.filename
                    or "\\" in info.filename or stat.S_ISLNK(info.external_attr >> 16)
                    or not dest.resolve().is_relative_to(ROOT)):
                raise ValueError(info.filename)
            dest.parent.mkdir(parents=True, exist_ok=True)
            part = dest.with_name(dest.name + ".nau-part")
            with z.open(info) as src, part.open("xb") as out:
                shutil.copyfileobj(src, out, 2**20)
            if dest.exists():
                if sha256(part) != sha256(dest) and not (str(name) == "GMod/integrity.json" and json.loads(part.read_text()) == json.loads(dest.read_text())):
                    raise FileExistsError(dest)
                part.unlink()
            else:
                part.rename(dest)
    print("Restored", path.name, flush=True)


def engine():
    gmod = Path(os.getenv("GMOD", r"C:\Program Files (x86)\Steam\steamapps\common\GarrysMod"))
    gma = ROOT / "GMod/gm_nau_pukou.gma"
    out = DAY / "engine"
    sys.path.insert(0, str(DAY.parent))
    import verify_gma
    expected = json.loads((ROOT / "GMod/integrity.json").read_text())
    if sha256(gma) != expected["sha256"]:
        raise ValueError("GMA hash mismatch")
    if out.exists():
        raise FileExistsError("Use a clean checkout for Hammer restoration")
    subprocess.run([gmod / "bin/win64/gmad.exe", "extract", "-file", gma, "-out", out], check=True)
    verify_gma.source = out
    if verify_gma.verify(gma) != expected:
        raise ValueError("GMA file mismatch")
    print("Verified engine files", out)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("targets", nargs="+", choices=FILES)
    p.add_argument("--from-dir", type=Path)
    args = p.parse_args()
    sums = (ROOT / "GMod/SHA256SUMS.txt").read_text("ascii").splitlines()
    hashes = {name: checksum for checksum, name in (row.split() for row in sums)}
    for group in dict.fromkeys(g for t in args.targets for g in FILES[t]):
        name = f"NAU-{group}.zip"
        if args.from_dir:
            restore(args.from_dir / name, hashes[name])
        else:
            with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
                path = Path(tmp) / name
                print("Downloading", name, flush=True)
                with urllib.request.urlopen(BASE + name, timeout=180) as src, path.open("wb") as dst:
                    shutil.copyfileobj(src, dst, 2**20)
                restore(path, hashes[name])
    if "hammer" in args.targets:
        engine()


if __name__ == "__main__":
    main()
