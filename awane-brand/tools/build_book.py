#!/usr/bin/env python3
"""Build a full Brand Identity Book + print-ready production files from a prepared logo.

Usage:
  python3 build_book.py --brand brand.json --work WORKDIR --out OUTDIR

WORKDIR must contain the output of prep_logo.py (logo.png, symbol.png, [wordmark.png], palette.json).
OUTDIR receives:
  <Name>_Brand-Identity-Book_SCREEN.pdf      16:9 pages, 1440x810 (phone / screen / sharing)
  <Name>_Brand-Identity-Book_PRINT.pdf       320x180 mm trim + 3 mm bleed + crop marks (print shop)
  <Name>_Brand-Identity-Book_A4.pdf          A4 landscape, office printer, white margins
  print/  ...production files at real size with bleed and crop marks
  logos/  ...PNG logo pack in every colour (+ SVG master if supplied)
  social/ ...PNG social posts 1080x1350, app icon 1024
  book.html                                  editable source
"""
import urllib.parse, argparse, base64, colorsys, glob, io, json, math, os, random, re, shutil, subprocess, sys, urllib.request
from html import escape as E
from PIL import Image

MM = 3.7795275591  # px per mm at 96 dpi

# ----------------------------------------------------------------------------- helpers

def rgb_of(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def uri(im):
    b = io.BytesIO(); im.save(b, "PNG"); return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def file_uri(path):
    ext = path.rsplit(".", 1)[-1].lower()
    mime = {"jpg": "jpeg", "jpeg": "jpeg", "png": "png", "webp": "webp"}.get(ext, "jpeg")
    im = Image.open(path)
    if max(im.size) > 2000:  # keep the html light
        im.thumbnail((2000, 2000)); b = io.BytesIO(); im.convert("RGB").save(b, "JPEG", quality=86)
        return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
    return f"data:image/{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def mono_mask(im):
    """Alpha mask for one-colour versions: white/near-white parts inside the logo become holes (knockout)."""
    rgb = im.convert("RGB")
    r, g, b = rgb.split()
    from PIL import ImageChops
    dist = ImageChops.invert(ImageChops.darker(ImageChops.darker(r, g), b))  # 255 - min(r,g,b) ~ distance from white
    dist = dist.point(lambda v: 255 if v >= 60 else int(v * 255 / 60))
    return ImageChops.multiply(im.getchannel("A"), dist)


_MASKS = {}


def recolour(im, hexcol):
    r, g, b = rgb_of(hexcol)
    key = id(im)
    if key not in _MASKS:
        _MASKS[key] = mono_mask(im)
    out = Image.new("RGBA", im.size, (r, g, b, 0)); out.putalpha(_MASKS[key]); return out


def ensure_font(family):
    """Install a Google font from github.com/google/fonts if the system lacks it."""
    have = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True).stdout
    if any(family.lower() == f.split(",")[0].strip().lower() for f in have.splitlines()):
        return True
    slug = family.lower().replace(" ", "")
    base = "https://raw.githubusercontent.com/google/fonts/main"
    for lic in ("ofl", "apache", "ufl"):
        try:
            meta = urllib.request.urlopen(f"{base}/{lic}/{slug}/METADATA.pb", timeout=20).read().decode()
        except Exception:
            continue
        names = sorted(set(re.findall(r'filename: "([^"]+)"', meta)))
        d = os.path.expanduser("~/.fonts"); os.makedirs(d, exist_ok=True); got = False
        for n in names:
            try:
                urllib.request.urlretrieve(f"{base}/{lic}/{slug}/" + urllib.parse.quote(n), os.path.join(d, n)); got = True
            except Exception:
                pass
        if got:
            subprocess.run(["fc-cache", "-f", d], capture_output=True); return True
    print(f"WARNING: font '{family}' not installed and not downloadable; a fallback font will be used.")
    return False


def star_path(cx, cy, r, inner=0.40):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * inner
        pts.append(f"{cx + rr * math.cos(a):.2f},{cy + rr * math.sin(a):.2f}")
    return "M" + " L".join(pts) + "Z"


def rays_svg(size, cols=("#CB9830", "#4390D9"), n=11, inner=0.42, spread=200):
    """Half sunburst of trapezoid rays radiating up from the bottom centre (the 'rays' motif)."""
    c = size / 2; out = []
    for i in range(n):
        a = math.radians(-90 - spread / 2 + spread * i / (n - 1))
        w = 0.055 if i % 2 == 0 else 0.042
        r0, r1 = size * inner / 2, size * (0.5 if i % 2 == 0 else 0.42)
        pts = []
        for r, dw in ((r0, w * 0.75), (r1, w)):
            for sgn in (-1, 1):
                aa = a + sgn * dw
                pts.append((c + r * math.cos(aa), size * 0.62 + r * math.sin(aa)))
        p = [pts[0], pts[2], pts[3], pts[1]]
        out.append(f'<path d="M{p[0][0]:.1f},{p[0][1]:.1f} L{p[1][0]:.1f},{p[1][1]:.1f} L{p[2][0]:.1f},{p[2][1]:.1f} L{p[3][0]:.1f},{p[3][1]:.1f}Z" fill="{cols[i % 2]}"/>')
    return f'<svg width="{size}" height="{size}" viewBox="0 0 {size} {size}">{"".join(out)}</svg>'


def star_svg(size, col):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 100 100"><path d="{star_path(50, 54, 50)}" fill="{col}"/></svg>'


def barcode(w, h, col="#111", seed=3):
    rnd = random.Random(seed); x = 0; bars = []
    while x < w:
        bw = rnd.choice([1, 1, 2, 3]); bars.append(f'<rect x="{x}" y="0" width="{bw}" height="{h}" fill="{col}"/>'); x += bw + rnd.choice([1, 2, 2, 3])
    return f'<svg width="{w}" height="{h}">{"".join(bars)}</svg>'


# ----------------------------------------------------------------------------- brand context

class B:
    pass


INDUSTRY = {
    "airline": {"ticket": True, "vehicle": True, "desk_sign": "CHECK-IN", "ticket_label": "Boarding pass", "cta": "Find flights", "search_fields": ["From", "To", "Depart", "Passengers"]},
    "transport": {"ticket": True, "vehicle": True, "desk_sign": "RECEPTION", "ticket_label": "Ticket", "cta": "Book a trip", "search_fields": ["From", "To", "Date", "Seats"]},
    "logistics": {"ticket": True, "vehicle": True, "desk_sign": "RECEPTION", "ticket_label": "Shipment label", "cta": "Track a parcel", "search_fields": ["From", "To", "Date", "Weight"]},
    "delivery": {"ticket": False, "vehicle": True, "desk_sign": "RECEPTION", "ticket_label": "Order", "cta": "Order now", "search_fields": ["Area", "Item", "Time", "Phone"]},
    "events": {"ticket": True, "vehicle": False, "desk_sign": "REGISTRATION", "ticket_label": "Event pass", "cta": "Get tickets", "search_fields": ["Event", "Date", "Guests", "Type"]},
    "hospitality": {"ticket": False, "vehicle": False, "desk_sign": "RECEPTION", "ticket_label": "Booking voucher", "cta": "Book a stay", "search_fields": ["Destination", "Check in", "Check out", "Guests"]},
    "tourism": {"ticket": True, "vehicle": False, "desk_sign": "WELCOME", "ticket_label": "Tour voucher", "cta": "Plan a trip", "search_fields": ["Destination", "Dates", "Guests", "Tour"]},
    "education": {"ticket": False, "vehicle": False, "desk_sign": "RECEPTION", "ticket_label": "Student card", "cta": "Apply now", "search_fields": ["Course", "Campus", "Start", "Mode"]},
    "general": {"ticket": False, "vehicle": False, "desk_sign": "RECEPTION", "ticket_label": "Pass", "cta": "Get in touch", "search_fields": ["Service", "Budget", "Date", "Contact"]},
}
for _k in ("hotel",): INDUSTRY[_k] = INDUSTRY["hospitality"]
for _k in ("ngo", "training"): INDUSTRY[_k] = INDUSTRY["education"]
for _k in ("agency", "corporate"): INDUSTRY[_k] = INDUSTRY["general"]


def load_brand(brand_path, work):
    d = json.load(open(brand_path))
    ind = INDUSTRY.get(d.get("industry", "general"), INDUSTRY["general"])
    for k, v in ind.items():
        d.setdefault(k, v)
    meta = json.load(open(os.path.join(work, "palette.json")))
    pal = {c["name"].lower(): c for c in meta["palette"]}
    for k, v in (d.get("colours") or {}).items():  # manual overrides
        pal[k.lower()]["hex"] = v; pal[k.lower()]["rgb"] = list(rgb_of(v))
    for k, v in (d.get("cmyk_override") or {}).items():
        pal[k.lower()]["cmyk"] = v
    for c in meta["palette"]:
        c.update(pal[c["name"].lower()])
    b = B(); b.d = d; b.meta = meta; b.pal = pal
    b.P = pal["primary"]["hex"]; b.D = pal["deep"]["hex"]; b.N = pal["navy"]["hex"]; b.L = pal["pale"]["hex"]; b.A = pal["accent"]["hex"]
    b.name = d["name"]; b.alt = d.get("name_alt"); b.alt_dir = d.get("name_alt_dir", "ltr"); b.alt_font = d.get("name_alt_font", "")
    b.H = d.get("fonts", {}).get("heading", "Montserrat"); b.T = d.get("fonts", {}).get("body", "Rubik")
    b.Disp = d.get("fonts", {}).get("display")
    for f in [b.H, b.T] + ([b.Disp] if b.Disp else []) + ([b.alt_font] if b.alt_font else []):
        ensure_font(f)
    logo = Image.open(os.path.join(work, "logo.png")).convert("RGBA")
    sym = Image.open(os.path.join(work, "symbol.png")).convert("RGBA")
    wpath = os.path.join(work, "wordmark.png")
    word = Image.open(wpath).convert("RGBA") if os.path.exists(wpath) else None
    b.logo_im, b.sym_im, b.word_im = logo, sym, word
    b.multicolour = d.get("logo_multicolour", False)
    cols = {"primary": b.P, "white": "#FFFFFF", "navy": b.N, "black": "#111111", "deep": b.D, "pale": b.L, "accent": b.A, "red": "#D93B30"}
    b.img = {}; b.R = {}
    for k, c in cols.items():
        b.img[f"logo_{k}"] = uri(recolour(logo, c)); b.img[f"sym_{k}"] = uri(recolour(sym, c))
    if b.multicolour:
        b.img["logo_primary"] = uri(logo); b.img["sym_primary"] = uri(sym)
    # optional full-colour reverse artwork (e.g. navy parts turned white) used wherever the white logo sits on dark colour
    for part, fn in (("logo", "logo_reverse.png"), ("sym", "symbol_reverse.png")):
        rp = os.path.join(work, fn)
        if os.path.exists(rp):
            r = Image.open(rp).convert("RGBA")
            b.img[f"{part}_white"] = uri(r)
            b.img[f"{part}_mono_white"] = uri(recolour(r, "#FFFFFF"))
    b.reverse_im = {k: Image.open(os.path.join(work, f)).convert("RGBA") for k, f in (("logo", "logo_reverse.png"), ("symbol", "symbol_reverse.png")) if os.path.exists(os.path.join(work, f))}
    b.logo_ratio = logo.width / logo.height; b.sym_ratio = sym.width / sym.height
    b.photos = [file_uri(p) for p in d.get("photos", []) if os.path.exists(p)]
    b.hero = file_uri(d["hero_image"]) if d.get("hero_image") and os.path.exists(d["hero_image"]) else (b.photos[0] if b.photos else None)
    b.vehicle_img = file_uri(d["vehicle_image"]) if d.get("vehicle_image") and os.path.exists(d["vehicle_image"]) else None
    b.industry = d.get("industry", "general")
    b.motif = d.get("motif", "star")
    b.web = d.get("website", "example.com"); b.email = d.get("email", f"name@{b.web}"); b.phone = d.get("phone", "+000 00 000 0000")
    b.address = d.get("address", "Head Office")
    b.city = d.get("city", "")
    b.tag = d.get("brand_line", ["Our promise.", "Our pride.", "Our future."])
    b.mission = d.get("mission", " ".join(b.tag))
    return b


def L(b, colour="primary", h=40, style=""):
    return f'<img class="lg" src="{b.img["logo_" + colour]}" style="height:{h}px;{style}">'


def S(b, colour="primary", h=40, style=""):
    return f'<img class="lg" src="{b.img["sym_" + colour]}" style="height:{h}px;{style}">'


def GS(b, h, style=""):
    """Ghost symbol for faded backgrounds: always one flat colour (faded multi-colour artwork turns muddy)."""
    key = "sym_mono_white" if "sym_mono_white" in b.img else "sym_white"
    return f'<img class="lg" src="{b.img[key]}" style="height:{h}px;{style}">'


def motif(b, size, col):
    if b.motif == "rays":
        return rays_svg(size, (b.A, "#FFFFFF" if col == "#FFFFFF" else b.D))
    if b.motif == "star":
        return star_svg(size, col)
    if b.motif == "dot":
        return f'<svg width="{size}" height="{size}"><circle cx="{size/2}" cy="{size/2}" r="{size/2}" fill="{col}"/></svg>'
    return ""


def alt(b, size=20, col="inherit", style=""):
    if not b.alt:
        return ""
    ff = f"font-family:'{b.alt_font}',sans-serif;" if b.alt_font else ""
    return f'<div dir="{b.alt_dir}" style="font-size:{size}px;color:{col};font-weight:600;{ff}{style}">{E(b.alt)}</div>'


# ----------------------------------------------------------------------------- pattern

def pattern(b, cols, rows, cell, seed=7, symbol=True):
    rnd = random.Random(seed)
    fills = [b.P, b.P, b.D, b.L, "#FFFFFF"]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{cols*cell}" height="{rows*cell}" viewBox="0 0 {cols*cell} {rows*cell}">']
    c = cell
    for r in range(rows):
        for q in range(cols):
            x, y = q * c, r * c
            bg = rnd.choice(fills); fg = rnd.choice([f for f in fills if f != bg])
            out.append(f'<rect x="{x}" y="{y}" width="{c}" height="{c}" fill="{bg}"/>')
            t = rnd.choices(["qc", "hc", "tri", "leaf", "motif", "sym", "solid"], [5, 4, 3, 3, 1.4 if b.motif != "none" else 0, 1.2 if symbol else 0, 1])[0]
            o = rnd.randrange(4)
            corners = [(x, y), (x + c, y), (x + c, y + c), (x, y + c)]
            cx, cy = corners[o]
            if t == "qc":
                sx = 1 if cx == x else -1; sy = 1 if cy == y else -1
                out.append(f'<path d="M{cx},{cy} L{cx + sx*c},{cy} A{c},{c} 0 0 {1 if sx*sy>0 else 0} {cx},{cy + sy*c} Z" fill="{fg}"/>')
            elif t == "hc":
                if o == 0: out.append(f'<path d="M{x},{y+c} A{c/2},{c/2} 0 0 1 {x+c},{y+c} Z" fill="{fg}"/>')
                elif o == 1: out.append(f'<path d="M{x},{y} A{c/2},{c/2} 0 0 0 {x+c},{y} Z" fill="{fg}"/>')
                elif o == 2: out.append(f'<path d="M{x},{y} A{c/2},{c/2} 0 0 1 {x},{y+c} Z" fill="{fg}"/>')
                else: out.append(f'<path d="M{x+c},{y} A{c/2},{c/2} 0 0 0 {x+c},{y+c} Z" fill="{fg}"/>')
            elif t == "tri":
                p = [corners[o], corners[(o + 1) % 4], corners[(o + 2) % 4]]
                out.append(f'<path d="M{p[0][0]},{p[0][1]} L{p[1][0]},{p[1][1]} L{p[2][0]},{p[2][1]} Z" fill="{fg}"/>')
            elif t == "leaf":
                a, d2 = corners[o], corners[(o + 2) % 4]
                out.append(f'<path d="M{a[0]},{a[1]} A{c},{c} 0 0 1 {d2[0]},{d2[1]} A{c},{c} 0 0 1 {a[0]},{a[1]} Z" fill="{fg}"/>')
            elif t == "motif":
                col = "#FFFFFF" if bg in (b.P, b.D) else b.P
                if b.motif == "star":
                    out.append(f'<path d="{star_path(x + c/2, y + c*0.54, c*0.32)}" fill="{col}"/>')
                elif b.motif == "rays":
                    out[-1] = f'<rect x="{x}" y="{y}" width="{c}" height="{c}" fill="{b.P}"/>'
                    for k in range(7):
                        aa = math.radians(-180 + 180 * k / 6)
                        r0, r1 = c * 0.22, c * (0.48 if k % 2 == 0 else 0.4)
                        wd = 0.10 if k % 2 == 0 else 0.08
                        pts = [(x + c/2 + r * math.cos(aa + sg * wd * (0.7 if r == r0 else 1)), y + c * 0.9 + r * math.sin(aa + sg * wd * (0.7 if r == r0 else 1))) for r, sg in ((r0, -1), (r1, -1), (r1, 1), (r0, 1))]
                        out.append('<path d="M' + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts) + f'Z" fill="{b.A if k % 2 == 0 else b.D}"/>')
                else:
                    out.append(f'<circle cx="{x+c/2}" cy="{y+c/2}" r="{c*0.22}" fill="{col}"/>')
            elif t == "sym":
                bgc = rnd.choice([b.L, "#FFFFFF"]); out[-1] = f'<rect x="{x}" y="{y}" width="{c}" height="{c}" fill="{bgc}"/>'
                hh = c * 0.6; ww = hh * b.sym_ratio
                out.append(f'<image href="{b.img["sym_primary"]}" x="{x + (c-ww)/2}" y="{y + (c-hh)/2}" width="{ww}" height="{hh}"/>')
    out.append("</svg>")
    return "".join(out)


