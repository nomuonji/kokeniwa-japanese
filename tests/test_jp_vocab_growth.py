"""Offline regression checks for JLPT post-format experiments."""
import copy
import random
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit, urlunsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import auto_post as ap
import format_jp_vocab_post as fjp
from format_referral import build_referral
import format_referral as referral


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
                parts = urlsplit(next(line for line in reply.splitlines() if line.startswith("http")))
                self.assertEqual(parts.path, f"/vocab/{level}/")
                self.assertEqual(parts.fragment, f"w{cur['rows'][0]['id']}")
                self.assertEqual(parse_qs(parts.query)["utm_content"], [f"{variant}-w{cur['rows'][0]['id']}"])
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
        parts = urlsplit(next(line for line in reply.splitlines() if line.startswith("http")))
        self.assertEqual(parts.path, "/vocab/n3/")
        self.assertEqual(parts.fragment, "w1")
        self.assertEqual(parse_qs(parts.query)["utm_content"], ["legacy-w1"])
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



class ReferralDeliveryReceiptTest(unittest.TestCase):
    def test_receipt_tracks_actual_sent_url_and_survives_next_post(self):
        import auto_post as ap
        from format_referral import build_referral, referral_receipt, append_referral_receipt
        from unittest.mock import patch
        meta = {"slug":"n3","first_id":7,"total":100,"words":["test"],"format_variant":"hook"}
        last = {"kind":"jp_vocab","meta":meta,"root_id":"root","replied":False}
        account = {"last_post":last,"token":"not-in-receipt","user_id":"test"}
        with patch.object(ap, "DRY_RUN", False), patch.object(ap.tc, "post_text", return_value="reply") as post:
            self.assertTrue(ap.do_referral("test", account))
            actual = post.call_args.args[2]
        receipt = account["referral_receipts"][0]
        self.assertEqual(receipt["status"], "published")
        self.assertEqual(receipt["campaign"], "kokeniwa_ja_jp_vocab_n3")
        self.assertEqual(receipt["content"], "hook-w7")
        self.assertEqual(receipt["root_id"], "root")
        self.assertEqual(receipt["reply_id"], "reply")
        self.assertNotIn("not-in-receipt", str(receipt))
        self.assertEqual(receipt, referral_receipt(actual,last,"published",receipt["observed_at"],"reply"))
        account["last_post"] = {"root_id":"next"}
        self.assertEqual(account["referral_receipts"][0],receipt)
        failed = referral_receipt(actual,last,"failed","date")
        self.assertFalse(failed["attributed"])
        self.assertIsNone(failed["campaign"])
        self.assertIsNone(referral_receipt("https://example.com/",last,"published","date","other")["content"])
        for i in range(130):
            append_referral_receipt(account, dict(receipt,root_id=str(i)))
        self.assertEqual(len(account["referral_receipts"]),120)
        append_referral_receipt(account,dict(receipt,root_id="129"))
        self.assertEqual(len(account["referral_receipts"]),120)

    def test_dry_run_does_not_add_receipt(self):
        import auto_post as ap
        from unittest.mock import patch
        account = {"last_post":{"kind":"jp_vocab","meta":{"slug":"n3","first_id":7,"total":100,"words":["test"],"format_variant":"hook"},"root_id":"root","replied":False}}
        with patch.object(ap,"DRY_RUN",True), patch.object(ap.tc,"post_text") as post:
            self.assertFalse(ap.do_referral("test",account))
            post.assert_not_called()
        self.assertNotIn("referral_receipts",account)


