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
# Drawn like the guide: yellow back plate, dark green lens housings, dim lamps when off.
DIM = {RED: "#5c2a2d", YEL: "#5a3a1b", GRN: "#0e2e22"}

def head(lamps):
    """lamps, top to bottom: (kind, colour, state); kind 'ball', 'arrow' or 'bar'; state None, 'on' or 'flash'."""
    n = len(lamps)
    h = 14 + 46 * n
    body = (f'<rect x="41" y="7" width="86" height="{h}" rx="12" fill="#8a5a1b"/>'
            f'<rect x="38" y="4" width="86" height="{h}" rx="12" fill="#fdb927"/>')
    for i, (kind, col, st) in enumerate(lamps):
        cy = 34 + 46 * i
        anim = BLINK if st == "flash" else ""
        body += f'<rect x="46" y="{cy-21}" width="70" height="42" rx="8" fill="#0d3d2e"/>'
        if kind == "ball":
            body += f'<circle cx="81" cy="{cy}" r="16" fill="{DIM[col]}"/>'
            if st:
                body += f'<circle cx="81" cy="{cy}" r="16" fill="{col}">{anim}</circle>'
        elif kind == "arrow":
            ap = f"M{68},{cy} l11,-10 v6 h14 v8 h-14 v6 z"
            body += f'<circle cx="81" cy="{cy}" r="16" fill="#0b1d16"/><path d="{ap}" fill="{DIM[col]}"/>'
            if st:
                body += f'<path d="{ap}" fill="{col}">{anim}</path>'
        else:
            body += (f'<circle cx="81" cy="{cy}" r="16" fill="#121518"/>'
                     f'<rect x="78" y="{cy-11}" width="6" height="22" fill="#fff"/>')
    return svg(162, h + 14, body)

def three(red=None, yel=None, grn=None):
    return head([("ball", RED, red), ("ball", YEL, yel), ("ball", GRN, grn)])

pics["light-flash-red"] = three(red="flash")
pics["light-flash-yellow"] = three(yel="flash")
pics["light-flash-green"] = three(grn="flash")
pics["light-steady-yellow"] = three(yel="on")
pics["light-steady-red"] = three(red="on")
pics["light-red-flash-green-arrow"] = head([("ball", RED, "on"), ("ball", YEL, None), ("ball", GRN, None), ("arrow", GRN, "flash")])
pics["light-green-flash-green-arrow"] = head([("ball", RED, None), ("ball", YEL, None), ("ball", GRN, "on"), ("arrow", GRN, "flash")])
pics["light-yellow-arrow"] = head([("ball", RED, None), ("ball", YEL, None), ("ball", GRN, "on"), ("arrow", YEL, "on")])
pics["light-transit-white"] = head([("bar", "#fff", "on"), ("ball", RED, "on"), ("ball", YEL, None), ("ball", GRN, None)])

# ---------- lane control signals ----------
def lanebox(x, kind, flash=False):
    a = BLINK if flash else ""
    b = f'<rect x="{x-5}" y="5" width="70" height="70" rx="9" fill="#fdb927"/><rect x="{x}" y="10" width="60" height="60" rx="7" fill="#0d3d2e"/>'
    if kind == "redx":
        return b + f'<g stroke="{RED}" stroke-width="9" stroke-linecap="round">{a}<path d="M{x+15},25 l30,30 M{x+45},25 l-30,30"/></g>'
    if kind == "yelx":
        return b + f'<g stroke="{YEL}" stroke-width="9" stroke-linecap="round">{a}<path d="M{x+15},25 l30,30 M{x+45},25 l-30,30"/></g>'
    return b + f'<g fill="{GRN}">{a}<path d="M{x+30},60 l16,-18 h-10 v-17 h-12 v17 h-10 z"/></g>'

