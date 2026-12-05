#!/usr/bin/env python3
"""Entry program: write the one-egg breakfast picture to /output/entry.png.

The grader runs this with no network and only the Python standard library,
so the picture itself is committed in the repository (rendered locally by
draw.py with Pillow) and this program just copies it, byte for byte, to
/output/entry.png (or $MAKEFUN_OUTPUT_DIR outside the grader).
"""
import os
import shutil
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def png_size(path):
    """Return (width, height) of a PNG by reading its IHDR chunk."""
    with open(path, "rb") as f:
        header = f.read(33)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG file")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(HERE, "entry.png")
    dst = os.path.join(out_dir, "entry.png")
    # Gate self-check: the sealed scorer refuses anything over 1 MiB or
    # 1024x1024, so fail loudly here instead of shipping an invalid entry.
    size = os.path.getsize(src)
    if size > MAX_BYTES:
        raise ValueError(f"entry.png is {size} bytes, over the 1 MiB cap")
    width, height = png_size(src)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"entry.png is {width}x{height}, over 1024x1024")
    shutil.copyfile(src, dst)
    # The grader collects outputs as another user: leave it world-readable.
    os.chmod(dst, 0o644)
    print("wrote", dst, size, "bytes", f"{width}x{height}")


if __name__ == "__main__":
    sys.exit(main())
