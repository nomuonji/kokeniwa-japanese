"""Check the two search-facing quiz descriptions and the contextual guide."""
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))
from lib import config, data_loader
from templates import quiz


class QuizPage(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.title = ""
        self.heading = ""
        self.description = ""
        self.canonical = ""
        self.guide_in_review = False
        self.in_review = False
        self.current = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ("title", "h1"):
            self.current = tag
        if tag == "meta" and attrs.get("name") == "description":
            self.description = attrs.get("content", "")
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonical = attrs.get("href", "")
        if tag == "details" and "quiz-review" in attrs.get("class", "").split():
            self.in_review = True
        if tag == "a" and attrs.get("href") == "/blog/japanese-business-manners/":
            self.guide_in_review = self.in_review

    def handle_endtag(self, tag):
        if tag == self.current:
            self.current = None
        if tag == "details":
            self.in_review = False

    def handle_data(self, data):
        if self.current == "title":
            self.title += data
        elif self.current == "h1":
            self.heading += data


class QuizSearchMetadataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.problems = data_loader.load_quiz_problems()
        cls.cfg = dict(config.load_config(), build_version="test")
        cls.index = {p["id"]: i for i, p in enumerate(cls.problems)}

    def page(self, id_):
        return QuizPage(quiz.render_problem(self.cfg, self.problems, self.index[id_]))

    def test_target_pages_describe_their_specific_learning_intent(self):
        for id_, phrases, answer in (
            (38, ("連絡", "Business Japanese"), "ご連絡"),
            (41, ("Potential Form", "ようになる"), "話せる"),
        ):
            with self.subTest(id=id_):
                page = self.page(id_)
                for phrase in phrases:
                    self.assertIn(phrase, page.title)
                    self.assertIn(phrase, page.heading)
                self.assertNotIn("___", page.description)
                self.assertNotIn(answer, page.title + page.heading + page.description)
                self.assertTrue(page.canonical.endswith(f"/quiz/{id_}/"))
        self.assertIn("連絡", self.page(38).description)
        self.assertIn("ようになる", self.page(41).description)

    def test_business_guide_is_available_after_review_only(self):
        self.assertTrue((ROOT / "content/blog/japanese-business-manners.md").is_file())
        self.assertTrue(self.page(38).guide_in_review)
        self.assertFalse(self.page(41).guide_in_review)
        self.assertFalse(self.page(39).guide_in_review)


if __name__ == "__main__":
    unittest.main()