class ThreadsGa4ReportTest(unittest.TestCase):
    def test_exact_filters_and_format_aggregation(self):
        import fetch_seo as seo
        from unittest.mock import patch
        prefix = seo.THREADS_CAMPAIGN_PREFIX
        def row(content, count):
            return {"dimensionValues": [{"value": prefix + "category"}, {"value": content}],
                    "metricValues": [{"value": str(count)}]}
        with patch.object(seo, "post", return_value={"rowCount": 3, "rows": [
                row("hook-w7", 3), row("hook-w8", 2), row("legacy-w1", 4)]}) as post:
            result = seo.ga4_threads_report("token", "123", "2026-12-01", "2026-12-20")
        self.assertEqual(result["status"], "observed")
        self.assertEqual(result["start"], "2026-12-12")
        self.assertEqual({r["format"]: r["sessions"] for r in result["by_format"]},
                         {"hook": 5, "legacy": 4})
        payload = post.call_args.args[2]
        self.assertEqual(payload["dateRanges"][0]["startDate"], "2026-12-12")
        self.assertEqual([d["name"] for d in payload["dimensions"]],
                         ["sessionManualCampaignName", "sessionManualAdContent"])
        filters = {x["filter"]["fieldName"]: x["filter"]["stringFilter"]
                   for x in payload["dimensionFilter"]["andGroup"]["expressions"]}
        self.assertEqual(filters["sessionManualSource"]["value"], "threads")
        self.assertEqual(filters["sessionManualMedium"]["value"], "social")
        self.assertEqual(filters["sessionManualCampaignName"]["value"], prefix)
        self.assertEqual(filters["sessionManualCampaignName"]["matchType"], "BEGINS_WITH")

    def test_missing_and_partial_are_not_observed_zero(self):
        import fetch_seo as seo
        from unittest.mock import patch
        with patch.object(seo, "post") as post:
            result = seo.ga4_threads_report("t", "123", "2026-12-01", "2026-12-11")
            self.assertEqual(result["status"], "before_rollout")
            post.assert_not_called()
        with patch.object(seo, "post", return_value={"rowCount": 0}):
            result = seo.ga4_threads_report("t", "123", "2026-12-12", "2026-12-20")
            self.assertEqual(result["status"], "no_rows")
            self.assertEqual(result["by_format"], [])
        with patch.object(seo, "post", return_value={
                "rowCount": 2, "metadata": {"subjectToThresholding": True},
                "rows": [{"dimensionValues": [{"value": seo.THREADS_CAMPAIGN_PREFIX + "category"},
                                              {"value": "(other)"}],
                          "metricValues": [{"value": "3"}]}]}):
            result = seo.ga4_threads_report("t", "123", "2026-12-12", "2026-12-20")
            self.assertEqual(result["status"], "partial")
            self.assertEqual(set(result["limitations"]),
                             {"thresholding", "truncated", "unclassified_row"})
            self.assertEqual(result["by_format"], [])
        with patch.object(seo, "post", side_effect=SystemExit("API rejected")):
            self.assertEqual(seo.ga4_threads_report("t", "123", "2026-12-12",
                                                   "2026-12-20")["status"], "api_error")



class ThreadsBookClicksTest(unittest.TestCase):
    def test_book_clicks_only_and_aggregate_without_url_query(self):
        import fetch_seo as seo
        from unittest.mock import patch
        prefix = seo.THREADS_CAMPAIGN_PREFIX
        def row(url, content, count):
            return {"dimensionValues": [{"value": prefix+"reading"},
                                        {"value": content}, {"value": url}],
                    "metricValues": [{"value": str(count)}]}
        with patch.object(seo, "post", return_value={"rowCount": 4, "rows": [
                row("https://www.amazon.co.jp/dp/B012345678?tag=one", "hook-w1", 2),
                row("https://www.amazon.co.jp/dp/B012345678?tag=two", "hook-w2", 3),
                row("https://www.amazon.com/dp/B012345678", "quiz-w3", 1),
                row("https://www.amazon.com.evil.test/dp/B012345678", "hook-w1", 99)]}) as post:
            result = seo.ga4_threads_book_clicks("t", "123", "2026-12-12", "2026-12-20")
        self.assertEqual(result["status"], "partial")
        self.assertEqual([r["outbound_click_events"] for r in result["rows"]], [5, 1])
        self.assertNotIn("tag=", str(result))
        payload = post.call_args.args[2]
        self.assertEqual(payload["metrics"], [{"name": "eventCount"}])
        filters = {x["filter"]["fieldName"]: x["filter"]["stringFilter"]
                   for x in payload["dimensionFilter"]["andGroup"]["expressions"]}
        self.assertEqual(filters["eventName"]["value"], "click")
        self.assertEqual(filters["outbound"]["value"], "true")
        self.assertEqual(filters["sessionManualCampaignName"]["value"], prefix)
        self.assertEqual(filters["linkUrl"]["matchType"], "FULL_REGEXP")

    def test_manual_report_no_gsc_lag_or_zero_inference(self):
        import datetime as dt
        import fetch_seo as seo
        from unittest.mock import patch
        with patch.object(seo, "post", return_value={"rowCount": 0}) as post:
            result = seo.threads_only_report("t", "123", 7, dt.date(2026, 12, 13))
        self.assertEqual(result["period"]["end"], "2026-12-12")
        self.assertTrue(result["recent_data_provisional"])
        self.assertEqual(post.call_count, 2)
        self.assertEqual(result["threads_referral"]["status"], "no_rows")
        self.assertEqual(result["book_outbound_clicks"]["status"], "no_rows")
        with patch.object(seo, "post", side_effect=SystemExit("denied")):
            result = seo.ga4_threads_book_clicks("t", "123", "2026-12-12", "2026-12-20")
        self.assertEqual(result["status"], "api_error")


