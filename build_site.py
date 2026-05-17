#!/usr/bin/env python3
"""Build helper for the Gujjudesign static atlas.

The published site is the hand-designed `index.html`. This helper keeps the
JSON data and batch image-generation config normalized without clobbering the
site design.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "styles.json"
BATCH_PATH = ROOT / "data" / "batch-config.json"
INDEX_PATH = ROOT / "index.html"


def slugify(style_id: int, name: str) -> str:
    # Match the original generator so existing image filenames remain stable,
    # including non-ASCII letters like the é in appliqué.
    slug = "".join(char.lower() if char.isalnum() else "-" for char in name).strip("-")
    slug = re.sub(r"-+", "-", slug)
    return f"{style_id:02d}-{slug}"


def load_styles() -> list[dict]:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Missing source data: {DATA_PATH}")
    styles = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    if not isinstance(styles, list) or not styles:
        raise ValueError("data/styles.json must contain a non-empty list")
    for style in styles:
        for key in ("id", "name", "category", "desc", "prompt"):
            if key not in style:
                raise ValueError(f"Style is missing {key}: {style!r}")
        style["slug"] = slugify(int(style["id"]), str(style["name"]))
        style["image"] = f"images/{style['slug']}.png"
    return styles


def build_batch_config(styles: list[dict]) -> list[dict]:
    return [
        {
            "name": style["slug"],
            "prompt": (
                f"Create a museum-quality visual hero image representing {style['name']} "
                f"from Gujarat, India. {style['desc']} Visual emphasis on authentic "
                "materials, motifs, patterns, color systems, and composition. Make it "
                "richly detailed, beautiful, educational, and unmistakably rooted in "
                "Gujarati craft traditions. Avoid text, watermarks, collage labels, or "
                "modern branding."
            ),
            "resolution": "2K",
            "aspect_ratio": "4:5",
        }
        for style in styles
    ]


def main() -> None:
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "images").mkdir(exist_ok=True)

    styles = load_styles()
    DATA_PATH.write_text(json.dumps(styles, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    BATCH_PATH.write_text(json.dumps(build_batch_config(styles), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if not INDEX_PATH.exists():
        raise FileNotFoundError("index.html is missing; restore the designed static page before publishing")

    print(f"Normalized {len(styles)} styles")
    print(f"Wrote {DATA_PATH.relative_to(ROOT)}")
    print(f"Wrote {BATCH_PATH.relative_to(ROOT)}")
    print("Preserved index.html design")


if __name__ == "__main__":
    main()
