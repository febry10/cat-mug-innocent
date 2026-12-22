#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

Validates entry.png (a 1024x1024 PNG of a calm ginger tabby beside a
tipped-over coffee mug) and copies it byte-for-byte to the output
directory. Pure Python 3.13 standard library, no network access.
"""

import hashlib
import os
import struct
import sys

EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_FILE_SIZE = 1 * 1024 * 1024  # 1 MiB
PNG_SIGNATURE = bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A])
SOURCE_NAME = "entry.png"


def repo_dir() -> str:
    """Directory containing this script, independent of the cwd."""
    return os.path.dirname(os.path.abspath(__file__))


def output_dir() -> str:
    """Output directory from MAKEFUN_OUTPUT_DIR, defaulting to /output."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def read_source(path: str) -> bytes:
    """Read the source PNG, failing with a clear message if missing."""
    try:
        with open(path, "rb") as handle:
            return handle.read()
    except FileNotFoundError:
        sys.exit(f"error: source image not found: {path}")
    except OSError as exc:
        sys.exit(f"error: could not read source image {path}: {exc}")


def validate_png(data: bytes, path: str) -> None:
    """Check the PNG signature, IHDR dimensions and file size."""
    if len(data) < 8 or data[:8] != PNG_SIGNATURE:
        sys.exit(f"error: {path} is not a PNG file "
                 f"(bad signature: {data[:8].hex()})")
    if len(data) < 24:
        sys.exit(f"error: {path} is too short to be a PNG "
                 f"({len(data)} bytes)")
    if data[12:16] != b"IHDR":
        sys.exit(f"error: {path} has no IHDR chunk "
                 f"(found {data[12:16]!r} instead)")
    if not data.endswith(b"IEND\xae\x42\x60\x82"):
        sys.exit(f"error: {path} is truncated "
                 f"(missing IEND trailer)")
    width, height = struct.unpack(">II", data[16:24])
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        sys.exit(f"error: {path} must be {EXPECTED_WIDTH}x"
                 f"{EXPECTED_HEIGHT}, got {width}x{height}")
    if len(data) > MAX_FILE_SIZE:
        sys.exit(f"error: {path} is {len(data)} bytes, "
                 f"over the {MAX_FILE_SIZE} byte limit")


def write_output(data: bytes, path: str) -> None:
    """Write the validated bytes to the output path with mode 0644."""
    os.umask(0o022)
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(data)
    os.chmod(path, 0o644)


def main() -> None:
    source_path = os.path.join(repo_dir(), SOURCE_NAME)
    data = read_source(source_path)
    validate_png(data, source_path)
    digest = hashlib.sha256(data).hexdigest()
    dest_path = os.path.join(output_dir(), SOURCE_NAME)
    write_output(data, dest_path)
    print(f"wrote {dest_path} ({len(data)} bytes, sha256 {digest})")


if __name__ == "__main__":
    main()
