"""Browser acceptance checks for the static public site; no production calls."""
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "browser-review"
OUT.mkdir(exist_ok=True)
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

def inspect(page, path, label):
    response = page.goto(path, wait_until="domcontentloaded")
    assert response and response.ok, (path, response.status if response else None)
    page.locator("main").wait_for()
    page.evaluate("document.fonts.ready")
    page.screenshot(path=str(OUT / (label + ".png")), full_page=False)
    width = page.evaluate("({scroll:document.documentElement.scrollWidth, viewport:document.documentElement.clientWidth})")
    assert width["scroll"] <= width["viewport"] + 2, (label, width)

def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT / "dist")))
    Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    urls = ET.parse(ROOT / "dist" / "sitemap.xml").findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")
    articles = [urlsplit(x.text).path for x in urls if x.text and urlsplit(x.text).path.startswith("/blog/") and urlsplit(x.text).path.count("/") == 3]
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for width, height, theme in [(390,844,"light"),(1440,1000,"light"),(390,844,"dark")]:
                name=f"{width}-{theme}"
                context=browser.new_context(viewport={"width":width,"height":height}, color_scheme=theme, reduced_motion="reduce")
                # The local acceptance test never needs remote fonts, analytics or external destinations.
                context.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base+"/") else route.abort())
                page=context.new_page()
                inspect(page,base+"/","home-"+name)
                lesson=page.locator(".kg-lesson details")
                assert lesson.count() == 1
                lesson.locator("summary").click()
                assert lesson.get_attribute("open") is not None
                assert lesson.locator("p").is_visible()
                assert page.locator(".kg-facts a").count() == 3
                lesson.locator("summary").click()
                question=page.locator(".kg-lesson>a").get_attribute("href")
                if width==390:
                    toggle=page.locator(".menu-toggle")
                    toggle.click()
                    assert page.locator("#main-nav").is_visible()
                    toggle.click()
                    assert not page.locator("#main-nav").is_visible()
                inspect(page,base+"/library/","library-"+name)
                search=page.locator("#kl-search")
                search.wait_for(state="visible")
                first=page.locator(".kl-item a strong").first.text_content().strip()
                search.fill(first)
                assert page.locator(".kl-item:not([hidden])").count()>0
                search.fill("zzzz_no_match_0837")
                assert page.locator(".kl-item:not([hidden])").count()==0
                page.locator("#kl-clear").click()
                assert page.locator(".kl-item:not([hidden])").count()>0
                inspect(page,base+"/vocab/","practice-"+name)
                word=page.locator(".ks-word").first
                word.locator("summary").click()
                assert word.get_attribute("open") is not None
                assert word.locator("p").is_visible()
                word.locator("summary").click()
                assert word.get_attribute("open") is None
                inspect(page,base+question,"question-"+name)
                quiz=page.locator(".quiz")
                answer=quiz.locator(".answer-panel")
                assert not answer.is_visible()
                if quiz.get_attribute("data-quiz") is not None:
                    choices=quiz.locator(".choice")
                    correct=int(quiz.get_attribute("data-answer"))
                    choices.nth(correct).click()
                    assert "correct" in choices.nth(correct).get_attribute("class")
                    assert answer.is_visible()
                    quiz.locator(".quiz-retry").click()
                    assert not answer.is_visible()
                    assert choices.nth(correct).is_enabled()
                else:
                    reveal=quiz.locator("[data-reveal]")
                    reveal.click()
                    assert answer.is_visible()
                    reveal.click()
                    assert not answer.is_visible()
                inspect(page,base+"/vocab/n5/","deck-"+name)
                cell=page.locator(".fc-cell").first
                cell.wait_for(state="visible")
                cell.click()
                assert "flipped" in cell.get_attribute("class")
                cell.click()
                assert "flipped" not in cell.get_attribute("class")
                page.screenshot(path=str(OUT / ("deck-loaded-"+name+".png")))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                inspect(page,base+"/word-search/","word-search-"+name)
                assert page.locator('meta[name="robots"]').get_attribute("content").startswith("noindex")
                assert "adult" not in page.locator("#kw-app").get_attribute("data-decks")
                page.locator("#kw-query").fill("学校")
                page.locator("#kw-app button").click()
                hit=page.locator(".kw-results a").first
                hit.wait_for(state="visible")
                assert "#w" in hit.get_attribute("href")
                hit.click()
                page.locator(".fc-cell.target").wait_for(state="visible")
                inspect(page,base+"/books/","books-"+name)
                assert page.locator(".kg-choose-grid a").count() >= 3
                covers=page.locator(".kg-shelf img")
                assert covers.count() == page.locator(".kg-shelf .kg-choose-grid a").count()
                for cover in covers.all():
                    cover.scroll_into_view_if_needed()
                    cover.evaluate("(img)=>img.decode()")
                    assert cover.evaluate("(img)=>img.naturalWidth > 0")
                if articles:
                    inspect(page,base+articles[0],"article-"+name)
                    toc=page.locator(".ke-toc details")
                    if toc.count():
                        assert (toc.get_attribute("open") is not None) == (width >= 940)
                        if width < 940:
                            toc.locator("summary").click()
                            assert toc.get_attribute("open") is not None
                    for link in page.locator(".ke-toc a").all():
                        href=link.get_attribute("href")
                        assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",href),href
                inspect(page,base+"/blog/daijoubu-meaning/","seo-guide-"+name)
                assert "/blog/daijoubu-meaning/" in articles
                diagram=page.locator(".kw-concept")
                assert diagram.count()==1
                assert diagram.locator(".kw-diagram-row").count()==3
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                page.screenshot(path=str(OUT / ("seo-guide-diagram-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                assert page.locator(".article-body table").count()>=3
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is not None
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                for link in page.locator(".ke-toc a").all():
                    href=link.get_attribute("href")
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",href),href
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-guide-exercise-"+name+".png")))
                inspect(page,base+"/blog/japanese-word-for-shadow/","seo-next-"+name)
                assert "/blog/japanese-word-for-shadow/" in articles
                diagram=page.locator(".kw-concept")
                assert diagram.count()==1 and diagram.locator(".kw-diagram-row").count()==3
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-word-for-shadow.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-word-for-shadow.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-next-exercise-"+name+".png")))
                inspect(page,base+"/blog/doki-doki-waku-waku-meaning/","seo-third-"+name)
                assert "/blog/doki-doki-waku-waku-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/doki-doki-waku-waku-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/doki-doki-waku-waku-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-third-exercise-"+name+".png")))
                inspect(page,base+"/blog/omae-anta-kimi-anata-meaning/","seo-fourth-"+name)
                assert "/blog/omae-anta-kimi-anata-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/omae-anta-kimi-anata-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/omae-anta-kimi-anata-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-fourth-exercise-"+name+".png")))
                inspect(page,base+"/blog/gachikoi-yumejoshi-doutan-kyohi-meaning/","seo-fifth-"+name)
                assert "/blog/gachikoi-yumejoshi-doutan-kyohi-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/gachikoi-yumejoshi-doutan-kyohi-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/gachikoi-yumejoshi-doutan-kyohi-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-fifth-exercise-"+name+".png")))
                inspect(page,base+"/blog/sugoi-sasuga-meaning/","seo-sixth-"+name)
                assert "/blog/sugoi-sasuga-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/sugoi-sasuga-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/sugoi-sasuga-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-sixth-exercise-"+name+".png")))
                inspect(page,base+"/blog/manga-sound-effects-list/","seo-seventh-"+name)
                assert "/blog/manga-sound-effects-list/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/manga-sound-effects-list.png" in og
                assert page.request.get(base+"/static/og/blog/manga-sound-effects-list.png").ok
                panel=page.locator('svg[aria-label^="Three original line-art panels"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-seventh-panel-"+name+".png")))
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-seventh-exercise-"+name+".png")))
                inspect(page,base+"/blog/japanese-word-for-demon/","seo-eighth-"+name)
                assert "/blog/japanese-word-for-demon/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-word-for-demon.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-word-for-demon.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-eighth-exercise-"+name+".png")))
                inspect(page,base+"/blog/japanese-word-for-silence/","seo-ninth-"+name)
                assert "/blog/japanese-word-for-silence/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-word-for-silence.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-word-for-silence.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-ninth-exercise-"+name+".png")))
                inspect(page,base+"/blog/japanese-word-for-dusk/","seo-tenth-"+name)
                assert "/blog/japanese-word-for-dusk/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                panel=page.locator('svg[aria-label^="Original timeline illustration"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-tenth-panel-"+name+".png")))
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-word-for-dusk.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-word-for-dusk.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-tenth-exercise-"+name+".png")))
                inspect(page,base+"/blog/oshi-oshikatsu-meaning/","seo-eleventh-"+name)
                assert "/blog/oshi-oshikatsu-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original fan preference diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-eleventh-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/oshi-oshikatsu-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/oshi-oshikatsu-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-eleventh-exercise-"+name+".png")))
                inspect(page,base+"/blog/doujin-meaning/","seo-twelfth-"+name)
                assert "/blog/doujin-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original fictional doujin event catalogue"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-twelfth-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/doujin-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/doujin-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-twelfth-exercise-"+name+".png")))
                inspect(page,base+"/blog/yabai-meaning/","seo-thirteenth-"+name)
                assert "/blog/yabai-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original two-panel dialogue"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-thirteenth-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/yabai-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/yabai-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-thirteenth-exercise-"+name+".png")))
                inspect(page,base+"/blog/nande-meaning/","seo-fourteenth-"+name)
                assert "/blog/nande-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original dialogue panels contrasting a question"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-fourteenth-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/nande-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/nande-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-fourteenth-exercise-"+name+".png")))
                inspect(page,base+"/blog/chotto-matte-meaning/","seo-fifteenth-"+name)
                assert "/blog/chotto-matte-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original three-panel dialogue illustration"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-fifteenth-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/chotto-matte-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/chotto-matte-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-fifteenth-exercise-"+name+".png")))
                inspect(page,base+"/blog/fujoshi-meaning/","seo-sixteenth-"+name)
                assert "/blog/fujoshi-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original three-profile diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-sixteenth-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/fujoshi-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/fujoshi-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-sixteenth-exercise-"+name+".png")))
                inspect(page,base+"/blog/shouganai-meaning/","seo-seventeenth-"+name)
                assert "/blog/shouganai-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original three-scene diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-seventeenth-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/shouganai-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/shouganai-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-seventeenth-exercise-"+name+".png")))
                inspect(page,base+"/blog/wakaranai-shiranai-meaning/","seo-eighteenth-"+name)
                assert "/blog/wakaranai-shiranai-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original two-scene illustration"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-eighteenth-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/wakaranai-shiranai-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/wakaranai-shiranai-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-eighteenth-exercise-"+name+".png")))
                inspect(page,base+"/blog/mendokusai-muzukashii-meaning/","seo-nineteenth-"+name)
                assert "/blog/mendokusai-muzukashii-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original two-by-two matrix"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-nineteenth-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/mendokusai-muzukashii-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/mendokusai-muzukashii-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-nineteenth-exercise-"+name+".png")))
                inspect(page,base+"/blog/hontou-ni-uso-meaning/","seo-twentieth-"+name)
                assert "/blog/hontou-ni-uso-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original three-response diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-twentieth-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/hontou-ni-uso-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/hontou-ni-uso-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-twentieth-exercise-"+name+".png")))
                inspect(page,base+"/blog/kira-kira-pika-pika-meaning/","seo-kira-kira-pika-pika-meaning-"+name)
                assert "/blog/kira-kira-pika-pika-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original sparkle-and-polish diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-kira-kira-pika-pika-meaning-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/kira-kira-pika-pika-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/kira-kira-pika-pika-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-kira-kira-pika-pika-meaning-exercise-"+name+".png")))
                inspect(page,base+"/blog/senpai-vs-sensei/","seo-senpai-vs-sensei-"+name)
                assert "/blog/senpai-vs-sensei/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original relationship map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-senpai-vs-sensei-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/senpai-vs-sensei.png" in og
                assert page.request.get(base+"/static/og/blog/senpai-vs-sensei.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-senpai-vs-sensei-exercise-"+name+".png")))
                inspect(page,base+"/blog/ore-boku-atashi-watashi/","seo-ore-boku-atashi-watashi-"+name)
                assert "/blog/ore-boku-atashi-watashi/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original first-person register diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-ore-boku-atashi-watashi-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/ore-boku-atashi-watashi.png" in og
                assert page.request.get(base+"/static/og/blog/ore-boku-atashi-watashi.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-ore-boku-atashi-watashi-exercise-"+name+".png")))
                inspect(page,base+"/blog/hai-un-meaning-japanese/","seo-hai-un-meaning-japanese-"+name)
                assert "/blog/hai-un-meaning-japanese/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original reply-function diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-hai-un-meaning-japanese-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/hai-un-meaning-japanese.png" in og
                assert page.request.get(base+"/static/og/blog/hai-un-meaning-japanese.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-hai-un-meaning-japanese-exercise-"+name+".png")))
                inspect(page,base+"/blog/fuwafuwa-sarasara-meaning/","seo-fuwafuwa-sarasara-meaning-"+name)
                assert "/blog/fuwafuwa-sarasara-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original texture comparison diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-fuwafuwa-sarasara-meaning-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/fuwafuwa-sarasara-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/fuwafuwa-sarasara-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-fuwafuwa-sarasara-meaning-exercise-"+name+".png")))
                inspect(page,base+"/blog/japanese-word-for-void/","seo-japanese-word-for-void-"+name)
                assert "/blog/japanese-word-for-void/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original void vocabulary map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-void-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-word-for-void.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-word-for-void.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-void-exercise-"+name+".png")))
                inspect(page,base+"/blog/japanese-word-for-fate/","seo-japanese-word-for-fate-"+name)
                assert "/blog/japanese-word-for-fate/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original fate perspective diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-fate-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-word-for-fate.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-word-for-fate.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-fate-exercise-"+name+".png")))
                inspect(page,base+"/blog/goro-goro-meaning/","seo-goro-goro-meaning-"+name)
                assert "/blog/goro-goro-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original goro goro scene map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-goro-goro-meaning-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/goro-goro-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/goro-goro-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-goro-goro-meaning-exercise-"+name+".png")))
                inspect(page,base+"/blog/paku-paku-meaning/","seo-paku-paku-meaning-"+name)
                assert "/blog/paku-paku-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original paku paku motion diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-paku-paku-meaning-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/paku-paku-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/paku-paku-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-paku-paku-meaning-exercise-"+name+".png")))
                inspect(page,base+"/blog/sou-desu-ne-sou-ka-meaning/","seo-sou-desu-ne-sou-ka-meaning-"+name)
                assert "/blog/sou-desu-ne-sou-ka-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original sou response map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-sou-desu-ne-sou-ka-meaning-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/sou-desu-ne-sou-ka-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/sou-desu-ne-sou-ka-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-sou-desu-ne-sou-ka-meaning-exercise-"+name+".png")))
                inspect(page,base+"/blog/japanese-word-for-nightmare/","seo-japanese-word-for-nightmare-"+name)
                assert "/blog/japanese-word-for-nightmare/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original nightmare context diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-nightmare-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-word-for-nightmare.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-word-for-nightmare.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-nightmare-exercise-"+name+".png")))
                inspect(page,base+"/blog/japanese-word-for-chaos/","seo-japanese-word-for-chaos-"+name)
                assert "/blog/japanese-word-for-chaos/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original chaos context diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-chaos-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-word-for-chaos.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-word-for-chaos.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-chaos-exercise-"+name+".png")))
                inspect(page,base+"/blog/japanese-word-for-curse/","seo-japanese-word-for-curse-"+name)
                assert "/blog/japanese-word-for-curse/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original curse context diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-curse-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-word-for-curse.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-word-for-curse.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-curse-exercise-"+name+".png")))
                inspect(page,base+"/blog/japanese-word-for-black/","seo-japanese-word-for-black-"+name)
                assert "/blog/japanese-word-for-black/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original black color context diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-black-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-word-for-black.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-word-for-black.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-black-exercise-"+name+".png")))
                inspect(page,base+"/blog/ni-vs-de-japanese/","seo-ni-vs-de-japanese-"+name)
                assert "/blog/ni-vs-de-japanese/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original ni de location map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-ni-vs-de-japanese-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/ni-vs-de-japanese.png" in og
                assert page.request.get(base+"/static/og/blog/ni-vs-de-japanese.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-ni-vs-de-japanese-exercise-"+name+".png")))
                inspect(page,base+"/blog/japanese-transitive-intransitive-verbs/","seo-japanese-transitive-intransitive-verbs-"+name)
                assert "/blog/japanese-transitive-intransitive-verbs/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original transitive intransitive event map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-japanese-transitive-intransitive-verbs-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-transitive-intransitive-verbs.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-transitive-intransitive-verbs.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-japanese-transitive-intransitive-verbs-exercise-"+name+".png")))
                inspect(page,base+"/blog/japanese-particle-quiz/","seo-japanese-particle-quiz-"+name)
                assert "/blog/japanese-particle-quiz/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original particle relation map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-japanese-particle-quiz-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-particle-quiz.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-particle-quiz.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-japanese-particle-quiz-exercise-"+name+".png")))
                inspect(page,base+"/blog/japanese-word-for-fallen-angel/","seo-japanese-word-for-fallen-angel-"+name)
                assert "/blog/japanese-word-for-fallen-angel/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original fallen angel meaning map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-fallen-angel-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-word-for-fallen-angel.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-word-for-fallen-angel.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-fallen-angel-exercise-"+name+".png")))
                inspect(page,base+"/blog/japanese-word-for-illusion/","seo-japanese-word-for-illusion-"+name)
                assert "/blog/japanese-word-for-illusion/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original illusion context map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-illusion-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-word-for-illusion.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-word-for-illusion.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-illusion-exercise-"+name+".png")))
                inspect(page,base+"/blog/maji-de-meaning/","seo-maji-de-meaning-"+name)
                assert "/blog/maji-de-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original maji de conversation diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-maji-de-meaning-panel-"+name+".png")))
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4),(".maji-cases details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p").first
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/maji-de-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/maji-de-meaning.png").ok
                inspect(page,base+"/blog/giri-giri-meaning/","seo-giri-giri-meaning-"+name)
                assert "/blog/giri-giri-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original girigiri timeline"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-giri-giri-meaning-panel-"+name+".png")))
                cases=page.locator(".girigiri-cases details")
                assert cases.count()==4
                for detail in cases.all():
                    answer=detail.locator("p").first
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                    detail.locator("summary").click()
                    assert answer.is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p")
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/giri-giri-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/giri-giri-meaning.png").ok
                inspect(page,base+"/blog/japanese-word-for-ghost/","seo-japanese-word-for-ghost-"+name)
                assert "/blog/japanese-word-for-ghost/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original ghost vocabulary map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-ghost-panel-"+name+".png")))
                vocabulary=page.locator("table").filter(has=page.get_by_role("columnheader",name="Reading",exact=True))
                assert vocabulary.count()==1 and vocabulary.locator("tbody tr").count()==10
                cases=page.locator(".ghost-cases details")
                assert cases.count()==4
                for detail in cases.all():
                    answer=detail.locator("p").first
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                    detail.locator("summary").click()
                    assert answer.is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p")
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-word-for-ghost.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-word-for-ghost.png").ok
                inspect(page,base+"/blog/kimochi-warui-meaning/","seo-kimochi-warui-meaning-"+name)
                assert "/blog/kimochi-warui-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original kimochi warui context diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-kimochi-warui-meaning-panel-"+name+".png")))
                cases=page.locator(".kimochi-cases details")
                assert cases.count()==4
                for detail in cases.all():
                    answer=detail.locator("p").first
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                    detail.locator("summary").click()
                    assert answer.is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p")
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/kimochi-warui-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/kimochi-warui-meaning.png").ok
                inspect(page,base+"/blog/urusai-meaning/","seo-urusai-meaning-"+name)
                assert "/blog/urusai-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original urusai and damare comparison"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-urusai-meaning-panel-"+name+".png")))
                cases=page.locator(".urusai-replies details")
                assert cases.count()==4
                for detail in cases.all():
                    answer=detail.locator("p").first
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                    detail.locator("summary").click()
                    assert answer.is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p")
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/urusai-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/urusai-meaning.png").ok
                inspect(page,base+"/blog/otsukaresama-meaning/","seo-otsukaresama-meaning-"+name)
                assert "/blog/otsukaresama-meaning/" in articles
                situations=page.locator("table").filter(has=page.get_by_role("columnheader",name="English and use",exact=True))
                assert situations.count()==1 and situations.locator("tbody tr").count()==12
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original workplace greeting timeline"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-otsukaresama-meaning-panel-"+name+".png")))
                survey=page.locator("table").filter(has=page.get_by_role("columnheader",name="Reported choice (FY2024)",exact=True))
                assert survey.count()==1
                assert survey.locator("tbody tr").count()==3
                assert survey.locator("tbody tr").first.locator("td").all_text_contents()==["お疲れ様（でした）","77.1%","71.2%"]
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p")
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/otsukaresama-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/otsukaresama-meaning.png").ok
                inspect(page,base+"/blog/japanese-word-for-abyss/","seo-japanese-word-for-abyss-"+name)
                assert "/blog/japanese-word-for-abyss/" in articles
                vocabulary=page.locator("table").filter(has=page.get_by_role("columnheader",name="Reading",exact=True))
                assert vocabulary.count()==1 and vocabulary.locator("tbody tr").count()==9
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original abyss vocabulary cross-section"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-abyss-panel-"+name+".png")))
                marine=page.locator('svg[aria-label^="Original marine depth diagram"]')
                assert marine.count()==1 and marine.is_visible()
                assert marine.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                marine.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-abyss-marine-"+name+".png")))
                translation=page.locator("details").filter(has=page.locator("summary",has_text="Read the English translation and explanation"))
                assert translation.count()==1 and translation.locator("p").count()==2
                assert not translation.locator("p").first.is_visible()
                translation.locator("summary").click()
                assert all(p.is_visible() for p in translation.locator("p").all())
                translation.locator("summary").click()
                assert not translation.locator("p").first.is_visible()
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p")
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-word-for-abyss.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-word-for-abyss.png").ok
                inspect(page,base+"/blog/japanese-word-for-despair/","seo-japanese-word-for-despair-"+name)
                assert "/blog/japanese-word-for-despair/" in articles
                vocabulary=page.locator("table").filter(has=page.get_by_role("columnheader",name="Reading",exact=True))
                assert vocabulary.count()==1 and vocabulary.locator("tbody tr").count()==9
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original despair vocabulary map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-despair-panel-"+name+".png")))
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p")
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                translation=page.locator("details").filter(has=page.locator("summary",has_text="English translation and reading notes"))
                assert translation.count()==1 and translation.locator("p").count()==2
                assert not translation.locator("p").first.is_visible()
                translation.locator("summary").click()
                assert all(p.is_visible() for p in translation.locator("p").all())
                translation.locator("summary").click()
                assert not translation.locator("p").first.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-word-for-despair.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-word-for-despair.png").ok
                inspect(page,base+"/blog/japanese-word-for-dark-moon/","seo-japanese-word-for-dark-moon-"+name)
                assert "/blog/japanese-word-for-dark-moon/" in articles
                vocabulary=page.locator("table").filter(has=page.get_by_role("columnheader",name="Reading",exact=True))
                assert vocabulary.count()==1 and vocabulary.locator("tbody tr").count()==8
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                for label in ["Original new moon illumination diagram","Original lunar calendar vocabulary timeline"]:
                    panel=page.locator('svg[aria-label^="'+label+'"]')
                    assert panel.count()==1 and panel.is_visible()
                    assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                    panel.scroll_into_view_if_needed()
                    page.screenshot(path=str(OUT / ("seo-dark-moon-"+label.split()[1]+"-"+name+".png")))
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p")
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-word-for-dark-moon.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-word-for-dark-moon.png").ok
                inspect(page,base+"/blog/japanese-word-for-eternal/","seo-japanese-word-for-eternal-"+name)
                vocabulary=page.locator("table").filter(has=page.get_by_role("columnheader",name="Meaning and focus",exact=True))
                assert vocabulary.count()==1 and vocabulary.locator("tbody tr").count()==9
                assert "/blog/japanese-word-for-eternal/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original eternity vocabulary timeline"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-eternal-panel-"+name+".png")))
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p")
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-word-for-eternal.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-word-for-eternal.png").ok
                inspect(page,base+"/blog/japanese-word-for-eclipse/","seo-japanese-word-for-eclipse-"+name)
                assert "/blog/japanese-word-for-eclipse/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                for label in ["Original eclipse geometry diagram","Original solar eclipse appearance comparison","Original lunar eclipse shadow cross section"]:
                    panel=page.locator('svg[aria-label^="'+label+'"]')
                    assert panel.count()==1 and panel.is_visible()
                    assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                    panel.scroll_into_view_if_needed()
                    page.screenshot(path=str(OUT / ("seo-eclipse-"+label.split()[1]+"-"+name+".png")))
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p")
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                translation=page.locator("details").filter(has=page.locator("summary",has_text="Read the English translation and explanation"))
                assert translation.count()==1
                assert translation.locator("p").count()==2
                assert not translation.locator("p").first.is_visible()
                translation.locator("summary").click()
                assert all(p.is_visible() for p in translation.locator("p").all())
                translation.locator("summary").click()
                assert not translation.locator("p").first.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-word-for-eclipse.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-word-for-eclipse.png").ok
                inspect(page,base+"/blog/japanese-word-for-revenge/","seo-japanese-word-for-revenge-"+name)
                assert "/blog/japanese-word-for-revenge/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original revenge vocabulary goal map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-revenge-panel-"+name+".png")))
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p")
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-word-for-revenge.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-word-for-revenge.png").ok
                inspect(page,base+"/blog/niko-niko-meaning/","seo-niko-niko-meaning-"+name)
                assert "/blog/niko-niko-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original smile timeline comparison"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-niko-niko-meaning-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    answer=detail.locator("p")
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                    detail.locator("summary").click()
                    assert answer.is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                transfer=page.locator(".transfer-practice details")
                assert transfer.count()==4
                for detail in transfer.all():
                    answer=detail.locator("p")
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                    detail.locator("summary").click()
                    assert answer.is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/niko-niko-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/niko-niko-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-niko-niko-meaning-exercise-"+name+".png")))
                inspect(page,base+"/blog/japanese-word-for-destruction/","seo-japanese-word-for-destruction-"+name)
                assert "/blog/japanese-word-for-destruction/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original destruction outcome map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-destruction-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                transfer=page.locator("details").filter(has=page.locator("summary",has_text=__import__("re").compile(r"^[1-6]\. ")))
                assert transfer.count()==6
                for detail in transfer.all():
                    answer=detail.locator("p")
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                    detail.locator("summary").click()
                    assert answer.is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-word-for-destruction.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-word-for-destruction.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-japanese-word-for-destruction-exercise-"+name+".png")))
                inspect(page,base+"/blog/betsu-ni-meaning/","seo-twentyfirst-"+name)
                assert "/blog/betsu-ni-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original question-and-reply diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-twentyfirst-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/betsu-ni-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/betsu-ni-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-twentyfirst-exercise-"+name+".png")))
                inspect(page,base+"/blog/japanese-word-for-moonlight/","seo-twentysecond-"+name)
                assert "/blog/japanese-word-for-moonlight/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original moonlit landscape"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-twentysecond-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/japanese-word-for-moonlight.png" in og
                assert page.request.get(base+"/static/og/blog/japanese-word-for-moonlight.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-twentysecond-exercise-"+name+".png")))
                context.close()
            browser.close()
    finally:
        server.shutdown()
    print("Browser acceptance: home, library search, responsive navigation and article links OK")

if __name__ == "__main__":
    main()
