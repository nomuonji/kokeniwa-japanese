import random
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit, urlunsplit
import format_referral as referral


class ReferralAttributionTests(unittest.TestCase):
    def cases(self):
        common = {"slug": "n3", "first_id": 7, "total": 100, "words": ["a", "b"]}
        return [
            ("jp_vocab", dict(common, format_variant="quiz",
                 quiz_answer={"jp": "語", "romaji": "go", "en": "word"}), "jp_vocab_n3", "quiz-w7", "w7"),
            ("jp_vocab", dict(common, format_variant="hook"), "jp_vocab_n3", "hook-w7", "w7"),
            ("jp_vocab", dict(common, format_variant="control"), "jp_vocab_n3", "control-w7", "w7"),
            ("jp_vocab", common, "jp_vocab_n3", "legacy-w7", "w7"),
        ]

    def test_cohorts_and_original_text(self):
        for kind, meta, campaign, content, fragment in self.cases():
            with self.subTest(kind=kind, content=content):
                random.seed(47)
                original = referral._build_referral(kind, meta)
                random.seed(47)
                result = referral.build_referral(kind, meta)
                url = next(line for line in result.splitlines() if line.startswith(referral.PAGES_BASE))
                parts = urlsplit(url)
                self.assertEqual(parts.fragment, fragment)
                self.assertEqual(parse_qs(parts.query), {
                    "utm_source": ["threads"], "utm_medium": ["social"],
                    "utm_campaign": ["kokeniwa_ja_" + campaign],
                    "utm_content": [content],
                })
                self.assertEqual(result.replace(url, urlunsplit(
                    (parts.scheme, parts.netloc, parts.path, "", parts.fragment)), 1), original)
                self.assertLessEqual(len(result), 500)

    def test_length_fallback_preserves_answer_and_destination(self):
        kind, meta, *_ = self.cases()[0]
        short = referral._build_referral(kind, meta)
        original = short + "x" * (500 - len(short))
        with patch.object(referral, "_build_referral", return_value=original):
            self.assertEqual(referral.build_referral(kind, meta), original)


if __name__ == "__main__":
    unittest.main()
