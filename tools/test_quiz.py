#!/usr/bin/env python3
"""Automated tests for the quiz page (docs/index.html) and the study pages.

Runs the built page in a headless Chromium browser and checks the quiz logic and screens.
Needs Playwright:  pip install playwright && python3 -m playwright install chromium
Run after building:  python3 tools/build.py && python3 tools/test_quiz.py
Exit code 0 means every test passed.
"""
import json, re, sys, traceback
from pathlib import Path
from urllib.parse import unquote
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
QUIZ = (DOCS / "index.html").as_uri()
GUIDE = (DOCS / "study-guide.html").as_uri()
CHEAT = (DOCS / "cheat-sheet.html").as_uri()
MOCK = json.loads((ROOT / "tools" / "mock-test.json").read_text())

TESTS = []
def test(fn): TESTS.append(fn); return fn

class Ctx:
    """A fresh browser context (empty local storage) with a page on the quiz."""
    def __init__(self, browser, width=390, height=844, scheme="light"):
        self.context = browser.new_context(viewport={"width": width, "height": height}, color_scheme=scheme)
        self.page = self.context.new_page()
        self.errors = []
        self.page.on("pageerror", lambda e: self.errors.append(str(e)))
        self.page.on("console", lambda m: self.errors.append(m.text) if m.type == "error" else None)
        # mailto links: record and stop them instead of leaving the page
        self.page.add_init_script("""
          window.__mailto = [];
          document.addEventListener('click', e => { const a = e.target.closest && e.target.closest('a[href^="mailto:"]');
            if (a) { window.__mailto.push(a.href); e.preventDefault(); } }, true);""")
        self.goto()
    def goto(self, url=QUIZ): self.page.goto(url); self.page.wait_for_load_state("load")
    def js(self, code, arg=None): return self.page.evaluate(code, arg) if arg is not None else self.page.evaluate(code)
    def seed(self, **items):
        """Write c3q.* keys into local storage and reload."""
        for k, v in items.items(): self.js("([k, v]) => localStorage.setItem('c3q.' + k, JSON.stringify(v))", [k, v])
        self.page.reload(); self.page.wait_for_load_state("load")
    def stored(self, k): return self.js("k => JSON.parse(localStorage.getItem('c3q.' + k))", k)
    def answer(self, right=True):
        """Answer the current question right or wrong by clicking an option."""
        self.js("""right => { const q = run.list[run.i];
          const o = right ? q.ans : [0,1,2,3].find(i => i !== q.ans);
          document.querySelector('.opt[data-o="' + o + '"]').click(); }""", right)
    def close(self):
        errs = [e for e in self.errors if "favicon" not in e]
        self.context.close()
        assert not errs, "page errors: " + "; ".join(errs[:3])

def all_right_stats(ctx, share=1.0, skip_chapter=None, wrong_chapter=None):
    """Stats with one question per topic group answered right (for `share` of the groups)."""
    return ctx.js("""([share, skip, wrong]) => { const s = {}, used = new Set(); let i = 0;
      const groups = [...new Set(DATA.questions.map(q => q.group))], keep = new Set(groups.slice(0, Math.ceil(groups.length * share)));
      for (const q of DATA.questions) { if (used.has(q.group) || !keep.has(q.group) || q.ch === skip) continue; used.add(q.group);
        s[q.id] = q.ch === wrong ? { r: 0, w: 1, last: 0 } : { r: 1, w: 0, last: 1 }; }
      return s; }""", [share, skip_chapter, wrong_chapter])

# ---------------------------------------------------------------- page and data
@test
def loads_without_errors(b):
    c = Ctx(b)
    assert c.page.inner_text("#ver").startswith(c.js("VERSION")), "version not shown"
    assert re.fullmatch(r"v1\.1\.\d+", c.js("VERSION")), "version not in the 1.1.x range"
    assert c.js("DATA.questions.length") == 489
    c.close()

