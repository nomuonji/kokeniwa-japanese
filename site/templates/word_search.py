"""On-demand public word search. No private or purchaser payloads."""
import json
from lib import config
from lib.render import esc
from templates import layout

def render(cfg):
    decks = []
    for key in config.PUBLIC_SETS:
        meta = config.VOCAB_SETS[key]
        decks.append({"src": f"/static/data/{meta['slug']}.json", "path": f"/vocab/{meta['slug']}/", "label": meta["title"]})
    title = "Search Japanese words"
    intro = "Find a word across public JLPT and themed vocabulary sets. Search by Japanese, kana, romaji, or English meaning, then open the matching flashcard."
    content = f"""<h1>{title}</h1><p class="lead">{intro}</p>
<section id="kw-app" data-decks="{esc(json.dumps(decks, ensure_ascii=False))}">
<form class="kw-form"><label for="kw-query">Word or meaning</label><div><input type="search" id="kw-query" maxlength="100" required placeholder="e.g. 学校, gakkou, school"><button class="kg-primary" type="submit">Search</button></div></form>
<p role="status" aria-live="polite"></p><ul class="kw-results"></ul>
<noscript>JavaScript is required for word search. <a href="/vocab/">Browse vocabulary</a></noscript>
</section><p><a href="/library/">Back to the study library →</a></p>"""
    return layout.page(cfg, title=title, description=intro, path="/word-search/", content=content, noindex=True, breadcrumbs=[("/vocab/", "Vocabulary"), ("/word-search/", title)], extra_scripts=f'<script src="{layout.asset("/static/word-search.js")}" defer></script>')
