"""Build Awane vector logo lockups (outlined type) as SVG."""
import math, os, uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.varLib.instancer import instantiateVariableFont

F = os.path.expanduser("~/.fonts/")
OUT = os.path.dirname(os.path.abspath(__file__))
TERRA, ESP, GOLD, CREAM = "#A65A3F", "#2B1E18", "#C49A4A", "#F3EEE7"

lat_path = F + "CormorantGaramond-SemiBold.ttf"
if not os.path.exists(lat_path):
    vf = TTFont(F + "CormorantGaramond-VF.ttf"); instantiateVariableFont(vf, {"wght": 600}, inplace=True); vf.save(lat_path)

def text_path(fontfile, text, size, x0, baseline, rtl=False):
    """Return (svg path d, advance width) of shaped text, origin at x0, baseline."""
    blob = hb.Blob.from_file_path(fontfile); face = hb.Face(blob); font = hb.Font(face)
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": True, "liga": True})
    tt = TTFont(fontfile); gs = tt.getGlyphSet(); order = tt.getGlyphOrder()
    upm = tt["head"].unitsPerEm; s = size / upm
    pen = SVGPathPen(gs); bp = BoundsPen(gs); x = 0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        g = order[info.codepoint]
        m = (s, 0, 0, -s, x0 + (x + pos.x_offset) * s, baseline - pos.y_offset * s)
        gs[g].draw(TransformPen(pen, m)); gs[g].draw(TransformPen(bp, m)); x += pos.x_advance
    global LAST_BOUNDS; LAST_BOUNDS = bp.bounds
    return pen.getCommands(), x * s

def symbol(cx, cy, r, ring=TERRA, bean="#FFFFFF", gold=GOLD):
    """Terracotta disc, cream bean tilted -32deg with a hand-like crease, gold 'hour' dot on the rim."""
    bw, bh = r * 0.50, r * 0.70
    # crease: S-curve along the bean's long axis
    crease = (f"M{-bw*0.06:.1f},{-bh*0.92:.1f} C{bw*0.42:.1f},{-bh*0.45:.1f} {-bw*0.42:.1f},{bh*0.35:.1f} {bw*0.06:.1f},{bh*0.92:.1f}")
    a = math.radians(-52)  # gold dot at ~1 o'clock
    gx, gy = cx + r * 0.86 * math.cos(a), cy + r * 0.80 * math.sin(a)
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{ring}"/>'
            f'<g transform="translate({cx},{cy}) rotate(32)">'
            f'<ellipse cx="0" cy="0" rx="{bw:.1f}" ry="{bh:.1f}" fill="{bean}"/>'
            f'<path d="{crease}" fill="none" stroke="{ring}" stroke-width="{r*0.085:.1f}" stroke-linecap="round"/></g>'
            f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="{r*0.072:.1f}" fill="{gold}"/>')

AR, LA = F + "Amiri-Bold.ttf", lat_path

def horizontal(word=ESP, **k):
    r = 100
    ar_d, ar_w = text_path(AR, "أوان", 118, 0, 0)
    la_d, la_w = text_path(LA, "awane", 118, 0, 0)
    gap = 60; tx = 2 * r + gap; block = max(ar_w, la_w)
    ar_x = tx + (block - ar_w) / 2; la_x = tx + (block - la_w) / 2
    ar_d, _ = text_path(AR, "أوان", 118, ar_x, 100); top = LAST_BOUNDS[1]
    la_d, _ = text_path(LA, "awane", 118, la_x, 200); bot = LAST_BOUNDS[3]
    W = tx + block + 4; cy = (top + bot) / 2; y0 = min(top, cy - r) - 8; H = max(bot, cy + r) + 8 - y0
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 {y0:.0f} {W+8:.0f} {H:.0f}" width="{(W+8)*3:.0f}" height="{H*3:.0f}">'
            + symbol(r, cy, r, **k) + f'<path d="{ar_d}" fill="{word}"/><path d="{la_d}" fill="{word}"/></svg>')

def stacked(word=ESP, **k):
    r = 90; W = 560
    ar_d, ar_w = text_path(AR, "أوان", 140, 0, 0)
    la_d, la_w = text_path(LA, "awane", 130, 0, 0)
    ar_d, _ = text_path(AR, "أوان", 140, (W - ar_w) / 2, 2 * r + 160)
    la_d, _ = text_path(LA, "awane", 130, (W - la_w) / 2, 2 * r + 275)
    H = 2 * r + 305
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -10 {W} {H+10}" width="{W*3}" height="{(H+10)*3}">'
            + symbol(W / 2, r, r, **k) + f'<path d="{ar_d}" fill="{word}"/><path d="{la_d}" fill="{word}"/></svg>')

def sym_only(**k):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 -2 204 204" width="2000" height="2000">{symbol(100,100,100,**k)}</svg>'

files = {
  "logo_horizontal.svg": horizontal(),
  "logo_horizontal_reverse.svg": horizontal(word=CREAM),
  "logo_stacked.svg": stacked(),
  "logo_stacked_reverse.svg": stacked(word=CREAM),
  "symbol.svg": sym_only(),
  "symbol_reverse.svg": sym_only(),
}
for n, s in files.items():
    open(os.path.join(OUT, n), "w").write(s)
print("ok", list(files))
