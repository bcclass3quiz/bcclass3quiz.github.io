#!/usr/bin/env python3
"""Build docs/index.html from the question file and the quiz template.

Usage: python3 tools/build.py
Reads  questions/ch*.txt (one file per chapter), tools/quiz-template.html, tools/renamed.json and tools/pics/*.svg
Writes docs/index.html (a single self-contained file, works offline).
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QDIR = ROOT / "questions"
TPL = ROOT / "tools" / "quiz-template.html"
OUT = ROOT / "docs" / "index.html"
MOCK = ROOT / "tools" / "mock-test.json"
PICS = ROOT / "tools" / "pics"
# old ID -> new ID for renamed questions; the quiz copies saved history across
RENAMED = json.loads((ROOT / "tools" / "renamed.json").read_text(encoding="utf-8"))["renamed"]

GUIDE = ROOT / "study-notes" / "study-guide.md"

def _slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")

def _plain(h):
    """A section heading without markup and without a trailing page note such as ' (p.134)'."""
    return re.sub(r"\s*\(p\.[^)]*\)\s*$", "", re.sub(r"<.*?>", "", h)).strip()

def guide_sections():
    """{chapter number: {section heading: anchor id}} from the ### headings of study-notes/study-guide.md."""
    out, ch = {}, None
    for ln in GUIDE.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^## Chapter (\d+)", ln)
        if m: ch = m.group(1); out[ch] = {}; continue
        m = re.match(r"^### (.+)$", ln)
        if m and ch:
            h = _plain(m.group(1))
            out[ch][h] = f"s-{ch}-{_slug(h)}"
    return out
GUIDE_SECTIONS = guide_sections()

CHAPTERS = {
    "1": "Getting your licence", "2": "Braking and stopping",
    "3": "Basic driving skills", "4": "Fuel-efficient driving",
    "5": "Trucks and trailers", "7": "Hours of service",
    "8-9": "Air brakes", "10": "Pre-trip inspections",
    "11": "Signs, signals and markings",
}
# which file each chapter's questions live in
CH_FILE = {"1": "ch01.txt", "2": "ch02.txt", "3": "ch03.txt", "4": "ch04.txt", "5": "ch05.txt",
           "7": "ch07.txt", "8-9": "ch08-09.txt", "10": "ch10.txt", "11": "ch11.txt"}
LEVELS = ("basic", "standard", "hard")   # difficulty, see questions/README.md
HEAD = re.compile(r"^\[(C(\d\d)-(\d+)([a-z]*))\]\s*Chapter ([\d-]+)\s*\|\s*Guide p\.(\d+)\s*\|\s*(.*)$")