@test
def question_data_is_sound(b):
    c = Ctx(b)
    bad = c.js("""() => DATA.questions.filter(q => !q.id || q.opts.length !== 4 || !(q.ans >= 0 && q.ans < 4)
        || new Set(q.opts).size !== 4 || !q.why || !q.page || !q.topic || !q.tid || !(q.ch in DATA.chapters)).map(q => q.id)""")
    assert not bad, f"bad questions: {bad[:5]}"
    dup = c.js("() => { const s = new Set(), d = []; DATA.questions.forEach(q => s.has(q.id) ? d.push(q.id) : s.add(q.id)); return d; }")
    assert not dup, f"duplicate IDs: {dup}"
    missing = c.js("() => DATA.questions.filter(q => q.img && !DATA.pics[q.img]).map(q => q.id)")
    assert not missing, f"missing pictures: {missing}"
    c.close()

@test
def every_topic_link_has_a_guide_section(b):
    c = Ctx(b)
    tids = set(c.js("() => DATA.questions.map(q => q.tid)"))
    guide = (DOCS / "study-guide.html").read_text()
    ids = set(re.findall(r'class="sub" id="([^"]+)"', guide))
    assert tids <= ids, f"links with no section: {sorted(tids - ids)[:5]}"
    c.close()

@test
def guide_section_is_highlighted(b):
    c = Ctx(b)
    tid = c.js("DATA.questions[0].tid")
    c.goto(GUIDE + "#" + tid)
    style = c.js("id => getComputedStyle(document.getElementById(id)).outlineStyle", tid)
    assert style == "solid", "linked section not highlighted"
    c.close()

# ---------------------------------------------------------------- menu and home
@test
def menu_has_four_tabs(b):
    c = Ctx(b)
    tabs = c.js("() => [...document.querySelectorAll('#tabs button')].map(x => x.dataset.tab)")
    assert tabs == ["home", "study", "mock", "progress"], tabs
    for t in tabs:
        c.page.click(f"#tabs button[data-tab={t}]")
        assert c.js("tab") == t
    c.close()

@test
def study_tab_links_every_chapter(b):
    c = Ctx(b)
    c.page.click("#tabs button[data-tab=study]")
    links = c.js("() => [...document.querySelectorAll('#app a')].map(a => a.getAttribute('href').replace(SITE, ''))")
    guide, sheet = (DOCS / "study-guide.html").read_text(), (DOCS / "cheat-sheet.html").read_text()
    chs = c.js("Object.keys(DATA.chapters)")
    for page, text in (("study-guide.html", guide), ("cheat-sheet.html", sheet)):
        assert page in links, f"no link to {page}"
        ids = [l.split("#")[1] for l in links if l.startswith(page + "#")]
        assert len(ids) == len(chs), f"{page}: {len(ids)} chapter links for {len(chs)} chapters"
        for i in ids: assert f'id="{i}"' in text, f"{page} has no section {i}"
    c.close()

@test
def chapter_rows_link_to_guide(b):
    c = Ctx(b)
    c.seed(stats=all_right_stats(c, 0.5))
    hrefs = c.js("() => [...document.querySelectorAll('.chread')].map(a => a.getAttribute('href').replace(SITE, ''))")
    assert hrefs and all(h.startswith("study-guide.html#ch-") for h in hrefs), hrefs
    c.close()

@test
def first_visit_points_to_study_material(b):
    c = Ctx(b)
    html = c.page.inner_html("#app")
    assert "cheat-sheet.html" in html and "study-guide.html" in html, "welcome has no study links"
    c.page.click("#toStudy")
    assert c.js("tab") == "study"
    c.seed(stats=all_right_stats(c, 0.2))
    assert not c.page.query_selector("#toStudy"), "welcome should hide after the first session"
    c.close()

