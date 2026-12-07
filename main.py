#!/usr/bin/env python3
"""Copy the bundled entry.png to the grader output directory.

Standard library only. The finished 1024x1024 front page ships in this
repository next to this script; the program copies it byte for byte to
MAKEFUN_OUTPUT_DIR (or /output) and checks the copy: size at most
1 MiB, PNG signature, IHDR dimensions exactly 1024x1024, and a sha256
identical to the source. A failed check removes the output, prints the
reason to stderr, and exits nonzero. No network, no randomness, no
wall clock, so two runs write the same bytes.
"""
import hashlib
import os
import struct
import sys
from pathlib import Path

MAX_BYTES = 1048576
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
JPEG_MAGIC = b"\xff\xd8\xff"
# JPEG start-of-frame markers carrying dimensions (baseline, extended,
# progressive, lossless and differential variants).
JPEG_SOF_MARKERS = {
    0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
    0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF,
}


def fail(message):
    print(f"entry check failed: {message}", file=sys.stderr)
    return 1


def png_dimensions(data):
    if len(data) < 24:
        raise ValueError("file too short for a PNG header")
    ihdr_len = struct.unpack(">I", data[8:12])[0]
    if ihdr_len != 13:
        raise ValueError(f"IHDR chunk length {ihdr_len} is not 13")
    if data[12:16] != b"IHDR":
        raise ValueError("first PNG chunk is not IHDR")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def jpeg_dimensions(data):
    # Walk JPEG segments to a start-of-frame segment; its payload is
    # precision (1 byte), height (2 bytes), width (2 bytes).
    pos = 2  # skip the SOI marker (FF D8)
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"JPEG segment at offset {pos} does not start with 0xFF")
        marker = data[pos + 1]
        if marker in JPEG_SOF_MARKERS:
            if pos + 9 > len(data):
                raise ValueError("JPEG start-of-frame segment is truncated")
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        if marker in (0xD9, 0xDA):
            break  # end of image or start of scan before any frame
        seg_len = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        if seg_len < 2:
            raise ValueError(f"JPEG segment at offset {pos} has invalid length {seg_len}")
        pos += 2 + seg_len
    raise ValueError("no JPEG start-of-frame segment found")


def check_dimensions(kind, width, height):
    if width == 0 or height == 0:
        return fail(f"{kind} dimensions {width}x{height} are invalid (zero side)")
    if width != 1024 or height != 1024:
        return fail(f"{kind} dimensions {width}x{height} are not 1024x1024")
    return 0


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target = out_dir / "entry.png"

    if not source.is_file():
        return fail(f"source image missing: {source}")
    data = source.read_bytes()
    if len(data) == 0:
        return fail("source image is empty")
    if len(data) > MAX_BYTES:
        return fail(f"source image is {len(data)} bytes, over the {MAX_BYTES} limit")
    if data.startswith(PNG_MAGIC):
        try:
            width, height = png_dimensions(data)
        except ValueError as exc:
            return fail(str(exc))
        bad = check_dimensions("PNG", width, height)
        if bad:
            return bad
    elif data.startswith(JPEG_MAGIC):
        try:
            width, height = jpeg_dimensions(data)
        except ValueError as exc:
            return fail(str(exc))
        bad = check_dimensions("JPEG", width, height)
        if bad:
            return bad
    else:
        return fail("source image is neither PNG nor JPEG (bad magic bytes)")

    out_dir.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)

    written = target.read_bytes()
    if len(written) != len(data):
        target.unlink(missing_ok=True)
        return fail(f"output size {len(written)} differs from source size {len(data)}")
    if hashlib.sha256(written).digest() != hashlib.sha256(data).digest():
        target.unlink(missing_ok=True)
        return fail("output sha256 differs from source sha256")

    digest = hashlib.sha256(written).hexdigest()
    print(f"wrote {target} ({len(written)} bytes, sha256 {digest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