def lanes(kinds, flash=False, mine=None):
    w = 80 * len(kinds) + 20
    body = f'<rect x="0" y="0" width="{w}" height="150" fill="#cfd5dc"/><rect x="0" y="80" width="{w}" height="70" fill="#26282b"/>'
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
    body = ('<rect width="240" height="200" fill="#26282b"/>'
            '' + centre + extra +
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
    '<rect width="300" height="200" fill="#26282b"/><path d="M50,0 v200 M250,0 v200" stroke="#fff" stroke-width="4" stroke-dasharray="22 18"/>'
    f'<path d="M110,0 v200 M118,0 v200 M182,0 v200 M190,0 v200" {Y} {DASH}/>'
    '<rect x="207" y="140" width="30" height="48" rx="4" fill="#1e6fd9"/>'
    '<text x="222" y="133" font-size="13" text-anchor="middle" fill="#fff" font-family="sans-serif">you</text>')
pics["line-two-way-left-turn"] = svg(300, 200,
    '<rect width="300" height="200" fill="#26282b"/><path d="M50,0 v200 M250,0 v200" stroke="#fff" stroke-width="4" stroke-dasharray="22 18"/>'
    f'<path d="M105,0 v200 M195,0 v200" {Y}/><path d="M113,0 v200 M187,0 v200" {Y} {DASH}/>'
    '<g stroke="#fff" stroke-width="7" fill="none"><path d="M158,160 v-30 a10,10 0 0 0 -10,-10 h-8"/></g><path d="M142,108 l-16,12 l16,12 z" fill="#fff"/>'
    '<g transform="rotate(180 150 85)"><g stroke="#fff" stroke-width="7" fill="none"><path d="M158,160 v-30 a10,10 0 0 0 -10,-10 h-8"/></g><path d="M142,108 l-16,12 l16,12 z" fill="#fff"/></g>'
    '<rect x="207" y="140" width="30" height="48" rx="4" fill="#1e6fd9"/>'
    '<text x="222" y="133" font-size="13" text-anchor="middle" fill="#fff" font-family="sans-serif">you</text>')
pics["line-solid-white"] = svg(240, 200,
    '<rect width="240" height="200" fill="#26282b"/>'
    '<path d="M120,0 v200" stroke="#fff" stroke-width="5"/>'
    '<rect x="50" y="140" width="30" height="48" rx="4" fill="#1e6fd9"/>'
    '<text x="65" y="133" font-size="13" text-anchor="middle" fill="#fff" font-family="sans-serif">you</text>'
    '<rect x="160" y="40" width="30" height="48" rx="4" fill="#9aa3ad"/>'
    '<path d="M175,100 v-4" stroke="none"/>')

# ---------- signs ----------
import math
def octagon(cx, cy, r):
    return " ".join(f"{cx + r*math.cos(math.radians(22.5 + 45*k)):.1f},{cy + r*math.sin(math.radians(22.5 + 45*k)):.1f}" for k in range(8))

def diamond(fill, inner):
    return svg(180, 180, f'<g transform="rotate(45 90 90)"><rect x="30" y="30" width="120" height="120" rx="10" fill="{fill}" stroke="#111" stroke-width="5"/></g>{inner}')

def rect(inner, w=130, h=170, fill="#fff", stroke="#111"):
    return svg(w + 10, h + 10, f'<rect x="5" y="5" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="4"/>{inner}')

pics["sign-stop"] = svg(180, 180,
    f'<polygon points="{octagon(90, 90, 92)}" fill="#fff" stroke="#bbb" stroke-width="2"/>'
    f'<polygon points="{octagon(90, 90, 86)}" fill="{RED}"/>'
    f'<polygon points="{octagon(90, 90, 77)}" fill="none" stroke="#fff" stroke-width="3"/>'
    '<text x="90" y="110" font-size="48" font-weight="700" text-anchor="middle" fill="#fff" font-family="sans-serif" textLength="104" lengthAdjust="spacingAndGlyphs">STOP</text>')
pics["sign-yield"] = svg(200, 180,
    '<polygon points="6,8 194,8 100,172" fill="#fff" stroke="#bbb" stroke-width="2" stroke-linejoin="round"/>'
    f'<polygon points="14,14 186,14 100,164" fill="{RED}" stroke="{RED}" stroke-width="6" stroke-linejoin="round"/>'
    '<polygon points="52,36 148,36 100,120" fill="#fff" stroke="#fff" stroke-width="4" stroke-linejoin="round"/>')
