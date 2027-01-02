"""Japanese reading practice pages.

The public site exposes the sentence and English answer only. Detailed
grammar/nuance explanations stay in the Kindle edition, avoiding duplication.
"""
import re

from lib import config
from lib.reading_topics import TOPICS
from lib import reading_category_practice
from lib.reading_workbook import reading_workbook_link
from lib.render import esc
from templates import layout

QUIZ_SCRIPT = f'<script src="{layout.asset("/static/quiz.js")}" defer></script>'


def _slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "reading"


def category_url(category):
    return f"/reading/category/{_slug(category)}/"


def problem_url(problem):
    return f"/reading/{problem['id']}/"


def _badges(p, link_category=True):
    cat = (f'<a class="badge badge-cat" href="{category_url(p["category"])}">{esc(p["category"])}</a>'
           if link_category else f'<span class="badge badge-cat">{esc(p["category"])}</span>')
    fmt = "Multiple choice" if p["format"] == "quiz" else "Translation"
    return f'{cat}<span class="badge">{fmt}</span>'


def _list_items(problems):
    return "\n".join(
        f'<a class="list-item" href="{problem_url(p)}"><div class="meta">'
        f'<span class="num">No.{p["id"]}</span>{_badges(p, False)}'
        f'<span class="num">{esc(p["point"])}</span></div>'
        f'<div class="en" lang="ja">{esc(p["sentence_ja"])}</div></a>'
        for p in problems)


def _category_chips(problems, active=None):
    counts = {}
    for p in problems:
        counts[p["category"]] = counts.get(p["category"], 0) + 1
    return '<div class="chip-row"><a class="chip" href="/reading/">All sentences</a>' + "".join(
        f'<a class="chip{" active" if c == active else ""}" href="{category_url(c)}">'
        f'{esc(c)}<span class="count">{counts[c]}</span></a>' for c in counts) + '</div>'


def render_index(cfg, problems):
    content = f'''<h1>Japanese Reading Training</h1>
<p class="lead">Read complete Japanese sentences in context. This free set includes {len(problems)} questions with natural English answers.</p>
<p class="scope-note">These exercises include answers and translations. For free grammar and vocabulary notes alongside the text, try <a href="/reading/articles/">long reading</a>.</p>
<h2>Start with a sentence, not another textbook</h2>
<p>Choose a category you already know a little about. Read one sentence before opening the answer. Notice whether you got stuck on a word, a grammar pattern, or how the ideas fit together. Compare your reading with the English answer, then try reading the Japanese sentence again.</p>
<p>If you can recognise words but cannot follow a longer passage, try the <a href="/reading/articles/">free annotated readings</a> instead. Use the notes to resolve the specific difficulty before adding more study materials.</p>
<p><a class="follow-btn" href="{problem_url(problems[0])}">Try the first sentence →</a></p>
<section class="note-box" aria-label="Reading workbook">
<h2>Continue with the reading workbook</h2>
<p>For detailed grammar and nuance explanations, explore the Kindle edition.</p>
<p>{reading_workbook_link()} · <a href="/books/#book-reading">Book details →</a></p>
</section>
<h2>Browse by category</h2>{_category_chips(problems)}<h2>All questions</h2>{_list_items(problems)}'''
    return layout.page(cfg, title="Japanese Reading Training", description=f"Japanese reading practice: {len(problems)} sentences with English answers.", path="/reading/", content=content, og_image="reading", breadcrumbs=[("/reading/", "Reading")], active_nav="/reading/")


def render_category(cfg, problems, category):
    subset = [p for p in problems if p["category"] == category]
    path = category_url(category)
    topic = TOPICS[category]
    by_id = {p["id"]: p for p in subset}
    examples = []
    featured_ids = set()
    for problem_id, prompt in topic["examples"]:
        if problem_id not in by_id:
            raise ValueError(f"Reading topic {category} has no published question {problem_id}")
        problem = by_id[problem_id]
        featured_ids.add(problem_id)
        examples.append(
            f'<li class="note-box"><p lang="ja">{esc(problem["sentence_ja"])}</p>'
            f'<p>{esc(prompt)}</p>'
            f'<p><a href="{problem_url(problem)}">Try question {problem_id} and check the answer →</a></p></li>'
        )
    remaining = [p for p in subset if p["id"] not in featured_ids]
    content = f'''<h1>{esc(topic["title"])}</h1>
<p class="lead">{esc(topic["intro"])}</p>
{_category_chips(problems, category)}
<section aria-label="Featured practice questions"><h2>Start with these sentences</h2>
<p>Read each sentence before opening its answer.</p><ul>{''.join(examples)}</ul></section>
<h2>More {esc(category)} questions</h2><p>{len(subset)} questions in this category.</p>
{reading_category_practice.render(category, category_url)}
{_list_items(remaining)}'''
    return layout.page(cfg, title=topic["title"], description=topic["description"], path=path, content=content, og_image="reading", breadcrumbs=[("/reading/", "Reading"), (path, category)], active_nav="/reading/")


