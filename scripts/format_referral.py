# -*- coding: utf-8 -*-
"""サイト誘導リプライの本文を組み立てる(kokeniwa-japanese 用)。

構成は「今日の単語おぼえてる？(self-test)」＋「無料の単語帳/学習サイトへ誘導」。
毎回同じ定型文だと bot 判定されやすいので、書き出し(hook)と締め(cta)を複数候補
からランダムに選び、単語の並びと合わせて投稿ごとに文面を変える。英語話者向け。

リンク先は該当カードへのディープリンク /vocab/{slug}/#w{先頭id}。
将来 独自ドメインへ移行する際は PAGES_BASE(または環境変数 PAGES_BASE)のみ変更。
"""
import os
import random
from urllib.parse import urlencode, urlsplit, urlunsplit

PAGES_BASE = os.environ.get("PAGES_BASE", "https://ja.kokeniwa.net").rstrip("/")

# {n}=語数, {total}=総語数, {url}=一覧ページ
HOOKS = [
    "Still remember today's words? 🤔",
    "Quick check — can you recall these {n}?",
    "Review time! Do the meanings come to mind? ✍️",
    "Test yourself 👀 Got them all?",
    "One more look before you go 👇",
]
CTAS = [
    "Check the meanings & all {total} words here 👇\n{url}",
    "See the answers in the free flashcard set 👇\n{url}",
    "Review all {total} words for free 👇\n{url}",
    "Keep going with the free flashcards 👇\n{url}",
]


def _build_referral(kind, meta):
    """meta(jp_vocab): {"slug","first_id","total","words":[...]}"""
    if kind == "jp_vocab":
        url = f"{PAGES_BASE}/vocab/{meta['slug']}/#w{meta['first_id']}"
        answer = meta.get("quiz_answer")
        if meta.get("format_variant") == "quiz" and answer:
            text = (f"Answer: {answer['jp']} ({answer['romaji']}) = {answer['en']}\n\n"
                    f"Review this word in the free {meta['total']}-word set:\n{url}")
            if len(text) <= 500:
                return text
        hook = random.choice(HOOKS).format(n=len(meta["words"]), total=meta["total"])
        cta = random.choice(CTAS).format(total=meta["total"], url=url)
        body = "\n".join(meta["words"])
        return f"{hook}\n\n{body}\n\n{cta}"
    raise ValueError(f"未知の誘導種別: {kind}")


def build_referral(kind, meta):
    """Keep the existing reply and deep link, adding cohort attribution if it fits.

    Missing format metadata predates the experiment (legacy), not control.
    These parameters identify content cohorts, not people or conversions.
    """
    text = _build_referral(kind, meta)

    if kind != "jp_vocab":
        raise ValueError(f"未知の誘導種別: {kind}")
    category = meta["slug"]
    item = f"w{meta['first_id']}"
    original = f"{PAGES_BASE}/vocab/{category}/#{item}"

    variant = meta.get("format_variant")
    if variant not in ("control", "hook", "quiz"):
        variant = "legacy"
    parts = urlsplit(original)
    query = urlencode({
        "utm_source": "threads",
        "utm_medium": "social",
        "utm_campaign": f"kokeniwa_ja_{kind}_{category}",
        "utm_content": f"{variant}-{item}",
    })
    tracked = urlunsplit((parts.scheme, parts.netloc, parts.path, query, parts.fragment))
    # Keep the answer and destination even if the added query would exceed the
    # existing 500-character limit. Such replies are not attributable by UTM.
    result = text.replace(original, tracked, 1)
    return result if len(result) <= 500 else text


def referral_receipt(text, last_post, status, observed_at, reply_id=None):
    """Record only delivered campaign identifiers; never infer traffic."""
    from urllib.parse import parse_qs
    campaign = content = None
    if status == "published":
        for line in text.splitlines():
            if not line.startswith(PAGES_BASE + "/"):
                continue
            try:
                parts = urlsplit(line.strip())
                query = parse_qs(parts.query)
            except ValueError:
                continue
            c = query.get("utm_campaign", [])
            t = query.get("utm_content", [])
            if (query.get("utm_source") == ["threads"]
                    and query.get("utm_medium") == ["social"]
                    and len(c) == len(t) == 1 and c[0].startswith("kokeniwa_ja_")):
                campaign, content = c[0], t[0]
                break
    return {
        "root_id": str(last_post["root_id"]),
        "reply_id": str(reply_id) if reply_id is not None else None,
        "observed_at": observed_at,
        "status": status,
        "campaign": campaign,
        "content": content,
        "attributed": campaign is not None,
    }


def append_referral_receipt(account, receipt):
    """Retain a bounded 40-day equivalent at three posts/day; no extra writes."""
    history = account.get("referral_receipts") or []
    if not isinstance(history, list):
        history = []
    account["referral_receipts"] = [
        r for r in history if isinstance(r, dict)
        and r.get("root_id") != receipt["root_id"]
    ][-119:] + [receipt]