def tiles_legend(b, c=70):
    items = []
    def box(inner, bg):
        return f'<svg width="{c}" height="{c}" viewBox="0 0 {c} {c}"><rect width="{c}" height="{c}" fill="{bg}"/>{inner}</svg>'
    items.append(box(f'<path d="M0,0 L{c},0 A{c},{c} 0 0 0 0,{c} Z" fill="{b.P}"/>', "#fff"))
    items.append(box(f'<path d="M0,0 A{c/2},{c/2} 0 0 0 {c},0 Z" fill="{b.P}"/><path d="M0,{c} A{c/2},{c/2} 0 0 1 {c},{c} Z" fill="{b.P}"/>', "#fff"))
    items.append(box(f'<path d="M0,0 A{c},{c} 0 0 1 {c},{c} A{c},{c} 0 0 1 0,0Z" fill="#fff"/>', b.P))
    items.append(box(f'<path d="M0,{c} L{c},0 L{c},{c}Z" fill="{b.P}"/>', b.L))
    if b.motif == "star":
        items.append(box(f'<path d="{star_path(c/2, c*0.54, c*0.32)}" fill="#fff"/>', b.P))
    if b.motif == "rays":
        items.append(f'<div style="width:{c}px;height:{c}px;background:{b.P};display:inline-block">{rays_svg(c, (b.A, b.D))}</div>')
    hh = c * .6
    items.append(box(f'<image href="{b.img["sym_primary"]}" x="{(c-hh*b.sym_ratio)/2}" y="{c*.2}" height="{hh}" width="{hh*b.sym_ratio}"/>', b.L))
    return "".join(items)


# ----------------------------------------------------------------------------- vehicle drawings

def aircraft(b, w=900):
    h = w * 0.3
    tail_sym_h = 95; tail_sym_w = tail_sym_h * b.sym_ratio
    return f'''<svg width="{w}" height="{h}" viewBox="0 0 1000 300">
 <defs><linearGradient id="fus" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".75" stop-color="#f1f3f6"/><stop offset="1" stop-color="#d9dde3"/></linearGradient></defs>
 <path d="M640,190 L760,250 L800,250 L720,188Z" fill="#c9ced6"/>
 <path d="M60,160 C60,128 95,118 140,116 L860,112 L960,128 C975,135 975,160 960,168 L860,192 L140,196 C95,196 60,188 60,160Z" fill="url(#fus)" stroke="#b9c0ca" stroke-width="1"/>
 <path d="M70,170 C120,172 180,168 860,160 L955,158 C950,166 940,170 860,176 L140,184 C105,184 80,180 70,170Z" fill="{b.D}"/>
 <path d="M800,116 L900,10 L960,10 L935,126Z" fill="{b.P}"/>
 <image href="{b.img['sym_white']}" x="{902 - tail_sym_w/2}" y="20" width="{tail_sym_w}" height="{tail_sym_h}"/>
 <path d="M860,118 L985,104 L985,116 L880,130Z" fill="{b.P}"/>
 <path d="M83,140 C90,128 112,124 128,124 L132,142Z" fill="#2a3442"/>
 {''.join(f'<rect x="{180 + i*22}" y="136" width="9" height="12" rx="4" fill="#3b4656"/>' for i in range(28))}
 <text x="200" y="128" font-family="{b.H}" font-weight="800" font-style="italic" font-size="17" fill="#111">{E(b.name.upper())}</text>
 {f'<text x="700" y="128" text-anchor="end" font-size="15" fill="#111" font-weight="600">{E(b.alt)}</text>' if b.alt else ''}
 <path d="M380,180 L560,186 L640,200 L420,205Z" fill="#b7bec8"/>
 <ellipse cx="455" cy="214" rx="62" ry="22" fill="#e4e8ed" stroke="#aab2bd"/><ellipse cx="400" cy="214" rx="10" ry="20" fill="#36404d"/>
 <rect x="150" y="196" width="6" height="40" fill="#6b7480"/><circle cx="153" cy="244" r="11" fill="#222"/>
 <rect x="500" y="200" width="6" height="40" fill="#6b7480"/><circle cx="497" cy="246" r="12" fill="#222"/><circle cx="512" cy="246" r="12" fill="#222"/>
</svg>'''


def van(b, w=900):
    lh = 70; lw = lh * b.logo_ratio
    return f'''<svg width="{w}" height="{w*0.42}" viewBox="0 0 1000 420">
 <path d="M40,330 L40,90 C40,70 55,60 75,60 L720,60 C760,60 800,80 830,120 L930,230 C950,250 960,270 960,300 L960,330Z" fill="#fff" stroke="#b9c0ca" stroke-width="2"/>
 <path d="M735,80 L800,80 C815,80 830,92 840,105 L905,200 L735,200Z" fill="#33404f"/>
 <rect x="40" y="250" width="920" height="45" fill="{b.P}"/><rect x="40" y="295" width="920" height="12" fill="{b.D}"/>
 <image href="{b.img['logo_primary']}" x="90" y="{150-lh/2}" width="{lw}" height="{lh}"/>
 <text x="90" y="283" font-family="{b.T}" font-size="24" fill="#fff">{E(b.web)}</text>
 <circle cx="230" cy="340" r="52" fill="#222"/><circle cx="230" cy="340" r="22" fill="#9aa3ad"/>
 <circle cx="800" cy="340" r="52" fill="#222"/><circle cx="800" cy="340" r="22" fill="#9aa3ad"/>
</svg>'''


def vehicle(b, w=900):
    if b.vehicle_img:
        return f'<img src="{b.vehicle_img}" style="width:{w}px">'
    return aircraft(b, w) if b.industry == "airline" else van(b, w)


# ----------------------------------------------------------------------------- real-size components (px at 96dpi)
# Each returns (html, width_px, height_px, bg) so it can be shown scaled in the book AND printed at size.

def card_front(b):
    w, h = 85 * MM, 55 * MM
    return f'<div class="cmp" style="width:{w}px;height:{h}px;background:{b.P};display:flex;align-items:center;justify-content:center">{L(b,"white",h*0.2)}</div>', w, h, b.P


def card_back(b):
    w, h = 85 * MM, 55 * MM
    c = b.d.get("sample_person", {"name": "Name Surname", "title": "Job title"})
    return f'''<div class="cmp" style="width:{w}px;height:{h}px;background:#fff;position:relative;font-family:'{b.T}';color:{b.N}">
 <div style="position:absolute;left:{6*MM}px;top:{7*MM}px;font-family:'{b.H}';font-weight:800;font-size:15px;color:{b.P}">{E(c['name'])}</div>
 <div style="position:absolute;left:{6*MM}px;top:{12*MM}px;font-size:8.5px">{E(c['title'])}</div>
 <div style="position:absolute;left:{6*MM}px;bottom:{6*MM}px;font-size:7.5px;line-height:1.5">{E(b.phone)}<br>{E(b.email)}<br>{E(b.web)}</div>
 <div style="position:absolute;right:{6*MM}px;bottom:{6*MM}px">{S(b,"primary",13*MM)}</div></div>''', w, h, "#fff"


def letterhead(b, design):
    w, h = 210 * MM, 297 * MM
    m = 20 * MM
    foot = f'<div style="font-size:8px;color:{b.N};opacity:.8">{E(b.address)} · {E(b.phone)} · {E(b.email)} · {E(b.web)}</div>'
    body = f'''<div style="position:absolute;left:{m}px;top:{72*MM}px;right:{m}px;font-size:10.5px;color:{b.N};line-height:1.6">
     <div style="display:flex;gap:40px;font-size:9px;margin-bottom:28px"><span>Ref: ______________</span><span>Date: ______________</span></div></div>'''
    inner = ""
    if design == "classic":
        inner = f'''<div style="position:absolute;left:{m}px;top:{16*MM}px">{L(b,"primary",11*MM)}</div>
        <div style="position:absolute;right:{m}px;top:{17*MM}px;text-align:right">{alt(b,13,b.N)}<div style="font-size:8px;color:{b.N};margin-top:4px">{E(b.address)}<br>{E(b.phone)}</div></div>
        <div style="position:absolute;left:{m}px;right:{m}px;top:{34*MM}px;height:1.5px;background:{b.P}"></div>
        <div style="position:absolute;left:{m}px;right:{m}px;top:{35.5*MM}px;height:1px;background:{b.A}"></div>
        <div style="position:absolute;left:0;right:0;bottom:{10*MM}px;padding:0 {m}px">{foot}</div>
        <div style="position:absolute;left:0;right:0;bottom:0;height:{6*MM}px;background:{b.P}"></div>'''
    elif design == "sidebar":
        inner = f'''<div style="position:absolute;left:0;top:0;bottom:0;width:{12*MM}px;background:{b.P}"></div>
        <div style="position:absolute;left:{3.5*MM}px;bottom:{20*MM}px;transform-origin:left bottom;transform:rotate(-90deg) translate(0,{5*MM}px);white-space:nowrap;color:#fff;font-family:'{b.H}';font-weight:700;letter-spacing:4px;font-size:10px">{E(b.name.upper())} · {E(b.web)}</div>
        <div style="position:absolute;left:{m+8*MM}px;top:{16*MM}px">{L(b,"primary",11*MM)}</div>
        <div style="position:absolute;right:{m}px;top:{17*MM}px;text-align:right">{alt(b,13,b.N)}<div style="font-size:8px;color:{b.N};margin-top:4px">{E(b.address)}<br>{E(b.phone)}<br>{E(b.email)}</div></div>
        <div style="position:absolute;left:{m+8*MM}px;right:{m}px;bottom:{12*MM}px">{foot}</div>'''
        body = body.replace(f"left:{m}px", f"left:{m+8*MM}px", 1)
    elif design == "band":
        inner = f'''<div style="position:absolute;left:0;right:0;top:0;height:{38*MM}px;background:{b.P}"></div>
        <div style="position:absolute;left:{m}px;top:{13.5*MM}px">{L(b,"white",11*MM)}</div>
        <div style="position:absolute;right:{m}px;top:{14*MM}px;text-align:right">{alt(b,13,"#fff")}</div>
        <div style="position:absolute;left:0;right:0;top:{38*MM}px;height:{2.5*MM}px;background:{b.N}"></div>
        <div style="position:absolute;right:{14*MM}px;top:{120*MM}px;opacity:.07">{S(b,"primary",130*MM)}</div>
        <div style="position:absolute;left:{m}px;right:{m}px;bottom:{14*MM}px;border-top:1px solid {b.A};padding-top:8px">{foot}</div>'''
    else:  # route
        inner = f'''<svg style="position:absolute;left:0;top:0" width="{w}" height="{60*MM}"><path d="M{m},{40*MM} Q{w/2},{8*MM} {w-m},{40*MM}" stroke="{b.P}" stroke-width="1.6" stroke-dasharray="5 5" fill="none"/>
        <circle cx="{m}" cy="{40*MM}" r="5" fill="{b.P}"/><circle cx="{w-m}" cy="{40*MM}" r="5" fill="{b.P}"/></svg>
        <div style="position:absolute;left:0;right:0;top:{15*MM}px;text-align:center">{L(b,"primary",10*MM)}</div>
        <div style="position:absolute;left:{m}px;top:{46*MM}px;font-size:8px;color:{b.N}">{E(b.address)}</div>
        <div style="position:absolute;right:{m}px;top:{46*MM}px;font-size:8px;color:{b.N}">{E(b.phone)} · {E(b.email)}</div>
        <svg style="position:absolute;right:0;bottom:0" width="{55*MM}" height="{55*MM}"><path d="M{55*MM},0 L{55*MM},{55*MM} L0,{55*MM}Z" fill="{b.P}"/><path d="M{55*MM},{14*MM} L{55*MM},{17*MM} L{17*MM},{55*MM} L{14*MM},{55*MM}Z" fill="{b.N}"/></svg>
        <div style="position:absolute;right:{8*MM}px;bottom:{8*MM}px">{S(b,"white",14*MM)}</div>
        <div style="position:absolute;left:{m}px;right:{70*MM}px;bottom:{12*MM}px">{foot}</div>'''
    return f'<div class="cmp" style="width:{w}px;height:{h}px;background:#fff;position:relative;font-family:\'{b.T}\';overflow:hidden">{inner}{body}</div>', w, h, "#fff"


def envelope(b):
    w, h = 220 * MM, 110 * MM
    return f'''<div class="cmp" style="width:{w}px;height:{h}px;background:#fff;position:relative;font-family:'{b.T}';color:{b.N};overflow:hidden">
 <div style="position:absolute;left:{12*MM}px;top:{10*MM}px">{L(b,"primary",9*MM)}</div>
 <div style="position:absolute;left:{12*MM}px;top:{22*MM}px;font-size:7.5px">{E(b.address)}</div>
 <div style="position:absolute;left:{120*MM}px;top:{58*MM}px;font-size:10px;line-height:1.6">Name Surname<br>Company<br>Street and city</div>
 <div style="position:absolute;left:0;right:0;bottom:0;height:{5*MM}px;background:{b.P}"></div></div>''', w, h, "#fff"


def stamps(b):
    ink = b.d.get("stamp_ink", b.D)
    city = (b.city or "Head office").upper()
    nm = E(b.d.get("stamp_top", b.name).upper()); alt_t = E(b.d["stamp_bottom"]) if b.d.get("stamp_bottom") else (E(b.alt) if b.alt else E(city))
    centre = E(b.d.get("stamp_centre", "HEAD OFFICE"))
    sh = 46; sw = sh * b.sym_ratio
    oval = f'''<svg width="420" height="290" viewBox="0 0 420 290"><defs>
 <path id="ot" d="M50,150 A160,110 0 0 1 370,150"/><path id="ob" d="M40,150 A170,118 0 0 0 380,150"/></defs>
 <ellipse cx="210" cy="145" rx="200" ry="135" fill="none" stroke="{ink}" stroke-width="6"/>
 <ellipse cx="210" cy="145" rx="150" ry="92" fill="none" stroke="{ink}" stroke-width="3"/>
 <text font-family="{b.H}" font-weight="800" font-size="30" fill="{ink}" letter-spacing="3"><textPath href="#ot" startOffset="50%" text-anchor="middle">{nm}</textPath></text>
 <text font-size="24" font-weight="700" fill="{ink}" font-family="{b.H}" letter-spacing="3"><textPath href="#ob" startOffset="50%" text-anchor="middle" dominant-baseline="hanging">{alt_t}</textPath></text>
 <image href="{b.img['sym_navy'] if ink==b.N else b.img['sym_deep']}" x="{210-sw/2}" y="70" width="{sw}" height="{sh}"/>
 <text x="210" y="155" text-anchor="middle" font-family="{b.H}" font-weight="800" font-size="27" fill="{ink}" letter-spacing="2">{centre}</text>
 <text x="210" y="185" text-anchor="middle" font-family="{b.H}" font-weight="700" font-size="14" fill="{ink}" letter-spacing="3">{E(city)}</text>
 <path d="{star_path(40,148,9)}" fill="{ink}"/><path d="{star_path(380,148,9)}" fill="{ink}"/></svg>'''
    est = b.d.get("founded", "")
    seal = f'''<svg width="220" height="220" viewBox="0 0 220 220"><defs><path id="st" d="M30,110 A80,80 0 0 1 190,110"/><path id="sb" d="M22,110 A88,88 0 0 0 198,110"/></defs>
 <circle cx="110" cy="110" r="104" fill="none" stroke="{ink}" stroke-width="5"/><circle cx="110" cy="110" r="70" fill="none" stroke="{ink}" stroke-width="2.5"/>
 <text font-family="{b.H}" font-weight="800" font-size="19" fill="{ink}" letter-spacing="2"><textPath href="#st" startOffset="50%" text-anchor="middle">{nm}</textPath></text>
 <text font-family="{b.H}" font-weight="700" font-size="13" fill="{ink}" letter-spacing="2"><textPath href="#sb" startOffset="50%" text-anchor="middle" dominant-baseline="hanging">{E(city)}</textPath></text>
 <image href="{b.img['sym_deep']}" x="{110-sw*0.4}" y="62" width="{sw*0.8}" height="{sh*0.8}"/>
 {f'<text x="110" y="140" text-anchor="middle" font-family="{b.H}" font-weight="700" font-size="12" fill="{ink}">EST. {E(str(est))}</text>' if est else ''}</svg>'''
    rec = f'''<div style="width:300px;height:170px;border:4px solid {ink};border-radius:10px;padding:8px;box-sizing:border-box"><div style="border:2px solid {ink};border-radius:6px;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;color:{ink};font-family:'{b.H}'">
 <img src="{b.img['logo_deep']}" style="height:22px"><div style="font-weight:800;font-size:28px;letter-spacing:5px">· RECEIVED ·</div><div style="font-size:10px;font-weight:700;letter-spacing:1px">DATE ________  BY ________</div></div></div>'''
    return oval, seal, rec