def parse(files):
    """files: list of (file name, text). Returns (questions, list of problems)."""
    qs, cur, errors = [], None, []
    for fname, text in files:
        for n, raw in enumerate(text.splitlines(), 1):
            line = raw.strip()
            m = HEAD.match(line)
            if m:
                if cur: qs.append(cur)
                qid, chnum = m.group(1), int(m.group(2))
                ch = "8-9" if chnum in (8, 9) else str(chnum)
                cur = {"id": qid, "group": f"C{m.group(2)}-{m.group(3)}", "ch": ch,
                       "page": int(m.group(6)), "src": m.group(7), "opts": [], "line": f"{fname}:{n}", "file": fname}
                if m.group(5).isdigit() and int(m.group(5)) != chnum:
                    errors.append(f"{qid} ({fname}:{n}): header says Chapter {m.group(5)} but the ID says chapter {chnum}")
                if fname != CH_FILE[ch]:
                    errors.append(f"{qid} ({fname}:{n}): belongs in {CH_FILE[ch]}")
                continue
            if cur is None or not line:
                continue
            if line.startswith("Q:"): cur["q"] = line[2:].strip()
            elif re.match(r"^[A-D]\)", line): cur["opts"].append(line[2:].strip())
            elif line.startswith("ANSWER:"): cur["ans"] = "ABCD".index(line.split(":")[1].strip())
            elif line.startswith("WHY:"): cur["why"] = line[4:].strip()
            elif line.startswith("IMG:"): cur["img"] = line[4:].strip()
            elif line.startswith("LEVEL:"): cur["level"] = line[6:].strip()
            elif line.startswith("TOPIC:"): cur["topic"] = line[6:].strip()
            elif line.startswith("LINK:"): cur.setdefault("links", []).append(line[5:].strip())
            elif line.startswith("="): qs.append(cur); cur = None
        if cur: qs.append(cur); cur = None
    for q in qs:
        for k in ("q", "ans", "why"):
            if k not in q: errors.append(f"{q['id']} ({q['line']}): missing {k}")
        if q.get("level") not in LEVELS: errors.append(f"{q['id']} ({q['line']}): LEVEL must be one of {', '.join(LEVELS)}, not {q.get('level')!r}")
        chs = ("8", "9") if q["ch"] == "8-9" else (q["ch"],)
        hits = [(c, GUIDE_SECTIONS.get(c, {}).get(q.get("topic", ""))) for c in chs]
        hits = [h for h in hits if h[1]]
        if not q.get("topic"): errors.append(f"{q['id']} ({q['line']}): missing TOPIC (a section heading from study-notes/study-guide.md)")
        elif len(hits) != 1: errors.append(f"{q['id']} ({q['line']}): TOPIC {q['topic']!r} must match exactly one ### section of study-notes/study-guide.md for chapter {q['ch']}")
        else: q["tid"] = hits[0][1]
        if len(q["opts"]) != 4: errors.append(f"{q['id']} ({q['line']}): has {len(q['opts'])} options")
        if len(set(q["opts"])) != len(q["opts"]): errors.append(f"{q['id']} ({q['line']}): duplicate options")
        del q["line"], q["file"]
    ids = [q["id"] for q in qs]
    # LINK lines join groups: linked questions never appear in the same quiz.
    parent = {}
    def find(g):
        while parent.get(g, g) != g: g = parent[g]
        return g
    byid = {q["id"]: q for q in qs}
    for q in qs:
        for other in q.pop("links", []):
            if other not in byid: errors.append(f"{q['id']}: LINK to unknown ID {other}"); continue
            a, b = find(q["group"]), find(byid[other]["group"])
            if a != b: parent[max(a, b)] = min(a, b)
    for q in qs: q["group"] = find(q["group"])
    pics = {p.stem for p in PICS.glob("*.svg")}
    errors += [f"{q['id']}: no picture named {q['img']}" for q in qs if q.get("img") and q["img"] not in pics]
    errors += [f"duplicate id {i}" for i in set(ids) if ids.count(i) > 1]
    # Renamed IDs: an old ID must never come back, and every new ID must exist.
    for old, new in RENAMED.items():
        if old in byid: errors.append(f"{old} is listed as renamed in tools/renamed.json but still exists; never reuse an old ID")
        if new not in byid: errors.append(f"tools/renamed.json: {old} was renamed to {new}, but {new} doesn't exist")
    return qs, errors

