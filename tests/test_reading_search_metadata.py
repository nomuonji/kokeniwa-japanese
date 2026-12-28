import json
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))
from templates import reading


class SearchPage(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.titles, self.descriptions, self.headings = [], [], []
        self.current = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ("title", "h1"):
            self.current = tag
            (self.titles if tag == "title" else self.headings).append("")
        if tag == "meta" and attrs.get("name") == "description":
            self.descriptions.append(attrs.get("content", ""))

    def handle_endtag(self, tag):
        if tag == self.current:
            self.current = None

    def handle_data(self, data):
        if self.current in ("title", "h1"):
            (self.titles if self.current == "title" else self.headings)[-1] += data


class ReadingSearchMetadataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads((ROOT / "site_config.json").read_text())
        cls.config["build_version"] = "test"
        cls.problems = [json.loads(line) for line in
                        (ROOT / "data/reading_problems.jsonl").read_text().splitlines() if line.strip()]

    def test_public_exercises_have_distinct_descriptive_metadata(self):
        titles, descriptions = set(), set()
        for index, problem in enumerate(self.problems):
            page = SearchPage(reading.render_problem(self.config, self.problems, index))
            with self.subTest(id=problem["id"]):
                self.assertEqual(len(page.titles), 1)
                self.assertEqual(len(page.descriptions), 1)
                self.assertEqual(len(page.headings), 1)
                self.assertIn(problem["point"], page.titles[0])
                self.assertIn(problem["point"], page.headings[0])
                self.assertIn(problem["point"], page.descriptions[0])
                self.assertNotIn(page.titles[0], titles)
                self.assertNotIn(page.descriptions[0], descriptions)
            titles.add(page.titles[0])
            descriptions.add(page.descriptions[0])

    def test_metadata_uses_the_visible_japanese_sentence_and_category(self):
        problem = self.problems[0]
        html = reading.render_problem(self.config, self.problems, 0)
        page = SearchPage(html)
        self.assertIn(problem["sentence_ja"][:45], page.descriptions[0])
        self.assertIn(f'href="{reading.category_url(problem["category"])}"', html)
        self.assertNotIn(problem["translation_en"], page.descriptions[0])


class ReadingCategoryPracticeTest(unittest.TestCase):
    def test_examples_are_original_and_links_are_valid(self):
        from lib import reading_category_practice as practice
        from lib.reading_topics import TOPICS
        bank = (ROOT / "data/reading_problems.jsonl").read_text()
        problems = [json.loads(line) for line in bank.splitlines() if line.strip()]
        cfg = json.loads((ROOT / "site_config.json").read_text())
        cfg["build_version"] = "test"
        for category, case in practice.CASES.items():
            with self.subTest(category=category):
                self.assertIn(category, TOPICS)
                self.assertEqual(len(case["examples"]), 2)
                html = reading.render_category(cfg, problems, category)
                for sentence, prompt, answer in case["examples"]:
                    self.assertNotIn(sentence, bank)
                    self.assertTrue(prompt and answer)
                    self.assertIn(sentence, html)
                for related in case["related"]:
                    self.assertIn(related, TOPICS)
                    self.assertIn(reading.category_url(related), html)


if __name__ == "__main__":
    unittest.main()
