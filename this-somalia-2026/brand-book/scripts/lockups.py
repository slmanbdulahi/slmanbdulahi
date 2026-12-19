"""Lockups with outlined type: horizontal, stacked, descriptor. Writes SVG + 3000px PNG per colourway."""
import os, sys, io
sys.path.insert(0, os.path.dirname(__file__))
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
import cairosvg
import mark

NAVY, BLUE, GOLD, SAND, WHITE, BLACK = "#0E3D6B", "#1B6FA8", "#E8BD63", "#EDE3D2", "#FFFFFF", "#0B0B0C"
_F = {}

def font(w):
    if w not in _F:
        fid = {400: "NWIDdgffTTNDNp8A", 500: "NWIDdgffTTBjNp8A", 600: "NWIDdgffTT6jRp8A", 700: "NWIDdgffTT0zRp8A", 800: "NWIDdgffTTtDRp8A", 900: "NWIDdgffTTnTRp8A"}[w]
        _F[w] = TTFont(os.path.expanduser(f"~/.fonts/k3k6o8UDI-1M0wlSV9XAw6lQkqWY8Q82sJaRE-{fid}.ttf"))
    return _F[w]

def text_path(s, size, x, y, w=800, track=0.0):
    """Outlined text; (x, y) = baseline start. Returns (path d, advance width)."""
    f = font(w); gs = f.getGlyphSet(); cmap = f.getBestCmap(); upm = f["head"].unitsPerEm; k = size / upm
    pen = SVGPathPen(gs); cx = 0
    for ch in s:
        g = cmap.get(ord(ch))
        if g is None: continue
        tp = TransformPen(pen, (k, 0, 0, -k, x + cx, y)); gs[g].draw(tp)
        cx += gs[g].width * k + track * size
    return pen.getCommands(), cx - track * size

def cap(size, w=800):
    f = font(w); return f["OS/2"].sCapHeight / f["head"].unitsPerEm * size

def mark_g(x, y, h, fill):
    s = h / 1480
    return f'<g transform="translate({x},{y}) scale({s})">' + "".join(f'<path d="{d}" fill="{fill}"/>' for d in mark.paths()) + "</g>"

def horizontal(c):
    H = 1000; ms = mark_g(0, 0, H, c["mark"])
    sz = 520; ch = cap(sz); gap = 0.16 * H
    x0 = 1514 * H / 1480 + 120
    y1 = H * 0.5 - gap / 2; y2 = y1 + gap + ch
    d1, w1 = text_path("THIS", sz, x0, y1, 800, 0.01)
    d2, w2 = text_path("SOMALIA ", sz, x0, y2, 800, 0.01)
    d3, w3 = text_path("2026", sz, x0 + w2 + 0.0, y2, 500, 0.0)
    W = x0 + w2 + w3 + 10
    body = ms + f'<path d="{d1}" fill="{c["text"]}"/><path d="{d2}" fill="{c["text"]}"/><path d="{d3}" fill="{c["year"]}"/>'
    return W, H, body

def stacked(c):
    mh = 1000; sz = 300; ch = cap(sz)
    d2, w2 = text_path("THIS SOMALIA", sz, 0, 0, 800, 0.02)
    d3, w3 = text_path("2026", sz * 0.62, 0, 0, 500, 0.30)
    W = max(w2, 1514 * mh / 1480); mx = (W - 1514 * mh / 1480) / 2
    y2 = mh + 150 + ch; y3 = y2 + 110 + cap(sz * 0.62)
    d2, _ = text_path("THIS SOMALIA", sz, (W - w2) / 2, y2, 800, 0.02)
    d3, _ = text_path("2026", sz * 0.62, (W - w3) / 2, y3, 500, 0.30)
    body = mark_g(mx, 0, mh, c["mark"]) + f'<path d="{d2}" fill="{c["text"]}"/><path d="{d3}" fill="{c["year"]}"/>'
    return W, y3 + 10, body

def descriptor(c):
    W, H, body = horizontal(c)
    sz = 120; x0 = 1514 * 1000 / 1480 + 120
    d, w = text_path("TOURISM & HOSPITALITY INVESTMENT SUMMIT", sz, x0, H + 260, 600, 0.16)
    return max(W, x0 + w), H + 280, body + f'<path d="{d}" fill="{c["text"]}"/>'

WAYS = {
    "full":       dict(mark=NAVY, text=NAVY, year=BLUE),
    "reverse":    dict(mark=WHITE, text=WHITE, year=GOLD),
    "gold":       dict(mark=GOLD, text=WHITE, year=GOLD),
    "navy":       dict(mark=NAVY, text=NAVY, year=NAVY),
    "white":      dict(mark=WHITE, text=WHITE, year=WHITE),
    "black":      dict(mark=BLACK, text=BLACK, year=BLACK),
    "ongold":     dict(mark=NAVY, text=NAVY, year=NAVY),
}

def write(name, W, H, body, out, px=3000):
    pad = 0.04 * max(W, H)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-pad:.0f} {-pad:.0f} {W + 2 * pad:.0f} {H + 2 * pad:.0f}">{body}</svg>'
    open(f"{out}/{name}.svg", "w").write(svg)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=f"{out}/{name}.png", output_width=px)

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for way, c in WAYS.items():
        for kind, fn in (("horizontal", horizontal), ("stacked", stacked), ("descriptor", descriptor)):
            write(f"logo_{kind}_{way}", *fn(c), out)
        write(f"symbol_{way}", 1514, 1480, mark_g(0, 0, 1480, c["mark"]), out)
    print("ok")