pics["sign-do-not-enter"] = rect(f'<circle cx="75" cy="75" r="62" fill="{RED}"/><rect x="28" y="63" width="94" height="24" fill="#fff"/>', w=150, h=150)
pics["sign-one-way"] = svg(230, 100,
    '<rect x="3" y="3" width="224" height="94" rx="8" fill="#222" stroke="#bbb" stroke-width="3"/>'
    '<path d="M30,50 L66,26 V42 H200 V58 H66 V74 z" fill="#fff"/>')
pics["sign-keep-right"] = rect(
    '<path d="M24,26 h50 v40 q0,30 -25,40 q-25,-10 -25,-40 z" fill="#111"/>'
    '<path d="M70,162 V132 C70,100 104,104 104,68 V54" stroke="#111" stroke-width="15" fill="none"/>'
    '<path d="M104,18 L80,56 h48 z" fill="#111"/>')
pics["sign-max-50"] = rect(
    '<text x="70" y="45" font-size="20" font-weight="700" text-anchor="middle" fill="#111" font-family="sans-serif">MAXIMUM</text>'
    '<text x="70" y="125" font-size="74" font-weight="700" text-anchor="middle" fill="#111" font-family="sans-serif">50</text>'
    '<text x="70" y="160" font-size="20" font-weight="700" text-anchor="middle" fill="#111" font-family="sans-serif">km/h</text>')
pics["sign-turn-left-only"] = svg(140, 140,
    '<rect x="4" y="4" width="132" height="132" rx="8" fill="#fff" stroke="#999" stroke-width="2"/>'
    '<rect x="10" y="10" width="120" height="120" rx="4" fill="#111"/>'
    '<path d="M92,124 V84 Q92,54 62,54 H56" stroke="#fff" stroke-width="18" fill="none"/>'
    '<path d="M22,54 L60,28 V80 z" fill="#fff"/>')
pics["sign-no-trucks"] = rect(
    '<g fill="#111"><rect x="55" y="63" width="46" height="25"/><path d="M55,68 h-12 l-9,10 v10 h21 z"/>'
    '<circle cx="46" cy="91" r="5.5"/><circle cx="90" cy="91" r="5.5"/></g>'
    '<path d="M30,97 H112" stroke="#111" stroke-width="2"/>'
    f'<circle cx="75" cy="78" r="62" fill="none" stroke="{RED}" stroke-width="11"/>'
    f'<path d="M31,34 L119,122" stroke="{RED}" stroke-width="11"/>', w=150, h=150)
pics["sign-curve-ahead"] = diamond(YEL,
    '<path d="M108,142 V110 C108,92 96,82 82,70" stroke="#111" stroke-width="15" fill="none"/>'
    '<path d="M61,52 L94,56 L70,84 z" fill="#111"/>')
pics["sign-stop-ahead"] = diamond(YEL,
    '<path d="M90,62 V50" stroke="#111" stroke-width="12"/><path d="M90,26 L62,56 h56 z" fill="#111"/>'
    f'<polygon points="{octagon(90, 108, 38)}" fill="{RED}"/>')
pics["sign-signal-ahead"] = diamond(YEL,
    f'<rect x="65" y="33" width="50" height="114" rx="7" fill="#111"/>'
    f'<circle cx="90" cy="58" r="14" fill="{RED}"/><circle cx="90" cy="90" r="14" fill="{YEL}"/><circle cx="90" cy="122" r="14" fill="{GRN}"/>')
pics["sign-road-narrows"] = diamond(YEL,
    '<path d="M60,140 V104 L72,80 V46 M120,140 V104 L108,80 V46" stroke="#111" stroke-width="14" fill="none"/>')
pics["sign-steep-hill"] = diamond(YEL,
    '<path d="M48,126 L132,126 L132,76 Z" fill="#111"/>'
    '<g transform="translate(50 124.8) rotate(-31) scale(1.2)" fill="#111">'
    '<polygon points="0,-8 0,-13 9,-25 24,-25 24,-8"/><rect x="26" y="-34" width="44" height="26" rx="2"/>'
    '<rect x="0" y="-10" width="70" height="5"/>'
    '<circle cx="10" cy="-5" r="5.5"/><circle cx="46" cy="-5" r="5.5"/><circle cx="60" cy="-5" r="5.5"/></g>')
