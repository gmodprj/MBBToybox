"""2026-12-18 승인판 재현 검사. 실사용 파일을 읽거나 쓰지 않는다.

사용: py -I -B -X utf8 tools/wbmerge/order_armor/verify.py build/armor_sets/RELEASE
"""
import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import phoenix_armor as ph

# Digests of the installed files at sign-off, excluding local path and timestamp data.
EXPECTED = {
    "module": (82, "d76c09d12c2f0b71c4ec11fb7117101035018698d0ff89c1758c32014ba57b42"),
    "shared": (20, "578336e0e1067955a76b8e72020d61f914fa8b12fff013bb763e66c8d0f782f1"),
}


def verify(folder):
    for name, (count, expected) in EXPECTED.items():
        actual = ph.inventory(folder / name)
        digest = hashlib.sha256(json.dumps(actual, sort_keys=True).encode()).hexdigest()
        ph.require(len(actual) == count and digest == expected, f"{name} differs from approved files")
        print(name, count, "SHA-256 OK")
    with (folder / "assignment.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    slots = {3: 31, 4: 84, **{i: 84 for i in range(10, 28)}}
    ph.require(Counter(int(r["군단"]) for r in rows) == slots, "Unexpected legion sizes")
    ph.require(len({(r["군단"], r["Pool"]) for r in rows}) == len(rows), "Duplicate troop")
    used = set()
    for row in rows:
        slot = int(row["군단"])
        first = 2837 if slot < 10 else 2837 + 12 * (slot - 9)
        hand, boot = int(row["장갑 번호"]), int(row["신발 번호"])
        ph.require(hand in range(first, first + 12, 2) and boot == hand + 1, "Mismatched pair")
        used.update((hand, boot))
    ph.require(used == set(range(2837, 3065)), "Unused item")
    print(len(rows), "troops,", len(used), "items OK")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    verify(Path(sys.argv[1]))