def ticket(b, w=620, h=250, kind="pass"):
    locs = b.d.get("locations", [])
    a = locs[0] if locs else {"code": "AAA", "name": "From"}
    z = locs[1] if len(locs) > 1 else {"code": "BBB", "name": "To"}
    label = b.d.get("ticket_label", "Boarding pass" if b.industry == "airline" else "Pass")
    icon = "✈" if b.industry == "airline" else "→"
    return f'''<div class="cmp" style="width:{w}px;height:{h}px;display:flex;font-family:'{b.T}';border-radius:14px;overflow:hidden;box-shadow:0 18px 40px rgba(0,0,0,.18)">
 <div style="flex:1;background:#fff;position:relative">
  <div style="background:{b.P};height:46px;display:flex;align-items:center;justify-content:space-between;padding:0 20px">{L(b,"white",18)}<span style="color:#fff;font-size:12px">{E(label)}</span></div>
  <div style="display:flex;align-items:center;gap:16px;padding:18px 20px 0;color:{b.P};font-family:'{b.H}';font-weight:800;font-size:40px">{E(a['code'])}<span style="font-size:20px;color:{b.N}">— {icon} —</span>{E(z['code'])}</div>
  <div style="display:flex;justify-content:space-between;padding:0 20px;font-size:10px;color:{b.N}"><span>{E(a.get('name',''))}</span><span>{E(z.get('name',''))}</span></div>
  <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:6px;padding:16px 20px;font-size:9px;color:#667">
   <div>Name<br><b style="color:{b.N};font-size:12px">SAMPLE / NAME</b></div><div>Ref<br><b style="color:{b.N};font-size:12px">{E(b.d.get('code_prefix','XX'))} 252</b></div><div>Seat / Gate<br><b style="color:{b.N};font-size:12px">1A</b></div><div>Date<br><b style="color:{b.N};font-size:12px">DD MMM</b></div></div>
  <div style="position:absolute;left:20px;bottom:14px">{barcode(220,30,b.N)}</div></div>
 <div style="width:{w*0.28}px;background:{b.P};border-left:2px dashed #fff;padding:16px;color:#fff;font-family:'{b.H}';font-weight:800;box-sizing:border-box">
  {L(b,"white",14)}<div style="font-size:24px;margin-top:26px">{E(a['code'])} {icon} {E(z['code'])}</div><div style="font-size:11px;font-weight:500;margin-top:10px">Seat 1A</div>
  <div style="margin-top:18px">{barcode(int(w*0.2),26,'#fff',5)}</div></div></div>'''


def badge(b, w=260, h=380):
    ev = b.d.get("event", {})
    title = ev.get("name", b.name); date = ev.get("date", ""); venue = ev.get("venue", "")
    return f'''<div class="cmp" style="width:{w}px;height:{h}px;background:{b.P};border-radius:12px;position:relative;overflow:hidden;font-family:'{b.H}';color:#fff">
 <div style="position:absolute;left:0;right:0;top:0;height:14px;background:{b.N}"></div>
 <div style="position:absolute;left:22px;top:34px">{L(b,"white",24)}</div>
 <div style="position:absolute;left:22px;top:90px;right:20px;font-weight:800;font-size:22px;line-height:1.1">{E(title)}</div>
 <div style="position:absolute;left:22px;top:178px;font-family:'{b.T}';font-size:11px">{E(date)}<br>{E(venue)}</div>
 <div style="position:absolute;right:-30px;bottom:40px;opacity:.18">{S(b,"white",210)}</div>
 <div style="position:absolute;left:0;right:0;bottom:0;height:70px;background:#fff;color:{b.P};display:flex;align-items:center;padding-left:22px;font-weight:800;font-size:22px">Guest Name</div></div>'''


def lanyard(b, w=40, h=380):
    reps = "".join(f'<div style="transform:rotate(90deg);margin:30px 0">{L(b,"white",12)}</div>' for _ in range(4))
    return f'<div style="width:{w}px;height:{h}px;background:{b.P};display:flex;flex-direction:column;align-items:center;justify-content:space-around;overflow:hidden;border-radius:4px">{reps}</div>'


def shirt(b, col, logo_col, w=300):
    collar = "#fff" if col != "#fff" else b.P
    return f'''<svg width="{w}" height="{w}" viewBox="0 0 300 300"><path d="M95,30 L60,45 L10,95 L40,135 L70,115 L70,285 L230,285 L230,115 L260,135 L290,95 L240,45 L205,30 C190,50 110,50 95,30Z" fill="{col}" stroke="rgba(0,0,0,.12)" stroke-width="2"/>
 <path d="M95,30 C110,52 190,52 205,30 L190,24 C175,40 125,40 110,24Z" fill="{collar}"/>
 <path d="M140,46 L150,90 L160,46Z" fill="{collar}" opacity=".9"/><circle cx="150" cy="68" r="2.5" fill="{collar}"/><circle cx="150" cy="82" r="2.5" fill="{collar}"/>
 <path d="M10,95 L40,135 L46,127 L17,87Z" fill="{collar}"/><path d="M290,95 L260,135 L254,127 L283,87Z" fill="{collar}"/>
 <image href="{b.img['logo_' + logo_col]}" x="170" y="90" width="48" height="{48/b.logo_ratio}"/></svg>'''


def tote(b, blue=True, w=260):
    bg = b.P if blue else "#F4F5F7"
    inner = (f'<image href="{b.img["sym_white"]}" x="{130-60*b.sym_ratio}" y="110" width="{120*b.sym_ratio}" height="120"/>' if blue else
             f'<image href="{b.img["logo_primary"]}" x="50" y="90" width="160" height="{160/b.logo_ratio}"/>'
             f'<foreignObject x="60" y="150" width="140" height="110"><div xmlns="http://www.w3.org/1999/xhtml" style="width:140px;height:110px;overflow:hidden">{pattern(b,4,3,35,seed=11)}</div></foreignObject>')
    return f'''<svg width="{w}" height="{w*1.25}" viewBox="0 0 260 325"><path d="M80,60 C80,0 180,0 180,60" stroke="{bg if blue else '#e3e6ea'}" stroke-width="10" fill="none"/>
 <rect x="20" y="60" width="220" height="255" fill="{bg}" stroke="rgba(0,0,0,.08)"/>{inner}</svg>'''


def mug(b, blue=True, w=200):
    bg = b.P if blue else "#fff"; lc = "white" if blue else "primary"
    return f'''<svg width="{w}" height="{w}" viewBox="0 0 200 200"><path d="M150,70 C190,70 190,140 150,140" stroke="{bg}" stroke-width="16" fill="none"/><path d="M150,70 C190,70 190,140 150,140" stroke="rgba(0,0,0,.08)" stroke-width="16" fill="none"/>
 <rect x="30" y="40" width="125" height="140" rx="10" fill="{bg}" stroke="rgba(0,0,0,.1)"/><ellipse cx="92" cy="42" rx="62" ry="8" fill="{b.D if blue else '#eee'}"/>
 <image href="{b.img['logo_' + lc]}" x="45" y="{110 - 95/b.logo_ratio/2}" width="95" height="{95/b.logo_ratio}"/></svg>'''


def bottle(b, blue=True, w=110):
    bg = b.P if blue else "#fff"; lc = "white" if blue else "primary"; lw = 230
    return f'''<svg width="{w}" height="{w*3}" viewBox="0 0 110 330"><rect x="38" y="8" width="34" height="34" rx="6" fill="#333"/>
 <path d="M30,50 L80,50 L95,85 L95,315 C95,322 90,326 83,326 L27,326 C20,326 15,322 15,315 L15,85Z" fill="{bg}" stroke="rgba(0,0,0,.1)"/>
 <g transform="translate(62,{300}) rotate(-90)"><image href="{b.img['logo_' + lc]}" x="0" y="0" width="{lw}" height="{lw/b.logo_ratio}"/></g></svg>'''


def notebook(b, blue=True, w=240):
    h = w * 1.35
    if blue:
        inner = f'<div style="position:absolute;right:-{w*0.25}px;bottom:-{w*0.15}px;opacity:1">{S(b,"white",h*0.85)}</div><div style="position:absolute;left:24px;top:22px">{L(b,"white",16)}</div>'
        bg = b.P
    else:
        inner = f'<div style="position:absolute;right:0;top:0">{pattern(b,3,3,w*0.6/3,seed=4)}</div><div style="position:absolute;left:24px;bottom:22px">{L(b,"primary",16)}</div>'
        bg = "#fff"
    rings = "".join(f'<div style="width:14px;height:6px;border-radius:3px;background:#777;margin:{h/22}px 0"></div>' for _ in range(10))
    return f'<div style="position:relative;width:{w}px;height:{h}px;background:{bg};border-radius:4px 10px 10px 4px;overflow:hidden;box-shadow:0 16px 34px rgba(0,0,0,.18)">{inner}<div style="position:absolute;left:4px;top:10px">{rings}</div></div>'


def phone(b, screen, w=250):
    h = w * 2.05
    return f'<div style="width:{w}px;height:{h}px;border-radius:{w*0.15}px;background:#111;padding:9px;box-sizing:border-box;box-shadow:0 24px 50px rgba(0,0,0,.25)"><div style="width:100%;height:100%;border-radius:{w*0.12}px;overflow:hidden;background:#fff;position:relative;font-family:\'{b.T}\'">{screen}</div></div>'


def screens(b):
    head = f'<div style="padding:30px 16px 10px">{L(b,"primary",14)}</div>'
    hero = (f'<div style="height:200px;background:url({b.hero}) center/cover;position:relative"><div style="position:absolute;left:16px;bottom:16px;color:#fff;font-family:\'{b.H}\';font-weight:800;font-size:24px;line-height:1.05;text-shadow:0 2px 12px rgba(0,0,0,.35)">{E(b.d.get("app_headline", b.tag[0]))}</div></div>' if b.hero else
            f'<div style="height:200px;background:{b.P};position:relative;overflow:hidden"><div style="position:absolute;right:-20px;top:-10px;opacity:.25">{S(b,"white",230)}</div><div style="position:absolute;left:16px;bottom:16px;color:#fff;font-family:\'{b.H}\';font-weight:800;font-size:24px;line-height:1.05">{E(b.d.get("app_headline", b.tag[0]))}</div></div>')
    locs = b.d.get("locations", [{"code": "AAA"}, {"code": "BBB"}])
    a, z = locs[0]["code"], (locs[1] if len(locs) > 1 else locs[0])["code"]
    has_route = len(b.d.get("locations", [])) > 1
    chip = (f'<div style="margin:14px;padding:12px;border-radius:10px;background:{b.L};color:{b.P};font-family:\'{b.H}\';font-weight:800;font-size:18px;display:flex;justify-content:space-between">{E(a)}<span>→</span>{E(z)}</div>' if has_route else
            f'<div style="margin:14px;display:grid;grid-template-columns:1fr 1fr;gap:6px">' + "".join(f'<div style="padding:8px;border-radius:8px;background:{b.L};font-size:9px;color:{b.N}">{E(x)}<br><b>Choose</b></div>' for x in b.d.get("search_fields", [])[:4]) + '</div>')
    s1 = f'''{head}{hero}{chip}
    <div style="margin:0 14px;background:{b.P};color:#fff;border-radius:8px;padding:10px;text-align:center;font-family:'{b.H}';font-weight:700;font-size:12px">{E(b.d.get("cta","Get started"))}</div>'''
    lines = b.d.get("social_lines", [b.mission])
    s2_alt = f'''{head}<div style="margin:6px 14px;font-family:'{b.H}';font-weight:800;color:{b.N};font-size:16px">{E(b.d.get("app_list_title","Today"))}</div>''' + "".join(f'<div style="margin:8px 14px;border-radius:12px;background:{[b.P,b.L,b.D][i%3]};height:92px;padding:12px;color:{"#fff" if i%3!=1 else b.N};font-family:\'{b.H}\';font-weight:800;font-size:14px">{E(t)}</div>' for i, t in enumerate(lines[:3]))
    s2 = f'''{head}<div style="margin:6px 14px;font-family:'{b.H}';font-weight:800;color:{b.N};font-size:16px">{E(b.d.get("ticket_label","Your pass"))}</div>
    <div style="margin:0 14px;border-radius:12px;border:1px solid #e3e7ee;padding:14px"><div style="font-family:'{b.H}';font-weight:800;font-size:30px;color:{b.P}">{E(a)} → {E(z)}</div>
    <div style="font-size:9px;color:#778;margin:8px 0 14px">Ref {E(b.d.get('code_prefix','XX'))} 252 · Seat 1A · DD MMM</div>{barcode(180,70,b.N)}</div>
    <div style="position:absolute;bottom:0;left:0;right:0;height:46px;border-top:1px solid #eee;display:flex;justify-content:space-around;align-items:center;font-size:9px;color:{b.P}"><b>Home</b><span>Trips</span><span>Profile</span></div>'''
    s3 = f'<div style="position:absolute;inset:0;background:{b.P}"></div><div style="position:absolute;left:0;right:0;bottom:0">{pattern(b,4,5,58,seed=21)}</div><div style="position:absolute;left:0;right:0;top:120px;text-align:center">{L(b,"white",22)}</div>'
    return s1, (s2 if has_route else s2_alt), s3


def website(b, w=900):
    h = w * 0.6
    right = f'<div style="flex:1;background:url({b.hero}) center/cover"></div>' if b.hero else f'<div style="flex:1;overflow:hidden">{pattern(b,6,4,w*0.5/6,seed=31)}</div>'
    return f'''<div style="width:{w}px;border-radius:12px;overflow:hidden;box-shadow:0 30px 60px rgba(0,0,0,.25);background:#fff;font-family:'{b.T}'">
 <div style="height:26px;background:#e8eaee;display:flex;align-items:center;gap:6px;padding-left:12px"><i style="width:9px;height:9px;border-radius:50%;background:#f26"></i><i style="width:9px;height:9px;border-radius:50%;background:#fb3"></i><i style="width:9px;height:9px;border-radius:50%;background:#3c6"></i><span style="margin-left:20px;background:#fff;border-radius:5px;padding:2px 60px 2px 10px;font-size:10px;color:#667">{E(b.web)}</span></div>
 <div style="height:46px;background:{b.P};display:flex;align-items:center;justify-content:space-between;padding:0 26px">{L(b,"white",18)}<span style="color:#fff;font-size:11px;word-spacing:18px">{E(" ".join(b.d.get("nav",["Home","Services","About","Contact"])))}</span></div>
 <div style="display:flex;height:{h*0.55}px"><div style="width:44%;background:{b.P};padding:34px 26px;box-sizing:border-box;color:#fff;font-family:'{b.H}';font-weight:800;font-size:30px;line-height:1.08">{E(b.mission)}</div>{right}</div>
 <div style="margin:-22px 26px 0;position:relative;background:#fff;border-radius:10px;box-shadow:0 8px 24px rgba(0,0,0,.12);display:flex;align-items:center;padding:14px 18px;gap:26px;font-size:10px;color:{b.N}">
  {"".join(f'<div style="flex:1"><span style="color:#889">{E(x)}</span><br><b>Choose</b></div>' for x in b.d.get("search_fields",["From","To","Date","Guests"]))}<div style="background:{b.P};color:#fff;font-family:'{b.H}';font-weight:700;padding:10px 18px;border-radius:6px">{E(b.d.get("cta","Get started"))}</div></div>
 <div style="display:flex;gap:16px;padding:22px 26px 26px">{"".join(f'<div style="flex:1;height:{h*0.16}px;border-radius:8px;background:{c}"></div>' for c in (b.L, b.L, b.L))}</div></div>'''


