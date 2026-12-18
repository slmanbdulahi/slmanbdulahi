#!/usr/bin/env python3
"""Numbered moodboard sheet from a folder of images (refs/ or brand/ captures), to read yourself and show the user.

python3 moodboard.py refs/ moodboard.jpg [--cols 5] [--title "Direction A · Desert Light"] [--pick 3,7,12]
"""
import argparse, glob, json, os
from PIL import Image, ImageDraw, ImageFont, ImageOps

ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("out")
ap.add_argument("--cols", type=int, default=5); ap.add_argument("--title", default=""); ap.add_argument("--pick", default="")
ap.add_argument("--cell", type=int, default=420)
a = ap.parse_args()
files = sorted(f for f in glob.glob(os.path.join(a.src, "*")) if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")))
if a.pick:
    want = {int(x) for x in a.pick.split(",")}
    files = [f for f in files if os.path.splitext(os.path.basename(f))[0].isdigit() and int(os.path.splitext(os.path.basename(f))[0]) in want]
C = a.cell; cols = min(a.cols, max(1, len(files))); rows = (len(files) + cols - 1) // cols
top = 90 if a.title else 20
sheet = Image.new("RGB", (cols * (C + 16) + 16, top + rows * (C + 16) + 16), "#111113")
d = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34); small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
except Exception:
    font = small = ImageFont.load_default()
if a.title:
    d.text((20, 26), a.title, fill="#FFFFFF", font=font)
for i, f in enumerate(files):
    try:
        im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
    except Exception:
        continue
    im = ImageOps.fit(im, (C, C), Image.LANCZOS)
    x = 16 + (i % cols) * (C + 16); y = top + (i // cols) * (C + 16)
    sheet.paste(im, (x, y))
    lab = os.path.splitext(os.path.basename(f))[0]
    d.rectangle([x, y, x + 14 + 14 * len(lab), y + 34], fill="#000000"); d.text((x + 7, y + 5), lab, fill="#FFFFFF", font=small)
sheet.save(a.out, quality=85)
print(len(files), "images ->", a.out)
