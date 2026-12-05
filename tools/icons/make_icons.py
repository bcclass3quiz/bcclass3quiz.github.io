#!/usr/bin/env python3
"""Render tools/icons/icon.svg to the PNG sizes the site needs (run once after changing the SVG).
Needs Playwright (same as the tests). Output goes next to this script; build.py copies it to docs/."""
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
svg = (HERE / "icon.svg").read_text()
SIZES = {"favicon-32.png": 32, "apple-touch-icon.png": 180, "icon-192.png": 192, "icon-512.png": 512}
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, n in SIZES.items():
        pg = b.new_page(viewport={"width": n, "height": n})
        art = svg.replace('rx="112"', 'rx="0"') if name == "apple-touch-icon.png" else svg   # iPhones round the corners themselves
        pg.set_content(f'<html><body style="margin:0">{art.replace("<svg ", f"<svg width=\'{n}\' height=\'{n}\' ", 1)}</body></html>')
        pg.screenshot(path=str(HERE / name), omit_background=True); pg.close()
    b.close()
print("icons written")