def social(b, i):
    w, h = 432, 540
    lines = b.d.get("social_lines", ["Discover more.", "One brand. One promise.", "Book today."])
    line = lines[i % len(lines)]
    if i == 0:
        top = f'<div style="height:{h*0.62}px;background:url({b.hero}) center/cover"></div>' if b.hero else f'<div style="height:{h*0.62}px;overflow:hidden">{pattern(b,6,5,72,seed=41)}</div>'
        inner = f'{top}<div style="position:absolute;left:28px;top:26px">{L(b,"white",22)}</div><div style="position:absolute;left:28px;bottom:34px;right:28px;color:#fff;font-family:\'{b.H}\';font-weight:800;font-size:38px;line-height:1.05">{E(line)}</div>'
        bg = b.P
    elif i == 1:
        inner = f'<div style="position:absolute;left:28px;top:26px">{L(b,"white",22)}</div><div style="position:absolute;left:28px;top:110px;right:28px;color:#fff;font-family:\'{b.H}\';font-weight:800;font-size:46px;line-height:1.02">{E(line)}</div><div style="position:absolute;right:-40px;bottom:-30px;opacity:.95">{S(b,"white",300)}</div>'
        bg = b.P
    else:
        inner = f'<div style="height:{h*0.56}px;overflow:hidden">{pattern(b,6,4,72,seed=43)}</div><div style="position:absolute;left:28px;top:{h*0.62}px;right:28px;color:{b.P};font-family:\'{b.H}\';font-weight:800;font-size:36px;line-height:1.05">{E(line)}</div><div style="position:absolute;left:28px;bottom:26px">{L(b,"primary",20)}</div>'
        bg = "#fff"
    return f'<div class="cmp" style="width:{w}px;height:{h}px;background:{bg};position:relative;overflow:hidden">{inner}</div>', w, h, bg


def rollup(b, i):
    w, h = 80 * MM / 1, 200 * MM / 1  # designed at 1:10 (80 x 200 mm -> 800 x 2000 mm when printed)
    w, h = 302.4, 756
    foot = f'<div style="position:absolute;left:0;right:0;bottom:0;height:60px;background:{b.N if i!=3 else b.P};display:flex;align-items:center;justify-content:center;color:#fff;font-family:\'{b.T}\';font-size:13px">{E(b.web)}</div>'
    head = f'<div style="position:absolute;left:24px;top:28px">{L(b,"white",22)}{alt(b,12,"#fff","margin-top:8px")}</div>'
    msgs = b.d.get("rollup_lines", [b.mission, " ".join(b.tag), f"Since {b.d.get('founded','')}".strip(), b.d.get("closing", "See you soon.")])
    m = msgs[i % len(msgs)]
    if i == 0:
        mid = (f'<div style="position:absolute;left:0;right:0;top:250px;height:330px;background:url({b.hero}) center/cover"></div>' if b.hero else f'<div style="position:absolute;left:0;top:250px;height:330px;overflow:hidden">{pattern(b,4,5,76,seed=51)}</div>')
        body = f'<div style="position:absolute;left:24px;right:20px;top:120px;color:#fff;font-family:\'{b.H}\';font-weight:800;font-size:30px;line-height:1.05">{E(m)}</div>{mid}'
        bg = b.P
    elif i == 1:
        body = f'<div style="position:absolute;left:24px;right:20px;top:130px;color:#fff;font-family:\'{b.H}\';font-weight:800;font-size:34px;line-height:1.05">{"<br>".join(E(t) for t in b.tag)}</div><div style="position:absolute;left:50%;transform:translateX(-50%);top:330px">{S(b,"white",300)}</div>'
        bg = b.P
    elif i == 2 and not b.d.get("timeline"):
        body = f'<div style="position:absolute;left:0;right:0;top:0;height:110px;background:{b.P}"></div><div style="position:absolute;left:24px;right:20px;top:140px;color:{b.P};font-family:\'{b.H}\';font-weight:800;font-size:30px;line-height:1.05">{E(m)}</div><div style="position:absolute;left:50%;transform:translateX(-50%);top:330px">{S(b,"primary",280)}</div>'
        bg = "#fff"
    elif i == 2:
        tl = b.d.get("timeline", [])[:4]
        rows = "".join(f'<div style="margin-bottom:16px"><b style="font-family:\'{b.H}\';font-size:22px;color:{b.P}">{E(str(t["year"]))}</b><div style="font-size:11px;color:{b.N}">{E(t["text"])}</div></div>' for t in tl)
        body = f'<div style="position:absolute;left:0;right:0;top:0;height:110px;background:{b.P}"></div><div style="position:absolute;left:24px;right:20px;top:140px;color:{b.P};font-family:\'{b.H}\';font-weight:800;font-size:30px;line-height:1.05">{E(m)}</div><div style="position:absolute;left:24px;right:20px;top:260px;font-family:\'{b.T}\'">{rows}</div>'
        bg = "#fff"
    else:
        body = f'<div style="position:absolute;left:24px;right:20px;top:140px;color:#fff;font-family:\'{b.H}\';font-weight:800;font-size:32px;line-height:1.05">{E(m)}</div><div style="position:absolute;left:0;bottom:60px">{pattern(b,4,4,75.6,seed=57)}</div>'
        bg = b.N
    return f'<div class="cmp" style="width:{w}px;height:{h}px;background:{bg};position:relative;overflow:hidden">{body}{head}{foot}</div>', w, h, bg


def invitation(b):
    w, h = 239 * MM / 1.0 * 0.0 + 620, 246  # ~23.9 x 9.5 cm ratio
    ev = b.d.get("event", {})
    return f'''<div class="cmp" style="width:{w}px;height:{h}px;display:flex;font-family:'{b.T}';border-radius:6px;overflow:hidden;background:#fff">
 <div style="width:46px;background:{b.P};display:flex;align-items:center;justify-content:center"><div style="transform:rotate(-90deg)">{barcode(150,26,'#fff',9)}</div></div>
 <div style="flex:1;padding:22px 26px;color:{b.N}"><div style="font-family:'{b.H}';font-weight:800;color:{b.P};font-size:15px;letter-spacing:1px">{E(ev.get('welcome','YOU ARE INVITED'))}</div>
  <div style="font-family:'{b.H}';font-weight:800;font-size:26px;margin-top:14px;line-height:1.1">{E(ev.get('name', b.name))}</div>
  <div style="display:flex;gap:28px;margin-top:18px;font-size:10px"><div>DATE<br><b style="font-size:13px">{E(ev.get('date',''))}</b></div><div>TIME<br><b style="font-size:13px">{E(ev.get('time',''))}</b></div><div>VENUE<br><b style="font-size:13px">{E(ev.get('venue',''))}</b></div></div>
  <div style="margin-top:18px">{L(b,"primary",18)}</div></div>
 <div style="width:170px;background:{b.P};border-left:2px dashed #fff;padding:22px 18px;color:#fff;box-sizing:border-box">{L(b,"white",14)}<div style="font-size:10px;margin-top:30px">GUEST</div><div style="font-family:'{b.H}';font-weight:800;font-size:15px">Honoured Guest</div><div style="margin-top:24px">{barcode(130,32,'#fff',13)}</div></div></div>''', w, h, "#fff"


# ----------------------------------------------------------------------------- 3D texture export

def export_textures(b, br, outdir):
    """Render brand artwork as texture PNGs for render3d.py (Blender)."""
    os.makedirs(outdir, exist_ok=True)
    P, D, N, Lc = b.P, b.D, b.N, b.L
    def wrap(bg, logo_col, w, h, u_list=(0.25, 0.75), lh=0.36, vertical=False, band=None):
        items = ""
        for u in u_list:
            if vertical:
                lw = h * 0.62; lhh = lw / b.logo_ratio
                items += f'<div style="position:absolute;left:{u*w - lhh/2}px;top:{h*0.18}px;width:{lhh}px;height:{lw}px"><img src="{b.img["logo_"+logo_col]}" style="position:absolute;left:{lhh/2 - lw/2}px;top:{lw/2 - lhh/2}px;width:{lw}px;height:{lhh}px;transform:rotate(-90deg)"></div>'
            else:
                lw = w * lh / len(u_list) * 1.2; lhh = lw / b.logo_ratio
                items += f'<img src="{b.img["logo_"+logo_col]}" style="position:absolute;left:{u*w - lw/2}px;top:{h/2 - lhh/2}px;width:{lw}px">'
        bnd = f'<div style="position:absolute;left:0;right:0;bottom:0;height:{h*0.16}px;background:{band}"></div>' if band else ""
        return f'<div style="width:{w}px;height:{h}px;background:{bg};position:relative;overflow:hidden">{bnd}{items}</div>', w, h
    def strip(w, h):
        reps = "".join(f'<img src="{b.img["logo_white"]}" style="height:{h*0.5}px;margin:0 {h*0.8}px">' for _ in range(10))
        return f'<div style="width:{w}px;height:{h}px;background:{P};display:flex;align-items:center;overflow:hidden;white-space:nowrap">{reps}</div>', w, h
    hero = (f'background:url({b.hero}) center/cover' if b.hero else f'background:{D}')
    def bb1():
        w, h = 600, 840
        return f'<div style="width:{w}px;height:{h}px;background:{P};position:relative;overflow:hidden"><div style="position:absolute;left:40px;top:40px">{L(b,"white",40)}</div><div style="position:absolute;left:120px;top:150px">{S(b,"white",440)}</div><div style="position:absolute;left:40px;bottom:50px;color:#fff;font-family:\'{b.H}\';font-weight:800;font-size:60px;line-height:1.02">{"<br>".join(E(t) for t in b.tag)}</div></div>', w, h
    def bb2():
        w, h = 600, 840
        top = f'<div style="height:480px;{hero}"></div>' if b.hero else f'<div style="height:480px;overflow:hidden">{pattern(b,5,4,120,seed=81)}</div>'
        return f'<div style="width:{w}px;height:{h}px;background:{P};position:relative;overflow:hidden">{top}<div style="position:absolute;left:40px;top:40px">{L(b,"white",40)}</div><div style="position:absolute;left:40px;right:40px;bottom:60px;color:#fff;font-family:\'{b.H}\';font-weight:800;font-size:54px;line-height:1.04">{E(b.mission)}</div></div>', w, h
    def cover(blue):
        w, h = 600, 840
        if blue:
            inner = f'<div style="position:absolute;right:-180px;bottom:-60px">{S(b,"white",760)}</div><div style="position:absolute;left:60px;top:60px">{L(b,"white",44)}</div><div style="position:absolute;left:60px;bottom:60px;color:#fff;font-family:\'{b.H}\';font-weight:800;font-size:34px;line-height:1.05">{"<br>".join(E(t) for t in b.tag)}</div>'
            return f'<div style="width:{w}px;height:{h}px;background:{P};position:relative;overflow:hidden">{inner}</div>', w, h
        return f'<div style="width:{w}px;height:{h}px;background:#fff;position:relative;overflow:hidden"><div style="position:absolute;right:0;top:0">{pattern(b,3,4,140,seed=4)}</div><div style="position:absolute;left:60px;bottom:60px">{L(b,"primary",44)}</div></div>', w, h
    def box_front():
        w = h = 800
        return f'<div style="width:{w}px;height:{h}px;background:{P};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:26px">{L(b,"white",90)}{alt(b,40,"#fff")}</div>', w, h
    def box_side():
        return f'<div style="width:800px;height:800px;overflow:hidden">{pattern(b,5,5,160,seed=91)}</div>', 800, 800
    def box_top():
        return f'<div style="width:800px;height:800px;background:{P};display:flex;align-items:center;justify-content:center">{S(b,"white",420)}</div>', 800, 800
    def bag_front():
        w, h = 800, 1000
        return f'<div style="width:{w}px;height:{h}px;background:#fff;position:relative;overflow:hidden"><div style="position:absolute;left:0;right:0;bottom:0;height:420px;overflow:hidden">{pattern(b,5,3,160,seed=93)}</div><div style="position:absolute;left:0;right:0;top:220px;display:flex;justify-content:center">{L(b,"primary",90)}</div></div>', w, h
    def media_wall():
        w, h = 1440, 600; cols, rows = 8, 4
        cells = "".join(f'<div style="background:{P if (i + i//cols) % 2 == 0 else "#fff"};display:flex;align-items:center;justify-content:center">{L(b,"white" if (i + i//cols) % 2 == 0 else "primary",34)}</div>' for i in range(cols*rows))
        return f'<div style="width:{w}px;height:{h}px;display:grid;grid-template-columns:repeat({cols},1fr);grid-template-rows:repeat({rows},1fr)">{cells}</div>', w, h
    def booth_back():
        w, h = 1440, 600
        right = f'<div style="position:absolute;right:0;top:0;bottom:0;width:640px;{hero}"></div>' if b.hero else f'<div style="position:absolute;right:0;top:0;bottom:0;width:640px;overflow:hidden">{pattern(b,5,5,130,seed=95)}</div>'
        return f'<div style="width:{w}px;height:{h}px;background:{P};position:relative;overflow:hidden">{right}<div style="position:absolute;left:70px;top:70px">{L(b,"white",56)}</div><div style="position:absolute;left:70px;top:200px;width:650px;color:#fff;font-family:\'{b.H}\';font-weight:800;font-size:58px;line-height:1.05">{E(b.mission)}</div><div style="position:absolute;left:70px;bottom:50px;color:#fff;font-size:24px">{E(b.web)}</div></div>', w, h
    def booth_side():
        return f'<div style="width:720px;height:600px;overflow:hidden;position:relative">{pattern(b,6,5,120,seed=97)}</div>', 720, 600
    def header():
        return f'<div style="width:1500px;height:100px;background:{P};display:flex;align-items:center;justify-content:center">{L(b,"white",56)}</div>', 1500, 100
    def counter():
        return f'<div style="width:700px;height:500px;background:{P};position:relative;overflow:hidden"><div style="position:absolute;left:0;right:0;bottom:0;height:160px;overflow:hidden">{pattern(b,6,2,117,seed=99)}</div><div style="position:absolute;left:0;right:0;top:130px;display:flex;justify-content:center">{L(b,"white",70)}</div></div>', 700, 500
    def screen(i):
        s = screens(b)[i]
        return f'<div style="width:232px;height:500px;position:relative;overflow:hidden;background:#fff;font-family:\'{b.T}\'">{s}</div>', 232, 500
    jobs = {
        "mug_primary": (wrap(P, "white", 2048, 754), 1), "mug_white": (wrap("#FFFFFF", "primary", 2048, 754), 1),
        "bottle_primary": (wrap(P, "white", 1100, 1240, (0.75,), vertical=True), 1), "bottle_white": (wrap("#F5F6F8", "primary", 1100, 1240, (0.75,), vertical=True), 1),
        "cup": (wrap("#FFFFFF", "primary", 1850, 1000, (0.25, 0.75), 0.42, band=P), 1),
        "card_front": (card_front(b)[:3], 6), "card_back": (card_back(b)[:3], 6),
        "letterhead": (letterhead(b, "classic")[:3], 2.2), "envelope": (envelope(b)[:3], 2.2),
        "rollup_1": (rollup(b, 0)[:3], 3.5), "rollup_2": (rollup(b, 1)[:3], 3.5),
        "billboard_1": (bb1(), 2.2), "billboard_2": (bb2(), 2.2),
        "notebook_primary": (cover(True), 2), "notebook_white": (cover(False), 2),
        "screen_1": (screen(0), 4), "screen_2": (screen(1), 4), "screen_3": (screen(2), 4),
        "box_front": (box_front(), 1.5), "box_side": (box_side(), 1.5), "box_top": (box_top(), 1.5), "bag_front": (bag_front(), 1.5),
        "badge": ((badge(b), 260, 380), 4), "strap": (strip(2400, 150), 1),
        "apparel_front": ((f'<div style="width:1000px;height:1000px;display:flex;align-items:center;justify-content:center">{L(b,"primary",1000*0.6/b.logo_ratio)}</div>', 1000, 1000), 3),
        "apparel_front_white": ((f'<div style="width:1000px;height:1000px;display:flex;align-items:center;justify-content:center">{L(b,"white",1000*0.6/b.logo_ratio)}</div>', 1000, 1000), 3),
        "apparel_back": ((f'<div style="width:1000px;height:1200px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:40px">{S(b,"primary",520)}{L(b,"primary",1000*0.7/b.logo_ratio)}</div>', 1000, 1200), 3),
        "cap_front": ((f'<div style="width:1200px;height:500px;display:flex;align-items:center;justify-content:center">{L(b,"white",1200*0.8/b.logo_ratio)}</div>', 1200, 500), 3),
        "sticker": ((f'<div style="width:800px;height:800px;border-radius:50%;background:{P};display:flex;align-items:center;justify-content:center">{S(b,"white",460)}</div>', 800, 800), 3),
        "media_wall": (media_wall(), 2), "booth_back": (booth_back(), 2), "booth_side": (booth_side(), 2), "booth_header": (header(), 1.5), "counter": (counter(), 2),
    }
    tex = {}
    for name, ((html, w, h), scale) in jobs.items():
        pg = br.new_page(viewport={"width": int(math.ceil(w)), "height": int(math.ceil(h))}, device_scale_factor=scale)
        pg.set_content(html_doc(b, f'<div id="t" style="width:{w}px;height:{h}px;overflow:hidden">{html}</div>'), wait_until="load"); pg.wait_for_timeout(250)
        transparent = name.startswith(("apparel", "cap_", "sticker"))
        if transparent:
            pg.add_style_tag(content="html,body{background:transparent!important}")
        pg.locator("#t").screenshot(path=os.path.join(outdir, name + ".png"), omit_background=transparent); pg.close()
        tex[name] = name + ".png"
    json.dump({"primary": P, "deep": D, "navy": N, "pale": Lc, "accent": b.A, "name": b.name, "tex": tex}, open(os.path.join(outdir, "textures.json"), "w"), indent=1)
    print(f"Exported {len(tex)} textures -> {outdir}")


