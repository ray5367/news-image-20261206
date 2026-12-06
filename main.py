#!/usr/bin/env python3
"""Entry for make.fun news-image-20261206.

Writes the front-page image for Sunday 6 December 2026 to the
output directory. The image itself (entry.png) is drawn at build
time by gen_image.py and committed in this repository; this program
only copies those exact bytes, so the two grading runs produce
identical output.

Standard library only. No network access, no clock reads, no
randomness: the same input bytes always give the same output bytes.
"""
import hashlib
import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMAGE = HERE / "entry.png"


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    if not IMAGE.is_file():
        raise SystemExit("entry.png is missing from the repository")
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"
    # A verbatim copy keeps the committed bytes intact: no re-encode,
    # no metadata changes, so repeated runs stay byte-identical.
    shutil.copyfile(IMAGE, out_path)
    # Fail loudly on a partial or corrupted copy instead of handing
    # the grader a file that is not the committed image.
    if _sha256(out_path) != _sha256(IMAGE):
        raise SystemExit("entry.png copy does not match the committed image")


if __name__ == "__main__":
    main()
