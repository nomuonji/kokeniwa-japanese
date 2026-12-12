# -*- coding: utf-8 -*-
"""Threads 自動投稿のオーケストレーター(kokeniwa-japanese / GitHub Actions から実行)。

処理の流れ(各アカウント):
  1. (前回投稿があり未リプライなら)サイト誘導リプライを前回投稿へぶら下げる
  2. 期限が近ければトークンをリフレッシュ
  3. カーソル位置の語彙(6語)を1件投稿
  4. 次回の誘導用に last_post を保存し、カーソルを進める
状態(トークン・カーソル・last_post)は Gist に保存。

コンテンツ種別(acc["content"]):
  jp_vocab : JLPT語彙を6語ずつ、レベルをローテーション(既定 n3→n2→n1)

環境変数:
  GH_GIST_TOKEN, GIST_ID  : Gist アクセス(gist_state.py が使用)
  PAGES_BASE              : (任意)誘導リンクのドメイン(format_referral.py が使用)
  DRY_RUN=1               : 実投稿せず内容を表示するだけ
  ACCOUNTS="jp"           : (任意)対象アカウントを限定
  REFRESH_BEFORE_DAYS=10  : (任意)期限が何日以内でリフレッシュするか
"""
import copy
import datetime as dt
import os
import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gist_state
import threads_client as tc
import format_jp_vocab_post as fjp
from format_referral import build_referral, referral_receipt, append_referral_receipt

NOW = dt.datetime.now(dt.timezone.utc)
DRY_RUN = os.environ.get("DRY_RUN") == "1"
REFRESH_BEFORE = dt.timedelta(days=int(os.environ.get("REFRESH_BEFORE_DAYS", "10")))


def jp_vocab_pick(acc):
    """jp_vocab アカウント: ローテーションで次レベルの6語チャンクを返す。"""
    rotation = acc.get("rotation") or list(fjp.ROTATION)
    acc["rotation"] = rotation
    rot = int(acc.get("rot_index", 0)) % len(rotation)
    level = rotation[rot]
    words = fjp.load_words(level)
    cursors = acc.setdefault("cursors", {})
    cur = int(cursors.get(level, 0)) % len(words)
    rows = fjp.pick_chunk(words, cur)
    cursors[level] = (cur + fjp.WORDS_PER_POST) % len(words)
    acc["rot_index"] = (rot + 1) % len(rotation)
    variant = fjp.choose_variant(acc, level)
    control = fjp.build_post(level, rows)
    text = fjp.build_post(level, rows, variant)
    if text == control:
        variant = "control"
    if len(text) > fjp.THREADS_LIMIT:
        raise ValueError("Vocabulary post exceeds Threads length limit")
    meta = {"slug": fjp.LEVELS[level]["slug"], "first_id": rows[0]["id"],
            "total": len(words), "words": [f"{r['jp']} ({r['romaji']})" for r in rows],
            "format_variant": variant}
    if variant == "quiz":
        meta["quiz_answer"] = {"jp": rows[0]["jp"], "romaji": rows[0]["romaji"],
                               "en": rows[0]["en"]}
    card_rows = [{"id": r["id"], "term": r["jp"], "reading": f"{r['kana']} · {r['romaji']}",
                  "meaning": r["en"], "example": r.get("example_ja", ""),
                  "example_sub": r.get("example_en", ""), "tag": f"JLPT {level.upper()}"}
                 for r in rows]
    return {"posts": [text], "kind": "jp_vocab", "meta": meta, "level": level,
            "ig_text": control,
            "rows": rows, "card_rows": card_rows,
            "label": f"jp_vocab:{level} cursor={cur}/{len(words)} format={variant}"}


def build_current(acc):
    content_key = acc["content"]
    if content_key == "jp_vocab":
        return jp_vocab_pick(acc)
    raise ValueError(f"未知のコンテンツ種別: {content_key}")


def maybe_refresh(name, acc):
    if DRY_RUN:
        return False
    exp = acc.get("expires_at")
    need = True
    if exp:
        try:
            expires = dt.datetime.fromisoformat(exp)
            if expires.tzinfo is None:
                expires = expires.replace(tzinfo=dt.timezone.utc)
            need = (expires - NOW) <= REFRESH_BEFORE
        except ValueError:
            need = True
    if not need:
        return False
    try:
        res = tc.refresh_token(acc["token"])
        acc["token"] = res["access_token"]
        secs = int(res.get("expires_in", 60 * 24 * 3600))
        acc["expires_at"] = (NOW + dt.timedelta(seconds=secs)).isoformat()
        print(f"[{name}] トークンをリフレッシュ(新期限 {acc['expires_at']})")
        return True
    except tc.ThreadsError as e:
        print(f"[{name}] リフレッシュskip: {e}")
        return False


