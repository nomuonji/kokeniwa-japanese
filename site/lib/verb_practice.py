"""Original public practice for the verb-forms category."""
from lib.render import esc

CASES = [
  [
    "毎朝、七時に＿＿。",
    "Choose the polite form of 起きる (to get up).",
    [
      "起きます",
      "起きります",
      "起こします"
    ],
    0,
    "起きる is an ichidan verb. Drop る and add ます. 起こします comes from 起こす, to wake someone up."
  ],
  [
    "昨日、駅まで＿＿。",
    "Choose the plain past form of 歩く (to walk).",
    [
      "歩いて",
      "歩いた",
      "歩かた"
    ],
    1,
    "歩く changes to 歩いた in the plain past. 歩いて is the て-form and does not finish this sentence by itself."
  ],
  [
    "ここでは写真を＿＿ください。",
    "Ask someone not to take pictures.",
    [
      "撮らないで",
      "撮らなくて",
      "撮りません"
    ],
    0,
    "撮らないでください is a request not to do something. 撮らなくて can connect clauses, but is not the form used before ください here."
  ],
  [
    "明日は学校に＿＿。",
    "Choose the polite negative of 来る (to come).",
    [
      "来りません",
      "来ません",
      "来ないます"
    ],
    1,
    "来る is irregular. Its polite negative is 来ません（きません）. 来ない is the plain negative and does not take ます."
  ],
  [
    "名前を紙に＿＿ください。",
    "Transfer the て-form rule to 書く (to write).",
    [
      "書きて",
      "書いて",
      "書いた"
    ],
    1,
    "書く becomes 書いて before ください. The く changes to いて, as in 歩いて. 行く is an exception: 行って."
  ]
]

CHART = [
  [
    "Class",
    "Dictionary",
    "Polite",
    "Plain negative",
    "Plain past"
  ],
  [
    "Ichidan",
    "見る",
    "見ます",
    "見ない",
    "見た"
  ],
  [
    "Godan",
    "書く",
    "書きます",
    "書かない",
    "書いた"
  ],
  [
    "Godan, exception",
    "行く",
    "行きます",
    "行かない",
    "行った"
  ],
  [
    "Irregular",
    "する",
    "します",
    "しない",
    "した"
  ],
  [
    "Irregular",
    "来る（くる）",
    "来ます（きます）",
    "来ない（こない）",
    "来た（きた）"
  ]
]


def render():
    header, *rows = CHART
    head = "".join(f'<th scope="col">{esc(cell)}</th>' for cell in header)
    body = "".join("<tr>" + "".join(f"<td>{esc(cell)}</td>" for cell in row) + "</tr>" for row in rows)
    exercises = []
    for number, (sentence, task, choices, answer, reason) in enumerate(CASES, 1):
        buttons = "".join(
            f'<li><button type="button" class="choice" data-index="{i}">'
            f'<span class="marker">{chr(65+i)}</span><span class="label" lang="ja">{esc(choice)}</span></button></li>'
            for i, choice in enumerate(choices))
        exercises.append(
            f'<div class="quiz" data-quiz data-answer="{answer}"><h3>Question {number}</h3>'
            f'<p lang="ja">{esc(sentence)}</p><p>{esc(task)}</p><ul class="choices">{buttons}</ul>'
            f'<p class="verdict" role="status"></p><details class="quiz-review"><summary>Answer and explanation</summary>'
            f'<div class="answer-panel open"><p>{esc(choices[answer])} — {esc(reason)}</p></div></details></div>')
    return (f'<section class="scope-note" aria-labelledby="verb-chart"><h2 id="verb-chart">Japanese verb conjugation chart</h2>'
            '<p>Compare the endings before trying the questions. The plain past of godan verbs depends on the final kana. 行く is an important exception.</p>'
            f'<div style="overflow-x:auto"><table><caption>Five verbs in four forms</caption><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
            '<h2>Practice changing the verb</h2><p>Choose a form in context, then check the explanation. The last question applies the same rule to a new verb.</p>'
            + "".join(exercises) + '</section>')
