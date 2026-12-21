"""Browser tests of the site with real clicks and key presses, in Chromium, WebKit (Safari) and Firefox.

Run after "ltpgal build":  LTPGAL_UI=1 uv run python -m unittest tests.test_ui
LTPGAL_UI_BROWSERS=webkit limits the engines. Needs "uv run playwright install chromium webkit firefox" once.
"""
from __future__ import annotations

import functools
import http.server
import os
import threading
import unittest
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
ENABLED = os.environ.get("LTPGAL_UI") == "1" and (SITE / "index.html").exists()
ENGINES = os.environ.get("LTPGAL_UI_BROWSERS", "chromium,webkit,firefox").split(",")

STATE = """() => ({hash: location.hash, y: Math.round(scrollY), cards: document.querySelectorAll('#grid .card').length,
  open: [...document.querySelectorAll('dialog')].filter(d => d.open).map(d => d.id),
  summary: document.getElementById('summary').textContent})"""
ON_TOP = """sel => [...document.querySelectorAll(sel)].every(el => {
  const b = el.getBoundingClientRect(), e = document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2);
  return !!e && (e === el || el.contains(e)); })"""
RECT = "sel => { const b = document.querySelector(sel).getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; }"
# elements that stick out of the window (or of a dialog): those clipped on purpose by a box of theirs
# ("…" captions, scrolling panes) and the hidden filters panel do not count
OVERFLOW = """sel => {
  const root = sel ? document.querySelector(sel) : document.body;
  const R = sel ? root.getBoundingClientRect() : {left: 0, right: innerWidth};
  const name = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (typeof el.className === 'string' && el.className ? '.' + el.className.trim().split(/\\s+/)[0] : '');
  const out = [];
  for (const el of root.querySelectorAll('*')) {
    if (el.closest('svg') && el.tagName.toLowerCase() !== 'svg') continue;
    if (el.closest('#sidebar') && !document.body.classList.contains('filters-open') && document.body.classList.contains('filters-hidden')) continue;
    if (el.closest('#sidebar') && innerWidth <= 900 && !document.body.classList.contains('filters-open')) continue;
    const b = el.getBoundingClientRect();
    if (!b.width || !b.height || getComputedStyle(el).visibility === 'hidden') continue;
    if (b.left >= R.left - 1 && b.right <= R.right + 1) continue;
    let a = el.parentElement, clipped = false;
    for (; a && a !== root; a = a.parentElement) if (getComputedStyle(a).overflowX !== 'visible') { clipped = true; break; }
    if (!clipped) out.push(name(el));
  }
  for (const el of root.querySelectorAll('.d-side, .menu, .sh-bar, .toolbar, .top, .chips, .pal-row, .d-actions, .prompt-row, .saved-bar, .cmp-bar, .agent-body'))
    if (el.offsetParent !== null && el.scrollWidth > el.clientWidth + 1) out.push(name(el) + ' scrolls sideways');
  return [...new Set(out)];
}"""


def setUpModule():
    if not ENABLED:
        raise unittest.SkipTest("set LTPGAL_UI=1 and build the site first")
    global SERVER, BASE, PW
    from playwright.sync_api import sync_playwright
    handler = functools.partial(QuietHandler, directory=str(SITE))
    SERVER = QuietServer(("127.0.0.1", 0), handler)
    threading.Thread(target=SERVER.serve_forever, daemon=True).start()
    BASE = "http://127.0.0.1:%d/" % SERVER.server_address[1]
    PW = sync_playwright().start()


def tearDownModule():
    if ENABLED:
        SERVER.shutdown()
        PW.stop()


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class QuietServer(http.server.ThreadingHTTPServer):
    def handle_error(self, request, client_address):  # the browser closed a connection early
        pass


