"""The Cat Clearly Did Not Knock Over That Mug — entry program.

The picture itself ships in this repository as entry.png: one square
1024x1024 PNG, under 1 MiB. This program does no drawing and no network
access. It checks that the bundled image is a whole, well-formed PNG of
the size the gate allows, then copies its bytes verbatim to the output
location the grader reads.

Output location: $MAKEFUN_OUTPUT_DIR/entry.png when that variable is set,
otherwise /output/entry.png.
"""

import os
import struct
import sys

SOURCE_NAME = "entry.png"
DEST_NAME = "entry.png"
MAX_BYTES = 1_048_576
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def fail(message):
    print("error: " + message, file=sys.stderr)
    return 1


def read_png_header(path):
    """Return (width, height) from the IHDR chunk of a PNG file."""
    with open(path, "rb") as handle:
        head = handle.read(33)
    if len(head) < 33 or head[:8] != PNG_SIGNATURE:
        return None
    if head[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def main():
    os.umask(0o022)
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)

    if not os.path.isfile(source):
        return fail("bundled image %s is missing" % SOURCE_NAME)

    size = os.path.getsize(source)
    if size > MAX_BYTES:
        return fail(
            "bundled image is %d bytes, over the %d byte limit"
            % (size, MAX_BYTES)
        )

    dimensions = read_png_header(source)
    if dimensions is None:
        return fail("bundled image is not a valid PNG file")
    width, height = dimensions
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        return fail(
            "bundled image is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    destination = os.path.join(out_dir, DEST_NAME)

    with open(source, "rb") as src, open(destination, "wb") as dst:
        while True:
            chunk = src.read(65536)
            if not chunk:
                break
            dst.write(chunk)

    written = os.path.getsize(destination)
    print(
        "wrote %s (%dx%d PNG, %d bytes)"
        % (destination, width, height, written)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
