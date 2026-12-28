"""Original supplementary exercises for selected public pages.

These examples are written separately from the book explanations.
"""
from lib.render import esc

CASES = {
    38: [
        "連絡",
        "A client writes to confirm a meeting. Which sentence thanks them for contacting you?",
        "ご連絡ありがとうございます。 / ご連絡をお待ちしております。",
        "The first thanks the client for a message already received. The second asks them to get in touch later. ご連絡 is a conventional polite form, and お連絡 is also used."
    ],
    43: [
        "手を洗っ",
        "Which sentence puts the second action after the first is finished?",
        "資料を読んでから、質問してください。 / 資料を読みながら、質問を書いてください。",
        "読んでから makes reading precede the question. 読みながら places writing during the reading. The verb before から takes the て-form."
    ],
    51: [
        "季節の中",
        "What group does 中で establish in this sentence?",
        "三つの案の中で、二番目が一番分かりやすいです。",
        "The comparison is among three proposals. 中で marks that set, and 一番 identifies the clearest one within it."
    ],
    73: [
        "空が暗い",
        "Which sentence reports what you see, and which reports what you heard?",
        "雲が黒くて、雨が降りそうです。 / 天気予報では、明日は雨が降るそうです。",
        "降りそう uses the verb stem and describes an appearance. 降るそう uses the plain form and reports information from another source."
    ],
    81: [
        "あの人の名前",
        "When does each verb fit?",
        "新しい単語を覚えます。 / 昨日聞いた名前を思い出します。",
        "覚える here means to learn or commit something to memory. 思い出す means to retrieve a memory. 思い出せない expresses inability to recall it."
    ],
    109: [
        "部下から上司",
        "You are leaving before a colleague at work. What can each person say?",
        "お先に失礼します。 / お疲れ様でした。",
        "The first politely announces your departure. The second acknowledges the day's work and can be a natural reply. ご苦労様 can imply a higher-to-lower relationship, depending on workplace custom."
    ],
    118: [
        "急が",
        "Which sentence gives a possible consequence if the action is not taken?",
        "今出ないと、会議に遅れます。 / 今は出られないので、あとで電話します。",
        "出ないと sets up a conditional warning. 出られないので presents being unable to go out as the reason for calling later. Compare the consequence with the reason."
    ],
}


def render(problem):
    case = CASES.get(problem["id"])
    if not case:
        return ""
    anchor, prompt, example, answer = case
    if anchor not in problem["sentence_ja"]:
        raise ValueError(f"Practice for {problem['id']} needs review: source sentence changed")
    return (
        '<section class="note-box" lang="en"><h2>Another situation to practice</h2>'
        f'<p>{esc(prompt)}</p><p>{esc(example)}</p>'
        f'<details><summary>Check the explanation</summary>'
        f'<p>{esc(answer)}</p></details></section>'
    )
