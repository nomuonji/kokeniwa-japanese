import sys
import unittest
from pathlib import Path
from html.parser import HTMLParser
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


class ShrineTranslationTest(unittest.TestCase):
    def test_worked_translation_and_answers_render(self):
        from lib import md
        from html import unescape

        root = Path(__file__).resolve().parents[1]
        source = (root / "content/blog/japanese-shrine-etiquette.md").read_text(encoding="utf-8")
        meta, html = md.render_article(source)
        self.assertIn("omikuji translation", meta["description"].lower())
        self.assertIn("original, fictional practice slip", html)
        self.assertLess(html.index("Omikuji translation practice"), html.index("Check your understanding"))
        self.assertLess(html.index("Check your understanding"), html.index("<h3>Answers</h3>"))
        for japanese, meaning in [
            ("ゆっくり進めばかなう", "Your wish may come true if you proceed slowly"),
            ("便りあり", "News will come"),
            ("近くにあり", "It is nearby"),
            ("忘れ物に注意", "Watch for things you might leave behind"),
        ]:
            with self.subTest(japanese=japanese):
                self.assertIn(japanese, unescape(html))
                self.assertIn(meaning, unescape(html))
        self.assertIn('href="https://www.jinjahoncho.or.jp/omairi/omikuji/"', html)
        self.assertIn('href="https://www.meijijingu.or.jp/sanpai/6.php"', html)
        self.assertNotIn("{{", html)
        self.assertNotIn("](", html)

    def test_travel_and_shrine_guides_link_to_real_targets(self):
        from lib import md

        root = Path(__file__).resolve().parents[1]
        for source, target in [
            ("japanese-shrine-etiquette", "japanese-travel-words"),
            ("japanese-travel-words", "japanese-shrine-etiquette"),
        ]:
            with self.subTest(source=source):
                _, html = md.render_article((root / f"content/blog/{source}.md").read_text(encoding="utf-8"))
                self.assertIn(f'href="/blog/{target}/"', html)
                self.assertTrue((root / f"content/blog/{target}.md").is_file())


class GamanUsageTest(unittest.TestCase):
    def test_examples_render_with_their_translations(self):
        from lib import md
        import re

        root = Path(__file__).resolve().parents[1]
        meta, html = md.render_article((root / "content/blog/gaman.md").read_text(encoding="utf-8"))
        self.assertIn("Gaman", meta["title"])
        items = re.findall(r"<li>(.*?)</li>", html, re.S)
        for japanese, translation in [
            ("バスが来るまで", "let’s put up with it"),
            ("夕飯まではお菓子を我慢する", "hold off on sweets"),
            ("この音はもう我慢できない", "can’t stand this noise"),
            ("笑うのを我慢できなかった", "couldn’t stop myself from laughing"),
            ("試験が終わるまで、ゲームは我慢する", "hold off on gaming"),
        ]:
            with self.subTest(japanese=japanese):
                self.assertTrue(any(japanese in item and translation in item for item in items))
        self.assertNotIn("{{", html)
        self.assertNotIn("](", html)

    def test_context_links_resolve(self):
        from lib import md

        root = Path(__file__).resolve().parents[1]
        _, html = md.render_article((root / "content/blog/gaman.md").read_text(encoding="utf-8"))
        self.assertIn('href="/blog/shoganai/"', html)
        self.assertTrue((root / "content/blog/shoganai.md").is_file())
        self.assertIn('href="https://www.nichiren.or.jp/glossary/id39/"', html)


class GuideLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_guide = False
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "section" and attrs.get("aria-labelledby") == "japanese-words-guide":
            self.in_guide = True
        if self.in_guide and tag == "a":
            self.links.append(attrs.get("href"))

    def handle_endtag(self, tag):
        if tag == "section" and self.in_guide:
            self.in_guide = False


def load_articles():
    from lib import md
    articles = []
    for path in (Path(__file__).resolve().parents[1] / "content" / "blog").glob("*.md"):
        meta, html = md.render_article(path.read_text(encoding="utf-8"))
        if meta.get("draft") != "true":
            articles.append(dict(meta, slug=path.stem, html=html))
    return articles


class JapaneseWordsArchiveTest(unittest.TestCase):
    def test_guide_links_resolve_to_published_articles_in_category(self):
        articles = load_articles()
        words = [a for a in articles if a.get("category") == "Japanese Words"]
        from lib import config
        from templates import blog
        cfg = config.load_config()
        cfg["build_version"] = "test"
        page = blog.render_category(cfg, "Japanese Words", words, articles)
        guide = GuideLinks()
        guide.feed(page)
        self.assertEqual(len(guide.links), len(set(guide.links)))
        self.assertTrue(guide.links)
        targets = {blog.article_url(a) for a in words}
        self.assertTrue(set(guide.links) <= targets)
        for path in ("/blog/shoganai/", "/blog/japanese-family-words/",
                     "/blog/japanese-onomatopoeia/", "/blog/ikigai-venn-diagram/"):
            with self.subTest(path=path):
                self.assertIn(path, guide.links)
        self.assertIn('rel="canonical" href="' + cfg["base_url"]
                      + '/blog/category/japanese-words/"', page)

    def test_other_categories_do_not_show_the_guide(self):
        articles = load_articles()
        culture = [a for a in articles if a.get("category") == "Culture & Communication"]
        from lib import config
        from templates import blog
        cfg = config.load_config()
        cfg["build_version"] = "test"
        page = blog.render_category(cfg, "Culture & Communication", culture, articles)
        self.assertNotIn('aria-labelledby="japanese-words-guide"', page)


if __name__ == "__main__":
    unittest.main()