# ----------------------------------------------------------------------------- book pages

class Book:
    def __init__(s, b):
        s.b = b; s.pages = []; s.toc = []

    def add(s, html, bg="#fff", fg=None, toc=None, cls=""):
        n = len(s.pages) + 1
        if toc:
            s.toc.append((toc, n))
        num = "" if n == 1 else f'<div class="pn" style="color:{fg or ("#fff" if bg not in ("#fff", "#FFFFFF", s.b.L) else s.b.N)}">{n}</div>'
        s.pages.append((f'<section class="page {cls}" style="background:{bg}">{html}{num}</section>', bg))


def T(b, text, col=None, size=56, style=""):
    return f'<h1 style="font-family:\'{b.H}\';font-weight:800;font-size:{size}px;line-height:1.02;letter-spacing:-.5px;margin:0;color:{col or b.P};{style}">{text}</h1>'


def P_(text, col, size=17, style=""):
    return f'<p style="font-size:{size}px;line-height:1.5;color:{col};margin:0;{style}">{text}</p>'


def scene(inner, bg):
    return f'<div style="position:absolute;inset:0;background:{bg};display:flex;align-items:center;justify-content:center">{inner}</div>'


def scaled(html, w, h, target_w, rot=0, shadow=True):
    sc = target_w / w
    sh = "box-shadow:0 22px 50px rgba(10,20,40,.22);" if shadow else ""
    return f'<div style="width:{w*sc}px;height:{h*sc}px;transform:rotate({rot}deg);{sh}"><div style="zoom:{sc};width:{w}px;height:{h}px">{html}</div></div>'


def side(b, title, text, bg=None, col="#fff", w=320):
    return f'<div style="position:absolute;left:0;top:0;bottom:0;width:{w}px;background:{bg or b.P};padding:70px 44px;box-sizing:border-box">{T(b,title,col,34)}<div style="height:22px"></div>{text}</div>'


def render_page(b, key, title, text, pos="left"):
    """Full-bleed 3D render / photo mockup with a caption panel, in the style of the user's own books."""
    side = {"left": "left:60px;bottom:60px", "right": "right:60px;bottom:60px", "top-left": "left:60px;top:60px", "top-right": "right:60px;top:60px"}[pos]
    return (f'<div style="position:absolute;inset:0;background:url({b.R[key]}) center/cover"></div>'
            f'<div style="position:absolute;{side};max-width:420px;background:{b.P};padding:26px 30px;color:#fff">'
            f'{T(b,E(title),"#fff",30)}<p style="font-size:15px;line-height:1.5;margin:10px 0 0">{E(text)}</p></div>')


KNOWN_RENDERS = {"mugs", "bottles", "cups", "cards", "stationery", "notebook", "phones", "rollups", "billboards", "giftbox", "badge", "media_wall", "booth"}


