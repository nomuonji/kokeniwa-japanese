"""Check editorial reading hubs against the published question bank."""
import json
import sys
import unittest
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))
from lib.reading_topics import TOPICS
from templates import reading


class ReadingTopicsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = json.loads((ROOT / "site_config.json").read_text(encoding="utf-8"))
        cls.cfg["build_version"] = "test"
        cls.problems = [
            json.loads(line) for line in
            (ROOT / "data/reading_problems.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        cls.problems = [p for p in cls.problems if p["status"] == "published"]
        for p in cls.problems:
            p["id"] = int(p["id"])

    def test_every_published_category_has_distinct_editorial_metadata(self):
        self.assertEqual(set(TOPICS), {p["category"] for p in self.problems})
        self.assertEqual(len(TOPICS), len({t["title"] for t in TOPICS.values()}))
        self.assertEqual(len(TOPICS), len({t["description"] for t in TOPICS.values()}))
        for category, topic in TOPICS.items():
            with self.subTest(category=category):
                self.assertTrue(topic["intro"])
                self.assertTrue(topic["description"])
                self.assertEqual(len(topic["examples"]), len({i for i, _ in topic["examples"]}))

    def test_featured_questions_belong_to_category_and_are_linked_once(self):
        by_id = {p["id"]: p for p in self.problems}
        for category, topic in TOPICS.items():
            with self.subTest(category=category):
                html = reading.render_category(self.cfg, self.problems, category)
                for problem_id, prompt in topic["examples"]:
                    problem = by_id[problem_id]
                    self.assertEqual(problem["category"], category)
                    self.assertIn(escape(prompt), html)
                    self.assertEqual(html.count(f'href="/reading/{problem_id}/"'), 1)
                    self.assertIn(escape(problem["sentence_ja"]), html)

    def test_missing_featured_question_is_not_silently_published(self):
        category = "particles"
        problems = [p for p in self.problems if p["id"] != 1]
        with self.assertRaisesRegex(ValueError, "no published question 1"):
            reading.render_category(self.cfg, problems, category)


if __name__ == "__main__":
    unittest.main()