class UI:
    engine = "chromium"
    size = (1440, 900)

    @classmethod
    def setUpClass(cls):
        cls.browser = getattr(PW, cls.engine).launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()

    def setUp(self):
        self.ctx = self.browser.new_context(viewport={"width": self.size[0], "height": self.size[1]})
        self.pg = self.ctx.new_page()
        self.errors = []
        self.pg.on("pageerror", lambda e: self.errors.append(str(e)))
        self.pg.goto(BASE, wait_until="domcontentloaded")
        self.pg.wait_for_selector("#grid .card")
        self.pg.wait_for_timeout(300)

    def tearDown(self):
        self.ctx.close()
        self.assertEqual(self.errors, [], "errors in the page")

    # helpers
    def state(self):
        return self.pg.evaluate(STATE)

    def wait(self, ms=400):
        self.pg.wait_for_timeout(ms)

    def on_top(self, sel):
        return self.pg.evaluate(ON_TOP, sel)

    def rect(self, sel):
        return self.pg.evaluate(RECT, sel)

    def no_overflow(self):
        return self.pg.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")

    def overflowing(self, sel=None):
        return self.pg.evaluate(OVERFLOW, sel)

    def check_overflow_everywhere(self):
        self.assertEqual(self.overflowing(), [], "home")
        self.pg.click("#menu-btn")
        self.wait(300)
        self.assertEqual(self.overflowing(), [], "menu")
        self.pg.keyboard.press("Escape")
        self.open_card(0)
        for i in range(6):
            self.assertEqual(self.overflowing("#detail"), [], "figure %d" % i)
            tips = self.pg.locator("#detail [data-tip]")
            for k in range(tips.count()):
                tips.nth(k).hover()
                t = self.pg.evaluate("(() => { const b = document.querySelector('.tip').getBoundingClientRect(); return [b.left, b.right, innerWidth]; })()")
                self.assertTrue(t[0] >= 0 and t[1] <= t[2], "tooltip out of the window %s" % t)
            self.pg.keyboard.press("ArrowRight")
            self.wait(300)
        self.pg.keyboard.press("Escape")
        self.wait(400)
        self.pg.click("#random")
        self.wait(600)
        self.assertEqual(self.overflowing("#shuffle"), [], "random")
        self.pg.keyboard.press("Escape")
        self.wait(400)
        for i in range(2):
            card = self.pg.locator("#grid .card").nth(i)
            card.hover()
            card.locator(".qbtn.save").click()
        self.pg.click("#saved-toggle")
        self.wait(500)
        self.assertEqual(self.overflowing(), [], "saved")
        self.pg.locator('#saved-bar [data-export="compare"]').click()
        self.wait(700)
        self.assertEqual(self.overflowing("dialog.compare"), [], "compare")

    def open_card(self, n=0):
        self.pg.locator("#grid .card").nth(n).click()
        self.wait(600)
        self.assertEqual(self.state()["open"], ["detail"])