def build_pages(b):
    bk = Book(b); d = b.d; W, H = 1440, 810
    R = lambda k: k in b.R
    RP = lambda k, t, x, toc=None, pos="left": bk.add(render_page(b, k, t, x, pos), "#000", "#fff", toc=toc)
    pc = lambda t, c="#fff", s=17, st="": P_(t, c, s, st)

    # 1 cover
    bk.add(f'''<div style="position:absolute;left:90px;top:80px">{L(b,"white",52)}</div>
    <div style="position:absolute;left:90px;bottom:110px">{T(b,"<br>".join(b.d.get("book_title","Brand Identity Book").split()),"#fff",104)}</div>
    <div style="position:absolute;right:170px;top:110px">{S(b,"white",600)}</div>''', b.P)
    contents_index = len(bk.pages)
    bk.add("", "#fff")  # placeholder; filled after
    # 3 story
    st = d.get("story", {"title": f"This is {b.name}.", "text": b.mission})
    top = (f'<div style="position:absolute;left:0;right:0;top:0;height:500px;background:url({b.hero}) center/cover"></div>' if b.hero else
           f'<div style="position:absolute;left:0;right:0;top:0;height:500px;overflow:hidden">{pattern(b,16,6,90,seed=2)}</div>')
    bk.add(f'''{top}<div style="position:absolute;left:90px;top:560px;width:560px">{T(b,E(st["title"]),"#fff",48)}</div>
      <div style="position:absolute;left:760px;top:565px;width:560px">{pc(E(st["text"]),"#fff",18)}</div>''', b.P, toc="Our story")
    # 4 timeline
    tl = d.get("timeline", [])
    if tl:
        n = len(tl[:7]); gap = (W - 180) / max(n, 1)
        items = "".join(f'''<div style="position:absolute;left:{90 + i*gap}px;top:350px;width:{gap-24}px">
          <div style="position:absolute;top:-30px;left:0">{motif(b,20,"#fff") or '<div style="width:14px;height:14px;border-radius:50%;background:#fff"></div>'}</div>
          <div style="font-family:'{b.H}';font-weight:800;font-size:30px;color:#fff;margin-top:22px">{E(str(t["year"]))}</div>{pc(E(t["text"]),"#fff",15,"margin-top:8px")}</div>''' for i, t in enumerate(tl[:7]))
        yr = f'{tl[0]["year"]} to {tl[-1]["year"]}'
        bk.add(f'<div style="position:absolute;left:90px;top:80px">{T(b,E(str(yr)),"#fff",72)}</div><div style="position:absolute;left:0;right:0;top:332px;height:3px;background:#fff"></div>{items}', b.P, toc="Timeline")
    # 5 brand line
    bk.add(f'''<div style="position:absolute;left:90px;top:150px">{T(b,"<br>".join(E(t) for t in b.tag),"#fff",120,"line-height:1.0")}</div>
      <div style="position:absolute;right:120px;top:90px">{motif(b,180,"#fff")}</div>
      <div style="position:absolute;left:90px;bottom:80px">{pc(E(d.get("brand_line_rule","The brand line. Always these short sentences, always in this order.")),"#fff",17)}</div>''', b.P, toc="Brand line and voice")
    # 6 voice
    v = d.get("voice", {})
    rows = "".join(f'<tr><td style="color:{b.P};font-weight:600">{E(x)}</td><td style="text-decoration:line-through;color:#667">{E(y)}</td></tr>' for x, y in v.get("pairs", []))
    bk.add(f'''<div style="position:absolute;left:90px;top:80px;width:620px">{T(b,E(v.get("title","Speak plainly")),b.P,60)}</div>
      <div style="position:absolute;left:840px;top:90px;width:500px">{pc(E(v.get("summary","Warm, plain and proud. One idea in each sentence.")),b.N,18)}</div>
      <table class="vt" style="position:absolute;left:90px;top:300px;width:1260px"><tr><th>Write this</th><th>Not this</th></tr>{rows}</table>
      <div style="position:absolute;left:90px;bottom:80px;width:1200px">{pc(E(v.get("note","")),b.N,15)}</div>''', "#fff", toc=None)
    # 7 logo intro
    bk.add(f'''<div style="position:absolute;left:90px;top:90px">{T(b,"The logo","#fff",96)}</div>
      <div style="position:absolute;right:120px;top:40px;opacity:.13">{GS(b,740)}</div>
      <div style="position:absolute;left:90px;bottom:100px;width:560px">{pc(E(d.get("logo_meaning","Draw nothing new. Use the master files.")),"#fff",20)}</div>''', b.P, toc="The logo")
    # 8 primary on wall
    bk.add(f'''<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 45% 40%,#fbfbfc 0%,#e3e5e9 70%,#cfd2d7 100%)"></div>
      <div style="position:absolute;left:0;right:0;top:300px;display:flex;justify-content:center">{L(b,"primary",150,"filter:drop-shadow(4px 6px 3px rgba(0,0,0,.25)) drop-shadow(12px 22px 18px rgba(0,0,0,.18))")}</div>
      <div style="position:absolute;left:60px;bottom:60px;background:{b.P};color:#fff;padding:16px 28px;font-size:17px">The primary logo: symbol and name together, in the primary colour.</div>''', "#e9ebee")
    # 9 versions
    cap = lambda t, c: f'<div style="position:absolute;left:24px;bottom:18px;font-size:13px;color:{c}">{t}</div>'
    q4 = (f'<div style="background:{b.L};position:relative;display:flex;align-items:center;justify-content:center">{alt(b,44,b.P)}{cap("Second-language name alone, beside the symbol or logo.",b.N)}</div>' if b.alt else
          f'<div style="background:{b.L};position:relative;display:flex;align-items:center;justify-content:center">{L(b,"navy",70)}{cap("Navy on pale. Quiet, formal pieces.",b.N)}</div>')
    q3 = (f'<div style="background:{b.P};position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px">{L(b,"white",70)}{alt(b,26,"#fff")}{cap("Logo with the second-language name below.","#fff")}</div>' if b.alt else
          f'<div style="background:{b.P};position:relative;display:flex;align-items:center;justify-content:center">{L(b,"white",80)}{cap("White on primary.","#fff")}</div>')
    bk.add(f'''<div style="position:absolute;inset:0;display:grid;grid-template-columns:1.62fr 1fr;grid-template-rows:1fr 1fr">
      <div style="background:#fff;position:relative;display:flex;align-items:center;justify-content:center">{L(b,"primary",110)}{cap("Primary logo. First choice everywhere.",b.N)}</div>
      <div style="background:{b.P};position:relative;display:flex;align-items:center;justify-content:center">{S(b,"white",210)}{cap("Symbol. App icons, small items, signature pieces.","#fff")}</div>
      {q3}{q4}</div>''', "#fff", toc="Logo versions")
    # 10 construction + 11 clear space
    lw, lh = b.meta["logo_size"]
    dispH = 220; sc = dispH / lh; dispW = lw * sc
    lines = ""
    if b.meta.get("word_box"):
        wb = b.meta["word_box"]; sb = b.meta["symbol_box"]
        for y in (0, wb[1], wb[3], lh):
            lines += f'<div style="position:absolute;left:-40px;right:-40px;top:{y*sc}px;height:1px;background:{b.P};opacity:.55"></div>'
        for x in (sb[0], sb[2], wb[0], lw):
            lines += f'<div style="position:absolute;top:-40px;bottom:-40px;left:{x*sc}px;width:1px;background:{b.P};opacity:.55"></div>'
        ratio = lh / max(1, (wb[3] - wb[1]))
        rule = f"The symbol is {ratio:.1f} times the height of the letters. The name sits on the lower part of the symbol."
    else:
        for y in (0, lh / 2, lh):
            lines += f'<div style="position:absolute;left:-40px;right:-40px;top:{y*sc}px;height:1px;background:{b.P};opacity:.55"></div>'
        rule = "Every part is fixed. Scale the whole logo, never parts of it."
    parts = d.get("logo_parts", [{"t": "The symbol", "d": "Always upright, never removed."}, {"t": "The name", "d": "Artwork, not typed text."}])
    pt = "".join(f'<div style="width:300px"><b style="color:{b.N}">{E(p["t"])}</b>{pc(E(p["d"]),b.N,14)}</div>' for p in parts)
    bk.add(f'''<div style="position:absolute;left:90px;top:80px">{T(b,"How it is built",b.P,52)}</div>
      <div style="position:absolute;left:820px;top:86px;width:520px">{pc(E(rule),b.N,16)}</div>
      <div style="position:absolute;left:{(W-dispW)/2}px;top:300px;width:{dispW}px;height:{dispH}px">{lines}{L(b,"primary",dispH,"position:absolute;left:0;top:0")}</div>
      <div style="position:absolute;left:90px;bottom:70px;display:flex;gap:60px">{pt}</div>''', "#fff")
    mn = d.get("min_sizes", {"logo_mm": 25, "logo_px": 120, "symbol_mm": 8, "symbol_px": 24})
    x = (b.meta["word_box"][3] - b.meta["word_box"][1]) * sc * 0.75 if b.meta.get("word_box") else dispH * 0.3
    bk.add(f'''<div style="position:absolute;left:90px;top:80px">{T(b,"Give it room",b.P,52)}</div>
      <div style="position:absolute;left:90px;top:250px;background:{b.L};padding:{x}px;border:1px dashed {b.P}"><div style="background:#fff">{L(b,"primary",dispH*0.62)}</div></div>
      <div style="position:absolute;left:90px;bottom:80px;width:640px">{pc(E(d.get("clear_space_rule","Keep a space the height of the capital letters clear on every side. No text, photo edge or other logo may enter it.")),b.N,16)}</div>
      <div style="position:absolute;right:0;top:0;bottom:0;width:440px;background:{b.P};padding:80px 50px;box-sizing:border-box;color:#fff">{T(b,"Smallest sizes","#fff",34)}
       <div style="margin-top:50px">{L(b,"white",18)}{pc(f"Logo: {mn['logo_mm']} mm wide in print, {mn['logo_px']} px on screen.","#fff",15,"margin-top:12px")}</div>
       <div style="margin-top:50px">{S(b,"white",28)}{pc(f"Symbol: {mn['symbol_mm']} mm high in print, {mn['symbol_px']} px on screen.","#fff",15,"margin-top:12px")}</div>
       {pc(f"Below {mn['logo_mm']} mm, use the symbol alone.","#fff",15,"margin-top:50px")}</div>''', "#fff", toc="Clear space and size")
    # 12 colour versions
    cell = lambda bg, lc, t, tc: f'<div style="background:{bg};position:relative;display:flex;align-items:center;justify-content:center">{L(b,lc,64)}<div style="position:absolute;left:24px;bottom:18px;font-size:13px;color:{tc}">{t}</div></div>'
    bk.add(f'''<div style="position:absolute;inset:0;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr">
      {cell(b.P,"white","White on primary. Use this most.","#fff")}{cell("#fff","primary","Primary on white.",b.N)}
      {cell(b.N,"white","White on navy. Small areas and night scenes.","#fff")}{cell("#fff","black","Black. Only when colour cannot be printed.","#333")}</div>''', "#fff", toc="Logo colours")
    # 13 photo use
    if b.photos:
        p2 = b.photos[1] if len(b.photos) > 1 else b.photos[0]
        bk.add(f'''<div style="position:absolute;left:0;top:0;width:720px;height:640px;background:url({b.hero}) center/cover"><div style="position:absolute;left:44px;top:50px">{L(b,"white",44)}</div></div>
          <div style="position:absolute;right:0;top:0;width:720px;height:640px;background:url({p2}) center/cover"><div style="position:absolute;left:120px;top:300px">{L(b,"primary",44)}</div></div>
          <div style="position:absolute;left:0;top:640px;width:720px;bottom:0;background:{b.P};padding:40px 44px;box-sizing:border-box">{pc("<b>Yes.</b> White logo on a calm, darker part of the photo.","#fff",17)}</div>
          <div style="position:absolute;right:0;top:640px;width:720px;bottom:0;background:#fff;padding:40px 44px;box-sizing:border-box">{pc("<b>No.</b> A coloured logo on a busy photo disappears. Move the logo or put it on a solid panel.",b.N,17)}</div>''', "#fff")
    # 14 misuse
    ms = [
        ("Do not stretch", f'{L(b,"primary",34,"transform:scaleX(1.45)")}'),
        ("Do not tilt", f'{L(b,"primary",34,"transform:rotate(-14deg)")}'),
        ("Do not change the colour", f'{L(b,"red",34)}'),
        ("Do not add shadows", f'{L(b,"primary",34,"filter:drop-shadow(5px 5px 2px rgba(0,0,0,.55))")}'),
        ("Do not add words", f'<div style="text-align:center">{L(b,"primary",30)}<div style="font-family:Georgia,serif;font-size:13px;color:#333;margin-top:6px">Group Holdings</div></div>'),
        ("Do not use a weak contrast", f'<div style="position:absolute;inset:0;background:{b.P};display:flex;align-items:center;justify-content:center">{L(b,"pale",34,"opacity:.45")}</div>'),
        ("Do not outline it", f'{L(b,"white",34,"filter:drop-shadow(1px 0 0 "+b.P+") drop-shadow(-1px 0 0 "+b.P+") drop-shadow(0 1px 0 "+b.P+") drop-shadow(0 -1px 0 "+b.P+")")}'),
        ("Do not retype the name", f'<div style="display:flex;align-items:center;gap:10px">{S(b,"primary",36)}<span style="font-family:Georgia,serif;font-size:24px;color:{b.P}">{E(b.name.title())}</span></div>'),
    ]
    grid = "".join(f'<div><div style="height:200px;border:1px solid #dde2ea;position:relative;display:flex;align-items:center;justify-content:center;overflow:hidden">{h}</div><div style="font-size:14px;color:{b.N};margin-top:10px">{t}</div></div>' for t, h in ms)
    bk.add(f'<div style="position:absolute;left:90px;top:70px">{T(b,"Never do this",b.P,52)}</div><div style="position:absolute;left:90px;right:90px;top:200px;display:grid;grid-template-columns:repeat(4,1fr);gap:28px 28px">{grid}</div>', "#fff", toc="Logo misuse")
    # 15 colours
    p = b.pal
    def sw(c, tc):
        return f'<div style="background:{c["hex"]};padding:26px;color:{tc};position:relative"><div style="font-family:\'{b.H}\';font-weight:800;font-size:24px">{E(d.get("colour_names",{}).get(c["name"].lower(),c["name"]))}</div><div style="font-size:12px;line-height:1.6;margin-top:6px">{c["hex"]}<br>RGB {" ".join(map(str,c["rgb"]))}<br>CMYK {" ".join(map(str,c["cmyk"]))}</div></div>'
    pn = d.get("colour_names", {}).get("primary", "Primary")
    bk.add(f'''<div style="position:absolute;left:0;top:0;bottom:0;width:780px;background:{b.P};padding:80px 90px;box-sizing:border-box;color:#fff">{T(b,E(pn),"#fff",92)}
       <div style="font-size:22px;line-height:1.7;margin-top:40px">{b.P}<br>RGB {" ".join(map(str,p["primary"]["rgb"]))}<br>CMYK {" ".join(map(str,p["primary"]["cmyk"]))}</div>
       <div style="position:absolute;left:90px;bottom:90px;width:560px">{pc(E(p["primary"]["use"]),"#fff",17)}</div></div>
      <div style="position:absolute;left:780px;right:0;top:0;bottom:0;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1.4fr 1.4fr">
       <div style="grid-column:1/3">{sw(p["white"],b.N)}</div>{sw(p["deep"],"#fff")}{sw(p["navy"],"#fff")}{sw(p["pale"],b.N)}{sw(p["accent"],b.N)}</div>''', b.P, toc="Colour")
    # 16 ratio
    bars = "".join(f'<div style="flex:{c["percent"]};background:{c["hex"]};{"border:1px solid #dde;" if c["name"]=="White" else ""}padding:14px;color:{"#fff" if c["name"] in ("Primary","Deep","Navy") else b.N};font-weight:700;font-size:18px">{c["percent"]}%</div>' for c in b.meta["palette"] if c["percent"])
    rules = [("Flat colour", "No gradients on walls, signs or print. Colour meets colour with a clean edge."),
             ("White on primary", f"Use 18 pt or larger, or bold. Set small text in navy on white, so everyone can read it. (White on primary: {b.meta['white_on_primary_contrast']}:1.)"),
             ("Printing", "CMYK values are a starting point. Approve a printed proof beside an approved sample before a large run.")]
    rr = "".join(f'<div style="width:380px"><b style="color:{b.N};font-size:18px">{E(t)}</b>{pc(E(x),b.N,15,"margin-top:8px")}</div>' for t, x in rules)
    bk.add(f'<div style="position:absolute;left:90px;top:80px">{T(b,"How much of each",b.P,52)}</div><div style="position:absolute;left:90px;right:90px;top:220px;height:260px;display:flex">{bars}</div><div style="position:absolute;left:90px;top:560px;display:flex;gap:60px">{rr}</div>', "#fff")
    # 17 typography
    disp = (f'<div style="margin-top:70px"><div style="font-family:\'{b.Disp}\';font-size:44px;color:{b.N}">{E(b.Disp)}</div>{pc("Large numbers and display lines. Two or three words at most.",b.N,15)}</div>' if b.Disp else "")
    bk.add(f'''<div style="position:absolute;left:0;top:0;bottom:0;width:820px;background:{b.P};padding:70px 90px;box-sizing:border-box;color:#fff">
        <div style="font-family:'{b.H}';font-weight:800;font-size:300px;line-height:1">Aa</div>
        <div style="font-family:'{b.H}';font-weight:800;font-size:54px;margin-top:20px">{E(b.H)}</div>
        <div style="font-family:'{b.H}';font-size:22px;line-height:1.5;margin-top:16px">ABCDEFGHIJKLMNOPQRSTUVWXYZ<br>abcdefghijklmnopqrstuvwxyz<br>0123456789</div>
        {pc("Headlines, signs and labels. ExtraBold and Bold.","#fff",16,"margin-top:24px")}</div>
      <div style="position:absolute;left:900px;top:80px;width:460px">
        <div style="font-family:'{b.T}';font-size:52px;color:{b.N};font-weight:500">{E(b.T)}</div>{pc("Body text, forms, letters and captions. Regular and Medium.",b.N,16,"margin-top:10px")}
        <div style="font-family:'{b.T}';font-size:15px;color:#778;margin-top:14px">abcdefghijklmnopqrstuvwxyz 0123456789</div>{disp}</div>''', "#fff", toc="Typography")
    ts = d.get("type_sample", {"headline": "Your headline here", "sub": "A short subheading", "body": "Body text sits here. Keep lines short and plain.", "button": "Get started"})
    spec = [("Headline", f"{b.H} ExtraBold. Line height 100%. Tighten the letters slightly."), ("Subheading", f"{b.H} Bold. About a third of the headline size."),
            ("Body", f"{b.T} Regular. Line height 150%. Keep lines under 70 characters."), ("Buttons and labels", f"{b.H} Bold. Sentence case, not all capitals.")]
    bk.add(f'''<div style="position:absolute;left:90px;top:80px;width:820px">{T(b,E(ts["headline"]),b.P,92,"letter-spacing:-1.5px")}
       <div style="font-family:'{b.H}';font-weight:700;font-size:30px;color:{b.N};margin-top:30px">{E(ts["sub"])}</div>
       {pc(E(ts["body"]),b.N,19,"margin-top:18px;max-width:640px")}
       <div style="display:inline-block;margin-top:30px;background:{b.P};color:#fff;font-family:'{b.H}';font-weight:700;padding:16px 34px;font-size:17px">{E(ts["button"])}</div></div>
      <div style="position:absolute;left:1030px;top:90px;width:330px">{"".join(f'<div style="margin-bottom:36px"><b style="font-size:14px;color:{b.N}">{t}</b>{pc(E(x),b.N,14,"margin-top:6px")}</div>' for t,x in spec)}
       {pc("The words on the left are sample text.","#889",12)}</div>''', "#fff")
    # 19 pattern
    bk.add(f'''<div style="position:absolute;left:0;top:0;right:0;height:450px;overflow:hidden">{pattern(b,16,5,90,seed=7)}</div>
      <div style="position:absolute;left:90px;top:500px;width:520px">{T(b,"The pattern",b.P,52)}{pc(E(d.get("pattern_text","Simple shapes and the symbol on a square grid. Mix the tiles in the brand colours.")),b.N,16,"margin-top:16px")}</div>
      <div style="position:absolute;left:720px;top:510px;display:flex;gap:6px">{tiles_legend(b,90)}</div>
      <div style="position:absolute;left:720px;top:640px;width:620px">{pc("Crop it at the edge of a page, box or counter. Keep it to one side. Never place text on top of it.",b.N,16)}</div>''', "#fff", toc="Pattern")
    # 20 graphic devices
    locs = d.get("locations", [])
    c1, c2 = (locs[0]["code"], locs[1]["code"]) if len(locs) > 1 else ("A", "B")
    plane = '<text x="250" y="300" font-size="44" fill="#fff" transform="rotate(-38 250 300)">✈</text>' if b.industry == "airline" else '<circle cx="262" cy="286" r="9" fill="#fff"/>'
    third = (f'''<div style="position:absolute;left:960px;top:0;bottom:0;right:0;background:{b.N}"><svg width="480" height="810"><path d="M-40,560 Q240,440 520,560" stroke="#fff" stroke-width="26" fill="none"/><path d="M20,620 Q240,540 460,620" stroke="{b.D}" stroke-width="12" fill="none"/></svg>
         <div style="position:absolute;left:40px;top:120px">{motif(b,400,"#fff")}</div><div style="position:absolute;left:40px;bottom:44px;font-weight:600;color:#fff;font-size:15px">The horizon and sunrise</div></div>''' if len(locs) < 2 else None)
    bk.add(f'''<div style="position:absolute;left:0;top:0;bottom:0;width:480px;background:{b.P};overflow:hidden"><div style="position:absolute;left:30px;top:30px">{motif(b,150,"#fff")}</div><div style="position:absolute;left:40px;top:160px">{S(b,"white",900)}</div>
         <div style="position:absolute;left:30px;bottom:30px;background:#fff;color:{b.P};padding:8px 14px;font-weight:600;font-size:15px">The cropped symbol</div></div>
       <div style="position:absolute;left:480px;top:0;bottom:0;width:480px;background:#fff"><div style="position:absolute;left:0;right:0;top:330px;height:56px;background:{b.P}"></div><div style="position:absolute;left:0;right:0;top:396px;height:10px;background:{b.N}"></div><div style="position:absolute;left:0;right:0;top:414px;height:4px;background:{b.N}"></div>
         <div style="position:absolute;left:40px;bottom:44px;font-weight:600;color:{b.N};font-size:15px">The stripe</div></div>
       <div style="position:absolute;left:960px;top:0;bottom:0;right:0;background:{b.N}"><svg width="480" height="810"><path d="M60,620 Q200,250 440,180" stroke="{b.P}" stroke-width="5" fill="none"/><circle cx="60" cy="620" r="12" fill="#fff"/><circle cx="440" cy="180" r="12" fill="#fff"/>{plane}
         <text x="400" y="140" font-family="{b.H}" font-weight="800" font-size="30" fill="#fff">{E(c2)}</text><text x="40" y="680" font-family="{b.H}" font-weight="800" font-size="30" fill="#fff">{E(c1)}</text></svg>
         <div style="position:absolute;left:40px;bottom:44px;font-weight:600;color:#fff;font-size:15px">The route</div></div>''' if third is None else f'''<div style="position:absolute;left:0;top:0;bottom:0;width:480px;background:{b.P};overflow:hidden"><div style="position:absolute;left:40px;top:160px">{S(b,"white",900)}</div>
         <div style="position:absolute;left:30px;bottom:30px;background:#fff;color:{b.P};padding:8px 14px;font-weight:600;font-size:15px">The cropped symbol</div></div>
       <div style="position:absolute;left:480px;top:0;bottom:0;width:480px;background:#fff"><div style="position:absolute;left:0;right:0;top:330px;height:56px;background:{b.P}"></div><div style="position:absolute;left:0;right:0;top:396px;height:10px;background:{b.A}"></div><div style="position:absolute;left:0;right:0;top:414px;height:4px;background:{b.D}"></div>
         <div style="position:absolute;left:40px;bottom:44px;font-weight:600;color:{b.N};font-size:15px">The stripe</div></div>{third}''', "#fff")
    # 21 photography
    if len(b.photos) >= 3:
        ph = b.photos
        g = lambda i: ph[i % len(ph)]
        bk.add(f'''<div style="position:absolute;left:0;top:0;width:960px;height:540px;background:url({g(0)}) center/cover"></div>
          <div style="position:absolute;left:964px;top:0;right:0;height:540px;background:url({g(1)}) center/cover"></div>
          <div style="position:absolute;left:0;top:544px;width:478px;bottom:0;background:url({g(2)}) center/cover"></div>
          <div style="position:absolute;left:482px;top:544px;width:478px;bottom:0;background:url({g(3)}) center/cover"></div>
          <div style="position:absolute;left:964px;top:544px;right:0;bottom:0;background:{b.P};padding:36px 40px;box-sizing:border-box">{T(b,E(d.get("photo_title","Show the real thing")),"#fff",30)}{pc(E(d.get("photo_text","Real places and people, in natural light. Use our own photo library. Ask the photographer for permission before print.")),"#fff",15,"margin-top:12px")}</div>''', "#fff", toc="Photography")
    # 22-23 signature application (vehicle / livery)
    if b.vehicle_img or d.get("vehicle"):
        vname = d.get("vehicle_name", "The aircraft" if b.industry == "airline" else "The vehicles")
        bk.add(f'''<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 70%,#f2f3f5 0%,#c9ccd2 100%)"></div>
          <div style="position:absolute;left:90px;top:80px">{T(b,E(vname),"#fff",72,"text-shadow:0 2px 20px rgba(0,0,0,.2)")}{pc("Our largest and most seen piece of branding.","#fff",19,"margin-top:12px;text-shadow:0 1px 8px rgba(0,0,0,.3)")}</div>
          <div style="position:absolute;left:180px;top:330px;transform:rotate(-6deg);filter:drop-shadow(0 30px 30px rgba(0,0,0,.25))">{vehicle(b,1150)}</div>''', "#c9ccd2", toc="Livery" if b.industry == "airline" else "Vehicles")
        lv = d.get("livery_notes", [{"t": "Body", "d": "White body. Clean and bright."}, {"t": "Name", "d": "Logo artwork, never retyped."}, {"t": "Stripe", "d": "Deep colour along the side with no break."}, {"t": "Tail / back", "d": "Solid primary. White symbol."}])
        bk.add(f'''<div style="position:absolute;left:150px;top:130px">{vehicle(b,1140)}</div>
          <div style="position:absolute;left:90px;top:560px;display:flex;gap:40px">{"".join(f'<div style="width:270px"><b style="color:{b.P};font-size:17px">{E(x["t"])}</b>{pc(E(x["d"]),b.N,14,"margin-top:6px")}</div>' for x in lv)}</div>
          <div style="position:absolute;left:90px;bottom:50px">{pc(E(d.get("livery_footnote","Give painters and sign makers the vector files, not this page.")),"#778",13)}</div>''', "#fff")
    # 24 brand in use
    bk.add(f'''<div style="position:absolute;right:0;top:0;width:560px;bottom:0;overflow:hidden">{pattern(b,6,9,93.4,seed=24)}</div><div style="position:absolute;left:0;top:0;width:900px;height:280px;overflow:hidden">{pattern(b,10,3,93.4,seed=25)}</div>
      <div style="position:absolute;left:90px;top:380px">{T(b,"The brand<br>in use","#fff",80)}{pc("Every item a customer, guest or colleague will hold, wear or walk past.","#fff",19,"margin-top:24px;width:560px")}</div>''', b.P, toc="The brand in use")
    # 25 card
    cf, w1, h1, _ = card_front(b); cb, w2, h2, _ = card_back(b)
    if R("cards"):
        RP("cards", "Business card", f"85 × 55 mm, matt stock, 350 gsm. Front: white logo on the primary colour. Back: name in {b.H}, details in {b.T}.", toc="Stationery")
    else:
      bk.add(side(b, "Business card", pc(f"85 × 55 mm, matt stock, 350 gsm.<br><br>Front: white logo on the primary colour, centred.<br><br>Back: name in {b.H} ExtraBold, details in {b.T}, symbol bottom right.", "#fff", 15), w=300) +
           f'<div style="position:absolute;left:300px;right:0;top:0;bottom:0;background:{b.L}"><div style="position:absolute;left:120px;top:120px">{scaled(cf,w1,h1,560,-8)}</div><div style="position:absolute;left:470px;top:370px">{scaled(cb,w2,h2,560,-6)}</div></div>', b.L, toc="Stationery")
    # 26 letterheads
    lh_html = "".join(f'<div>{scaled(*letterhead(b,k)[:3],250)}<div style="font-weight:700;color:{b.N};font-size:15px;margin-top:14px">{n}</div></div>' for k, n in (("classic", "Classic"), ("sidebar", "Side Bar"), ("band", "Bold Band"), ("route", "Route")))
    bk.add(f'''<div style="position:absolute;left:90px;top:60px">{T(b,"Letterheads",b.P,52)}</div><div style="position:absolute;left:760px;top:66px;width:580px">{pc("A4. Classic, Side Bar, Bold Band and Route. Pick one for the whole company and keep it.",b.N,16)}</div>
      <div style="position:absolute;left:90px;top:180px;display:flex;gap:70px">{lh_html}</div>
      <div style="position:absolute;left:90px;bottom:46px">{pc(f"Body text: {b.T} 10.5 pt in navy. The office stamp goes beside the signature, never on top of it.",b.N,14)}</div>''', b.L)
    # 27 envelope
    ev_html, ew, eh, _ = envelope(b)
    bk.add(f'''<div style="position:absolute;left:0;top:0;bottom:0;width:640px;background:{b.N}"></div><div style="position:absolute;left:60px;top:150px;transform:rotate(-18deg)">{scaled(letterhead(b,"classic")[0],210*MM,297*MM,430,0)}</div>
      <div style="position:absolute;left:760px;top:70px;width:560px;height:240px;background:{b.P};clip-path:polygon(0 0,100% 0,100% 100%,50% 60%,0 100%);box-shadow:0 10px 30px rgba(0,0,0,.2)"></div>
      <div style="position:absolute;left:1015px;top:100px">{S(b,"white",80)}</div>
      <div style="position:absolute;left:760px;top:340px">{scaled(ev_html,ew,eh,560)}</div>
      <div style="position:absolute;left:760px;bottom:60px;width:560px">{pc("Envelope DL, 220 × 110 mm. Logo top left, primary edge at the base, solid primary back.",b.N,15)}</div>''', b.L)
    if R("stationery"):
        RP("stationery", "Letterhead and envelope", "One letterhead design for the whole company. Envelope DL with the primary edge at the base.", pos="right")
    # 28 stamps
    ov, se, rc = stamps(b)
    bk.add(side(b, "Stamps", pc(f"The oval office stamp is the standard. It carries the {'second-language name' if b.alt else 'city'} and the head office address.<br><br>The round seal is for company documents. The received stamp is for incoming post.<br><br>Stamp ink: {d.get('stamp_ink', b.D)}.", "#fff", 15), w=300) +
           f'<div style="position:absolute;left:300px;right:0;top:0;bottom:0;background:#fff"><div style="position:absolute;left:200px;top:60px;transform:scale(1.2);transform-origin:0 0">{ov}</div><div style="position:absolute;left:180px;top:520px">{se}</div><div style="position:absolute;left:470px;top:560px">{rc}</div></div>', "#fff")
    # 29 ticket
    if d.get("ticket"):
        tk = ticket(b)
        bk.add(f'''<div style="position:absolute;inset:0;background:#c9ccd1"></div><div style="position:absolute;left:150px;top:130px;transform:rotate(-12deg)">{tk}</div><div style="position:absolute;left:230px;top:420px;transform:rotate(-8deg)">{tk}</div>
          <div style="position:absolute;right:90px;top:80px;width:300px;background:{b.P};padding:24px 28px;color:#fff">{T(b,E(d.get("ticket_label","Boarding pass")),"#fff",26)}{pc("Codes largest. The reference and seat appear on both parts.","#fff",14,"margin-top:8px")}</div>''', "#c9ccd1", toc="Travel documents" if b.industry == "airline" else "Tickets")
    # 31 badge + lanyard
    if R("badge"):
        RP("badge", "Badge and lanyard", "Name type large enough to read from two metres. The lanyard is 20 mm wide with the white logo repeated.", toc="Badges and staff wear", pos="right")
    else:
      bk.add(f'''<div style="position:absolute;left:0;top:0;bottom:0;width:640px;background:#c9ccd1"></div><div style="position:absolute;left:150px;top:150px;transform:rotate(-14deg)">{badge(b)}</div><div style="position:absolute;left:470px;top:60px;transform:rotate(-18deg)">{lanyard(b)}</div>
      <div style="position:absolute;left:640px;top:0;bottom:0;right:0;background:{b.L}"><div style="position:absolute;left:100px;top:90px;transform:rotate(18deg)">{lanyard(b,40,520)}</div>
       <div style="position:absolute;left:300px;bottom:100px;width:440px">{T(b,"Badge and lanyard",b.P,40)}{pc("Name type large enough to read from two metres. The lanyard is 20 mm wide with the white logo repeated.",b.N,16,"margin-top:12px")}</div></div>''', b.L, toc="Badges and staff wear")
    # 32 apparel
    bk.add(side(b, "Polo shirt", pc("Primary colour for staff on duty. White for events.<br><br>Embroider the logo on the left chest, 80 mm wide. Collar in the other colour.<br><br>One large logo on the back.", "#fff", 15), w=300) +
           f'<div style="position:absolute;left:300px;right:0;top:0;bottom:0;background:{b.L};display:flex;align-items:center;justify-content:center;gap:40px">{shirt(b,b.P,"white",480)}{shirt(b,"#fff","primary",480)}</div>', b.L)
    # 34 tote / mug / bottle / notebook
    bk.add(side(b, "Tote bag", pc("Symbol alone on a primary bag. Logo with the pattern on a natural bag.<br><br>Screen print in one or two colours. Handles match the bag.", "#fff", 15), w=300) +
           f'<div style="position:absolute;left:300px;right:0;top:0;bottom:0;background:#d7dade;display:flex;align-items:center;justify-content:center;gap:80px">{tote(b,False,380)}{tote(b,True,380)}</div>', "#d7dade", toc="Gifts")
    gift_r = [k for k in ("mugs", "bottles", "cups", "notebook", "giftbox") if R(k)]
    gift_txt = {"mugs": ("Mug", "One colour print on both sides. Primary mug with a white inside, white mug with a primary inside."),
                "bottles": ("Water bottle", "The logo reads upwards from the base. Primary and white, matt finish."),
                "cups": ("Paper cups", "White cup, primary band and lid. Logo on both sides."),
                "notebook": ("Notebook and pen", "Primary cover with the cropped symbol, or white with the pattern. White pen with a primary clip."),
                "giftbox": ("Gift box and bag", "Logo on the front, pattern on the sides, symbol on the lid. The pattern stays on one side.")}
    for i, k in enumerate(gift_r):
        RP(k, *gift_txt[k], pos="left" if i % 2 == 0 else "right")
    if len(gift_r) < 3:
      bk.add(f'''<div style="position:absolute;inset:0;display:grid;grid-template-columns:1fr 1fr 1fr">
       <div style="background:{b.L};position:relative;display:flex;align-items:center;justify-content:center;gap:10px">{mug(b,True,230)}{mug(b,False,200)}<div style="position:absolute;left:40px;bottom:46px;font-weight:600;color:{b.N}">Mug. One colour print on both sides.</div></div>
       <div style="background:#fff;position:relative;display:flex;align-items:center;justify-content:center;gap:40px">{bottle(b,True,150)}{bottle(b,False,150)}<div style="position:absolute;left:40px;bottom:46px;font-weight:600;color:{b.N}">Bottle. The logo reads upwards from the base.</div></div>
       <div style="background:#dfe2e6;position:relative;display:flex;align-items:center;justify-content:center;gap:24px"><div style="transform:rotate(-8deg)">{notebook(b,True,190)}</div><div style="transform:rotate(6deg)">{notebook(b,False,190)}</div><div style="position:absolute;left:40px;right:30px;bottom:30px;font-weight:600;color:{b.N}">Notebook. Primary cover with the cropped symbol, or white with the pattern.</div></div></div>''', "#fff")
    # 38 app
    s1, s2, s3 = screens(b)
    bk.add(f'''<div style="position:absolute;left:90px;top:80px;width:470px">{T(b,"Mobile app","#fff",56)}{pc("The main task comes first: one clear choice, one button. Photos at full width, with nothing decorative around them.","#fff",17,"margin-top:18px")}</div>
      <div style="position:absolute;left:90px;bottom:90px"><div style="width:120px;height:120px;border-radius:28px;background:#fff;display:flex;align-items:center;justify-content:center">{S(b,"primary",80)}</div>{pc("App icon: the symbol on white.","#fff",14,"margin-top:14px")}</div>
      <div style="position:absolute;left:600px;top:120px;display:flex;gap:34px;align-items:flex-end"><div style="transform:translateY(40px)">{phone(b,s2,240)}</div>{phone(b,s1,265)}<div style="transform:translateY(40px)">{phone(b,s3,240)}</div></div>''', b.P, toc="Digital")
    if R("phones"):
        RP("phones", "App screens", "The main task first: one clear choice, one button. The symbol on white is the app icon.", pos="right")
    # 39 website
    bk.add(f'''<div style="position:absolute;left:90px;top:80px;width:330px">{T(b,"Website",b.P,52)}<div style="font-weight:700;color:{b.N};margin-top:10px;font-size:18px">{E(b.web)}</div>{pc("Primary header, a real photo, the main action straight below. Prices and times in navy, never in grey.",b.N,15,"margin-top:16px")}</div>
      <div style="position:absolute;left:470px;top:100px">{website(b,880)}</div>''', "#eef0f3")
    # 40 social
    sp = "".join(scaled(*social(b, i)[:3], 340, 0) for i in range(3))
    bk.add(f'''<div style="position:absolute;left:90px;top:70px">{T(b,"Social posts",b.P,52)}</div><div style="position:absolute;left:760px;top:76px;width:580px">{pc("4:5 format. One picture, one short line, the logo in a corner. If the line needs a second read, cut it.",b.N,16)}</div>
      <div style="position:absolute;left:90px;top:220px;display:flex;gap:60px">{sp}</div>''', b.L)
    # 41 outdoor
    om = b.d.get("outdoor_line", " ".join(b.tag))
    if R("billboards"):
        RP("billboards", "Billboards", "Seven words at most. The photo or symbol fills the top, the message sits on solid colour below.", toc="Outdoor and signs", pos="top-right")
    else:
      bk.add(f'''<div style="position:absolute;inset:0;background:linear-gradient(180deg,#7fb0e6 0%,#bcd7f3 55%,#e9f1fa 100%)"></div>
      <div style="position:absolute;left:300px;top:540px;width:16px;height:300px;background:#3a3f47"></div><div style="position:absolute;left:470px;top:540px;width:16px;height:300px;background:#3a3f47"></div>
      <div style="position:absolute;left:220px;top:90px;width:340px;height:470px;background:{b.P};box-shadow:0 20px 40px rgba(0,0,0,.25);overflow:hidden"><div style="position:absolute;left:24px;top:24px">{L(b,"white",22)}</div><div style="position:absolute;left:80px;top:80px">{S(b,"white",260)}</div><div style="position:absolute;left:24px;bottom:24px;color:#fff;font-family:'{b.H}';font-weight:800;font-size:32px;line-height:1.05">{"<br>".join(E(t) for t in b.tag)}</div></div>
      <div style="position:absolute;left:820px;top:540px;width:16px;height:300px;background:#3a3f47"></div><div style="position:absolute;left:990px;top:540px;width:16px;height:300px;background:#3a3f47"></div>
      <div style="position:absolute;left:740px;top:90px;width:340px;height:470px;background:{b.P};box-shadow:0 20px 40px rgba(0,0,0,.25);overflow:hidden">{f'<div style="height:270px;background:url({b.hero}) center/cover"></div>' if b.hero else f'<div style="height:270px;overflow:hidden">{pattern(b,4,3,85,seed=61)}</div>'}<div style="position:absolute;left:24px;top:24px">{L(b,"white",22)}</div><div style="position:absolute;left:24px;right:20px;bottom:30px;color:#fff;font-family:'{b.H}';font-weight:800;font-size:30px;line-height:1.05">{E(b.mission)}</div></div>
      <div style="position:absolute;right:0;bottom:0;width:330px;background:{b.D};padding:26px 30px;color:#fff;font-size:15px;line-height:1.5">Outdoor: seven words at most. The photo fills the top, the message sits on solid colour below.</div>''', "#bcd7f3", toc="Outdoor and signs")
    # 44 roll-ups
    ru = "".join(scaled(*rollup(b, i)[:3], 190, 0) for i in range(4))
    bk.add(f'''<div style="position:absolute;left:90px;top:70px">{T(b,"Roll-up banners","#fff",52)}</div><div style="position:absolute;left:820px;top:76px;width:520px">{pc("80 × 200 cm. Logo in the top 30 cm, message at eye level, website in the footer.","#fff",16)}</div>
      <div style="position:absolute;left:90px;top:200px;display:flex;gap:56px">{ru}</div>''', b.P)
    if R("rollups"):
        RP("rollups", "Roll-up banners", "80 × 200 cm. Logo in the top 30 cm, message at eye level, website in the footer.", pos="right")
    # 46 signage / desk
    sign = d.get("desk_sign", "CHECK-IN" if b.industry == "airline" else "RECEPTION")
    bann = lambda: f'<div style="width:210px;height:560px;background:{b.P};position:relative;overflow:hidden;box-shadow:0 14px 30px rgba(0,0,0,.18)"><div style="position:absolute;left:18px;top:22px">{L(b,"white",16)}{alt(b,10,"#fff","margin-top:6px")}</div><div style="position:absolute;left:30px;top:220px">{S(b,"white",280)}</div></div>'
    bk.add(f'''<div style="position:absolute;left:60px;top:100px">{bann()}</div><div style="position:absolute;right:60px;top:100px">{bann()}</div>
      <div style="position:absolute;left:360px;top:110px;width:720px;height:120px;background:{b.P};display:flex;align-items:center;justify-content:center;color:#fff;font-family:'{b.H}';font-weight:800;font-size:50px;letter-spacing:2px">{E(sign)}</div>
      <div style="position:absolute;left:360px;top:280px;width:720px;text-align:center">{pc("Desk sign overhead, banners at each end, and a plain primary desk.",b.N,17)}</div>
      <div style="position:absolute;left:360px;top:440px;width:720px;height:14px;background:{b.N}"></div>
      <div style="position:absolute;left:360px;top:454px;width:720px;height:200px;background:{b.P};display:flex;align-items:center;justify-content:space-around">{L(b,"white",34)}{L(b,"white",34)}</div>''', b.L)
    # event pages
    ev = d.get("event")
    if ev:
        inv, iw, ih, _ = invitation(b)
        bk.add(f'''<div style="position:absolute;left:0;top:0;right:0;height:560px;{f"background:url({b.hero}) center/cover" if b.hero else f"background:{b.N}"}"></div>{'' if b.hero else f'<div style="position:absolute;left:0;top:0;right:0;height:560px;overflow:hidden;opacity:.9">{pattern(b,16,6,93,seed=71)}</div>'}
          <div style="position:absolute;left:90px;top:610px;width:760px">{T(b,E(ev.get("short", ev.get("name","The event"))),"#fff",54)}</div><div style="position:absolute;left:920px;top:615px;width:430px">{pc(E(ev.get("date",""))+"<br>"+E(ev.get("venue","")),"#fff",18)}</div>''', b.P, toc="Events")
        bk.add(f'''<div style="position:absolute;left:90px;top:120px">{scaled(inv,iw,ih,760,0)}</div>
          <div style="position:absolute;left:940px;top:120px;width:400px">{T(b,"Invitation",b.P,44)}{pc("A ticket to the event. Name, date, time and venue, nothing more. Barcode for entry.",b.N,16,"margin-top:12px")}</div>
          <div style="position:absolute;left:90px;top:460px;width:1260px;height:260px;display:grid;grid-template-columns:repeat(8,1fr);grid-template-rows:repeat(2,1fr)">{"".join(f'<div style="background:{b.P if (i+i//8)%2==0 else "#fff"};display:flex;align-items:center;justify-content:center">{L(b,"white" if (i+i//8)%2==0 else "primary",20)}</div>' for i in range(16))}</div>
          <div style="position:absolute;left:90px;bottom:40px">{pc("Media wall: logos repeated so one is always in frame behind a speaker.",b.N,15)}</div>''', b.L)
    if R("media_wall"):
        RP("media_wall", "Media wall", "Logos repeated in a chequerboard so one is always in frame behind a speaker.", toc=None if ev else "Events")
    if R("booth"):
        RP("booth", "Exhibition booth", "Message on the back wall, pattern on the side, logo on the header and counter.", pos="right")
    order = d.get("render_order", [])
    extra = sorted([k for k in b.R if k not in KNOWN_RENDERS], key=lambda k: (order.index(k) if k in order else 999, k))
    for i, k in enumerate(extra):
        cap = d.get("mockup_captions", {}).get(k, [k.replace("_", " ").replace("-", " ").capitalize(), ""])
        RP(k, cap[0], cap[1] if len(cap) > 1 else "", toc="More applications" if i == 0 else None, pos="left" if i % 2 == 0 else "right")
    # offices
    if tl:
        n = len(tl[:7]); gw = 1180 / n
        cells = "".join(f'<div style="position:absolute;left:{40 + i*gw}px;top:40px;width:{gw-20}px;color:#fff"><div style="font-family:\'{b.H}\';font-weight:800;font-size:28px">{E(str(t["year"]))}</div><div style="font-size:11px;margin-top:6px;opacity:.85">{E(t["text"])}</div></div>' for i, t in enumerate(tl[:7]))
        bk.add(f'''<div style="position:absolute;inset:0;background:linear-gradient(180deg,#f1f2f4 0%,#e3e5e8 70%,#cfd1d4 100%)"></div>
          <div style="position:absolute;left:0;right:0;top:0;height:40px;background:repeating-linear-gradient(90deg,#d5d7da 0 6px,#e9eaec 6px 14px)"></div>
          <div style="position:absolute;left:90px;top:110px;width:1260px;height:420px;background:#fff;box-shadow:0 10px 30px rgba(0,0,0,.12)">
            <div style="position:absolute;left:30px;top:24px">{L(b,"primary",20)}</div><div style="position:absolute;left:30px;top:60px;font-family:'{b.H}';font-weight:800;font-size:44px;color:{b.N}">{E(str(tl[0]["year"]))} — {E(str(tl[-1]["year"]))}</div>
            <div style="position:absolute;left:0;right:0;top:150px;height:170px;background:{b.N}">{cells}</div><div style="position:absolute;left:0;right:0;bottom:0;height:24px;background:{b.P}"></div></div>
          <div style="position:absolute;left:0;right:0;bottom:0;height:200px;background:{b.P};padding:50px 90px;box-sizing:border-box;display:flex;gap:120px">{T(b,"Offices","#fff",52)}{pc("Walls tell the story in flat colour, with the primary colour leading. Corridor timeline shown.","#fff",17,"width:560px")}</div>''', b.P, toc="Offices")
    # files
    files = d.get("files", [["Logo, all colours", "logos/"], ["Business card", "print/business-card_85x55.pdf"], ["Letterheads", "print/letterhead-*_A4.pdf"], ["Envelope", "print/envelope-DL_220x110.pdf"], ["Stamps", "print/stamps_artwork.pdf"], ["Roll-up banners", "print/rollup-*_800x2000.pdf"], ["Social posts", "social/"], ["This book", "Brand-Identity-Book PDFs"]])
    pad = 15 if len(files) <= 8 else max(6, int(15 - (len(files) - 8) * 2))
    rows = "".join(f'<tr><td style="padding:{pad}px 0"><b>{E(a)}</b></td><td style="padding:{pad}px 0">{E(c)}</td></tr>' for a, c in files)
    bk.add(f'''<div style="position:absolute;left:90px;top:80px">{T(b,"Where the files are",b.P,52)}</div><div style="position:absolute;left:820px;top:86px;width:500px">{pc("SVG and PDF for print. PNG for screens. Never copy a logo out of this book.",b.N,16)}</div>
      <table class="ft" style="position:absolute;left:90px;top:260px;width:1260px">{rows}</table>''', "#fff", toc="Files")
    # back cover
    bk.add(f'''<div style="position:absolute;left:90px;top:80px">{L(b,"white",54)}</div>
      <div style="position:absolute;left:90px;bottom:150px">{T(b,"<br>".join(E(x) for x in d.get("closing","See you soon.").split(". ") if x).replace("<br>",".<br>") if ". " in d.get("closing","") else E(d.get("closing","See you soon.")),"#fff",104)}</div>
      <div style="position:absolute;left:90px;bottom:80px">{pc(E(b.web),"#fff",19)}</div>
      <div style="position:absolute;right:-80px;bottom:-120px;opacity:.14">{GS(b,820)}</div>''', b.P)
    # contents
    half = (len(bk.toc) + 1) // 2
    col = lambda items: "".join(f'<div style="display:flex;justify-content:space-between;padding:9px 0;font-size:19px;color:{b.N}"><span>{E(t)}</span><span style="color:{b.P};font-weight:600">{n}</span></div>' for t, n in items)
    bk.pages[contents_index] = (f'''<section class="page" style="background:#fff"><div style="position:absolute;left:90px;top:80px">{T(b,"Contents",b.P,56)}</div>
      <div style="position:absolute;left:90px;top:200px;width:560px">{col(bk.toc[:half])}</div><div style="position:absolute;left:770px;top:200px;width:560px">{col(bk.toc[half:])}</div><div class="pn" style="color:{b.N}">2</div></section>''', "#fff")
    return bk