def main():
    paths = sorted(QDIR.glob("ch*.txt"))
    stray = set(CH_FILE.values()) ^ {p.name for p in paths}
    if stray:
        print("Question files don't match the chapter list:", *sorted(stray), sep="\n  "); sys.exit(1)
    qs, errors = parse([(p.name, p.read_text(encoding="utf-8")) for p in paths])
    if errors:
        print("Problems in the question file:", *errors, sep="\n  "); sys.exit(1)
    mock = json.loads(MOCK.read_text(encoding="utf-8"))
    mock.pop("_about", None)
    merrs = []
    if set(mock["chapters"]) != set(CHAPTERS): merrs.append("mock-test.json chapters must match the chapter list exactly")
    if sum(c["count"] for c in mock["chapters"].values()) != mock["size"]:
        merrs.append(f"mock-test.json counts add up to {sum(c['count'] for c in mock['chapters'].values())}, not {mock['size']}")
    for ch, c in mock["chapters"].items():
        bad = [l for l in c.get("levels", []) if l not in LEVELS]
        if bad: merrs.append(f"mock-test.json chapter {ch}: unknown level {bad}")
        groups = {q["group"] for q in qs if q["ch"] == ch and q["level"] in c.get("levels", LEVELS)}
        if len(groups) < c["count"]: merrs.append(f"mock-test.json chapter {ch}: wants {c['count']} but only {len(groups)} topics qualify")
    if merrs:
        print("Problems in tools/mock-test.json:", *merrs, sep="\n  "); sys.exit(1)
    used = {q["img"] for q in qs if q.get("img")}
    pics = {p.stem: p.read_text(encoding="utf-8").strip() for p in sorted(PICS.glob("*.svg")) if p.stem in used}
    data = {"chapters": CHAPTERS, "notes": note_anchors(), "questions": qs, "pics": pics, "mock": mock, "renamed": RENAMED}
    html = TPL.read_text(encoding="utf-8").replace(
        "/*__DATA__*/null", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    import shutil   # site icons and app manifest (source in tools/icons/)
    for f in ("icon.svg", "favicon-32.png", "apple-touch-icon.png", "icon-192.png", "icon-512.png", "manifest.webmanifest"):
        shutil.copy(ROOT / "tools" / "icons" / f, OUT.parent / f)
    print(f"Built {OUT.relative_to(ROOT)}: {len(qs)} questions, {OUT.stat().st_size/1024:.0f} KB")

NOTES = ROOT / "study-notes"
def note_anchors():
    """Chapter key -> anchor id of that chapter on each study page, so the quiz can link to it."""
    out = {c: {} for c in CHAPTERS}
    for src, key, pat in (("study-guide.md", "guide", r"^## (Chapter (\d+): .+)$"),
                          ("quick-cheat-sheet.md", "sheet", r"^## ((\d+)\. .+)$")):
        for h, n in re.findall(pat, (NOTES / src).read_text(encoding="utf-8"), flags=re.M):
            ch = next((c for c in CHAPTERS if n in c.split("-")), None)
            if ch and key not in out[ch]: out[ch][key] = "ch-" + _slug(h.strip())
    missing = [f"{c} ({k})" for c in CHAPTERS for k in ("guide", "sheet") if k not in out[c]]
    if missing: sys.exit("study pages have no section for chapter " + ", ".join(missing))
    return out

NOTE_PAGES = {"quick-cheat-sheet.md": "cheat-sheet.html", "study-guide.md": "study-guide.html"}
NOTE_CSS = """
:root{--ink:#1d2733;--mute:#5f6b7a;--line:#e3e8ee;--acc:#0b63c4;--acc-soft:#e8f1fc;--bg:#f4f6f9;--card:#fff;--hl:#fff4d6}
@media (prefers-color-scheme:dark){:root{--ink:#e6ebf1;--mute:#9aa6b4;--line:#2b3440;--acc:#6db1f7;--acc-soft:#1b2a3c;--bg:#0f1318;--card:#181e26;--hl:#3a3218}}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:70px}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.top{position:sticky;top:0;z-index:5;background:var(--card);border-bottom:1px solid var(--line);backdrop-filter:blur(6px)}
.top .in{max-width:1180px;margin:0 auto;padding:10px 20px;display:flex;gap:18px;align-items:center;flex-wrap:wrap}
.top b{margin-right:auto;font-size:1rem}
@media (max-width:560px){.top b{display:none}.top .in{justify-content:space-between;gap:10px}}.top a{color:var(--mute);text-decoration:none;font-size:.95rem;padding:4px 0}
.top a.on{color:var(--acc);border-bottom:2px solid var(--acc)}
.hero{background:linear-gradient(135deg,#0b63c4,#0a3f7a);color:#fff}
.hero .in{max-width:1180px;margin:0 auto;padding:36px 20px 30px}
.hero h1{margin:0 0 6px;font-size:2rem;line-height:1.2}.hero p{margin:0;opacity:.9;max-width:60ch}
.wrap{max-width:1180px;margin:0 auto;padding:24px 20px 60px;display:grid;grid-template-columns:240px 1fr;gap:28px;align-items:start}
.toc{position:sticky;top:76px;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px;font-size:.92rem;max-height:calc(100vh - 100px);overflow:auto}
.toc h4{margin:0 0 8px;font-size:.78rem;letter-spacing:.06em;text-transform:uppercase;color:var(--mute)}
.toc ul{list-style:none;margin:0;padding:0}.toc li{margin:2px 0}
.toc a{display:block;padding:5px 8px;border-radius:8px;color:var(--ink);text-decoration:none}.toc a:hover{background:var(--acc-soft);color:var(--acc)}
article{min-width:0}
.intro,section.ch{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:22px 26px;margin-bottom:22px;box-shadow:0 1px 2px rgba(0,0,0,.04)}
.intro{border-left:5px solid var(--acc)}
section.ch h2{margin:0 0 12px;font-size:1.45rem;padding-bottom:10px;border-bottom:1px solid var(--line)}
h3{font-size:1.08rem;margin:1.6em 0 .5em;color:var(--acc)}
p{margin:.6em 0}strong{font-weight:650}
ul,ol{padding-left:1.3em;margin:.4em 0 .9em}li{margin:.3em 0}li::marker{color:var(--acc)}
li>ul{margin:.2em 0 .3em}
a{color:var(--acc)}hr{display:none}
table{border-collapse:separate;border-spacing:0;width:100%;margin:1em 0;font-size:.95rem;border:1px solid var(--line);border-radius:10px;overflow:hidden}
th,td{padding:9px 12px;text-align:left;vertical-align:top;border-bottom:1px solid var(--line)}
th{background:var(--acc-soft);font-weight:650}tr:last-child td{border-bottom:0}
.sub{border-radius:12px;scroll-margin-top:76px}
.sub:target{background:var(--hl);outline:2px solid #e0a419;outline-offset:6px;margin:1em 0;padding:4px 14px 8px;animation:pulse 1.6s ease-out 1}
.sub:target::before{content:"Linked from your quiz";display:inline-block;margin-top:10px;font-size:.78rem;font-weight:650;letter-spacing:.04em;text-transform:uppercase;color:#9a6b00;background:#ffe6a3;border-radius:6px;padding:2px 8px}
.sub:target h3{margin-top:.5em}
@keyframes pulse{0%{outline-color:transparent;outline-offset:16px}100%{outline-color:#e0a419;outline-offset:6px}}
@media (prefers-reduced-motion:reduce){.sub:target{animation:none}}
@media (prefers-color-scheme:dark){.sub:target::before{color:#ffe6a3;background:#5a4510}}
.fbk{max-width:1180px;margin:-30px auto 0;padding:0 20px 40px;text-align:center;color:var(--mute);font-size:.92rem}
.totop{display:inline-block;margin-top:10px;font-size:.85rem;color:var(--mute);text-decoration:none}
@media (max-width:860px){.wrap{grid-template-columns:1fr}.toc{position:static;max-height:none}
 .hero h1{font-size:1.55rem}.intro,section.ch{padding:18px 18px;border-radius:12px}body{font-size:16px}}
"""

def _prep(md):
    """Make GitHub-style Markdown work in Python-Markdown: blank line before lists, 4-space nesting."""
    out, prev = [], ""
    for ln in md.splitlines():
        ln = re.sub(r"^  (?=[-*] |\d+\. )", "    ", ln)
        is_item = re.match(r"^\s*([-*]|\d+\.) ", ln)
        if is_item and prev.strip() and not re.match(r"^\s*([-*]|\d+\.) ", prev):
            out.append("")
        if ln.startswith("|") and prev.strip() and not prev.startswith("|"):
            out.append("")
        out.append(ln); prev = ln
    return "\n".join(out)

def build_notes():
    import markdown
    for src, dest in NOTE_PAGES.items():
        md = _prep((NOTES / src).read_text(encoding="utf-8"))
        lines = md.splitlines()
        title = lines[0].lstrip("# ").strip()
        heading, _, sub = title.partition(": ")
        body_md = "\n".join(lines[1:])
        parts = re.split(r"^## (.+)$", body_md, flags=re.M)
        intro = markdown.markdown(parts[0], extensions=["tables"])
        secs, toc = [], []
        for i in range(1, len(parts), 2):
            h = parts[i].strip(); sid = "ch-" + _slug(h)
            toc.append(f'<li><a href="#{sid}">{h}</a></li>')
            inner = markdown.markdown(parts[i + 1], extensions=["tables"])
            cm = re.match(r"Chapter (\d+)", h)
            if cm and dest == "study-guide.html":   # anchors so the quiz can link to a section
                # each ### section becomes a block with the anchor id, so the linked one can be highlighted (:target)
                bits = re.split(r"<h3>(.*?)</h3>", inner)
                inner = bits[0] + "".join(
                    f'<div class="sub" id="s-{cm.group(1)}-{_slug(_plain(bits[j]))}"><h3>{bits[j]}</h3>{bits[j + 1]}</div>'
                    for j in range(1, len(bits), 2))
            secs.append(f'<section class="ch" id="{sid}"><h2>{h}</h2>{inner}<a class="totop" href="#">&uarr; Back to top</a></section>')
        def fix(x):
            return x.replace('href="quick-cheat-sheet.md"', 'href="cheat-sheet.html"').replace('href="study-guide.md"', 'href="study-guide.html"')
        nav = "".join(f'<a href="{h}"{" class=on" if h == dest else ""}>{t}</a>' for h, t in
                      [("index.html", "Practice quiz"), ("cheat-sheet.html", "Quick cheat sheet"), ("study-guide.html", "Study guide")])
        html = (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
                f'<meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title>'
                f'<link rel="icon" href="icon.svg" type="image/svg+xml"><link rel="icon" href="favicon-32.png" sizes="32x32" type="image/png"><link rel="apple-touch-icon" href="apple-touch-icon.png"><link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="#0b63c4">'
                f'<style>{NOTE_CSS}</style></head><body>'
                f'<div class="top"><div class="in"><b>BC Class 3 Knowledge Test</b>{nav}</div></div>'
                f'<header class="hero"><div class="in"><h1>{sub or heading}</h1><p>{heading}. Chapter by chapter, with page references to ICBC&rsquo;s <i>Driving Commercial Vehicles</i> guide.</p></div></header>'
                f'<div class="wrap"><nav class="toc"><h4>Chapters</h4><ul>{"".join(toc)}</ul></nav>'
                f'<article><div class="intro">{fix(intro)}</div>{fix("".join(secs))}</article></div>'
                f'<footer class="fbk">Found a bug, or have an idea or a question? <a href="index.html#feedback-{dest.split(".")[0].replace("-", "")}">Report a bug or suggest something</a></footer></body></html>')
        (OUT.parent / dest).write_text(html, encoding="utf-8")
        print(f"Built docs/{dest}")

if __name__ == "__main__":
    main()
    build_notes()