class Desktop(UI):
    def test_load(self):
        s = self.state()
        self.assertGreaterEqual(s["cards"], 24)
        self.assertRegex(s["summary"], r"[\d,]+ figures")
        self.assertEqual(self.pg.locator(".skeleton-card").count(), 0)
        self.assertTrue(self.no_overflow())

    def test_menu_is_above_the_page_and_its_items_work(self):
        for _ in range(3):
            self.pg.mouse.wheel(0, 300)
        self.pg.click("#menu-btn")
        self.wait()
        self.assertTrue(self.on_top("#menu .menu-item"))
        self.assertTrue(self.on_top("#menu .range"))
        for item, dialog in (("agent", "agent-dialog"), ("help", "help-dialog"), ("feeds", "feeds-dialog")):
            if self.pg.locator("#menu").is_hidden():
                self.pg.click("#menu-btn")
                self.wait()
            self.pg.locator('[data-m="%s"]' % item).click()
            self.wait()
            self.assertEqual(self.state()["open"], [dialog], item)
            self.pg.keyboard.press("Escape")
            self.wait()
            self.assertEqual(self.state()["open"], [], item)
        self.pg.click("#menu-btn")
        self.wait()
        self.pg.keyboard.press("Escape")
        self.wait()
        self.assertTrue(self.pg.locator("#menu").is_hidden())

    def test_figure_view(self):
        self.open_card(0)
        media, side, img = self.rect(".d-media"), self.rect(".d-side"), self.rect(".d-media img")
        self.assertLessEqual(media[2], side[0] + 1)                       # image left, details right
        self.assertTrue(media[0] - 1 <= img[0] and img[2] <= media[2] + 1 and media[1] - 1 <= img[1] and img[3] <= media[3] + 1)
        first = self.state()["hash"]
        self.pg.keyboard.press("ArrowRight")
        self.wait()
        self.assertNotEqual(self.state()["hash"], first)
        self.pg.keyboard.press("Escape")
        self.wait(600)
        s = self.state()
        self.assertEqual((s["open"], s["hash"]), ([], ""))

    def test_closing_a_figure_keeps_the_grid_and_the_scroll(self):
        for _ in range(12):
            self.pg.mouse.wheel(0, 900)
            self.wait(120)
        self.wait(500)
        before = self.state()
        self.assertGreater(before["cards"], 48)
        for how in ("escape", "button", "backdrop", "back"):
            cid = self.pg.evaluate("""() => [...document.querySelectorAll('#grid .card')].find(c => {
                const b = c.getBoundingClientRect(); return b.top > 80 && b.bottom < innerHeight; }).dataset.id""")
            self.pg.locator('#grid .card[data-id="%s"]' % cid).click()
            self.wait(600)
            if how == "escape":
                self.pg.keyboard.press("Escape")
            elif how == "button":
                self.pg.locator('#detail [aria-label="Close"]').first.click()
            elif how == "backdrop":
                self.pg.mouse.click(15, self.size[1] // 2)
            else:
                self.pg.go_back()
            self.wait(700)
            s = self.state()
            self.assertEqual(s["open"], [], how)
            self.assertEqual((s["cards"], s["y"]), (before["cards"], before["y"]), how)

    def test_keyword_from_a_figure_then_back(self):
        total = self.state()["summary"]
        self.open_card(0)
        self.pg.locator("#detail .chip").first.click()
        self.wait(600)
        s = self.state()
        self.assertEqual(s["open"], [])
        self.assertNotEqual(s["summary"], total)
        self.pg.go_back()
        self.wait(600)
        self.assertEqual(self.state()["open"], ["detail"])
        self.pg.keyboard.press("Escape")
        self.wait(600)
        s = self.state()
        self.assertEqual((s["open"], s["summary"]), ([], total))

    def test_search_suggestions_and_home(self):
        total = self.state()["summary"]
        self.pg.fill("#q", "mom")
        self.wait(500)
        self.assertTrue(self.pg.locator("#suggest .sg").first.is_visible())
        self.assertTrue(self.on_top("#suggest .sg"))
        self.pg.keyboard.press("Enter")
        self.wait(600)
        self.assertIn("=", self.state()["hash"])
        self.assertNotEqual(self.state()["summary"], total)
        self.pg.click("#home")
        self.wait(600)
        s = self.state()
        self.assertEqual((s["hash"], s["summary"]), ("", total))
        self.assertEqual(self.pg.input_value("#q"), "")

    def test_filters_panel(self):
        total = self.state()["summary"]
        self.pg.click("#toggle-filters")
        self.wait(400)
        self.assertTrue(self.pg.locator("#sidebar").is_visible())
        self.pg.locator('.fgroup[data-group="physics"] .fh').click()
        self.wait(400)
        self.pg.locator('.fgroup[data-group="physics"] .opt').first.click()
        self.wait(500)
        self.assertNotEqual(self.state()["summary"], total)
        self.assertGreater(self.pg.locator("#pills .pill").count(), 0)
        self.pg.click("#clear")
        self.wait(500)
        self.assertEqual(self.state()["summary"], total)

    def test_views(self):
        self.pg.locator('#views [data-view="map"]').click()
        self.wait(800)
        self.assertGreater(self.pg.locator(".viz .tick").count(), 4)
        self.pg.locator('#views [data-view="graph"]').click()
        self.wait(1200)
        self.assertGreater(self.pg.locator(".graph .node").count(), 20)
        self.pg.locator('#views [data-view="grid"]').click()
        self.wait(600)
        self.assertGreater(self.state()["cards"], 0)

    def test_random_figures_and_mosaic(self):
        self.pg.keyboard.press("r")
        self.wait(600)
        self.assertEqual(self.state()["open"], ["shuffle"])
        src = self.pg.locator(".sh-media img").get_attribute("src")
        self.pg.keyboard.press(" ")
        self.wait(500)
        self.assertNotEqual(self.pg.locator(".sh-media img").get_attribute("src"), src)
        img, box = self.rect(".sh-media img"), self.rect(".sh-media")
        self.assertTrue(box[0] <= img[0] and img[2] <= box[2] and box[1] <= img[1] and img[3] <= box[3])
        self.pg.keyboard.press("Enter")
        self.wait(600)
        self.assertEqual(sorted(self.state()["open"]), ["detail", "shuffle"])
        self.pg.keyboard.press("Escape")
        self.wait(600)
        self.assertEqual(self.state()["open"], ["shuffle"])
        self.pg.evaluate("() => { const s = document.getElementById('mosaic'); s.value = 4; s.dispatchEvent(new Event('input', {bubbles: true})); s.dispatchEvent(new Event('change', {bubbles: true})); }")
        self.wait(800)
        self.assertEqual(self.pg.locator(".mo-cell").count(), 16)
        self.pg.keyboard.press("Escape")
        self.wait(500)
        self.assertEqual(self.state()["open"], [])

    def test_save_and_compare(self):
        card = self.pg.locator("#grid .card").nth(0)
        card.hover()
        card.locator(".qbtn.save").click()
        self.wait(300)
        self.open_card(1)
        self.pg.keyboard.press("s")
        self.wait(300)
        self.pg.keyboard.press("Escape")
        self.wait(500)
        self.assertIn("2", self.pg.locator("#saved-toggle").inner_text())
        self.pg.click("#saved-toggle")
        self.wait(600)
        self.assertEqual(self.state()["cards"], 2)
        self.pg.locator('#saved-bar [data-export="compare"]').click()
        self.wait(800)
        self.assertEqual(self.pg.locator(".cmp-pane").count(), 2)
        self.pg.keyboard.press("Escape")
        self.wait(500)
        self.assertEqual(self.state()["open"], [])

    def test_columns_and_loading_more(self):
        self.pg.click("#menu-btn")
        self.wait()
        self.pg.evaluate("() => { const s = document.getElementById('cols'); s.value = 8; s.dispatchEvent(new Event('input', {bubbles: true})); }")
        self.wait(500)
        self.pg.keyboard.press("Escape")
        cols = self.pg.evaluate("getComputedStyle(document.getElementById('grid')).gridTemplateColumns.split(' ').length")
        self.assertEqual(cols, 8)
        n = self.state()["cards"]
        for _ in range(8):
            self.pg.mouse.wheel(0, 1500)
            self.wait(150)
        self.wait(600)
        self.assertGreater(self.state()["cards"], n)

    def test_dark_theme(self):
        self.pg.click("#menu-btn")
        self.wait()
        self.pg.locator('#menu [data-pick-theme="dark"]').click()
        self.wait()
        self.assertEqual(self.pg.evaluate("document.documentElement.dataset.theme"), "dark")

    def test_menu_items_work_with_a_chosen_theme(self):  # <html data-theme> once a theme is picked
        self.pg.evaluate("localStorage.setItem('ltp-theme', 'light')")
        self.pg.reload(wait_until="domcontentloaded")
        self.pg.wait_for_selector("#grid .card")
        for item, dialog in (("agent", "agent-dialog"), ("help", "help-dialog"), ("feeds", "feeds-dialog")):
            self.pg.click("#menu-btn")
            self.wait()
            self.pg.locator('[data-m="%s"]' % item).click()
            self.wait()
            self.assertEqual(self.state()["open"], [dialog], item)
            self.pg.keyboard.press("Escape")
            self.wait()

    def test_nothing_sticks_out(self):
        self.check_overflow_everywhere()

    def test_404_page(self):  # served by GitHub Pages for unknown paths
        self.pg.goto(BASE + "404.html", wait_until="domcontentloaded")
        self.assertGreater(self.pg.locator("a[href]").count(), 0)


class Phone(UI):
    size = (390, 844)

    def test_layout_fits(self):
        self.assertTrue(self.no_overflow())
        top = self.rect(".top")
        self.assertLessEqual(top[2], self.size[0] + 1)

    def test_filters_drawer(self):
        self.pg.click("#toggle-filters")
        self.wait(500)
        self.assertTrue(self.pg.evaluate("document.body.classList.contains('filters-open')"))
        self.assertTrue(self.pg.evaluate("(() => { const e = document.elementFromPoint(60, 20); return !!(e && e.closest('#sidebar')); })()"))
        self.pg.mouse.click(self.size[0] - 20, self.size[1] // 2)
        self.wait(500)
        self.assertFalse(self.pg.evaluate("document.body.classList.contains('filters-open')"))

    def test_figure_view_stacks(self):
        self.open_card(0)
        media, side = self.rect(".d-media"), self.rect(".d-side")
        self.assertLessEqual(media[3], side[1] + 1)
        self.pg.keyboard.press("Escape")
        self.wait(500)
        self.assertEqual(self.state()["open"], [])

    def test_nothing_sticks_out(self):
        self.check_overflow_everywhere()

    def test_random_bar_fits(self):
        self.pg.click("#random")
        self.wait(700)
        right = self.pg.evaluate("Math.max(...[...document.querySelectorAll('.sh-bar button, .sh-bar input')].map(e => e.getBoundingClientRect().right))")
        bar = self.rect(".sh-bar")
        self.assertLessEqual(right, bar[2] + 1)


for _engine in ENGINES:
    for _base in (Desktop, Phone):
        _name = _base.__name__ + _engine.capitalize()
        globals()[_name] = type(_name, (_base, unittest.TestCase), {"engine": _engine})
del _engine, _base, _name
