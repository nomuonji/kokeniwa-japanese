"""Offline regression checks for JLPT post-format experiments."""
import copy
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import auto_post as ap
import format_jp_vocab_post as fjp
from format_referral import build_referral


class JpVocabGrowthTest(unittest.TestCase):
    def test_every_cursor_and_format(self):
        for level in fjp.LEVELS:
            words = fjp.load_words(level)
            variants_seen = set()
            for cursor in range(len(words)):
                rows = fjp.pick_chunk(words, cursor)
                old = "\n".join(
                    [f"【JLPT {level.upper()} Vocabulary No.{rows[0]['id']}-{rows[-1]['id']}】", ""]
                    + [f"・{r['jp']} ({r['romaji']}) = {r['en']}" for r in rows]
                    + ["", "#JLPT"])
                self.assertEqual(fjp.build_post(level, rows), old)
                for variant in fjp.VARIANTS:
                    text = fjp.build_post(level, rows, variant)
                    self.assertLessEqual(len(text), 500, (level, cursor, variant))
                    self.assertTrue(text.endswith("#JLPT"))
                    for row in rows:
                        self.assertIn(f"{row['jp']} ({row['romaji']})", text)
                    if text != old:
                        variants_seen.add(variant)
                        if variant == "quiz":
                            self.assertIn("Answer in the next review reply.", text)
                            self.assertIn(f"What does {rows[0]['jp']} ({rows[0]['romaji']}) mean?", text)
                            # If an identical row occurs later, only its own list entry is allowed.
                            line = f"・{rows[0]['jp']} ({rows[0]['romaji']}) = {rows[0]['en']}"
                            self.assertEqual(text.splitlines().count(line), sum(
                                f"・{r['jp']} ({r['romaji']}) = {r['en']}" == line for r in rows[1:]))
            self.assertEqual(variants_seen, {"hook", "quiz"})

    def test_per_level_counter_and_rotation(self):
        acc = {"content": "jp_vocab", "rotation": ["n3", "n2", "n1"],
               "rot_index": 1, "cursors": {"n2": 899}}
        for variant in fjp.VARIANTS:
            for level in ["n2", "n1", "n3"]:
                cur = ap.jp_vocab_pick(acc)
                self.assertEqual(cur["level"], level)
                self.assertEqual(cur["meta"]["format_variant"], variant)
                self.assertEqual(len(cur["card_rows"]), 6)
                self.assertEqual(cur["ig_text"], fjp.build_post(level, cur["rows"]))
                self.assertEqual(acc["rotation"], ["n3", "n2", "n1"])
                reply = build_referral("jp_vocab", cur["meta"])
                self.assertIn(f"/vocab/{level}/#w{cur['rows'][0]['id']}", reply)
                self.assertNotIn("/kindle/", reply)
                self.assertLessEqual(len(reply), 500)
                if variant == "quiz":
                    self.assertIn(cur["rows"][0]["en"], reply)
                    self.assertEqual(set(cur["meta"]["quiz_answer"]), {"jp", "romaji", "en"})
        self.assertEqual(acc["cursors"]["n2"], 17)
        self.assertEqual(acc["vocab_format_counts"], {"n2": 3, "n1": 3, "n3": 3})

    def test_legacy_referral_and_custom_rotation(self):
        reply = build_referral("jp_vocab", {"slug": "n3", "first_id": 1,
                                           "words": ["以外 (igai)"], "total": 803})
        self.assertIn("/vocab/n3/#w1", reply)
        acc = {"content": "jp_vocab", "rotation": ["n5", "n4", "n5"], "rot_index": 1}
        self.assertEqual(ap.jp_vocab_pick(acc)["level"], "n4")
        self.assertEqual(acc["rotation"], ["n5", "n4", "n5"])

    def test_failure_and_dry_run_preserve_state(self):
        acc = {"content": "jp_vocab", "user_id": "test", "token": "dummy",
               "rotation": ["n3", "n2", "n1"], "rot_index": 0, "cursors": {"n3": 0},
               "vocab_format_counts": {"n3": 2}}
        before = copy.deepcopy(acc)
        with patch.object(ap, "DRY_RUN", True), patch.object(ap.tc, "post_thread") as post:
            ap.post_account("jp", acc)
            post.assert_not_called()
        self.assertEqual(acc, before)
        with patch.object(ap, "DRY_RUN", False), patch.object(ap.tc, "post_thread", side_effect=RuntimeError("offline failure")):
            with self.assertRaises(RuntimeError):
                ap.post_account("jp", acc)
        self.assertEqual(acc, before)
        with patch.object(ap, "DRY_RUN", False), patch.object(ap.tc, "post_thread", return_value=["test-id"]):
            ap.post_account("jp", acc)
        self.assertEqual(acc["cursors"]["n3"], 6)
        self.assertEqual(acc["rot_index"], 1)
        self.assertEqual(acc["vocab_format_counts"]["n3"], 3)
        self.assertEqual(acc["last_post"]["meta"]["format_variant"], "quiz")
        self.assertEqual(acc["last_post"]["root_id"], "test-id")


if __name__ == "__main__":
    unittest.main()
