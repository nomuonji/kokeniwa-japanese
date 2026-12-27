"""Resize workbook covers for web display. Requires Pillow with WebP support.

Run from the repository root and commit the generated WebP files.
The original JPEGs remain unchanged and are used as browser fallbacks.
"""
from pathlib import Path
import sys

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))
from lib.book_covers import COVER_STEMS, THUMB_WIDTHS  # noqa: E402

for stem in COVER_STEMS:
    original = ROOT / "site" / "static" / "covers" / f"{stem}.jpg"
    with Image.open(original) as image:
        image = ImageOps.exif_transpose(image).convert("RGB")
        for width in THUMB_WIDTHS:
            height = round(image.height * width / image.width)
            thumbnail = image.resize((width, height), Image.Resampling.LANCZOS)
            thumbnail.save(original.with_name(f"{stem}-{width}.webp"),
                           format="WEBP", quality=85, method=6)
