"""Published cloze and translation exercises link only after review."""
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))
from lib import config, data_loader, practice_links
from templates import quiz, reading


class CrosslinkParser(HTMLParser):
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
            "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__()
        self.stack = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and any("practice-crosslink" in classes for _, classes in self.stack):
            self.links.append((attrs.get("href"), [classes for _, classes in self.stack]))
        if tag not in self.VOID:
            self.stack.append((tag, set(attrs.get("class", "").split())))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break


def q(id_, sentence, **fields):
    return dict(id=id_, sentence_ja=sentence, choices=["で", "に"], answer_index=0,
                status="published", **fields)


def r(id_, sentence, **fields):
    return dict(id=id_, sentence_ja=sentence, format="translation", status="published", **fields)


class PracticeLinksTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.quizzes = data_loader.load_quiz_problems()
        cls.readings = data_loader.load_reading_problems()
        cls.q_to_r, cls.r_to_q = practice_links.match_practices(cls.quizzes, cls.readings)
        cls.quiz_by_id = {p["id"]: p for p in cls.quizzes}
        cls.reading_by_id = {p["id"]: p for p in cls.readings}
        cls.cfg = dict(config.load_config(), build_version="test")

    def test_public_pairs_are_exact_reciprocal_cloze_to_translation(self):
        self.assertEqual(self.q_to_r.get(2), 2)
        self.assertEqual(self.q_to_r.get(47), 47)
        self.assertEqual(len(self.q_to_r), len(self.r_to_q))
        for quiz_id, reading_id in self.q_to_r.items():
            with self.subTest(quiz=quiz_id, reading=reading_id):
                q_, r_ = self.quiz_by_id[quiz_id], self.reading_by_id[reading_id]
                self.assertEqual(q_["status"], "published")
                self.assertEqual(r_["status"], "published")
                self.assertEqual(r_["format"], "translation")
                self.assertIn("___", q_["sentence_ja"])
                self.assertEqual(practice_links.completed_quiz_sentence(q_), r_["sentence_ja"])
                self.assertEqual(self.r_to_q[reading_id], quiz_id)

    def test_full_sentence_and_mismatched_exercises_do_not_link(self):
        for id_ in (19, 37, 53, 71, 89, 125, 143, 144, 28, 121, 128, 130):
            with self.subTest(id=id_):
                self.assertNotIn(id_, self.q_to_r)
                self.assertNotIn(id_, self.r_to_q)

    def test_matching_uses_sentence_not_id_and_rejects_ambiguous_or_unpublished_rows(self):
        quizzes = [q(1, "学校___行きます。"), q(2, "家___帰ります。"),
                   q(3, "家___帰ります。"), q(4, "駅___行きます。"),
                   q(5, "今日は晴れです。"), q(6, "店___行きます。")]
        quizzes[3]["status"] = "draft"
        readings = [r(21, "学校で行きます。"), r(22, "家で帰ります。"),
                    r(23, "駅で行きます。"), r(24, "今日は晴れです。"),
                    r(25, "店で行きます。")]
        readings[4]["status"] = "draft"
        self.assertEqual(practice_links.match_practices(quizzes, readings), ({1: 21}, {21: 1}))
        readings.append(r(26, "学校で行きます。"))
        self.assertEqual(practice_links.match_practices(quizzes, readings), ({}, {}))

    def test_invalid_blanks_indices_formats_and_near_matches_are_skipped(self):
        for template, index in (("学校___へ___。", 0), ("学校__へ。", 0),
                                ("学校___へ。", -1), ("学校___へ。", True),
                                ("学校___へ。", 2)):
            problem = q(1, template)
            problem["answer_index"] = index
            self.assertIsNone(practice_links.completed_quiz_sentence(problem))
        quiz_ = q(1, "学校___行きます。")
        readings = [r(2, "学校で行きます"), r(3, "学校で 行きます。"), r(4, "学校で行きます。")]
        readings[2]["format"] = "quiz"
        self.assertEqual(practice_links.match_practices([quiz_], readings), ({}, {}))

    def test_rendered_links_are_inside_answer_panels(self):
        for quiz_id, reading_id in self.q_to_r.items():
            with self.subTest(quiz=quiz_id):
                qi = next(i for i, p in enumerate(self.quizzes) if p["id"] == quiz_id)
                ri = next(i for i, p in enumerate(self.readings) if p["id"] == reading_id)
                quiz_doc = CrosslinkParser()
                quiz_doc.feed(quiz.render_problem(self.cfg, self.quizzes, qi, related_reading_id=reading_id))
                self.assertEqual(len(quiz_doc.links), 1)
                href, ancestors = quiz_doc.links[0]
                self.assertEqual(href, f"/reading/{reading_id}/")
                self.assertTrue(any("quiz-review" in c for c in ancestors))
                self.assertTrue(any("answer-panel" in c for c in ancestors))
                reading_doc = CrosslinkParser()
                reading_doc.feed(reading.render_problem(self.cfg, self.readings, ri, related_quiz_id=quiz_id))
                self.assertEqual(len(reading_doc.links), 1)
                href, ancestors = reading_doc.links[0]
                self.assertEqual(href, f"/quiz/{quiz_id}/")
                self.assertTrue(any("answer-panel" in c for c in ancestors))

    def test_unmatched_rendering_has_no_crosslink(self):
        for template, rows in ((quiz, self.quizzes), (reading, self.readings)):
            doc = CrosslinkParser()
            doc.feed(template.render_problem(self.cfg, rows, 0))
            self.assertEqual(doc.links, [])


if __name__ == "__main__":
    unittest.main()
