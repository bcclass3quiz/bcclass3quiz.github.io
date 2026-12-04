#!/usr/bin/env python3
"""Draw the quiz pictures (signs, signals, road markings) as SVG files.

Usage: python3 tools/make_pics.py      -> writes tools/pics/<name>.svg
These are simple original drawings of standard sign shapes and colours,
not copies of any guide's artwork. Edit or add drawings here, then run
tools/build.py.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent / "pics"
RED, YEL, GRN, ORG, FYG = "#c8102e", "#ffcc00", "#16a34a", "#f47c20", "#c6e82d"
BLINK = '<animate attributeName="opacity" values="1;1;0.12;0.12" keyTimes="0;0.5;0.5;1" dur="1.1s" repeatCount="indefinite"/>'
pics = {}

def svg(w, h, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">{body}</svg>'

# ---------- traffic lights ----------
OFF = "#3a3f46"
def arrow(cx, cy, col, d="left"):
    # left-pointing arrow centred on lamp
    p = f"M{cx-15},{cy} l13,-12 v7 h15 v10 h-15 v7 z"
    if d == "up": p = f"M{cx},{cy-16} l12,13 h-7 v15 h-10 v-15 h-7 z"
    return f'<path d="{p}" fill="{col}"/>'

def light(red=None, yel=None, grn=None, extra=""):
    """Each lamp: None (off), 'on', 'flash', or ('arrow', 'on'|'flash')."""
    body = '<rect x="50" y="6" width="60" height="168" rx="12" fill="#1f2328"/>'
    for cy, col, st in ((40, RED, red), (90, YEL, yel), (140, GRN, grn)):
        kind = st[0] if isinstance(st, tuple) else "ball"
        mode = st[1] if isinstance(st, tuple) else st
        anim = BLINK if mode == "flash" else ""
        if mode is None:
            body += f'<circle cx="80" cy="{cy}" r="20" fill="{OFF}"/>'
        elif kind == "arrow":
            body += f'<circle cx="80" cy="{cy}" r="20" fill="#14171b"/><g>{arrow(80, cy, col)}{anim}</g>'
        else:
            body += f'<circle cx="80" cy="{cy}" r="20" fill="{col}">{anim}</circle>'
    return svg(160, 180, body + extra)

pics["light-flash-red"] = light(red="flash")
pics["light-flash-yellow"] = light(yel="flash")
pics["light-flash-green"] = light(grn="flash")
pics["light-steady-yellow"] = light(yel="on")
pics["light-steady-red"] = light(red="on")
pics["light-red-flash-green-arrow"] = light(red="on", grn=("arrow", "flash"))
pics["light-green-flash-green-arrow"] = svg(220, 180,
    '<rect x="20" y="6" width="60" height="168" rx="12" fill="#1f2328"/>'
    f'<circle cx="50" cy="40" r="20" fill="{OFF}"/><circle cx="50" cy="90" r="20" fill="{OFF}"/>'
    f'<circle cx="50" cy="140" r="20" fill="#14171b"/><g>{arrow(50,140,GRN)}{BLINK}</g>'
    '<rect x="140" y="6" width="60" height="168" rx="12" fill="#1f2328"/>'
    f'<circle cx="170" cy="40" r="20" fill="{OFF}"/><circle cx="170" cy="90" r="20" fill="{OFF}"/>'
    f'<circle cx="170" cy="140" r="20" fill="{GRN}"/>')
pics["light-yellow-arrow"] = light(yel=("arrow", "on"))
pics["light-transit-white"] = svg(160, 180,
    '<rect x="50" y="6" width="60" height="168" rx="12" fill="#1f2328"/>'
    '<rect x="62" y="28" width="36" height="22" rx="3" fill="#f5f5f5"/>'
    f'<circle cx="80" cy="100" r="20" fill="{OFF}"/><circle cx="80" cy="145" r="20" fill="{OFF}"/>')

# ---------- lane control signals ----------
def lanebox(x, kind, flash=False):
    a = BLINK if flash else ""
    b = f'<rect x="{x}" y="10" width="60" height="60" rx="6" fill="#1f2328"/>'
    if kind == "redx":
        return b + f'<g stroke="{RED}" stroke-width="9" stroke-linecap="round">{a}<path d="M{x+15},25 l30,30 M{x+45},25 l-30,30"/></g>'
    if kind == "yelx":
        return b + f'<g stroke="{YEL}" stroke-width="9" stroke-linecap="round">{a}<path d="M{x+15},25 l30,30 M{x+45},25 l-30,30"/></g>'
    return b + f'<g fill="{GRN}">{a}<path d="M{x+30},20 l16,18 h-10 v17 h-12 v-17 h-10 z"/></g>'

def lanes(kinds, flash=False, mine=None):
    w = 80 * len(kinds) + 20
    body = f'<rect x="0" y="0" width="{w}" height="150" fill="#cfd5dc"/><rect x="0" y="80" width="{w}" height="70" fill="#5b6168"/>'
    for i, k in enumerate(kinds):
        body += lanebox(20 + 80 * i, k, flash)
        if i: body += f'<path d="M{10+80*i},85 v60" stroke="#fff" stroke-width="3" stroke-dasharray="12 10"/>'
    if mine is not None:
        x = 30 + 80 * mine
        body += f'<rect x="{x+8}" y="112" width="24" height="34" rx="3" fill="#1e6fd9"/><text x="{x+20}" y="104" font-size="11" text-anchor="middle" fill="#fff" font-family="sans-serif">you</text>'
    return svg(w, 150, body)

pics["lane-red-x"] = lanes(["green", "redx", "green"], mine=1)
pics["lane-all-yellow-x"] = lanes(["yelx", "yelx", "yelx"], flash=True)

# ---------- road markings (top-down, you drive up the right lane) ----------
def road(centre, extra=""):
    body = ('<rect width="240" height="200" fill="#5b6168"/>'
            '<path d="M14,0 v200 M226,0 v200" stroke="#fff" stroke-width="4"/>' + centre + extra +
            '<rect x="160" y="140" width="30" height="48" rx="4" fill="#1e6fd9"/>'
            '<text x="175" y="133" font-size="13" text-anchor="middle" fill="#fff" font-family="sans-serif">you</text>'
            '<rect x="50" y="20" width="30" height="48" rx="4" fill="#9aa3ad"/>')
    return svg(240, 200, body)

Y = f'stroke="{YEL}" stroke-width="5"'
DASH = 'stroke-dasharray="22 18"'
pics["line-single-yellow"] = road(f'<path d="M120,0 v200" {Y}/>')
pics["line-double-solid-yellow"] = road(f'<path d="M115,0 v200 M125,0 v200" {Y}/>')
pics["line-broken-solid-yellow"] = road(f'<path d="M115,0 v200" {Y}/><path d="M125,0 v200" {Y} {DASH}/>')
pics["line-broken-yellow"] = road(f'<path d="M120,0 v200" {Y} {DASH}/>')
pics["line-double-broken-yellow"] = svg(300, 200,
    '<rect width="300" height="200" fill="#5b6168"/><path d="M14,0 v200 M286,0 v200" stroke="#fff" stroke-width="4"/>'
    f'<path d="M105,0 v200 M113,0 v200 M187,0 v200 M195,0 v200" {Y} {DASH}/>'
    '<rect x="215" y="140" width="30" height="48" rx="4" fill="#1e6fd9"/>'
    '<text x="230" y="133" font-size="13" text-anchor="middle" fill="#fff" font-family="sans-serif">you</text>')
pics["line-two-way-left-turn"] = svg(300, 200,
    '<rect width="300" height="200" fill="#5b6168"/><path d="M14,0 v200 M286,0 v200" stroke="#fff" stroke-width="4"/>'
    f'<path d="M105,0 v200 M195,0 v200" {Y}/><path d="M113,0 v200 M187,0 v200" {Y} {DASH}/>'
    '<g stroke="#fff" stroke-width="7" fill="none"><path d="M158,160 v-30 a10,10 0 0 0 -10,-10 h-8"/></g><path d="M142,108 l-16,12 l16,12 z" fill="#fff"/>'
    '<g transform="rotate(180 150 85)"><g stroke="#fff" stroke-width="7" fill="none"><path d="M158,160 v-30 a10,10 0 0 0 -10,-10 h-8"/></g><path d="M142,108 l-16,12 l16,12 z" fill="#fff"/></g>'
    '<rect x="215" y="140" width="30" height="48" rx="4" fill="#1e6fd9"/>'
    '<text x="230" y="133" font-size="13" text-anchor="middle" fill="#fff" font-family="sans-serif">you</text>')
pics["line-solid-white"] = svg(240, 200,
    '<rect width="240" height="200" fill="#5b6168"/><path d="M14,0 v200 M226,0 v200" stroke="#fff" stroke-width="4"/>'
    '<path d="M120,0 v200" stroke="#fff" stroke-width="5"/>'
    '<rect x="50" y="140" width="30" height="48" rx="4" fill="#1e6fd9"/>'
    '<text x="65" y="133" font-size="13" text-anchor="middle" fill="#fff" font-family="sans-serif">you</text>'
    '<rect x="160" y="40" width="30" height="48" rx="4" fill="#9aa3ad"/>'
    '<path d="M175,100 v-4" stroke="none"/>')

# ---------- signs ----------
def diamond(fill, inner):
    return svg(180, 180, f'<g transform="rotate(45 90 90)"><rect x="30" y="30" width="120" height="120" rx="10" fill="{fill}" stroke="#111" stroke-width="5"/></g>{inner}')

def rect(inner, w=130, h=170, fill="#fff", stroke="#111"):
    return svg(w + 10, h + 10, f'<rect x="5" y="5" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="4"/>{inner}')

pics["sign-stop"] = svg(180, 180,
    f'<polygon points="53,5 127,5 175,53 175,127 127,175 53,175 5,127 5,53" fill="{RED}" stroke="#fff" stroke-width="5"/>'
    '<text x="90" y="105" font-size="44" font-weight="700" text-anchor="middle" fill="#fff" font-family="sans-serif">STOP</text>')
pics["sign-yield"] = svg(200, 180,
    f'<polygon points="8,10 192,10 100,170" fill="{RED}"/><polygon points="38,28 162,28 100,135" fill="#fff"/>')
pics["sign-do-not-enter"] = rect(f'<circle cx="70" cy="90" r="55" fill="{RED}"/><rect x="30" y="80" width="80" height="20" fill="#fff"/>', w=130, h=170)
pics["sign-one-way"] = svg(220, 90,
    '<rect x="5" y="5" width="210" height="80" rx="6" fill="#111" stroke="#fff" stroke-width="4"/>'
    '<path d="M30,38 h120 v-16 l40,23 l-40,23 v-16 h-120 z" fill="#fff"/>')
pics["sign-keep-right"] = rect(
    '<path d="M50,150 v-60 a20,20 0 0 1 40,0 v60 z" fill="#111"/>'
    '<path d="M70,60 c40,0 35,40 35,80" stroke="#111" stroke-width="9" fill="none"/>'
    '<path d="M93,130 l12,22 l12,-22 z" fill="#111"/>')
pics["sign-max-50"] = rect(
    '<text x="70" y="45" font-size="20" font-weight="700" text-anchor="middle" fill="#111" font-family="sans-serif">MAXIMUM</text>'
    '<text x="70" y="125" font-size="74" font-weight="700" text-anchor="middle" fill="#111" font-family="sans-serif">50</text>'
    '<text x="70" y="160" font-size="20" font-weight="700" text-anchor="middle" fill="#111" font-family="sans-serif">km/h</text>')
pics["sign-turn-left-only"] = rect(
    '<path d="M95,155 v-70 a20,20 0 0 0 -20,-20 h-25" stroke="#111" stroke-width="14" fill="none"/>'
    '<path d="M52,42 l-30,23 l30,23 z" fill="#111"/>')
pics["sign-no-trucks"] = rect(
    '<g fill="#111"><rect x="22" y="70" width="62" height="40"/><path d="M84,80 h22 l12,15 v15 h-34 z"/>'
    '<circle cx="38" cy="115" r="8"/><circle cx="100" cy="115" r="8"/></g>'
    f'<circle cx="70" cy="92" r="55" fill="none" stroke="{RED}" stroke-width="10"/>'
    f'<path d="M31,53 L109,131" stroke="{RED}" stroke-width="10"/>')
pics["sign-curve-right"] = diamond(YEL,
    '<path d="M75,135 v-30 c0,-25 30,-30 30,-50" stroke="#111" stroke-width="12" fill="none"/>'
    '<path d="M90,52 l17,-22 l15,24 z" fill="#111"/>')
pics["sign-stop-ahead"] = diamond(YEL,
    f'<polygon points="78,44 102,44 118,60 118,84 102,100 78,100 62,84 62,60" fill="{RED}"/>'
    '<path d="M90,145 v-30" stroke="#111" stroke-width="10"/><path d="M76,118 l14,-16 l14,16 z" fill="#111"/>')
pics["sign-signal-ahead"] = diamond(YEL,
    f'<rect x="72" y="42" width="36" height="96" rx="8" fill="#111"/>'
    f'<circle cx="90" cy="60" r="10" fill="{RED}"/><circle cx="90" cy="90" r="10" fill="{YEL}"/><circle cx="90" cy="120" r="10" fill="{GRN}"/>')
pics["sign-road-narrows"] = diamond(YEL,
    '<path d="M55,145 v-40 l18,-25 v-40 M125,145 v-40 l-18,-25 v-40" stroke="#111" stroke-width="10" fill="none"/>')
pics["sign-steep-hill"] = diamond(YEL,
    '<path d="M46,100 L134,125 L46,125 Z" fill="#111"/>'
    '<g transform="translate(82 111) rotate(16)"><rect x="-26" y="-30" width="34" height="22" fill="#111"/>'
    '<path d="M8,-26 h12 l8,10 v8 h-20 z" fill="#111"/><circle cx="-16" cy="-5" r="5" fill="#111"/><circle cx="18" cy="-5" r="5" fill="#111"/></g>')
pics["sign-railway-crossbuck"] = svg(200, 200,
    f'<g transform="rotate(40 100 100)"><rect x="10" y="80" width="180" height="40" fill="#fff" stroke="{RED}" stroke-width="7"/></g>'
    f'<g transform="rotate(-40 100 100)"><rect x="10" y="80" width="180" height="40" fill="#fff" stroke="{RED}" stroke-width="7"/></g>'
    '<g transform="rotate(40 100 100)"><rect x="13" y="83" width="174" height="34" fill="#fff"/></g>')
pics["sign-object-marker"] = svg(90, 200,
    '<defs><pattern id="hz" width="40" height="40" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
    f'<rect width="20" height="40" fill="{YEL}"/><rect x="20" width="20" height="40" fill="#111"/></pattern></defs>'
    '<rect x="5" y="5" width="80" height="190" fill="url(#hz)" stroke="#111" stroke-width="3"/>')
pics["sign-flagger-ahead"] = diamond(ORG,
    '<circle cx="90" cy="55" r="10" fill="#111"/><path d="M90,66 v40 M90,106 l-14,32 M90,106 l14,32 M90,78 l-24,14 M90,78 l26,-8" stroke="#111" stroke-width="9" stroke-linecap="round" fill="none"/>'
    '<path d="M118,70 v-34" stroke="#111" stroke-width="5"/><rect x="108" y="24" width="22" height="16" fill="#111"/>')
pics["sign-school-zone"] = svg(170, 190,
    f'<polygon points="85,6 164,62 164,184 6,184 6,62" fill="{FYG}" stroke="#111" stroke-width="5"/>'
    '<g fill="#111"><circle cx="65" cy="80" r="10"/><path d="M57,92 h16 l6,40 h-8 l-4,30 h-8 l-4,-30 h-8 z"/>'
    '<circle cx="105" cy="92" r="9"/><path d="M98,103 h14 l5,34 h-7 l-3,25 h-7 l-3,-25 h-7 z"/></g>')
pics["sign-sharp-curve-speed"] = svg(180, 230,
    f'<g transform="rotate(45 90 90)"><rect x="30" y="30" width="120" height="120" rx="10" fill="{YEL}" stroke="#111" stroke-width="5"/></g>'
    '<path d="M80,145 v-50 c0,-20 25,-25 40,-40" stroke="#111" stroke-width="11" fill="none"/><path d="M110,46 l24,-4 l-6,24 z" fill="#111"/>'
    f'<rect x="30" y="178" width="120" height="48" rx="5" fill="{YEL}" stroke="#111" stroke-width="4"/>'
    '<text x="90" y="211" font-size="24" font-weight="700" text-anchor="middle" fill="#111" font-family="sans-serif">40 km/h</text>')

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, s in pics.items():
        (OUT / f"{name}.svg").write_text(s + "\n", encoding="utf-8")
    print(f"Wrote {len(pics)} pictures to {OUT}")