def _category_continuation(problems, index):
    """Keep practice on the current theme without recording user progress."""
    p = problems[index]
    subset = [q for q in problems if q["category"] == p["category"]]
    position = next(i for i, q in enumerate(subset) if q["id"] == p["id"])
    category = category_url(p["category"])
    next_link = (
        f'<p><a class="follow-btn" data-category-next href="{problem_url(subset[position + 1])}">Next in this category →</a></p>'
        if position + 1 < len(subset)
        else f'<p>You are at the last question in this category. <a href="{category}">Review the category</a>.</p>'
    )
    return (f'<section class="note-box" aria-label="Practice this category">'
            f'<h2>Keep practising {esc(p["category"])}</h2>'
            f'<p>Question {position + 1} of {len(subset)} in this category.</p>'
            f'{next_link}<p><a href="{category}">All questions in this category</a></p></section>')


def _answer_panel_body(p, related_quiz_id=None):
    practice_link = (
        f'<p class="practice-crosslink"><a href="/quiz/{related_quiz_id}/">'
        'Review the grammar quiz for this sentence →</a></p>'
        if related_quiz_id is not None else ""
    )
    return f'''<h2>Natural English</h2><p lang="en">{esc(p["translation_en"])}</p>
<div class="note-box"><p>📘 The Kindle edition includes detailed grammar and nuance explanations.</p><p>{reading_workbook_link()} · <a href="/books/#book-reading">Book details →</a></p></div>{practice_link}'''


def render_problem(cfg, problems, index, *, related_quiz_id=None):
    p = problems[index]
    path = problem_url(p); panel_id = f"answer-{p['id']}"
    if p["format"] == "quiz":
        choices = "".join(f'<li><button type="button" class="choice" data-index="{i}"><span class="marker">{chr(65+i)}</span><span class="label">{esc(c)}</span></button></li>' for i, c in enumerate(p["choices"]))
        interaction = f'<p class="question-ja">Q. {esc(p["question_en"])}</p><ul class="choices">{choices}</ul><p class="verdict" role="status"></p><div class="answer-panel" id="{panel_id}">{_answer_panel_body(p, related_quiz_id)}</div>'
        attrs = f' data-quiz data-answer="{p["answer_index"]}"'
    else:
        interaction = f'<p class="question-ja">Q. {esc(p["question_en"])}</p><p><button type="button" class="reveal-btn" data-reveal="{panel_id}">Show English answer</button></p><div class="answer-panel" id="{panel_id}">{_answer_panel_body(p, related_quiz_id)}</div>'
        attrs = ""
    prev_link = f'<a class="prev" href="{problem_url(problems[index-1])}">← Previous</a>' if index else ""
    next_link = f'<a class="next" href="{problem_url(problems[index+1])}">Next →</a>' if index < len(problems)-1 else ""
    content = f'''<h1>Japanese Reading: {esc(p["point"])} <span class="num">No.{p["id"]}</span></h1><article class="quiz"{attrs}><div class="quiz-meta">{_badges(p)}</div><p class="sentence-en" lang="ja">{esc(p["sentence_ja"])}</p>{interaction}</article>{_category_continuation(problems, index)}<nav class="pager" aria-label="All questions">{prev_link}{next_link}</nav><p><a href="/reading/">Back to all questions →</a></p>'''
    sentence_preview = p["sentence_ja"][:45]
    if len(p["sentence_ja"]) > 45:
        sentence_preview += "…"
    return layout.page(
        cfg, title=f"{p['point']} — Japanese Reading No.{p['id']}",
        description=f"Practice Japanese reading: {p['point']}. {sentence_preview} "
                    f"Check the natural English answer in this free exercise.",
        path=path, content=content, og_image="reading",
        breadcrumbs=[("/reading/", "Reading"),
                     (category_url(p["category"]), p["category"]),
                     (path, f"No.{p['id']}")],
        active_nav="/reading/", extra_scripts=QUIZ_SCRIPT)
