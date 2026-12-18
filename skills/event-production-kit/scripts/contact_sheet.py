#!/usr/bin/env python3
"""QA helper: render a PDF into contact sheets of 9 pages each.
Usage: python3 contact_sheet.py BOOK.pdf OUTDIR [--dpi 40]"""
import glob, os, subprocess, sys, tempfile
from PIL import Image

pdf, out = sys.argv[1], sys.argv[2]
dpi = sys.argv[sys.argv.index("--dpi") + 1] if "--dpi" in sys.argv else "40"
os.makedirs(out, exist_ok=True)
tmp = tempfile.mkdtemp()
subprocess.run(["pdftoppm", "-r", dpi, "-jpeg", pdf, os.path.join(tmp, "p")], check=True)
fs = sorted(glob.glob(os.path.join(tmp, "p-*.jpg")))
for k in range(0, len(fs), 9):
    ims = [Image.open(f) for f in fs[k:k + 9]]
    w, h = ims[0].size
    sheet = Image.new("RGB", (w * 3 + 20, h * 3 + 20), "#777")
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % 3) * (w + 10), (i // 3) * (h + 10)))
    path = os.path.join(out, f"sheet-{k // 9 + 1:02d}_pages-{k + 1}-{k + len(ims)}.jpg")
    sheet.save(path, quality=85)
    print(path)
