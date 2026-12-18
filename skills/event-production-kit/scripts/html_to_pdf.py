#!/usr/bin/env python3
"""Print a deck written as one HTML file (one <section> per 1920x1080 page) to PDF, plus a light copy for phones.

python3 html_to_pdf.py deck.html OUT.pdf [--lite OUT_LITE.pdf] [--w 1920 --h 1080] [--expect 25]
Sections need: width/height of the page, overflow:hidden, page-break-after:always. Fonts must be installed (fc-list).
"""
import argparse, glob, os, subprocess, tempfile
from PIL import Image
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser(); ap.add_argument("html"); ap.add_argument("out")
ap.add_argument("--lite"); ap.add_argument("--w", type=int, default=1920); ap.add_argument("--h", type=int, default=1080)
ap.add_argument("--expect", type=int); ap.add_argument("--chromium", default="/opt/pw-browsers/chromium")
a = ap.parse_args()
kw = {"executable_path": a.chromium} if os.path.exists(a.chromium) else {}
with sync_playwright() as p:
    br = p.chromium.launch(**kw); pg = br.new_page(viewport={"width": a.w, "height": a.h})
    pg.goto("file://" + os.path.abspath(a.html)); pg.wait_for_timeout(2500)
    pg.pdf(path=a.out, width=f"{a.w}px", height=f"{a.h}px", print_background=True); br.close()
n = int([l for l in subprocess.run(["pdfinfo", a.out], capture_output=True, text=True).stdout.splitlines() if l.startswith("Pages")][0].split()[1])
print(n, "pages ->", a.out)
if a.expect and n != a.expect:
    raise SystemExit(f"expected {a.expect} pages, got {n}: a section overflowed or a break is missing")
if a.lite:
    d = tempfile.mkdtemp()
    subprocess.run(["pdftoppm", "-r", "110", "-jpeg", "-jpegopt", "quality=82", a.out, os.path.join(d, "p")], capture_output=True)
    ims = [Image.open(f).convert("RGB") for f in sorted(glob.glob(os.path.join(d, "p*.jpg")))]
    ims[0].save(a.lite, save_all=True, append_images=ims[1:], resolution=110); print("lite ->", a.lite)