pics["sign-railway-crossbuck"] = svg(200, 200,
    f'<g transform="rotate(40 100 100)"><rect x="10" y="80" width="180" height="40" fill="#fff" stroke="{RED}" stroke-width="7"/></g>'
    f'<g transform="rotate(-40 100 100)"><rect x="10" y="80" width="180" height="40" fill="#fff" stroke="{RED}" stroke-width="7"/></g>'
    '<g transform="rotate(40 100 100)"><rect x="13" y="83" width="174" height="34" fill="#fff"/></g>')
pics["sign-object-marker"] = svg(58, 196,
    '<defs><pattern id="hz" width="34" height="34" patternUnits="userSpaceOnUse" patternTransform="rotate(-48)">'
    f'<rect width="17" height="34" fill="{YEL}"/><rect x="17" width="17" height="34" fill="#111"/></pattern>'
    '<clipPath id="oc"><rect x="3" y="3" width="52" height="190" rx="7"/></clipPath></defs>'
    '<g clip-path="url(#oc)"><rect x="0" y="0" width="58" height="196" fill="url(#hz)"/></g>')
pics["sign-flagger-ahead"] = diamond(ORG,
    '<circle cx="78" cy="54" r="10" fill="#111"/>'
    '<path d="M78,68 V104" stroke="#111" stroke-width="18" stroke-linecap="butt"/>'
    '<path d="M74,102 L68,138 M84,102 L90,138" stroke="#111" stroke-width="10"/>'
    '<path d="M70,72 L62,100" stroke="#111" stroke-width="8" stroke-linecap="round"/>'
    '<path d="M86,74 L112,71" stroke="#111" stroke-width="8" stroke-linecap="round"/>'
    '<path d="M114,60 V134" stroke="#111" stroke-width="4"/>'
    f'<polygon points="{octagon(114, 48, 14)}" fill="#111"/>')
pics["sign-school-zone"] = svg(170, 170,
    '<polygon points="85,6 165,86 165,164 5,164 5,86" fill="#e9ea5e" stroke="#bbb" stroke-width="3" stroke-linejoin="round"/>'
    '<g fill="#111">'
    '<circle cx="58" cy="70" r="8"/><path d="M56,79 L42,106 L70,106 z"/><path d="M50,104 L38,136 h8 L58,108 L66,138 h8 L66,104 z"/>'
    '<circle cx="104" cy="58" r="9"/><path d="M93,70 h22 l6,36 h-32 z"/><path d="M95,104 L82,138 h9 L106,110 L116,138 h9 L118,104 z"/>'
    '<path d="M72,84 L92,78" stroke="#111" stroke-width="5"/><rect x="118" y="96" width="14" height="12" rx="2"/></g>')
pics["sign-sharp-curve-speed"] = svg(180, 244,
    f'<g transform="rotate(45 90 90)"><rect x="30" y="30" width="120" height="120" rx="10" fill="{YEL}" stroke="#111" stroke-width="5"/></g>'
    '<path d="M72,140 V102 Q72,78 96,78 H108" stroke="#111" stroke-width="14" fill="none"/><path d="M138,78 L106,56 v44 z" fill="#111"/>'
    f'<rect x="30" y="176" width="120" height="62" rx="6" fill="{YEL}" stroke="#111" stroke-width="4"/>'
    '<text x="90" y="212" font-size="34" font-weight="700" text-anchor="middle" fill="#111" font-family="sans-serif">30</text>'
    '<text x="90" y="231" font-size="16" font-weight="700" text-anchor="middle" fill="#111" font-family="sans-serif">km/h</text>')
if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, s in pics.items():
        (OUT / f"{name}.svg").write_text(s + "\n", encoding="utf-8")
    print(f"Wrote {len(pics)} pictures to {OUT}")
