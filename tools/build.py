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

if __name__ == "__main__":
    main()