@test
def chapters_listed_in_order(b):
    c = Ctx(b)
    assert c.js("chKeys") == ["1", "2", "3", "4", "5", "7", "8-9", "10", "11"], c.js("chKeys")
    c.page.click("#gear")
    boxes = c.js("() => [...document.querySelectorAll('#rep input[type=checkbox]')].map(x => x.value)")
    assert boxes == c.js("chKeys"), boxes
    c.close()

@test
def site_icons_on_every_page(b):
    for page in ("index.html", "study-guide.html", "cheat-sheet.html"):
        html = (DOCS / page).read_text()
        for f in ("icon.svg", "favicon-32.png", "apple-touch-icon.png", "manifest.webmanifest"):
            assert f'href="{f}"' in html, f"{page} does not link {f}"
    for f in ("icon.svg", "favicon-32.png", "apple-touch-icon.png", "icon-192.png", "icon-512.png", "manifest.webmanifest"):
        assert (DOCS / f).exists(), f"docs/{f} missing"
    m = json.loads((DOCS / "manifest.webmanifest").read_text())
    for i in m["icons"]: assert (DOCS / i["src"]).exists(), i["src"]

@test
def home_order(b):
    c = Ctx(b)
    c.seed(stats=all_right_stats(c, 0.2))
    html = c.page.inner_html("#app")
    order = [html.find(x) for x in ['Your path to the mock test', 'id="study"', 'id="gear"', 'Today', '<h2>Chapters', 'Mock test locked', '<h2>Study</h2>']]
    assert -1 not in order and order == sorted(order), f"home order wrong: {order}"
    c.close()

@test
def fresh_start(b):
    c = Ctx(b)
    assert c.page.query_selector("#mock") is None, "mock test should be locked on a fresh start"
    assert "Mock test locked" in c.page.inner_text("#app")
    assert "25 questions · all chapters" in c.page.inner_text("#study")
    assert c.page.query_selector("#pweak").is_disabled() and c.page.query_selector("#pflag").is_disabled()
    c.close()

# ---------------------------------------------------------------- settings popup
@test
def settings_popup_saves(b):
    c = Ctx(b)
    c.page.click("#gear")
    assert c.page.query_selector("#rep .repcard") is not None
    c.page.click("#snone"); c.page.check('#rep input[value="3"]'); c.page.click('#scount button[data-n="10"]')
    c.page.click("#ssave")
    assert c.page.query_selector("#rep") is None, "popup should close after Save"
    assert c.stored("settings") == {"chapters": ["3"], "count": 10}
    assert "10 questions · Ch 3" in c.page.inner_text("#study")
    c.page.reload()
    assert "10 questions · Ch 3" in c.page.inner_text("#study"), "settings not kept after reload"
    c.close()

@test
def settings_popup_x_discards(b):
    c = Ctx(b)
    c.page.click("#gear"); c.page.click("#snone"); c.page.click('#scount button[data-n="50"]')
    c.page.click("#rclose")
    assert c.page.query_selector("#rep") is None
    assert c.js("settings.count") == 25 and len(c.js("settings.chapters")) == len(c.js("chKeys"))
    c.page.click("#gear"); c.page.mouse.click(195, 20)   # tap the dimmed strip above the popup
    assert c.page.query_selector("#rep") is None, "tapping outside should close"
    c.close()

@test
def settings_need_a_chapter(b):
    c = Ctx(b)
    c.page.click("#gear"); c.page.click("#snone"); c.page.click("#ssave")
    assert c.page.query_selector("#rep") is not None, "popup closed with no chapter"
    assert "at least one chapter" in c.page.inner_text("#serr")
    c.close()

@test
def settings_start_session(b):
    c = Ctx(b)
    c.page.click("#gear"); c.page.click("#snone"); c.page.check('#rep input[value="5"]'); c.page.check('#rep input[value="7"]')
    c.page.click('#scount button[data-n="50"]'); c.page.click("#sstart")
    info = c.js("() => ({ n: run.total, chs: [...new Set(run.list.map(q => q.ch))], groups: new Set(run.list.map(q => q.group)).size })")
    assert info["n"] == 50 and set(info["chs"]) <= {"5", "7"} and info["groups"] == 50, info
    c.close()

