"""Restore selected v1.0.0 resources into this checkout. Python 3.10+."""
import argparse
import hashlib
from pathlib import Path, PurePosixPath
import shutil
import stat
import tempfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
URL = "https://github.com/Yowane-Hakudesu/NAU-Pukou/releases/download/v1.0.0/"
GROUPS = {"windows": ["Windows"], "blender": ["Scenes", "Textures"], "gltf": ["glTF"]}


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(2**20), b""):
            h.update(block)
    return h.hexdigest()


def destination(info, group):
    name = PurePosixPath(info.filename)
    if (name.is_absolute() or ".." in name.parts or "\\" in info.filename
            or ":" in info.filename or stat.S_ISLNK(info.external_attr >> 16)):
        raise ValueError(info.filename)
    if info.is_dir() or name.parts[0] == "Licenses":
        return None  # Already tracked at repository root
    if group == "Windows":
        if str(name) == "Explorer/开始漫游.txt" or name.parts[:2] == ("Explorer", "notices"):
            return None
        allowed = name.parts[:2] == ("Explorer", "Campus") or str(name) == "Explorer/NAU_Explorer.exe"
    elif group == "Scenes":
        allowed = (len(name.parts) == 1 and name.suffix == ".blend") or (
            name.parts[0] == "Source" and name.suffix in {".blend", ".nau", ".npz"})
    else:
        allowed = name.parts[0] == {"Textures": "Textures", "glTF": "Game"}[group]
    target = ROOT / name
    if not allowed or target.resolve() != target or not target.is_relative_to(ROOT):
        raise ValueError(info.filename)
    return target


def restore(archive, group, expected):
    print("Checking", archive.name, flush=True)
    if sha256(archive) != expected:
        raise ValueError(f"SHA-256 mismatch: {archive}")
    with zipfile.ZipFile(archive) as z:
        files = [(item, destination(item, group)) for item in z.infolist()]
        for item, target in files:
            if target is None:
                continue
            target.parent.mkdir(exist_ok=True, parents=True)
            with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
                partial = Path(tmp) / "asset"
                with z.open(item) as src, partial.open("wb") as dst:
                    shutil.copyfileobj(src, dst, 2**20)
                if target.exists():
                    if sha256(target) != sha256(partial):
                        raise FileExistsError(f"Local file differs, move it first: {target}")
                else:
                    partial.rename(target)
    print("Ready", archive.name, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("groups", nargs="+", choices=list(GROUPS))
    parser.add_argument("--from-dir", type=Path, help="Use already downloaded ZIP files")
    args = parser.parse_args()
    manifest = (ROOT / "SHA256SUMS.txt").read_text("ascii").splitlines()
    hashes = {name: digest for digest, name in (line.split() for line in manifest)}
    for key in dict.fromkeys(args.groups):
        for group in GROUPS[key]:
            name = f"NAU-{group}.zip"
            if args.from_dir:
                restore(args.from_dir / name, group, hashes[name])
                continue
            with tempfile.TemporaryDirectory() as tmp:
                print("Downloading", name, flush=True)
                path = Path(tmp) / name
                with urllib.request.urlopen(URL + name, timeout=120) as src, path.open("wb") as dst:
                    shutil.copyfileobj(src, dst, 2**20)
                restore(path, group, hashes[name])


if __name__ == "__main__":
    main()