class ConfirmedPublicationCheckpointTests(unittest.TestCase):
    def run_case(self, failure=None, dry=False):
        import os
        from contextlib import ExitStack
        state = {"accounts": {"a": {"cursor": 0}, "b": {"cursor": 0}}}
        events = []

        def referral(name, acc):
            if not dry:
                acc["referral_receipts"] = [{"root_id": name, "status": "published"}]

        def post(name, acc):
            events.append(("post", name))
            if failure == "post" and name == "a":
                raise RuntimeError("root failed")
            if not dry:
                acc["cursor"] += 1
                acc["last_post"] = {"root_id": name}
            return {}

        def ig(name, acc, cur):
            events.append(("ig", name))
            if not dry:
                acc["instagram"] = {"last_error": "fixture"} if failure == "ig" and name == "a" else {"last_id": name}
            if failure == "ig" and name == "a":
                raise RuntimeError("ig failed")

        def save(s):
            events.append(("save", copy.deepcopy(s)))
            if failure == "save":
                raise RuntimeError("storage failed")

        with ExitStack() as stack:
            stack.enter_context(patch.dict(os.environ, {"ACCOUNTS": ""}))
            stack.enter_context(patch.object(ap, "DRY_RUN", dry))
            stack.enter_context(patch.object(ap.gist_state, "load_state", return_value=state))
            stack.enter_context(patch.object(ap.gist_state, "save_state", side_effect=save))
            stack.enter_context(patch.object(ap, "do_referral", side_effect=referral))
            stack.enter_context(patch.object(ap, "maybe_refresh", return_value=False))
            stack.enter_context(patch.object(ap, "post_account", side_effect=post))
            stack.enter_context(patch.object(ap, "post_instagram", side_effect=ig))
            if failure == "save":
                with self.assertRaisesRegex(RuntimeError, "storage failed"):
                    ap.main()
            elif failure:
                with self.assertRaises(SystemExit) as error:
                    ap.main()
                self.assertEqual(error.exception.code, 1)
            else:
                ap.main()
        return events

    def test_confirmed_threads_checkpoint_before_ig_and_next_account(self):
        events = self.run_case()
        self.assertEqual([e[0] for e in events], ["post", "save", "ig", "save"] * 2)
        self.assertEqual(events[1][1]["accounts"]["a"]["last_post"]["root_id"], "a")
        self.assertEqual(events[1][1]["accounts"]["b"]["cursor"], 0)
        self.assertEqual(events[3][1]["accounts"]["a"]["instagram"]["last_id"], "a")

    def test_save_failure_prevents_further_publication(self):
        events = self.run_case("save")
        self.assertEqual([e[0] for e in events], ["post", "save"])

    def test_referral_survives_root_failure_and_other_account_continues(self):
        events = self.run_case("post")
        self.assertEqual([e[0] for e in events], ["post", "save", "post", "save", "ig", "save"])
        self.assertEqual(events[1][1]["accounts"]["a"]["cursor"], 0)
        self.assertEqual(events[1][1]["accounts"]["a"]["referral_receipts"][0]["status"], "published")

    def test_ig_failure_preserves_threads_receipt(self):
        events = self.run_case("ig")
        self.assertEqual(events[1][1]["accounts"]["a"]["last_post"]["root_id"], "a")
        self.assertEqual(events[3][1]["accounts"]["a"]["instagram"]["last_error"], "fixture")
        self.assertEqual(events[4], ("post", "b"))

    def test_dry_run_never_writes(self):
        events = self.run_case(dry=True)
        self.assertNotIn("save", [e[0] for e in events])


class NextStudyLinkTests(unittest.TestCase):
    def test_n2_has_relevant_next_step_without_expanding_other_sets(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "site"))
        from lib import config
        from templates import vocab
        cfg = config.load_config()
        cfg["build_version"] = "offline-test"
        html = vocab.render_trainer(cfg, "n2", [])
        next_step = html.split('aria-label="Next study step"', 1)[1].split("</section>", 1)[0]
        self.assertIn('href="/reading/"', next_step)
        self.assertIn('href="/books/#book-reading"', next_step)
        self.assertIn("separate reading workbook", next_step)
        self.assertGreater(html.index('aria-label="Next study step"'), html.index('id="vocab-app"'))
        for key in config.VOCAB_SETS:
            if key != "n2":
                self.assertNotIn('aria-label="Next study step"', vocab.render_trainer(cfg, key, []))


if __name__ == "__main__":
    unittest.main()
