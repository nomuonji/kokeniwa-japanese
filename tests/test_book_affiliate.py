"""Check actual workbook links and disclosures without altering external listings."""
import sys
from pathlib import Path
from html.parser import HTMLParser
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))
from templates import pages, reading
from lib.reading_workbook import READING_BOOK


class Links(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.links = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.links.append(dict(attrs))


class AffiliateTests(unittest.TestCase):
    def test_only_untagged_japanese_amazon_urls_change(self):
        url = "https://www.amazon.co.jp/dp/B0HHG4MQ8X?ref=abc#section"
        tagged = pages.with_tag(url)
        self.assertEqual(tagged, "https://www.amazon.co.jp/dp/B0HHG4MQ8X?ref=abc&tag=kokeniwa-22#section")
        self.assertEqual(pages.with_tag(tagged), tagged)
        for value in ("https://www.amazon.com/dp/B0HHG4MQ8X", "https://example.org/?x=1",
                      "https://www.amazon.co.jp.evil.test/dp/B0HHG4MQ8X",
                      "https://www.amazon.co.jp/dp/B0HHG4MQ8X?tag=other-22"):
            self.assertEqual(pages.with_tag(value), value)

    def test_reading_workbook_links_use_the_existing_us_listing(self):
        problem = {"id": 1, "category": "particles", "format": "translation",
                   "point": "Example", "sentence_ja": "例です。", "translation_en": "It is an example."}
        with patch.object(reading.layout, "page", side_effect=lambda cfg, **kwargs: kwargs["content"]):
            index = reading.render_index({}, [problem])
        answer = reading._answer_panel_body(problem)
        for html in (index, answer):
            links = [a for a in Links(html).links if urlsplit(a.get("href", "")).hostname == "www.amazon.com"]
            self.assertEqual(len(links), 1)
            self.assertEqual(urlsplit(links[0]["href"]).path, "/dp/" + READING_BOOK["asin"])
            self.assertFalse(urlsplit(links[0]["href"]).query)
            self.assertIn("noopener", links[0].get("rel", "").split())
            self.assertIn("/books/#book-reading", [a.get("href") for a in Links(html).links])

    def test_hub_and_each_workbook_disclose_and_tag_existing_links(self):
        books = (pages.ANIME_BOOK, pages.COLLOCATIONS_BOOK, pages.ONOMATOPOEIA_BOOK)
        renderers = (pages.render_anime_book, pages.render_collocations_book, pages.render_onomatopoeia_book)
        with patch.object(pages.layout, "page", side_effect=lambda cfg, **kwargs: kwargs["content"]):
            hub = pages.render_books({})
            for book, render in zip(books, renderers):
                for html in (hub, render({})):
                    with self.subTest(book=book["title"]):
                        asin = urlsplit(book["amazon_url"]).path.rsplit("/", 1)[-1]
                        links = [a for a in Links(html).links if urlsplit(a.get("href", "")).path == "/dp/" + asin]
                        self.assertTrue(links)
                        for link in links:
                            self.assertEqual(parse_qs(urlsplit(link["href"]).query).get("tag"), [pages.ASSOCIATE_TAG])
                            self.assertIn("sponsored", link.get("rel", "").split())
                        self.assertIn("As an Amazon Associate", html)


if __name__ == "__main__":
    unittest.main()
