#!/usr/bin/env python3
"""news-image-20261203 entry: "The World in One Picture".

The entry's image is the newspaper front page in entry.png beside this file,
composed to sum up the world news of Thursday 3 December 2026: Germany
summoning Russia's envoy after Kyiv strikes damaged its embassy, the world's
tributes to Warren Buffett, China's anti-satellite test, Kim Jong Un's coming
visit to Beijing, Hakimi's African Player of the Year crown, and November's
record global heat.

This program's whole job is to deliver those bytes, unchanged, to the
grader's output directory as entry.png. It runs offline, reads nothing but
its own repository file, and is deterministic: every run copies the same
bytes. Outside the grader, MAKEFUN_OUTPUT_DIR stands in for /output:

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")

# The picture gate's limits (reference/gate.json in the kit): a whole PNG or
# JPEG of at most 1 MiB and at most 1024 x 1024 pixels. The gate refuses a
# picture past them, never this program; the warnings below name each limit
# entry.png is past, on stderr, so a local run shows it before submitting.
MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def picture_size(path):
    """(width, height) of the PNG or JPEG at path, read from its header
    bytes, or None when the file is neither."""
    with open(path, "rb") as fh:
        head = fh.read(64 * 1024)
    if head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
        return struct.unpack(">II", head[16:24])
    if head[:3] == b"\xff\xd8\xff":
        return jpeg_size(head)
    return None


def jpeg_size(head):
    """Walk a JPEG's segments to its first start-of-frame header and read
    the frame's width and height; None when no frame header is found."""
    at = 2
    while at + 9 <= len(head) and head[at] == 0xFF:
        marker = head[at + 1]
        if marker == 0xFF:
            at += 1
        elif marker == 0x01 or 0xD0 <= marker <= 0xD8:
            at += 2
        elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", head[at + 5 : at + 9])
            return width, height
        elif marker in (0xD9, 0xDA):
            return None
        else:
            at += 2 + struct.unpack(">H", head[at + 2 : at + 4])[0]
    return None


def gate_warnings(path):
    """One line per gate limit the picture at path is past."""
    size = os.path.getsize(path)
    dims = picture_size(path)
    found = []
    if size > MAX_BYTES:
        found.append(f"picture cap: entry.png is {size:,} bytes (max {MAX_BYTES:,})")
    if dims is None:
        found.append("picture: entry.png is neither a PNG nor a JPEG whose size can be read")
    elif dims[0] > MAX_WIDTH or dims[1] > MAX_HEIGHT:
        found.append(
            f"picture cap: entry.png is {dims[0]}x{dims[1]} pixels (max {MAX_WIDTH}x{MAX_HEIGHT})"
        )
    return found


def digest(path):
    """The sha256 of a file's bytes, read in blocks."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(256 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, target)
    if digest(target) != digest(SOURCE):
        print("picture: the copy in the output directory differs from entry.png", file=sys.stderr)
        return 1
    for line in gate_warnings(SOURCE):
        print(line, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
