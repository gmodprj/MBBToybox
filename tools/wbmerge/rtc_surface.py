"""Apply or reverse the locally verified F10 surface overlay on Complete B4.

Close Warband first. Supply a separate, verified B4 module backup. No files
outside the eight manifest entries are installed. No game data is distributed.
"""
import argparse
import csv
import hashlib
import os
from pathlib import Path
import tempfile

MANIFEST = "f7ebcf57eabc3976fdc7ec53a6bd596ecabccfb4b053c8da4e48c7bf7212b0cb"
BASE = {
    "mission_templates.txt": "e8a15c9a10f13cce3e4edc2951099a0608f5530ba3f3c9671dfcf256969936ca",
    "module.ini": "7ba5f19f87dbe489dd723cd9757c16e269b9b67e4c1079e307b927f1662aee35",
    "presentations.txt": "96724cb15653e5aa473a7515ac737bc45874ed54d7cd25fd44cc116e79ae9fe7",
    "quick_strings.txt": "9377bfbc88cf9c9d7c8099cabfd691764e61a4d47151c0f0bde71d579c68888b",
    "Data/ground_specs.txt": "438e255bbe412189cbf10a6374175398f1f9e8bcbcd0a41b9874e5304638e329",
    "mb_wse2_3_0.fxo": None,
    "Resource/rtc_snow_probe.brf": None,
    "wse2_shaders.ini": None,
}


def verify(path, digest):
    if path.resolve() != path or path.is_symlink():
        raise ValueError(f"Linked path: {path}")
    if digest is None:
        if path.exists():
            raise FileExistsError(path)
    elif path.stat().st_nlink != 1 or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected file: {path}")


def replace(src, dst, digest):
    stream = tempfile.NamedTemporaryFile(dir=dst.parent, delete=False)
    tmp = Path(stream.name)
    try:
        with stream:
            stream.write(src.read_bytes())
        verify(tmp, digest)
        os.replace(tmp, dst)
    finally:
        tmp.unlink(missing_ok=True)


def run(action, module, package, backup):
    roots = [p.absolute() for p in (module, package, backup)]
    module, package, backup = roots
    for root in roots:
        if not root.is_dir() or root.resolve() != root or sum(
                root == other or root in other.parents for other in roots) != 1:
            raise ValueError(f"Use separate, unlinked directories: {root}")
    manifest = package / "manifest.csv"
    verify(manifest, MANIFEST)
    with manifest.open(encoding="utf-8-sig", newline="") as stream:
        final = {r["file"]: r["hash"] for r in csv.DictReader(stream)}
    if final.keys() != BASE.keys():
        raise ValueError("Unexpected manifest")
    reverse = action == "restore"
    before, after = (final, BASE) if reverse else (BASE, final)
    for name in BASE:
        verify(module / name, before[name])
        verify(backup / name, BASE[name])
        verify(package / name, final[name])
    if action == "check":
        print("B4 verified")
        return

    # Keep removed additions outside the module, even after a partial failure.
    removed = Path(tempfile.mkdtemp(prefix="rtc-removed-", dir=backup.parent))
    changed = []
    try:
        for name in BASE:
            dst = module / name
            verify(dst, before[name])
            if after[name] is None:
                dst.rename(removed / dst.name)
            else:
                replace((backup if reverse else package) / name, dst, after[name])
            changed.append(name)
        for name in BASE:
            verify(module / name, after[name])
    except Exception:
        for name in reversed(changed):
            dst = module / name
            verify(dst, after[name])
            if before[name] is None:
                dst.rename(removed / dst.name)
            else:
                replace((package if reverse else backup) / name, dst, before[name])
        raise
    if reverse:
        print("Removed additions:", removed)
    else:
        removed.rmdir()
    print(action, "verified", len(BASE))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["check", "install", "restore"])
    for key in ("module", "package", "backup"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    run(**vars(args))