@test
def chapters_link_opens_settings(b):
    c = Ctx(b)
    c.page.click("#toSettings")
    assert c.page.query_selector("#sh") is not None
    c.close()

@test
def old_settings_are_cleaned(b):
    c = Ctx(b)
    c.seed(settings={"chapters": ["3", "nope"], "count": 0, "oneVariant": False, "fresh": True})
    assert c.js("settings") == {"chapters": ["3"], "count": 25}
    c.seed(settings={"chapters": [], "count": 100})
    assert c.js("settings.chapters.length") == c.js("chKeys.length") and c.js("settings.count") == 100
    c.close()

# ---------------------------------------------------------------- study session
@test
def session_new_topics_first_with_weak_spots(b):
    c = Ctx(b)
    stats = c.js("""() => { const s = {}; DATA.questions.filter(q => q.ch === '3').slice(0, 30).forEach((q, i) => s[q.id] = i < 12 ? {r:0,w:1,last:0} : {r:1,w:0,last:1}); return s; }""")
    c.seed(stats=stats, settings={"chapters": ["3"], "count": 25})
    r = c.js("""() => { const l = studySession(); const tried = new Set(DATA.questions.filter(q => stats[q.id]).map(q => q.group));
       return { n: l.length, weak: l.filter(q => stats[q.id] && stats[q.id].last === 0).length,
                fresh: l.filter(q => !tried.has(q.group)).length, groups: new Set(l.map(q => q.group)).size,
                chs: [...new Set(l.map(q => q.ch))] }; }""")
    assert r["n"] == 25 and r["groups"] == 25 and r["chs"] == ["3"], r
    assert r["weak"] == 5 and r["fresh"] == 20, f"expected 5 weak + 20 new, got {r}"
    c.close()

@test
def session_after_every_topic_is_seen(b):
    c = Ctx(b)
    stats = c.js("""() => { const s = {}; DATA.questions.filter(q => q.ch === '1').forEach((q, i) => s[q.id] = i < 3 ? {r:0,w:2,last:0} : {r:1,w:0,last:1}); return s; }""")
    c.seed(stats=stats, settings={"chapters": ["1"], "count": 10})
    r = c.js("""() => { const l = studySession(); return { n: l.length, weak: l.filter(q => stats[q.id].last === 0).length,
       groups: new Set(l.map(q => q.group)).size }; }""")
    weak_groups = c.js("() => new Set(DATA.questions.filter(q => q.ch === '1' && stats[q.id] && stats[q.id].last === 0).map(q => q.group)).size")
    assert r["n"] == 10 and r["groups"] == 10 and r["weak"] == weak_groups, r
    c.close()

@test
def session_smaller_than_count(b):
    c = Ctx(b)
    c.seed(settings={"chapters": ["1"], "count": 100})
    n, groups = c.js("() => { const l = studySession(); return [l.length, new Set(DATA.questions.filter(q => q.ch === '1').map(q => q.group)).size]; }")
    assert n == groups, f"session of {n}, chapter has {groups} topics"
    c.close()

# ---------------------------------------------------------------- answering, results, resume
@test
def full_session_flow(b):
    c = Ctx(b)
    c.page.click("#gear"); c.page.click('#scount button[data-n="10"]'); c.page.click("#ssave")
    c.page.click("#study")
    assert c.js("document.body.classList.contains('inquiz')"), "menu should hide during a quiz"
    for i in range(10):
        assert c.page.query_selector(".topicbox") is not None, "topic should show in practice"
        c.answer(right=i % 2 == 0)
        assert c.page.query_selector("#report") is not None, "Report button missing"
        c.page.click("#next")
    assert c.page.query_selector(".ring") is not None, "results page not shown"
    assert c.js("daily[today()]") == 10
    h = c.stored("hist")[-1]
    assert (h["r"], h["d"], h["m"]) == (5, 10, 0), h
    assert len([k for k, v in c.stored("stats").items() if v["last"] == 0]) == 5
    assert c.page.inner_text("#again") == "New session"
    c.page.click("#again"); assert c.js("run.total") == 10 and c.js("run.mock") is False
    c.close()

