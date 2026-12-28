"""Static site builder. Generates dist/ from data/ and content/.

Usage:
    python site/build_site.py
Preview:
    cd dist && python -m http.server 8000
"""
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib import config, data_loader, md, practice_links, study_guides
from lib.render import write_page
from templates import fans as fans_tpl
from templates import blog as blog_tpl
from templates import pages as pages_tpl
from templates import library as library_tpl
from templates import word_search as word_search_tpl
from templates import quiz as quiz_tpl
from templates import vocab as vocab_tpl
from templates import reading as reading_tpl
from templates import reading_articles as reading_articles_tpl


def build_version():
    """Return a stable fingerprint for everything that can affect the site."""
    digest = hashlib.sha256()
    roots = [config.SITE_DIR, config.CONTENT_DIR, config.DATA_DIR, config.ROOT / "anki"]
    files = [config.ROOT / "site_config.json"]
    for root in roots:
        if root.is_dir():
            files.extend(path for path in root.rglob("*")
                         if path.is_file() and path.suffix not in (".pyc", ".pyo"))
    for path in sorted(files, key=lambda item: item.as_posix()):
        digest.update(path.relative_to(config.ROOT).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()[:16]


def load_articles():
    articles = []
    blog_dir = config.CONTENT_DIR / "blog"
    if not blog_dir.is_dir():
        return articles
    for path in sorted(blog_dir.glob("*.md")):
        meta, html = md.render_article(path.read_text(encoding="utf-8"))
        if meta.get("draft") == "true":
            continue
        for key in ("title", "date"):
            if key not in meta:
                raise ValueError(f"{path.name}: front matter is missing {key}")
        articles.append({
            "slug": path.stem,
            "title": meta["title"],
            "date": meta["date"],
            "updated": meta.get("updated", meta["date"]),
            "description": meta.get("description", ""),
            "category": meta.get("category", ""),
            "vocab": meta.get("vocab", ""),
            "html": html,
        })
    articles.sort(key=lambda a: a["date"], reverse=True)
    return articles


def load_reading_articles():
    """Load JSON long readings and fail fast on broken article data."""
    articles = []
    reading_dir = config.CONTENT_DIR / "reading"
    if not reading_dir.is_dir():
        return articles
    for path in sorted(reading_dir.glob("*.json")):
        article = json.loads(path.read_text(encoding="utf-8"))
        for key in ("slug", "title_ja", "title_en", "date", "description", "paragraphs"):
            if not article.get(key):
                raise ValueError(f"{path.name}: missing required field {key}")
        if article["slug"] != path.stem:
            raise ValueError(f"{path.name}: slug must match filename")
        if not isinstance(article["paragraphs"], list) or not article["paragraphs"]:
            raise ValueError(f"{path.name}: paragraphs must be a non-empty list")
        for p_index, paragraph in enumerate(article["paragraphs"]):
            sentences = paragraph.get("sentences", [])
            if not isinstance(sentences, list) or not sentences:
                raise ValueError(f"{path.name}: paragraph {p_index + 1} has no sentences")
            for s_index, sentence in enumerate(sentences):
                if not sentence.get("ja") or not sentence.get("en"):
                    raise ValueError(
                        f"{path.name}: paragraph {p_index + 1} sentence {s_index + 1} needs ja and en"
                    )
        articles.append(article)
    articles.sort(key=lambda a: a["date"], reverse=True)
    return articles


def build(cfg):
    # Keep dist itself; only swap its contents (safe if a process holds dist as cwd).
    config.DIST_DIR.mkdir(parents=True, exist_ok=True)
    for child in config.DIST_DIR.iterdir():
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()

    pages = {}        # path -> html (every page, for link checking)
    indexable = set()  # paths for the sitemap (noindex excluded)

    def emit(path, html, noindex=False):
        html = study_guides.add_links(path, html, articles, cfg["lang"])
        pages[path] = html
        if not noindex:
            indexable.add(path)
        rel = "index.html" if path == "/" else path.lstrip("/")
        if path.endswith("/"):
            rel = path.lstrip("/") + "index.html"
        write_page(rel, html)

    # --- data ---
    vocab_data = {k: data_loader.load_vocab(k) for k in config.VOCAB_SETS}
    counts = {k: len(v) for k, v in vocab_data.items()}
    articles = load_articles()
    long_readings = load_reading_articles()

    # --- vocabulary (grid + light JSON; grids are noindex) ---
    emit("/vocab/", vocab_tpl.render_vocab_home(cfg, counts, vocab_data))
    data_dir = config.DIST_DIR / "static" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    for set_key, words in vocab_data.items():
        emit(vocab_tpl.set_url(set_key),
             vocab_tpl.render_trainer(cfg, set_key, words), noindex=True)
        (data_dir / f"{config.VOCAB_SETS[set_key]['slug']}.json").write_text(
            json.dumps(vocab_tpl.build_json(set_key, words),
                       ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8")

    # Load both published sets before rendering their answer-only cross-links.
    problems = data_loader.load_quiz_problems()
    reading_problems = data_loader.load_reading_problems()
    quiz_to_reading, reading_to_quiz = practice_links.match_practices(problems, reading_problems)

    # --- grammar quiz (indexable; one page per problem) ---
    if problems:
        emit("/quiz/", quiz_tpl.render_index(cfg, problems))
        for level_key in config.QUIZ_LEVELS:
            if any(p["level"] == level_key for p in problems):
                emit(f"/quiz/level/{level_key}/",
                     quiz_tpl.render_level(cfg, problems, level_key))
        for slug in config.QUIZ_CATEGORIES:
            if any(p["category"] == slug for p in problems):
                emit(f"/quiz/category/{slug}/",
                     quiz_tpl.render_category(cfg, problems, slug))
        for i in range(len(problems)):
            emit(quiz_tpl.problem_url(problems[i]),
                 quiz_tpl.render_problem(cfg, problems, i,
                                         related_reading_id=quiz_to_reading.get(problems[i]["id"])))

    # --- Japanese reading practice (public answers only; Kindle holds explanations) ---
    if reading_problems:
        emit("/reading/", reading_tpl.render_index(cfg, reading_problems))
        categories = []
        for p in reading_problems:
            if p["category"] not in categories:
                categories.append(p["category"])
        for category in categories:
            emit(reading_tpl.category_url(category), reading_tpl.render_category(cfg, reading_problems, category))
        for i in range(len(reading_problems)):
            emit(reading_tpl.problem_url(reading_problems[i]),
                 reading_tpl.render_problem(cfg, reading_problems, i,
                                            related_quiz_id=reading_to_quiz.get(reading_problems[i]["id"])))

    # --- long-form Japanese reading (separate from one-sentence training) ---
    if long_readings:
        emit("/reading/articles/", reading_articles_tpl.render_index(cfg, long_readings))
        for i, article in enumerate(long_readings):
            prev_article = long_readings[i - 1] if i > 0 else None
            next_article = long_readings[i + 1] if i < len(long_readings) - 1 else None
            emit(
                reading_articles_tpl.article_url(article),
                reading_articles_tpl.render_article(cfg, article, prev_article, next_article),
            )

    # --- blog (optional) ---
    if articles:
        emit("/blog/", blog_tpl.render_index(cfg, articles))
        # 記事末の「Keep reading」は同カテゴリを優先し、足りなければ新しい順で補う
        for a in articles:
            others = [b for b in articles if b["slug"] != a["slug"]]
            same = [b for b in others if b.get("category")
                    and b["category"] == a.get("category")]
            related = (same + [b for b in others if b not in same])[:3]
            emit(blog_tpl.article_url(a), blog_tpl.render_article(cfg, a, related))
        cats = {}
        for a in articles:
            if a.get("category"):
                cats.setdefault(a["category"], []).append(a)
        for cat, arts in sorted(cats.items()):
            emit(blog_tpl.category_url(cat),
                 blog_tpl.render_category(cfg, cat, arts, articles))

    # --- dedicated search acquisition channel: practical fandom guides ---
    fan_guides = fans_tpl.load_guides(config.CONTENT_DIR / "fans")
    if fan_guides:
        emit("/fans/", fans_tpl.render_index(cfg, fan_guides))
        for guide in fan_guides:
            emit(fans_tpl.url(guide), fans_tpl.render_guide(cfg, guide, fan_guides))

    # --- static pages ---
    emit("/", pages_tpl.render_home(cfg, counts=counts, articles=articles, reading_problems=reading_problems))
    emit("/about/", pages_tpl.render_about(cfg))
    emit("/books/", pages_tpl.render_books(cfg))
    emit(pages_tpl.ONOMATOPOEIA_BOOK_PATH, pages_tpl.render_onomatopoeia_book(cfg))
    emit(pages_tpl.ANIME_BOOK_PATH, pages_tpl.render_anime_book(cfg))
    emit(pages_tpl.COLLOCATIONS_BOOK_PATH, pages_tpl.render_collocations_book(cfg))
    emit(pages_tpl.COLLOCATIONS_SAMPLE_PATH, pages_tpl.render_collocations_sample(cfg))
    emit(pages_tpl.KINDLE_BONUS_PATH, pages_tpl.render_kindle_bonus(cfg), noindex=True)
    emit(pages_tpl.ONOMATOPOEIA_BONUS_PATH, pages_tpl.render_onomatopoeia_bonus(cfg), noindex=True)
    emit(pages_tpl.ANIME_BONUS_PATH, pages_tpl.render_anime_bonus(cfg), noindex=True)
    emit(pages_tpl.COLLOCATIONS_BONUS_PATH, pages_tpl.render_collocations_bonus(cfg), noindex=True)
    emit("/privacy/", pages_tpl.render_privacy(cfg))
    write_page("404.html", pages_tpl.render_404(cfg))

    # --- static assets ---
    # Public library includes sitemap routes and explicitly allowed public trainers.
    emit("/word-search/", word_search_tpl.render(cfg), noindex=True)
    emit("/library/", library_tpl.render(cfg, pages, indexable))

    static_src = config.SITE_DIR / "static"
    shutil.copytree(static_src, config.DIST_DIR / "static", dirs_exist_ok=True)
    sw_source = (static_src / "sw.js").read_text(encoding="utf-8")
    write_page("sw.js", sw_source.replace("__BUILD_VERSION__", cfg["build_version"]))
    write_page("version.json", json.dumps(
        {"version": cfg["build_version"]}, separators=(",", ":")) + "\n")

    # --- Anki decks (built by scripts/build_anki.py) ---
    anki_dir = config.ROOT / "anki"
    if anki_dir.is_dir():
        downloads = config.DIST_DIR / "downloads"
        downloads.mkdir(parents=True, exist_ok=True)
        for f in anki_dir.glob("*.csv"):
            shutil.copy2(f, downloads / f.name)

    study_guides.validate(indexable)

    # --- sitemap (noindex excluded) / robots / _headers ---
    lastmod = {blog_tpl.article_url(a): a.get("updated", a["date"]) for a in articles}
    lastmod.update({reading_articles_tpl.article_url(a): a["date"] for a in long_readings})
    lastmod["/quiz/category/verb-forms/"] = "2026-12-28"
    lastmod.update({f"/reading/category/{slug}/": "2026-12-28"
                    for slug in ("particles", "verb-forms", "te-form", "conditionals",
                                 "giving-receiving", "passive-causative", "keigo")})
    urls = "\n".join(
        f"  <url><loc>{cfg['base_url']}{path}</loc>"
        + (f"<lastmod>{lastmod[path]}</lastmod>" if path in lastmod else "")
        + "</url>"
        for path in sorted(indexable))
    write_page("sitemap.xml",
               '<?xml version="1.0" encoding="UTF-8"?>\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
               f"{urls}\n</urlset>\n")
    write_page("robots.txt",
               f"User-agent: *\nAllow: /\n\nSitemap: {cfg['base_url']}/sitemap.xml\n")
    write_page("_headers", """/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN

/static/*
  Cache-Control: public, max-age=86400

/sw.js
  Cache-Control: no-cache, no-store, must-revalidate
  Service-Worker-Allowed: /

/version.json
  Cache-Control: no-cache, no-store, must-revalidate

/downloads/*
  X-Robots-Tag: noindex
  Cache-Control: public, max-age=86400
  Content-Disposition: attachment
""")

    return pages


HREF_RE = re.compile(r'(?:href|src)="(/[^"]*)"')


def check_links(pages):
    """Verify that internal links point to files that exist."""
    broken = []
    for path, html in pages.items():
        for link in set(HREF_RE.findall(html)):
            link = link.split("#")[0].split("?")[0]
            if not link:
                continue
            if link in pages:
                continue
            target = config.DIST_DIR / link.lstrip("/")
            if link.endswith("/"):
                target = target / "index.html"
            if not target.is_file():
                broken.append(f"{path} -> {link}")
    return broken


def main():
    cfg = config.load_config()
    cfg["build_version"] = build_version()
    pages = build(cfg)
    broken = check_links(pages)
    # Verify the static book destination and every reading answer link.
    books = pages.get("/books/", "")
    if books.count('id="book-reading"') != 1:
        broken.append("/books/ -> missing or duplicate #book-reading")
    for path, html in pages.items():
        if re.fullmatch(r"/reading/\d+/", path) and 'href="/books/#book-reading"' not in html:
            broken.append(f"{path} -> missing matching reading book navigation")
        for slug in re.findall(r'href="/books/#book-([^"]+)"', html):
            if books.count(f'id="book-{slug}"') != 1:
                broken.append(f"{path} -> /books/#book-{slug}")
    # Verify category-local next links against the source order, including each
    # category's final question and non-contiguous categories in the full list.
    reading_problems = data_loader.load_reading_problems()
    reading_groups = {}
    for p in reading_problems:
        reading_groups.setdefault(p["category"], []).append(p)
    for group in reading_groups.values():
        for i, p in enumerate(group):
            path = reading_tpl.problem_url(p)
            html = pages.get(path, "")
            expected = [reading_tpl.problem_url(group[i + 1])] if i + 1 < len(group) else []
            actual = re.findall(r'data-category-next href="([^"]+)"', html)
            if actual != expected:
                broken.append(f"{path} -> wrong category continuation: {actual}")
            if f"Question {i + 1} of {len(group)} in this category." not in html:
                broken.append(f"{path} -> wrong category position")
            if f'href="{reading_tpl.category_url(p["category"])}">All questions in this category</a>' not in html:
                broken.append(f"{path} -> missing category review")
    print(f"generated {len(pages) + 1} pages -> {config.DIST_DIR}")  # +1 = 404.html
    if broken:
        print("BROKEN LINKS:")
        for b in sorted(broken):
            print(" ", b)
        sys.exit(1)
    print("link check: OK")


if __name__ == "__main__":
    main()
