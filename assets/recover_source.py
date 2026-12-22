"""Verify and recover exact Clay World source images from GitHub-safe ASCII parts.

Both inputs are preserved source bytes. Only the artist's original drawing
determines character identity; the generated material study is a surface reference.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCES = {
    "drawing": {
        "prefix": "original-six-characters.png.b64.part-",
        "parts": 3,
        "bytes": 839780,
        "dimensions": (2732, 2048),
        "sha256": "a9d15c156fdc474275d99327c68e602018add369e9a6f8b9fe73e0442af3edaa",
    },
    "materials": {
        "prefix": "material-study-original.png.b64.part-",
        "parts": 12,
        "bytes": 3562684,
        "dimensions": (1254, 1254),
        "sha256": "6018967d30a636759503b0b15ac623f4e15ffe51184edd304750c94d762b04c3",
    },
}
PNG = bytes.fromhex("89504e470d0a1a0a")


def recover(source: str) -> bytes:
    spec = SOURCES[source]
    parts = [(HERE / (spec["prefix"] + f"{i:02d}")).read_text(encoding="ascii")
             for i in range(1, spec["parts"] + 1)]
    encoded = "".join(parts)
    if source == "drawing":
        if [len(s) for s in parts] != [400000, 400000, 319708]:
            raise ValueError("Original drawing archive parts have unexpected lengths")
    elif [len(s) for s in parts] != [400000] * 11 + [350248]:
        raise ValueError("Material study archive parts have unexpected lengths")
    raw = base64.b64decode(encoded, validate=True)
    if len(raw) != spec["bytes"] or not raw.startswith(PNG):
        raise ValueError("Source image size or signature mismatch")
    dimensions = struct.unpack(">II", raw[16:24])
    if dimensions != spec["dimensions"]:
        raise ValueError(f"Source dimensions mismatch: {dimensions}")
    digest = hashlib.sha256(raw).hexdigest()
    if digest != spec["sha256"]:
        raise ValueError(f"Source SHA-256 mismatch: {digest}")
    return raw


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=sorted(SOURCES))
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--verify-only", action="store_true")
    action.add_argument("--output", type=Path, help="Write source PNG to a new file; never overwrite")
    args = parser.parse_args()
    raw = recover(args.source)
    if args.output:
        with args.output.open("xb") as target:
            target.write(raw)
    spec = SOURCES[args.source]
    print(f"{args.source}: verified {len(raw)} PNG bytes, "
          f"{spec['dimensions'][0]}x{spec['dimensions'][1]}, SHA-256 {spec['sha256']}")


if __name__ == "__main__":
    main()