@test
def resume_after_reload(b):
    c = Ctx(b)
    c.page.click("#study"); c.answer(True); c.page.click("#next"); c.answer(False); c.page.click("#next")
    ids = c.js("run.list.map(q => q.id)")
    c.page.reload()
    assert "Question 3 of 25" in c.page.inner_text("#app")
    c.page.click("#resume")
    assert c.js("run.list.map(q => q.id)") == ids and c.js("run.right") == 1 and len(c.js("run.missed")) == 1
    c.close()

@test
def skip_flag_and_keys(b):
    c = Ctx(b)
    c.page.click("#study")
    first = c.js("run.list[0].id")
    c.page.keyboard.press("s"); assert c.js("run.list[run.list.length - 1].id") == first, "skip didn't move the question to the end"
    q = c.js("run.list[run.i].id")
    c.page.keyboard.press("f"); assert q in c.stored("flags")
    c.page.keyboard.press("f"); assert q not in c.stored("flags")
    c.page.keyboard.press("a"); assert c.js("phase") == "fb"
    c.page.keyboard.press("Enter"); assert c.js("phase") == "ask" and c.js("run.i") == 1
    c.page.click("#study") if c.page.query_selector("#study") else None
    c.close()

@test
def keys_ignored_while_popup_open(b):
    c = Ctx(b)
    c.page.click("#study"); c.answer(False)
    c.page.click("#report"); c.page.keyboard.press("Enter")
    assert c.js("phase") == "fb" and c.js("run.i") == 0, "Enter moved on while the report popup was open"
    c.close()

@test
def weak_spots_and_flags(b):
    c = Ctx(b)
    ids = c.js("DATA.questions.slice(0, 3).map(q => q.id)")
    c.seed(stats={ids[0]: {"r": 0, "w": 1, "last": 0}, ids[1]: {"r": 1, "w": 1, "last": 1}}, flags=[ids[2]])
    assert c.page.inner_text("#pweak b") == "1" and c.page.inner_text("#pflag b") == "1"
    c.page.click("#pweak"); assert c.js("run.list.map(q => q.id)") == [ids[0]]
    c.answer(True); c.page.click("#next")
    c.page.click("#quit"); assert c.page.query_selector("#pweak").is_disabled(), "weak spot should drop off once answered right"
    c.close()

@test
def renamed_ids_keep_progress(b):
    c = Ctx(b)
    ren = c.js("DATA.renamed")
    if ren:
        old, new = next(iter(ren.items()))
        c.seed(stats={old: {"r": 3, "w": 0, "last": 1}}, flags=[old])
        assert c.js("id => stats[id] && flags.has(id)", new), "progress not copied to the renamed question"
    c.close()

@test
def clear_data(b):
    c = Ctx(b)
    c.seed(stats=all_right_stats(c, 0.1), daily={c.js("today()"): 20}, hist=[{"t": 1, "p": 50, "r": 5, "d": 10, "m": 0}])
    c.page.click("#tabs button[data-tab=progress]")
    c.page.click("#clear"); c.page.click("#clear")
    assert c.stored("stats") == {} and c.stored("daily") == {} and c.stored("hist") == []
    c.close()

