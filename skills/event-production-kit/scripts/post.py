"""Photographic finish for renders: highlight bloom, soft vignette, fine grain, gentle sharpening.

python3 post.py IN_DIR OUT_DIR [--bloom 0.35] [--vignette 0.22] [--grain 0.012]
Lamps, LED walls and candles get a soft halo the way a camera lens would; the grain hides the 'too clean' CG feel.
"""
import argparse, os
import numpy as np
from PIL import Image, ImageFilter


def finish(src, dst, bloom=0.35, vignette=0.22, grain=0.012, seed=3):
    im = Image.open(src).convert("RGB"); w, h = im.size
    a = np.asarray(im).astype(np.float32) / 255.0
    lum = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    hi = np.clip((lum - 0.72) / 0.28, 0, 1)[..., None] * a
    hi_im = Image.fromarray((hi * 255).astype(np.uint8))
    glow = np.zeros_like(a)
    for r, k in ((w / 160, 0.5), (w / 50, 0.35), (w / 18, 0.25)):
        glow += np.asarray(hi_im.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255.0 * k
    a = 1 - (1 - a) * (1 - np.clip(glow * bloom, 0, 1))                     # screen blend
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / 1.414
    a *= (1 - vignette * np.clip(d - 0.25, 0, 1) ** 1.6 / 0.75 ** 1.6)[..., None]
    if grain:
        a += np.random.default_rng(seed).normal(0, grain, (h, w, 1)).astype(np.float32)
    out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    out = out.filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=2))
    out.save(dst, optimize=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--bloom", type=float, default=0.35); ap.add_argument("--vignette", type=float, default=0.22)
    ap.add_argument("--grain", type=float, default=0.012)
    a = ap.parse_args(); os.makedirs(a.dst, exist_ok=True)
    for f in sorted(os.listdir(a.src)):
        if f.lower().endswith(".png"):
            finish(os.path.join(a.src, f), os.path.join(a.dst, f), a.bloom, a.vignette, a.grain); print("finished", f)
