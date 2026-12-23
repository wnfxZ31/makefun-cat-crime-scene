#!/usr/bin/env python3
"""Hand over the wordless cat crime-scene illustration, gates checked.

Revision pass: the picture carries no lettering at all; the checks here
only guard format, dimensions and size, never add a caption.

A tuxedo cat sits chin-high beside an overturned terracotta pot,
soil fanned across the sill, roots exposed, one soil paw print in
front of spotless white paws. No caption anywhere: the picture is
the whole joke. This script validates the shipped entry.png (PNG
signature, square 1024x1024 canvas, below 1 MiB) and copies it to
/output/entry.png, or to MAKEFUN_OUTPUT_DIR when that is set.
"""

import hashlib
import os
import sys
from pathlib import Path

HEADLINE = "THE PLANT FELL. THE CAT DID NOT."
NOTE = "Wordless: no caption, no lettering, no speech bubble."
MAGIC = bytes((137, 80, 78, 71, 13, 10, 26, 10))
LIMIT = 1 << 20
SIDE = 1024
ART = Path(__file__).resolve().parent / "entry.png"


class BadPicture(Exception):
    pass


def validate(path):
    blob = path.read_bytes()
    if not blob.startswith(MAGIC):
        raise BadPicture("missing PNG magic bytes")
    if len(blob) >= LIMIT:
        raise BadPicture(f"{len(blob)} bytes breaks the 1 MiB ceiling")
    w = int.from_bytes(blob[16:20], "big")
    h = int.from_bytes(blob[20:24], "big")
    if w != SIDE or h != SIDE:
        raise BadPicture(f"expected 1024x1024, found {w}x{h}")
    return blob


def main():
    try:
        blob = validate(ART)
    except (OSError, BadPicture) as problem:
        print(f"entry.png not deliverable: {problem}", file=sys.stderr)
        return 1
    folder = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    folder.mkdir(parents=True, exist_ok=True)
    dest = folder / "entry.png"
    if dest.resolve() != ART.resolve():
        dest.write_bytes(blob)
    assert dest.read_bytes() == blob, "copied picture differs from source"
    print(HEADLINE)
    print(NOTE)
    print(f"1024x1024 PNG, {len(blob)} bytes")
    print(f"sha256 {hashlib.sha256(blob).hexdigest()}")
    print(f"copied to {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
