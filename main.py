#!/usr/bin/env python3
"""Validator and publisher for the cat-mug entry image.

Checks that ``entry.png`` next to this script is a well-formed 1024x1024
PNG within the size limit, then copies it byte-for-byte into the output
directory so the grader can find it. Pure standard library, no network.
"""

import os
import shutil
import struct
import sys
import zlib

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1_048_576


def fail(message):
    """Report a problem on stderr and stop with a non-zero status."""
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def inspect_png(path):
    """Read the PNG header and return (width, height, total_bytes)."""
    if not os.path.isfile(path):
        fail(f"entry image not found: {path}")

    total = os.path.getsize(path)
    if total > MAX_BYTES:
        fail(f"entry image is {total} bytes, over the {MAX_BYTES} limit")

    with open(path, "rb") as handle:
        head = handle.read(33)

    if len(head) < 33 or head[:8] != PNG_MAGIC:
        fail("entry image does not start with the PNG signature")

    # First chunk must be IHDR: 4-byte length, 4-byte type, 13-byte payload.
    chunk_len = struct.unpack(">I", head[8:12])[0]
    chunk_type = head[12:16]
    if chunk_type != b"IHDR" or chunk_len != 13:
        fail("entry image is missing a valid IHDR chunk")

    width, height = struct.unpack(">II", head[16:24])
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        fail(f"entry image is {width}x{height}, expected "
             f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}")

    # Verify the IHDR CRC: CRC32 over the chunk type plus its payload must
    # match the 4 CRC bytes stored right after the payload.
    stored_crc = struct.unpack(">I", head[29:33])[0]
    actual_crc = zlib.crc32(head[12:29]) & 0xFFFFFFFF
    if actual_crc != stored_crc:
        fail("entry image has a corrupt IHDR chunk (CRC mismatch)")

    return width, height, total


def publish(source, dest_dir):
    """Copy the image verbatim into dest_dir and return the target path."""
    os.makedirs(dest_dir, exist_ok=True)
    target = os.path.join(dest_dir, "entry.png")
    shutil.copyfile(source, target)
    return target


def main():
    os.umask(0o022)

    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")

    width, height, total = inspect_png(source)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    target = publish(source, out_dir)

    print(f"wrote {target} ({width}x{height}, {total} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
