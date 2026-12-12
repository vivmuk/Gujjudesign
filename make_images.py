#!/usr/bin/env python3
"""Build the responsive image set the atlas serves.

The source art is 1856x2304 PNG (~1.1 MB each). The page only ever shows it at
~420-620 CSS px in the grid, ~900 px in the hero, and ~700 px in the modal, so
shipping the PNG is pure waste. This writes two WebP derivatives per style:

    images/thumb/<slug>.webp   620x770   grid cards and hero tiles
    images/full/<slug>.webp   1400x1738  exhibit modal

Originals stay in images/ as the archival master. Re-run after adding styles:

    python3 make_images.py            # skip files that already exist
    python3 make_images.py --force    # rebuild everything
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "images"
THUMB = SOURCE / "thumb"
FULL = SOURCE / "full"

# Source art is a fixed 4:5 frame, so every derivative keeps that ratio.
THUMB_SIZE = (620, 775)
FULL_SIZE = (1400, 1750)


def build(src: Path, out: Path, size: tuple[int, int], quality: int, force: bool) -> tuple[int, int]:
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists() and not force and out.stat().st_mtime >= src.stat().st_mtime:
        return out.stat().st_size, 0
    with Image.open(src) as im:
        im = im.convert("RGB")
        im.thumbnail(size, Image.LANCZOS)
        im.save(out, "WEBP", quality=quality, method=6)
    return out.stat().st_size, 1


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    sources = sorted(SOURCE.glob("*.png"))
    if not sources:
        raise SystemExit(f"no source PNGs in {SOURCE}")

    manifest, before, after_thumb, after_full = {}, 0, 0, 0
    built = 0
    for src in sources:
        before += src.stat().st_size
        t, n1 = build(src, THUMB / (src.stem + ".webp"), THUMB_SIZE, 72, args.force)
        f, n2 = build(src, FULL / (src.stem + ".webp"), FULL_SIZE, 80, args.force)
        built += n1 + n2
        after_thumb += t
        after_full += f
        manifest[src.stem] = {
            "thumb": f"images/thumb/{src.stem}.webp",
            "full": f"images/full/{src.stem}.webp",
            "w": THUMB_SIZE[0],
            "h": THUMB_SIZE[1],
            "fw": FULL_SIZE[0],
            "fh": FULL_SIZE[1],
        }

    (ROOT / "data" / "images.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")

    mb = 1024 * 1024
    print(f"{len(sources)} styles, {built} files written")
    print(f"originals {before / mb:6.1f} MB")
    print(f"thumbs    {after_thumb / mb:6.1f} MB  ({(after_thumb / len(sources)) / 1024:4.0f} KB each)")
    print(f"full     {after_full / mb:6.1f} MB  ({(after_full / len(sources)) / 1024:4.0f} KB each)")
    print(f"grid page shipping thumbs only: {after_thumb / before * 100:4.1f}% of the PNG weight")


if __name__ == "__main__":
    main()
