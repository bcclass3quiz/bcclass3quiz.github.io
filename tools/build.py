#!/usr/bin/env python3
"""Build docs/index.html from the question file and the quiz template.

Usage: python3 tools/build.py
Reads  questions/class3-questions.txt, tools/quiz-template.html and tools/pics/*.svg
Writes docs/index.html (a single self-contained file, works offline).
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "questions" / "class3-questions.txt"
TPL = ROOT / "tools" / "quiz-template.html"
OUT = ROOT / "docs" / "index.html"
PICS = ROOT / "tools" / "pics"

CHAPTERS = {
    "1": "Getting your licence", "2": "Braking and stopping",
    "3": "Basic driving skills", "4": "Fuel-efficient driving",
    "5": "Trucks and trailers", "7": "Hours of service",
    "8-9": "Air brakes (basics)", "10": "Pre-trip inspections",
    "11": "Signs, signals and markings",
}
HEAD = re.compile(r"^\[(C(\d\d)-(\d+)([a-z]*))\]\s*Chapter ([\d-]+)\s*\|\s*Guide p\.(\d+)\s*\|\s*(.*)$")

def parse(text):
    qs, cur, errors = [], None, []
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        m = HEAD.match(line)
        if m:
            if cur: qs.append(cur)
            qid, chnum = m.group(1), int(m.group(2))
            ch = "8-9" if chnum in (8, 9) else str(chnum)
            cur = {"id": qid, "group": f"C{m.group(2)}-{m.group(3)}", "ch": ch,
                   "page": int(m.group(6)), "src": m.group(7), "opts": [], "line": n}
            continue
        if cur is None or not line:
            continue
        if line.startswith("Q:"): cur["q"] = line[2:].strip()
        elif re.match(r"^[A-D]\)", line): cur["opts"].append(line[2:].strip())
        elif line.startswith("ANSWER:"): cur["ans"] = "ABCD".index(line.split(":")[1].strip())
        elif line.startswith("WHY:"): cur["why"] = line[4:].strip()
        elif line.startswith("IMG:"): cur["img"] = line[4:].strip()
        elif line.startswith("LINK:"): cur.setdefault("links", []).append(line[5:].strip())
        elif line.startswith("="): qs.append(cur); cur = None
    if cur: qs.append(cur)
    for q in qs:
        for k in ("q", "ans", "why"):
            if k not in q: errors.append(f"{q['id']} (line {q['line']}): missing {k}")
        if len(q["opts"]) != 4: errors.append(f"{q['id']}: has {len(q['opts'])} options")
        del q["line"]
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
    return qs, errors

def main():
    qs, errors = parse(SRC.read_text(encoding="utf-8"))
    if errors:
        print("Problems in the question file:", *errors, sep="\n  "); sys.exit(1)
    used = {q["img"] for q in qs if q.get("img")}
    pics = {p.stem: p.read_text(encoding="utf-8").strip() for p in sorted(PICS.glob("*.svg")) if p.stem in used}
    data = {"chapters": CHAPTERS, "questions": qs, "pics": pics}
    html = TPL.read_text(encoding="utf-8").replace(
        "/*__DATA__*/null", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(f"Built {OUT.relative_to(ROOT)}: {len(qs)} questions, {OUT.stat().st_size/1024:.0f} KB")

NOTES = ROOT / "study-notes"
NOTE_PAGES = {"quick-cheat-sheet.md": "cheat-sheet.html", "study-guide.md": "study-guide.html"}
NOTE_CSS = """
:root{--ink:#1c2430;--mute:#5d6878;--line:#dde2e8;--acc:#0a5fb0;--bg:#fff;--alt:#f6f7f9}
@media (prefers-color-scheme:dark){:root{--ink:#e7ebf0;--mute:#9aa5b3;--line:#2c3541;--acc:#6cb0f5;--bg:#12161c;--alt:#1b2129}}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:760px;margin:0 auto;padding:16px 18px 40px}
nav{font-size:.9rem;margin-bottom:8px}nav a{color:var(--acc);margin-right:14px}
h1{font-size:1.5rem;line-height:1.25}h2{font-size:1.25rem;margin-top:2em;padding-top:.6em;border-top:2px solid var(--line)}
h3{font-size:1.05rem;margin-top:1.4em}
a{color:var(--acc)}hr{border:0;border-top:1px solid var(--line);margin:1.5em 0}
table{border-collapse:collapse;width:100%;margin:.8em 0;font-size:.95rem}
th,td{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}th{background:var(--alt)}
li{margin:.25em 0}
@media print{
 :root{--ink:#000;--mute:#444;--line:#bbb;--acc:#000;--bg:#fff;--alt:#eee}
 body{font-size:10.5pt;line-height:1.35}main{max-width:none;padding:0}nav{display:none}
 h2{break-after:avoid;margin-top:1.2em}h3{break-after:avoid}li,tr{break-inside:avoid}
 a{text-decoration:none}
 @page{margin:14mm}
}
"""

def build_notes():
    import markdown
    for src, dest in NOTE_PAGES.items():
        md = (NOTES / src).read_text(encoding="utf-8")
        title = md.splitlines()[0].lstrip("# ").strip()
        body = markdown.markdown(md, extensions=["tables"])
        body = body.replace('href="quick-cheat-sheet.md"', 'href="cheat-sheet.html"').replace('href="study-guide.md"', 'href="study-guide.html"')
        html = (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
                f'<meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title>'
                f'<style>{NOTE_CSS}</style></head><body><main>'
                f'<nav><a href="index.html">Practice quiz</a><a href="cheat-sheet.html">Quick cheat sheet</a>'
                f'<a href="study-guide.html">Study guide</a></nav>{body}</main></body></html>')
        (OUT.parent / dest).write_text(html, encoding="utf-8")
        print(f"Built docs/{dest}")

if __name__ == "__main__":
    main()
    build_notes()
