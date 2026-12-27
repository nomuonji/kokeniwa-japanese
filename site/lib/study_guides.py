"""Curated links between practice hubs and existing editorial guides."""
import re

from lib.render import esc


GUIDES = {
    "/quiz/category/particles/": [
        "japanese-particles-wa-ga"
    ],
    "/quiz/category/counters/": [
        "japanese-counters"
    ],
    "/quiz/category/keigo/": [
        "japanese-business-manners",
        "yoroshiku-onegaishimasu"
    ],
    "/reading/category/particles/": [
        "japanese-particles-wa-ga"
    ],
    "/vocab/": [
        "japanese-onomatopoeia",
        "japanese-counters",
        "japanese-travel-words"
    ]
}


def validate(indexable):
    """Fail the build if a curated link points to a missing or noindex page."""
    for hub, slugs in GUIDES.items():
        if hub not in indexable:
            raise ValueError(f"Study guide hub is not indexable: {hub}")
        if len(slugs) != len(set(slugs)):
            raise ValueError(f"Duplicate study guide for {hub}")
        for slug in slugs:
            target = f"/blog/{slug}/"
            if target not in indexable:
                raise ValueError(f"Study guide is not indexable: {hub} -> {target}")


def add_links(path, html, articles, lang):
    """Place relevant guides after the introduction, before the exercise lists."""
    if path not in GUIDES:
        return html
    titles = {article["slug"]: article["title"] for article in articles}
    links = []
    for slug in GUIDES[path]:
        if slug not in titles:
            raise ValueError(f"Missing published study guide: {slug}")
        links.append(f'<li><a href="/blog/{esc(slug)}/">{esc(titles[slug])}</a></li>')
    heading = "関連する学習ガイド" if lang == "ja" else "Related study guides"
    section = (f'<section class="scope-note" aria-label="{heading}"><h2>{heading}</h2>'
               f'<ul>{"".join(links)}</ul></section>')
    main = html.find("<main")
    h1 = html.find("</h1>", main)
    if main < 0 or h1 < 0:
        raise ValueError(f"Missing page heading for study guide hub: {path}")
    intro = re.match(r"\s*<p(?:\s[^>]*)?>.*?</p>", html[h1 + len("</h1>"):], re.S)
    pos = h1 + len("</h1>") + (intro.end() if intro else 0)
    return html[:pos] + section + html[pos:]