CSS = """
@page { size: 1440px 810px; margin: 0 }
* { box-sizing: border-box }
html, body { margin: 0; padding: 0 }
body { font-family: '%T%', '%H%', Arial, sans-serif; -webkit-print-color-adjust: exact; print-color-adjust: exact }
.page { width: 1440px; height: 810px; position: relative; overflow: hidden; page-break-after: always; break-after: page }
.pn { position: absolute; right: 40px; bottom: 26px; font-size: 12px }
img.lg { display: block }
table.vt { border-collapse: collapse; font-size: 18px } table.vt th { text-align: left; font-size: 15px; padding: 0 0 14px; color: %N% }
table.vt td { padding: 18px 0; border-top: 1px solid #dde2ea }
table.ft { border-collapse: collapse; font-size: 17px; color: %N% } table.ft td { padding: 15px 0; border-top: 1px solid #dde2ea } table.ft td:first-child { width: 520px }
"""


def css(b):
    return CSS.replace("%T%", b.T).replace("%H%", b.H).replace("%N%", b.N)


def html_doc(b, body, extra_css=""):
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{css(b)}{extra_css}</style></head><body>{body}</body></html>'


# ----------------------------------------------------------------------------- rendering

def browser():
    from playwright.sync_api import sync_playwright
    pw = sync_playwright().start()
    exe = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    try:
        br = pw.chromium.launch()
    except Exception:
        br = pw.chromium.launch(executable_path=exe)
    return pw, br


