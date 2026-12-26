#!/usr/bin/env python3
"""make.fun bounty entry: validate and copy entry.png to the output directory."""

import hashlib
import os
import struct
import sys


def find_source():
    """Return the path to entry.png beside this script or in the CWD."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    for candidate in (
        os.path.join(script_dir, "entry.png"),
        os.path.join(os.getcwd(), "entry.png"),
    ):
        if os.path.isfile(candidate):
            return candidate
    print("ERROR: entry.png not found", file=sys.stderr)
    sys.exit(1)


def validate_png(data):
    """Validate PNG bytes. Exit 1 on any failure; return (size, width, height)."""
    size = len(data)
    if size > 1048576:
        print(f"ERROR: file too large ({size} > 1048576 bytes)", file=sys.stderr)
        sys.exit(1)

    if data[:8] != b"\x89PNG\r\n\x1a\n":
        print("ERROR: invalid PNG signature", file=sys.stderr)
        sys.exit(1)

    width, height = struct.unpack(">II", data[16:24])
    if width != 1024 or height != 1024:
        print(f"ERROR: expected 1024x1024, got {width}x{height}", file=sys.stderr)
        sys.exit(1)

    if hashlib.sha256(data).hexdigest() != (
        "7f63cebcf00a1aa6027065d3cf7dae2799f32f9aa8a7f0f54a893c6b94ce2340"
    ):
        print("ERROR: sha256 mismatch", file=sys.stderr)
        sys.exit(1)

    return size, width, height


def choose_output_dir():
    """Prefer $MAKEFUN_OUTPUT_DIR, then /output, then ./output."""
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir and os.path.isdir(env_dir):
        return env_dir
    if os.path.isdir("/output"):
        return "/output"
    default = "./output"
    try:
        os.makedirs(default, exist_ok=True)
        return default
    except OSError:
        pass
    return "/output"


def main():
    source_path = find_source()
    with open(source_path, "rb") as fh:
        data = fh.read()

    size, width, height = validate_png(data)

    output_dir = choose_output_dir()
    output_path = os.path.join(output_dir, "entry.png")

    with open(output_path, "wb") as out:
        out.write(data)

    print(f"Validated: {size} bytes, {width}x{height}")
    print(f"Output:    {output_path}")


if __name__ == "__main__":
    main()
