#!/usr/bin/env python3
"""make.fun entry: news-image-20261206, "The World in One Page".

The program's only job is to place the front-page image this
repository holds (entry.png, drawn at build time by gen_image.py)
at /output/entry.png. It copies bytes verbatim and then checks the
copy against the original with SHA-256, so a truncated or damaged
copy fails loudly instead of reaching the judge. Two runs of it
always produce the same bytes: no network, no clock, no random
numbers, standard library only.
"""
import hashlib
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "entry.png"
CHUNK = 1 << 16


def digest(path):
    """SHA-256 of a file, streamed so big files stay cheap."""
    hasher = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(CHUNK)
            if not block:
                break
            hasher.update(block)
    return hasher.hexdigest()


def place_image():
    """Copy entry.png to the output directory and verify the copy."""
    if not SOURCE.is_file():
        raise SystemExit("entry.png is missing from the repository")
    destination_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    destination_dir.mkdir(parents=True, exist_ok=True)
    destination = destination_dir / "entry.png"
    shutil.copyfile(SOURCE, destination)
    if digest(destination) != digest(SOURCE):
        raise SystemExit("entry.png copy does not match the committed image")


if __name__ == "__main__":
    place_image()
