"""Responsive artwork for the large Japanese workbook cover files."""
from lib.render import esc

COVER_STEMS = (
    "japanese-reading",
    "anime-japanese-context",
    "onomatopoeia-in-context",
    "collocations-in-context",
)
COVER_SOURCES = {f"/static/covers/{stem}.jpg" for stem in COVER_STEMS}
THUMB_WIDTHS = (320, 640)


def cover_image(source, alt, *, sizes="180px", lazy=False):
    """Use resized WebP artwork when supported, retaining the original JPEG fallback."""
    if source not in COVER_SOURCES:
        raise ValueError(f"Unknown workbook cover: {source}")
    stem = source.removesuffix(".jpg")
    srcset = ", ".join(f"{stem}-{width}.webp {width}w" for width in THUMB_WIDTHS)
    loading = ' loading="lazy"' if lazy else ""
    return (f'<picture class="book-art"><source type="image/webp" '
            f'srcset="{esc(srcset)}" sizes="{esc(sizes)}">'
            f'<img src="{esc(source)}" alt="{esc(alt)}" width="500" height="800"{loading}>'
            '</picture>')