# ---------------------------------------------------------------- readiness and mock test
@test
def readiness_rules(b):
    c = Ctx(b)
    assert c.js("readiness().ready") is False
    c.seed(stats=all_right_stats(c, 1.0)); assert c.js("readiness().ready") is True, c.js("readiness().steps")
    assert c.page.query_selector("#mock") is not None, "Start button missing when ready"
    c.seed(stats=all_right_stats(c, 0.6)); r = c.js("readiness()")
    assert not r["ready"] and not r["steps"][0]["done"], "60% of topics should not unlock"
    c.seed(stats=all_right_stats(c, 1.0, wrong_chapter="7")); r = c.js("readiness()")
    assert not r["ready"] and not r["steps"][2]["done"] and any("Ch 7" in x for x in r["blockers"]), r["blockers"]
    c.seed(stats=all_right_stats(c, 1.0, skip_chapter="4")); r = c.js("readiness()")
    assert not r["ready"] and any("Ch 4" in x and "tried" in x for x in r["blockers"]), r["blockers"]
    c.close()

@test
def readiness_threshold_edges(b):
    c = Ctx(b)
    need = c.js("Math.ceil(READY.topics * ALL_GROUPS.size)")
    assert need == 318, need
    s = all_right_stats(c, 1.0)
    # exactly 80% overall right: mark 20% of tried questions wrong, spread over chapters so each stays >= 70%
    ids = sorted(s); wrong = ids[::5]
    for k in wrong: s[k] = {"r": 0, "w": 1, "last": 0}
    c.seed(stats=s); r = c.js("readiness()")
    assert r["steps"][1]["done"], f"80% overall should pass: {r['steps'][1]}"
    c.close()

@test
def mock_locked_redirects(b):
    c = Ctx(b)
    c.js("startMock()")
    assert c.js("tab") == "mock" and c.js("run") is None, "locked mock test started"
    assert "Mock test locked" in c.page.inner_text("#app")
    c.close()

@test
def mock_pool_follows_the_mix(b):
    c = Ctx(b)
    for _ in range(5):
        pool = c.js("() => buildMockPool().map(q => ({ ch: q.ch, g: q.group, lv: q.level }))")
        assert len(pool) == MOCK.get("size", 35) == 35
        assert len({p["g"] for p in pool}) == 35, "duplicate topic in mock test"
        for ch, rule in MOCK["chapters"].items():
            got = [p for p in pool if p["ch"] == ch]
            assert len(got) == rule["count"], f"chapter {ch}: {len(got)} vs {rule['count']}"
            if rule.get("levels"): assert all(p["lv"] in rule["levels"] for p in got), f"chapter {ch} levels"
    c.close()

@test
def mock_test_flow(b):
    c = Ctx(b)
    c.seed(stats=all_right_stats(c, 1.0))
    c.page.click("#mock")
    assert c.js("run.mock") and c.js("run.total") == 35
    assert c.page.query_selector(".topicbox") is None, "topic shown in mock test"
    c.answer(False)
    assert c.page.query_selector(".opt.ok, .opt.bad, #report") is None, "feedback shown in mock test"
    c.page.click("#next")
    c.page.click("#quit"); assert c.page.query_selector(".ring") is None, "first tap should ask to confirm"
    c.page.click("#quit")
    h = c.stored("hist")[-1]
    assert (h["m"], h["d"], h["r"]) == (1, 35, 0), h
    assert "Not yet" in c.page.inner_text("#app")
    c.close()

@test
def mock_results_when_locked_again(b):
    c = Ctx(b)
    c.seed(stats=all_right_stats(c, 1.0))
    c.page.click("#mock")
    # scores drop below the bar during the test: the results page must not offer a new mock test
    for i in range(35):
        if i == 34: c.js("stats = {}")
        c.answer(False); c.page.click("#next")
    assert c.js("readiness().ready") is False
    assert c.page.inner_text("#again") == "Mock test locked"
    c.page.click("#again"); assert c.js("tab") == "mock" and c.js("phase") == ""
    c.close()

