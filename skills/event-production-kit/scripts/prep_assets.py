#!/usr/bin/env python3
"""Make every logo version, photo and QR the kit needs, in WORK/assets/.

python3 prep_assets.py --kit kit.json --work work/

From kit.json: logo (required; transparent PNG best, a white background is removed), symbol and wordmark (optional:
if missing the logo is split at its largest empty horizontal gap, else the whole logo is used), photos.hero/crew,
contact.qr, real_photos.*.
Writes: logo_colour/white/primary, symbol_colour/white/primary, wordmark_colour/white/primary, hero.jpg, crew.jpg, qr.png, real/*.
"""
import argparse, json, os, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageOps

ap = argparse.ArgumentParser(); ap.add_argument("--kit", required=True); ap.add_argument("--work", required=True)
a = ap.parse_args()
K = json.load(open(a.kit)); base = os.path.dirname(os.path.abspath(a.kit))
OUT = os.path.join(a.work, "assets"); os.makedirs(os.path.join(OUT, "real"), exist_ok=True)
P = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
prim = tuple(int(K["colors"]["primary"][i:i + 2], 16) for i in (1, 3, 5))


def load_rgba(path):
    im = Image.open(P(path)).convert("RGBA"); arr = np.array(im)
    if arr[..., 3].min() == 255:                       # no transparency: key out a light background
        rgb = arr[..., :3].astype(int); d = 765 - rgb.sum(2)
        arr[..., 3] = np.clip(d * 6, 0, 255).astype(np.uint8)
    im = Image.fromarray(arr); bb = im.getbbox()
    return im.crop(bb) if bb else im


def tint(im, col):
    arr = np.array(im); arr[..., 0], arr[..., 1], arr[..., 2] = col; return Image.fromarray(arr)


def upscale(im, minw=2400):
    if im.width < minw:
        k = minw / im.width; im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    return im


def save_set(im, name):
    im = upscale(im)
    im.save(os.path.join(OUT, f"{name}_colour.png"))
    tint(im, (255, 255, 255)).save(os.path.join(OUT, f"{name}_white.png"))
    tint(im, prim).save(os.path.join(OUT, f"{name}_primary.png"))
    tint(im, (26, 26, 28)).save(os.path.join(OUT, f"{name}_black.png"))


logo = load_rgba(K["logo"]); save_set(logo, "logo")
sym = load_rgba(K["symbol"]) if K.get("symbol") else None
wm = load_rgba(K["wordmark"]) if K.get("wordmark") else None
if sym is None or wm is None:
    alpha = np.array(logo)[..., 3] > 20; rows = alpha.any(1); best = (0, 0, 0); run = None
    for y, r in enumerate(rows):
        if not r and run is None: run = y
        if r and run is not None:
            if y - run > best[0]: best = (y - run, run, y)
            run = None
    if best[0] > logo.height * 0.02:
        top = logo.crop((0, 0, logo.width, best[1])); bot = logo.crop((0, best[2], logo.width, logo.height))
        top = top.crop(top.getbbox()); bot = bot.crop(bot.getbbox())
        sym = sym or top; wm = wm or bot
        print(f"split logo at rows {best[1]}-{best[2]}: check symbol_colour.png and wordmark_colour.png")
    else:
        sym = sym or logo; wm = wm or logo
        print("no split gap: symbol and wordmark both use the full logo")
save_set(sym, "symbol"); save_set(wm, "wordmark")


def photo(key, fallback_name):
    src = K.get("photos", {}).get(key)
    dst = os.path.join(OUT, fallback_name)
    if src and os.path.exists(P(src)):
        ImageOps.exif_transpose(Image.open(P(src))).convert("RGB").save(dst, quality=90)
    else:                                               # placeholder: dark gradient with the symbol, never a fake photo
        im = Image.new("RGB", (1600, 1000), (14, 14, 16)); d = ImageDraw.Draw(im)
        for y in range(1000):
            k = y / 1000; d.line([(0, y), (1600, y)], fill=tuple(int(c * (1 - k) * .8 + 14 * k) for c in prim))
        s = tint(upscale(sym, 10), (255, 255, 255)); s.thumbnail((700, 400)); im.paste(s, ((1600 - s.width) // 2, (1000 - s.height) // 2), s)
        im.save(dst, quality=90); print(f"no photos.{key}: placeholder made ({fallback_name})")


photo("hero", "hero.jpg"); photo("crew", "crew.jpg")
try:
    import qrcode
    q = qrcode.QRCode(border=2, box_size=20); q.add_data(K.get("contact", {}).get("qr") or "https://" + K.get("contact", {}).get("website", "").replace("www.", "")); q.make()
    q.make_image(fill_color="#1A1A1C", back_color="white").save(os.path.join(OUT, "qr.png"))
except ImportError:
    print("pip install qrcode for the booth QR")
for k, v in K.get("real_photos", {}).items():
    for i, f in enumerate(v if isinstance(v, list) else [v]):
        if os.path.exists(P(f)):
            ImageOps.exif_transpose(Image.open(P(f))).convert("RGB").save(os.path.join(OUT, "real", f"{k}_{i}.jpg"), quality=90)
print("assets ->", OUT)