def do_referral(name, acc):
    lp = acc.get("last_post")
    if not lp or lp.get("replied"):
        return False
    text = build_referral(lp["kind"], lp["meta"])
    if DRY_RUN:
        print(f"[{name}] (DRY_RUN 誘導リプライ)\n  " + text.replace("\n", "\n  "))
        return False
    try:
        rid = tc.post_text(acc["user_id"], acc["token"], text, reply_to_id=lp["root_id"])
        lp["replied"] = True
        lp["reply_id"] = rid
        append_referral_receipt(acc, referral_receipt(text, lp, "published", NOW.isoformat(), rid))
        print(f"[{name}] 誘導リプライ完了 reply_id={rid}")
    except tc.ThreadsError as e:
        lp["replied"] = True
        append_referral_receipt(acc, referral_receipt(text, lp, "failed", NOW.isoformat()))
        print(f"[{name}] 誘導リプライskip: {e}")
    return True


def post_account(name, acc):
    # Do not consume vocabulary or a format slot on a failed post.
    working = copy.deepcopy(acc)
    cur = build_current(working)
    label = f"[{name}] {cur['label']}"
    if DRY_RUN:
        print(f"{label} (DRY_RUN 投稿せず)")
        for i, p in enumerate(cur["posts"]):
            print(f"  --- part {i + 1} ---")
            print("  " + p.replace("\n", "\n  "))
    else:
        ids = tc.post_thread(acc["user_id"], acc["token"], cur["posts"])
        acc.update(working)
        print(f"{label} 投稿完了 media_ids={ids}")
        acc["last_post"] = {
            "kind": cur["kind"], "meta": cur["meta"],
            "root_id": ids[0], "replied": False,
            "posted_at": NOW.isoformat(),
        }
    return cur


def post_instagram(name, acc, cur):
    """Threads と同じ中身を Instagram へ(連携済みのアカウントのみ)。

    Threads 投稿が成功した後に呼ぶ。失敗しても Threads 側の状態は保存されるよう、
    例外は呼び出し元でまとめて扱う。
    """
    if not DRY_RUN and not (acc.get("instagram") or {}).get("enabled"):
        return None  # 未連携: 画像生成ライブラリも読まない(Threads 投稿に一切影響させない)
    import ig_post  # Pillow を使うので必要なときだけ読む
    try:
        return ig_post.post(name, acc, cur, NOW, REFRESH_BEFORE, dry_run=DRY_RUN)
    except Exception as e:
        if acc.get("instagram") is not None:
            acc["instagram"]["last_error"] = f"{NOW.isoformat()} {str(e)[:500]}"
        raise


def main():
    state = gist_state.load_state()
    accounts = state.get("accounts", {})
    only = os.environ.get("ACCOUNTS")
    targets = [a.strip() for a in only.split(",")] if only else list(accounts)

    errors = []
    for name in targets:
        acc = accounts.get(name)
        if not acc:
            print(f"[{name}] 状態に存在しないためskip")
            continue
        before = copy.deepcopy(acc)
        cur = None
        try:
            do_referral(name, acc)
            maybe_refresh(name, acc)
            cur = post_account(name, acc)
        except Exception as e:  # 1アカウントの投稿失敗で他を止めない
            errors.append(name)
            print(f"[{name}] 失敗: {e}")
            traceback.print_exc()

        # Confirmed Threads progress (including a referral or token refresh
        # preceding a failed root post) must survive later account/IG failures.
        # Persistence errors deliberately escape: do not issue more remote
        # publications if the state of a completed publication is uncertain.
        if not DRY_RUN and acc != before:
            gist_state.save_state(state)
            print(f"[{name}] Threads 状態を Gist へ保存しました")
        if cur is None:
            continue
        before_ig = copy.deepcopy(acc)
        try:
            post_instagram(name, acc, cur)
        except Exception as e:
            errors.append(f"{name}(instagram)")
            print(f"[{name}] Instagram 失敗: {e}")
            traceback.print_exc()
        if not DRY_RUN and acc != before_ig:
            gist_state.save_state(state)
            print(f"[{name}] Instagram 状態を Gist へ保存しました")

    if DRY_RUN:
        print("DRY_RUN のため Gist は更新しません")

    if errors:
        print(f"失敗したアカウント: {errors}")
        sys.exit(1)


if __name__ == "__main__":
    main()