# ---------------------------------------------------------------- daily goal and streak
@test
def streak_counting(b):
    c = Ctx(b)
    day = lambda n: c.js("n => { const d = new Date(); d.setDate(d.getDate() - n); return d.toLocaleDateString('en-CA'); }", n)
    c.seed(daily={day(1): 50, day(2): 60, day(3): 50, day(5): 80})
    assert c.js("streak()") == 3, "3 days in a row before today"
    c.seed(daily={day(0): 50, day(1): 50})
    assert c.js("streak()") == 2, "today counts once the goal is reached"
    c.seed(daily={day(0): 10, day(1): 50})
    assert c.js("streak()") == 1, "today not reached yet: still 1"
    c.seed(daily={day(2): 50})
    assert c.js("streak()") == 0, "a missed day breaks the streak"
    assert "50 more questions" in c.page.inner_text("#app")
    c.close()

@test
def daily_keeps_60_days(b):
    c = Ctx(b)
    old = {f"2025-01-{d:02d}": 5 for d in range(1, 29)}
    old.update({f"2025-02-{d:02d}": 5 for d in range(1, 29)}); old.update({f"2025-03-{d:02d}": 5 for d in range(1, 29)})
    c.seed(daily=old)
    c.js("countToday()")
    assert len(c.stored("daily")) == 60
    c.close()

# ---------------------------------------------------------------- reports and feedback (email only)
@test
def report_by_email(b):
    c = Ctx(b)
    c.page.click("#study"); c.answer(False); c.page.click("#report")
    assert c.page.query_selector("#rsend") is None and "github" not in c.page.inner_html("#rep").lower(), "GitHub option still there"
    qid = c.js("run.list[run.i].id")
    c.page.select_option("#rtype", index=2); c.page.fill("#rwhat", "Two options say the same thing")
    href = unquote(c.page.get_attribute("#rmail", "href"))
    assert href.startswith("mailto:shoeshineman.debug@gmail.com?subject=Quiz report: Question " + qid), href[:100]
    assert "Two options say the same thing" in href and "<- answer in the quiz" in href and c.js("VERSION") in href
    c.page.click("#rmail"); c.page.wait_for_timeout(300)
    assert c.js("window.__mailto.length") == 1
    assert c.page.query_selector("#rep") is None, "popup should close after sending"
    assert "email app" in c.page.inner_text("#toast")
    c.close()

@test
def report_copy_fallback(b):
    c = Ctx(b)
    c.page.click("#study"); c.answer(True); c.page.click("#report"); c.page.fill("#rwhat", "check this")
    c.js("Object.defineProperty(navigator, 'clipboard', { value: { writeText: () => Promise.reject(new Error('no')) } })")
    c.page.click("#rcopy")
    val = c.page.input_value("#rep textarea.copybox")
    assert "check this" in val and "Question ID:" in val, "fallback box doesn't hold the whole report"
    c.close()

@test
def feedback_by_email(b):
    c = Ctx(b)
    c.page.click("#fbbtn")
    assert c.page.is_visible("#fsteps")
    c.page.fill("#fwhat", "The gear button is hard to find"); c.page.fill("#fsteps", "1. Open\n2. Look")
    href = unquote(c.page.get_attribute("#rmail", "href"))
    assert "subject=Quiz feedback: [Bug] The gear button is hard to find" in href and "1. Open" in href and "from the home screen" in href
    c.page.click('#ftype button[data-t="Question"]')
    assert not c.page.is_visible("#fsteps"), "steps should only show for bugs"
    href = unquote(c.page.get_attribute("#rmail", "href"))
    assert "[Question]" in href and "Steps to make it happen again" not in href
    c.page.click("#rmail"); c.page.wait_for_timeout(300)
    assert c.page.query_selector("#rep") is None
    c.close()

@test
def feedback_from_study_pages(b):
    c = Ctx(b)
    for url, name in [(GUIDE, "study guide"), (CHEAT, "cheat sheet")]:
        c.goto(url); c.page.click("footer.fbk a"); c.page.wait_for_selector("#fh")
        assert "from the " + name in c.page.inner_text(".qline"), name
        assert "#feedback" not in c.page.url, "hash should be removed"
    c.close()

