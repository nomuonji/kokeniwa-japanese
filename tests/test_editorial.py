import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "site"))
from templates.editorial import article_navigation

class EditorialTest(unittest.TestCase):
    def test_stable_unique_and_preserved(self):
        html = '<h2 id="existing">Original</h2><h2>A &amp; B</h2><h3>A &amp; B</h3><p>body</p>'
        result, toc = article_navigation(html, False)
        self.assertIn('href="#existing"', toc)
        self.assertIn("A &amp; B", toc)
        self.assertIn('<p>body</p>', result)
        import re
        ids = re.findall(r'id="([^"]+)"', result)
        self.assertEqual(len(ids), len(set(ids)))
        for id_ in ids:
            self.assertIn('href="#' + id_ + '"', toc)
        self.assertEqual((result, toc), article_navigation(html, False))
    def test_short_article_no_toc(self):
        self.assertEqual(article_navigation("<h2>One</h2>", True)[1], "")
    def test_existing_unrelated_anchor_collision(self):
        first, _ = article_navigation("<h2>One</h2>", True)
        import re
        id_ = re.search(r'id="([^"]+)"', first).group(1)
        second, _ = article_navigation(f'<div id="{id_}"></div><h2>One</h2>', True)
        self.assertIn(f'id="{id_}-2"', second)

class BlogPracticeTest(unittest.TestCase):
    def test_practice_sections_render_with_answers_and_valid_navigation(self):
        from lib import md
        from html.parser import HTMLParser

        class Headings(HTMLParser):
            def __init__(self):
                super().__init__()
                self.items = []
                self.current = None

            def handle_starttag(self, tag, attrs):
                if tag in ("h2", "h3"):
                    self.current = []

            def handle_data(self, data):
                if self.current is not None:
                    self.current.append(data)

            def handle_endtag(self, tag):
                if tag in ("h2", "h3") and self.current is not None:
                    self.items.append("".join(self.current))
                    self.current = None

        root = Path(__file__).resolve().parents[1]
        targets = {
            "honne-tatemae": ("Practice the next line", "Check your reasoning", "大丈夫です"),
            "japanese-onomatopoeia": ("Practice choosing from context", "Check your answers", "ドキドキ"),
            "japanese-slang-for-learners": ("Practice interpreting a reaction", "Check your answers", "すごい"),
        }
        for slug, (practice, answers, japanese) in targets.items():
            with self.subTest(slug=slug):
                source = (root / "content" / "blog" / (slug + ".md")).read_text(encoding="utf-8")
                meta, html = md.render_article(source)
                headings = Headings()
                headings.feed(html)
                self.assertLess(headings.items.index(practice), headings.items.index(answers))
                self.assertIn(japanese, html)
                self.assertNotIn("{{", html)
                self.assertNotIn("](", html)
                self.assertGreaterEqual(meta["updated"], meta["date"])
                rendered, toc = article_navigation(html, False)
                self.assertIn(practice, rendered)
                self.assertIn(answers, rendered)
                self.assertIn("#", toc)

    def test_slang_links_to_existing_honne_article(self):
        from lib import md
        root = Path(__file__).resolve().parents[1]
        source = (root / "content/blog/japanese-slang-for-learners.md").read_text(encoding="utf-8")
        _, html = md.render_article(source)
        self.assertIn('href="/blog/honne-tatemae/"', html)
        self.assertTrue((root / "content/blog/honne-tatemae.md").is_file())


if __name__ == "__main__":
    unittest.main()
