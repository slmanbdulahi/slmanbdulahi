#!/usr/bin/env python3
"""Render the brand's hand-designed HTML artwork to the exact textures the 3D scenes read, then cut booth walls into panels.

python3 render_html.py --art art/ --out tex/

art/ holds one HTML file per texture, named <texture>.html. Each file is a full page you design for THIS brand
(its own CSS, fonts, motif). Sizes come from SIZES below (or <texture>@<W>x<H>.html to override).
Relative paths inside the HTML resolve from art/, so keep assets in art/assets/.
Missing brand-neutral textures (neighbour booths, speaker grill) are filled with plain defaults.
"""
import argparse, glob, os, re
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

SIZES = {  # name: (w, h) px  — real proportions of the built object
    "booth_back": (1475, 1200),    # 295 x 240 cm, cut into panel_b1..3
    "booth_side": (983, 1200),     # 195 x 240 cm, cut into panel_s1..2
    "fascia": (2950, 200), "counter": (1000, 1000),
    "island_wall": (1368, 1200), "island_side": (880, 1200),   # faces 3.42 x 3.0 m and 2.2 x 3.0 m "tower": (700, 3600), "ring": (2940, 210),
    "valance": (2400, 240), "flag": (600, 2000),
    "led_main": (3200, 1200), "led_left": (1920, 1080), "led_right": (1920, 1080), "led_side": (800, 1600),
    "podium": (750, 1150), "confidence": (1920, 1080),
    "vip_backdrop": (2600, 1000), "desk_front": (2000, 900), "media_wall": (2000, 1200),
    "facade": (2400, 1200),        # 12 x 6 m venue front, tiled behind outdoor scenes
    "totem": (800, 2100), "totem_1": (800, 2100), "totem_2": (800, 2100), "totem_3": (800, 2100),
    "badge": (1050, 1480), "badge_1": (1050, 1480), "badge_2": (1050, 1480), "badge_3": (1050, 1480), "badge_4": (1050, 1480),
    "lanyard": (1800, 104), "trophy_plate": (1080, 350), "trophy_mark": (800, 800),
    "speaker_grill": (400, 400), "neutral_back": (1475, 1200), "neutral_fascia": (2950, 200),
}
ALPHA = {"trophy_mark"}   # rendered with a transparent background (give the HTML body background:transparent)
CUT = {"booth_back": ("panel_b", 3), "booth_side": ("panel_s", 2), "neutral_back": ("npanel_b", 3)}

ap = argparse.ArgumentParser(); ap.add_argument("--art", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--only", default=""); ap.add_argument("--chromium", default="/opt/pw-browsers/chromium")
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
only = set(filter(None, a.only.split(",")))

jobs = []
for f in sorted(glob.glob(os.path.join(a.art, "*.html"))):
    base = os.path.basename(f)[:-5]; m = re.match(r"(.+)@(\d+)x(\d+)$", base)
    name, size = (m.group(1), (int(m.group(2)), int(m.group(3)))) if m else (base, SIZES.get(base))
    if size is None:
        print("unknown texture name (add @WxH):", base); continue
    if not only or name in only:
        jobs.append((name, size, os.path.abspath(f)))

kw = {"executable_path": a.chromium} if os.path.exists(a.chromium) else {}
with sync_playwright() as p:
    br = p.chromium.launch(**kw)
    for name, (w, h), f in jobs:
        pg = br.new_page(viewport={"width": w, "height": h}); pg.goto("file://" + f); pg.wait_for_timeout(600)
        pg.screenshot(path=os.path.join(a.out, name + ".png"), omit_background=name in ALPHA); pg.close(); print("rendered", name, w, h)
    br.close()

# brand-neutral defaults, so a missing neighbour booth never blocks a render
def neutral(name, w, h, label):
    im = Image.new("RGB", (w, h), "#EFEFED"); d = ImageDraw.Draw(im)
    if "fascia" in name:
        d.text((40, h // 3), label, fill="#8A8A88")
    else:
        d.ellipse([w // 2 - 200, h // 3 - 200, w // 2 + 200, h // 3 + 200], outline="#C9C9C7", width=8)
    im.save(os.path.join(a.out, name + ".png"))


for name, label in (("neutral_back", ""), ("neutral_fascia", "EXHIBITOR")):
    if not os.path.exists(os.path.join(a.out, name + ".png")):
        neutral(name, *SIZES[name], label)
if not os.path.exists(os.path.join(a.out, "speaker_grill.png")):
    Image.new("RGB", (400, 400), "#141416").save(os.path.join(a.out, "speaker_grill.png"))

for src, (prefix, n) in CUT.items():
    p = os.path.join(a.out, src + ".png")
    if os.path.exists(p):
        im = Image.open(p); pw = im.width / n
        for i in range(n):
            im.crop((round(i * pw), 0, round((i + 1) * pw), im.height)).save(os.path.join(a.out, f"{prefix}{i+1}.png"))
print("textures ->", a.out)
