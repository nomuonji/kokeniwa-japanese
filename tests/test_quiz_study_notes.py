"""Check the public quiz review content and the corrected question contracts."""
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))
from lib import config, data_loader
from templates.quiz import render_problem


class ReviewParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_review = False
        self.review_text = []
        self.summary = False

    def handle_starttag(self, tag, attrs):
        if tag == "details" and "quiz-review" in dict(attrs).get("class", "").split():
            self.in_review = True
        if self.in_review and tag == "summary":
            self.summary = True

    def handle_endtag(self, tag):
        if tag == "details":
            self.in_review = False

    def handle_data(self, text):
        if self.in_review:
            self.review_text.append(text)


class QuizStudyNotesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.problems = data_loader.load_quiz_problems()
        cls.by_id = {p["id"]: p for p in cls.problems}

    def test_review_fields_are_complete_and_examples_distinct(self):
        seen = set()
        for p in self.problems:
            fields = [p.get(k, "") for k in ("review_en", "example_ja", "example_en")]
            if not any(fields):
                continue
            with self.subTest(id=p["id"]):
                self.assertTrue(all(v.strip() for v in fields))
                self.assertNotEqual(p["sentence_ja"], p["example_ja"])
                self.assertNotIn(p["example_ja"], seen)
                seen.add(p["example_ja"])
        self.assertTrue(seen)

    def test_corrected_cloze_and_recipient(self):
        p = self.by_id[47]
        self.assertEqual(p["sentence_ja"].replace("___", p["choices"][p["answer_index"]]), "安ければ、買います。")
        p = self.by_id[121]
        self.assertEqual(p["sentence_ja"].replace("___", p["choices"][p["answer_index"]]), "私は妹に本を貸してあげました。")
        self.assertIn("without using", self.by_id[74]["question_en"])
        self.assertNotIn("___", self.by_id[98]["sentence_ja"])

    def test_register_and_intention_questions_are_unambiguous(self):
        warning = self.by_id[77]
        self.assertIn("softer", warning["question_en"])
        self.assertEqual(warning["choices"][warning["answer_index"]], "行かないで")
        visit = self.by_id[137]
        self.assertEqual(visit["choices"][visit["answer_index"]], "伺っ")
        self.assertNotIn("参っ", visit["choices"])
        deliberate = self.by_id[150]
        self.assertEqual(deliberate["choices"][deliberate["answer_index"]], "わざと")
        self.assertNotIn("わざわざ", deliberate["choices"])

    def test_reading_homework_uses_possessive(self):
        reading = {p["id"]: p for p in data_loader.load_reading_problems()}
        self.assertEqual(reading[121]["sentence_ja"], "私は妹の宿題を手伝ってあげました。")
        self.assertIn("妹の宿題", reading[121]["explanation_en"])

    def test_review_is_available_in_rendered_html(self):
        cfg = dict(config.load_config(), build_version="test")
        for id_ in (2, 47, 98, 121, 144):
            with self.subTest(id=id_):
                p = self.by_id[id_]
                doc = ReviewParser()
                doc.feed(render_problem(cfg, self.problems, self.problems.index(p)))
                self.assertTrue(doc.summary)
                text = "".join(doc.review_text)
                for value in (p["choices"][p["answer_index"]], p["review_en"], p["example_ja"], p["example_en"]):
                    self.assertIn(value, text)

    def test_ordinary_question_still_has_a_review(self):
        p = self.by_id[1]
        doc = ReviewParser()
        doc.feed(render_problem(dict(config.load_config(), build_version="test"), self.problems, self.problems.index(p)))
        self.assertIn(p["explanation_en"], "".join(doc.review_text))


if __name__ == "__main__":
    unittest.main()
