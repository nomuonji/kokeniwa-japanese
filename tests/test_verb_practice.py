"""Regression checks for the public verb chart and contextual exercises."""
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))
from lib import verb_practice


class PracticeParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.quizzes = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "data-quiz" in attrs:
            self.current = {"answer": int(attrs["data-answer"]), "choices": [], "review": False}
            self.quizzes.append(self.current)
        if self.current and tag == "button" and attrs.get("class") == "choice":
            self.current["choices"].append(int(attrs["data-index"]))
        if self.current and tag == "details" and attrs.get("class") == "quiz-review":
            self.current["review"] = True


class VerbPracticeTest(unittest.TestCase):
    def test_exercises_are_answerable_with_explanations(self):
        html = verb_practice.render()
        parser = PracticeParser()
        parser.feed(html)
        self.assertEqual(len(parser.quizzes), len(verb_practice.CASES))
        self.assertGreaterEqual(len(parser.quizzes), 4)
        for quiz, (_, _, choices, answer, reason) in zip(parser.quizzes, verb_practice.CASES):
            self.assertEqual(quiz["choices"], list(range(len(choices))))
            self.assertEqual(quiz["answer"], answer)
            self.assertIn(answer, quiz["choices"])
            self.assertTrue(quiz["review"])
            self.assertTrue(reason)
        self.assertIn("行った", html)
        self.assertIn("来ません", html)

    def test_chart_has_consistent_columns(self):
        header, *rows = verb_practice.CHART
        self.assertTrue(all(len(row) == len(header) for row in rows))
        self.assertEqual(len({row[1] for row in rows}), len(rows))


if __name__ == "__main__":
    unittest.main()