def pdf(br, html, path, width, height, wait=600):
    pg = br.new_page(); pg.set_content(html, wait_until="load"); pg.wait_for_timeout(wait)
    pg.pdf(path=path, width=width, height=height, print_background=True, prefer_css_page_size=False)
    pg.close()


def marks_html(trim_w, trim_h, bleed, slug):
    """Crop marks in mm around a trim box placed at (slug+bleed, slug+bleed)."""
    o = slug + bleed; L_ = slug - 1; out = []
    for x in (o, o + trim_w):
        out.append(f'<div class="cm" style="left:{x}mm;top:0;width:0;height:{L_}mm;border-left:.25pt solid #000"></div>')
        out.append(f'<div class="cm" style="left:{x}mm;bottom:0;width:0;height:{L_}mm;border-left:.25pt solid #000"></div>')
    for y in (o, o + trim_h):
        out.append(f'<div class="cm" style="top:{y}mm;left:0;height:0;width:{L_}mm;border-top:.25pt solid #000"></div>')
        out.append(f'<div class="cm" style="top:{y}mm;right:0;height:0;width:{L_}mm;border-top:.25pt solid #000"></div>')
    return "".join(out)


def print_piece(b, br, path, pieces, trim_w, trim_h, bleed=3, slug=10, marks=True, label=""):
    """pieces: list of (html, w_px, h_px, bg). Each becomes one PDF page at real size with bleed + crop marks."""
    sl = slug if marks else 0
    pw_, ph_ = trim_w + 2 * bleed + 2 * sl, trim_h + 2 * bleed + 2 * sl
    pages = []
    for html, w, h, bg in pieces:
        sc = (trim_w * MM) / w
        pages.append(f'''<div class="pp" style="width:{pw_}mm;height:{ph_}mm">
          <div style="position:absolute;left:{sl}mm;top:{sl}mm;width:{trim_w+2*bleed}mm;height:{trim_h+2*bleed}mm;background:{bg};overflow:hidden">
            <div style="position:absolute;left:{bleed}mm;top:{bleed}mm;width:{w*sc}px;height:{h*sc}px"><div style="zoom:{sc};width:{w}px;height:{h}px">{html}</div></div></div>
          {marks_html(trim_w, trim_h, bleed, sl) if marks else ""}
          {f'<div class="lab" style="left:{sl+bleed}mm;bottom:2mm">{E(label)} · trim {trim_w}×{trim_h} mm · bleed {bleed} mm</div>' if marks and label else ""}</div>''')
    extra = f"@page{{size:{pw_}mm {ph_}mm;margin:0}} .pp{{position:relative;overflow:hidden;page-break-after:always}} .cm{{position:absolute}} .lab{{position:absolute;font:7pt Arial;color:#000}}"
    pdf(br, html_doc(b, "".join(pages), extra).replace("@page { size: 1440px 810px; margin: 0 }", ""), path, f"{pw_}mm", f"{ph_}mm")


def load_renders(b, folder):
    b.R = {}
    if not folder or not os.path.isdir(folder):
        return
    for f in sorted(os.listdir(folder)):
        if f.lower().endswith((".png", ".jpg", ".jpeg")):
            im = Image.open(os.path.join(folder, f)).convert("RGB"); im.thumbnail((2400, 2400))
            bb = io.BytesIO(); im.save(bb, "JPEG", quality=90)
            b.R[os.path.splitext(f)[0]] = "data:image/jpeg;base64," + base64.b64encode(bb.getvalue()).decode()


def build(brand_path, work, out, renders=None):
    b = load_brand(brand_path, work)
    load_renders(b, renders)
    os.makedirs(out, exist_ok=True)
    for sub in ("print", "logos", "social"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    bk = build_pages(b)
    body = "".join(p for p, _ in bk.pages)
    doc = html_doc(b, body)
    open(os.path.join(out, "book.html"), "w").write(doc)
    safe = re.sub(r"[^A-Za-z0-9]+", "-", b.name).strip("-")
    pw, br = browser()
    try:
        # SCREEN
        pdf(br, doc, os.path.join(out, f"{safe}_{b.d.get('book_title','Brand Identity Book').replace(' ','-')}_SCREEN.pdf"), "1440px", "810px", 1200)
        # PRINT: 320x180 trim, 3mm bleed, crop marks. Page art scaled to cover trim+bleed (margins keep content safe).
        TW, TH, BL, SL = 320, 180, 3, 10
        sc = ((TH + 2 * BL) * MM) / 810  # cover height
        offx = ((TW + 2 * BL) * MM - 1440 * sc) / 2
        pp = []
        for p, bg in bk.pages:
            pp.append(f'''<div class="pp" style="width:{TW+2*BL+2*SL}mm;height:{TH+2*BL+2*SL}mm"><div style="position:absolute;left:{SL}mm;top:{SL}mm;width:{TW+2*BL}mm;height:{TH+2*BL}mm;overflow:hidden;background:{bg}">
              <div style="position:absolute;left:{offx}px;top:0;width:{1440*sc}px;height:{810*sc}px"><div style="zoom:{sc};width:1440px;height:810px">{p}</div></div></div>{marks_html(TW,TH,BL,SL)}</div>''')
        extra = f"@page{{size:{TW+2*BL+2*SL}mm {TH+2*BL+2*SL}mm;margin:0}} .pp{{position:relative;overflow:hidden;page-break-after:always}} .cm{{position:absolute}} .pp .page{{page-break-after:auto;break-after:auto}}"
        pdf(br, html_doc(b, "".join(pp), extra).replace("@page { size: 1440px 810px; margin: 0 }", ""), os.path.join(out, f"{safe}_{b.d.get('book_title','Brand Identity Book').replace(' ','-')}_PRINT.pdf"), f"{TW+2*BL+2*SL}mm", f"{TH+2*BL+2*SL}mm", 1500)
        # A4 office print
        a4 = []
        s4 = (277 * MM) / 1440
        for i, (p, bg) in enumerate(bk.pages):
            a4.append(f'''<div class="pp" style="width:297mm;height:210mm"><div style="position:absolute;left:10mm;top:{(210-277*810/1440)/2 - 4}mm;width:{1440*s4}px;height:{810*s4}px;overflow:hidden;outline:.3pt solid #ccc">
              <div style="zoom:{s4};width:1440px;height:810px">{p}</div></div>
              <div style="position:absolute;left:10mm;bottom:8mm;font:8pt '{b.T}',Arial;color:#667">{E(b.name)} · {E(b.d.get("book_title","Brand Identity Book"))} · page {i+1} of {len(bk.pages)}</div></div>''')
        extra = "@page{size:297mm 210mm;margin:0} .pp{position:relative;overflow:hidden;page-break-after:always} .pp .page{page-break-after:auto;break-after:auto}"
        pdf(br, html_doc(b, "".join(a4), extra).replace("@page { size: 1440px 810px; margin: 0 }", ""), os.path.join(out, f"{safe}_{b.d.get('book_title','Brand Identity Book').replace(' ','-')}_A4.pdf"), "297mm", "210mm", 1500)
        # PRODUCTION FILES
        P = lambda n: os.path.join(out, "print", n)
        print_piece(b, br, P("business-card_85x55.pdf"), [card_front(b), card_back(b)], 85, 55, label="Business card front/back")
        for k in ("classic", "sidebar", "band", "route"):
            print_piece(b, br, P(f"letterhead-{k}_A4.pdf"), [letterhead(b, k)], 210, 297, label=f"Letterhead {k}")
            print_piece(b, br, P(f"letterhead-{k}_A4_office-printer.pdf"), [letterhead(b, k)], 210, 297, bleed=0, marks=False)
        print_piece(b, br, P("envelope-DL_220x110.pdf"), [envelope(b)], 220, 110, label="Envelope DL")
        for i in range(4):
            print_piece(b, br, P(f"rollup-{i+1}_800x2000.pdf"), [rollup(b, i)], 800, 2000, bleed=5, label=f"Roll-up {i+1}")
        ov, se, rc = stamps(b)
        st = f'<div class="cmp" style="width:620px;height:820px;background:#fff;padding:40px">{ov}<div style="display:flex;gap:40px;margin-top:60px;align-items:center">{se}{rc}</div></div>'
        print_piece(b, br, P("stamps_artwork.pdf"), [(st, 620, 820, "#fff")], 164, 217, bleed=0, marks=False)
        if b.d.get("event"):
            print_piece(b, br, P("invitation_239x95.pdf"), [invitation(b)], 239, 95, label="Invitation")
            print_piece(b, br, P("badge_A6.pdf"), [(badge(b, 260, 380), 260, 380, b.P)], 105, 153, label="Badge")
        if b.d.get("ticket"):
            print_piece(b, br, P("ticket_203x82.pdf"), [(ticket(b), 620, 250, "#fff")], 203, 82, bleed=0, label="Ticket / pass")
        # PNGs: social, app icon
        for i in range(3):
            html, w, h, _ = social(b, i)
            pg = br.new_page(viewport={"width": int(w), "height": int(h)}, device_scale_factor=2.5)
            pg.set_content(html_doc(b, html)); pg.wait_for_timeout(400)
            pg.screenshot(path=os.path.join(out, "social", f"social-post-{i+1}_1080x1350.png"), clip={"x": 0, "y": 0, "width": w, "height": h}); pg.close()
        pg = br.new_page(viewport={"width": 512, "height": 512}, device_scale_factor=2)
        pg.set_content(html_doc(b, f'<div style="width:512px;height:512px;background:#fff;display:flex;align-items:center;justify-content:center">{S(b,"primary",330)}</div>'))
        pg.wait_for_timeout(300); pg.screenshot(path=os.path.join(out, "social", "app-icon_1024.png"), clip={"x": 0, "y": 0, "width": 512, "height": 512}); pg.close()
    finally:
        br.close(); pw.stop()
    # LOGO PACK
    for part, im in (("logo", b.logo_im), ("symbol", b.sym_im)):
        big = im.resize((int(im.width * 3000 / max(im.size)), int(im.height * 3000 / max(im.size))), Image.LANCZOS)
        for k, c in (("primary", b.P), ("white", "#FFFFFF"), ("navy", b.N), ("black", "#000000")):
            (big if (k == "primary" and b.multicolour) else recolour(big, c)).save(os.path.join(out, "logos", f"{safe}_{part}_{k}.png"))
    for part, im in getattr(b, "reverse_im", {}).items():
        im.save(os.path.join(out, "logos", f"{safe}_{part}_reverse-full-colour.png"))
    for f in glob.glob(os.path.join(work, "*.svg")):
        shutil.copy(f, os.path.join(out, "logos", os.path.basename(f) if os.path.basename(f).startswith(safe[:3]) else f"{safe}_master.svg"))
    # palette sheet
    with open(os.path.join(out, "logos", f"{safe}_colours.txt"), "w") as fh:
        for c in b.meta["palette"]:
            fh.write(f"{c['name']:8} {c['hex']}  RGB {' '.join(map(str,c['rgb']))}  CMYK {' '.join(map(str,c['cmyk']))}  ({c['percent']}%)  {c['use']}\n")
        fh.write("\nCMYK values are calculated starting points. Approve a printed proof before a large run.\n")
    print(f"Built {len(bk.pages)} pages ->", out)
    return len(bk.pages)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--brand", required=True); ap.add_argument("--work", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--export-textures", help="only export 3D textures to this folder, then stop")
    ap.add_argument("--renders", help="folder of render3d.py / photo_mockup.py images to use in the book")
    a = ap.parse_args()
    if a.export_textures:
        b = load_brand(a.brand, a.work); pw, br = browser()
        try:
            export_textures(b, br, a.export_textures)
        finally:
            br.close(); pw.stop()
    else:
        build(a.brand, a.work, a.out, a.renders)