@test
def report_link_before_answering(b):
    c = Ctx(b)
    c.page.click("#study")
    assert c.page.is_visible("#qrep"), "report link missing before answering"
    c.page.click("#qrep"); assert c.page.query_selector("#rh") is not None
    href = unquote(c.page.get_attribute("#rmail", "href"))
    assert "<- answer in the quiz" in href and "Topic:" in href
    c.page.click("#rclose"); assert c.js("phase") == "ask" and c.js("run.i") == 0, "reporting changed the quiz"
    c.answer(True)
    assert c.page.query_selector("#qrep") is None and c.page.query_selector("#report") is not None, "after answering, only the full Report button"
    c.close()

@test
def report_link_in_mock_hides_answer(b):
    c = Ctx(b)
    c.seed(stats=all_right_stats(c, 1.0))
    c.page.click("#mock")
    q = c.js("({ id: run.list[0].id, topic: run.list[0].topic })")
    c.page.click("#qrep")
    assert q["topic"] not in c.page.inner_text("#rep"), "topic shown in the mock test report"
    c.page.fill("#rwhat", "unclear")
    href = unquote(c.page.get_attribute("#rmail", "href"))
    assert q["id"] in href and "Sent during a mock test" in href
    assert "<- answer in the quiz" not in href and "Topic:" not in href and "Guide page:" not in href, "mock report reveals the answer"
    c.page.click("#rclose"); c.answer(False)
    assert c.page.is_visible("#qrep"), "report link should stay after answering in the mock test"
    c.page.click("#rclose") if c.page.query_selector("#rep") else None
    c.close()

@test
def start_session_button(b):
    c = Ctx(b)
    txt = c.page.inner_text("#study")
    assert txt.startswith("Start session") and "25 questions · all chapters" in txt, txt
    assert c.page.query_selector("#study").bounding_box()["height"] >= 80
    c.close()

# ---------------------------------------------------------------- layout
@test
def no_sideways_scrolling(b):
    for w, h in [(360, 740), (390, 844), (1280, 900)]:
        for scheme in ["light", "dark"]:
            c = Ctx(b, w, h, scheme)
            c.seed(stats=all_right_stats(c, 0.5))
            def check(where):
                over = c.js("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                assert over <= 0, f"{w}px {scheme}: {where} scrolls sideways by {over}px"
            check("home")
            c.page.click("#gear"); check("settings"); c.page.click("#rclose")
            c.page.click("#fbbtn"); check("feedback"); c.page.click("#rclose")
            for t in ["study", "mock", "progress"]: c.page.click(f"#tabs button[data-tab={t}]"); check(t)
            c.page.click("#tabs button[data-tab=home]"); c.page.click("#study"); c.answer(False); check("question")
            c.page.click("#report"); check("report"); c.page.click("#rclose")
            c.page.click("#quit"); check("results")
            c.close()

@test
def pictures_render(b):
    c = Ctx(b)
    ids = c.js("DATA.questions.filter(q => q.img).map(q => q.id)")
    for qid in ids[:40]:
        c.js("id => begin([byId[id]])", qid)
        box = c.page.query_selector(".pic svg").bounding_box()
        assert box and box["width"] > 20 and box["height"] > 20, f"{qid} picture not drawn"
    c.close()

def main():
    only = sys.argv[1:]
    failed = 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for t in TESTS:
            if only and t.__name__ not in only: continue
            try:
                t(browser); print(f"  ok    {t.__name__}")
            except Exception as e:
                failed += 1
                print(f"  FAIL  {t.__name__}: {e}")
                if "-v" in only: traceback.print_exc()
        browser.close()
    n = len([t for t in TESTS if not only or t.__name__ in only])
    print(f"\n{n - failed} of {n} tests passed")
    sys.exit(1 if failed else 0)

if __name__ == "__main__":
    main()
