"""Workbook artwork must stay available and fit the responsive image budget."""
from html.parser import HTMLParser
from pathlib import Path
import struct
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))
from lib.book_covers import COVER_SOURCES, cover_image


class Elements(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = {}

    def handle_starttag(self, tag, attrs):
        self.tags.setdefault(tag, []).append(dict(attrs))


class BookCoverTests(unittest.TestCase):
    def test_responsive_covers_and_original_fallbacks(self):
        total_bytes = {320: 0, 640: 0}
        for source in sorted(COVER_SOURCES):
            with self.subTest(source=source):
                self.assertTrue((ROOT / "site" / source.lstrip("/")).is_file())
                doc = Elements()
                doc.feed(cover_image(source, 'A "cover"', sizes="150px", lazy=True))
                self.assertEqual(doc.tags["img"][0]["src"], source)
                self.assertEqual(doc.tags["img"][0]["alt"], 'A "cover"')
                self.assertEqual(doc.tags["img"][0]["loading"], "lazy")
                variant = doc.tags["source"][0]
                self.assertEqual(variant["type"], "image/webp")
                self.assertEqual(variant["sizes"], "150px")
                for item in variant["srcset"].split(", "):
                    url, descriptor = item.split()
                    width = int(descriptor.removesuffix("w"))
                    data = (ROOT / "site" / url.lstrip("/")).read_bytes()
                    # The generated lossy WebP is a VP8 keyframe.
                    self.assertEqual(data[:4], b"RIFF")
                    self.assertEqual(data[8:16], b"WEBPVP8 ")
                    self.assertEqual(data[23:26], b"\x9d\x01\x2a")
                    w, h = struct.unpack_from("<HH", data, 26)
                    self.assertEqual((w & 0x3fff, h & 0x3fff), (width, width * 8 // 5))
                    total_bytes[width] += len(data)
        self.assertLess(total_bytes[320], 140_000)
        self.assertLess(total_bytes[640], 400_000)


if __name__ == "__main__":
    unittest.main()
