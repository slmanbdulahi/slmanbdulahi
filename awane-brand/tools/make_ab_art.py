#!/usr/bin/env python3
"""Awane direction A+B ("Sundial" light + "Timetable" type): flat print artworks.

Writes PNGs to awane-brand/tex-ab/. Transparent-background artworks are meant to be
printed onto garments/objects in AI photo scenes; full-bleed ones replace a whole surface.

Usage: python3 make_ab_art.py
"""
import base64, os
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "tex-ab"); os.makedirs(OUT, exist_ok=True)
F = os.path.expanduser("~/.fonts/")
TERRA, CLAY, ESP, CREAM, GOLD = "#A65A3F", "#733C29", "#2B1E18", "#F3EEE7", "#C49A4A"

# the four hours of the day the blends are named after
HOURS = [("05:12", "فجر", "FAJR", "Dawn"), ("09:40", "ضحى", "DUHA", "Mid-morning"),
         ("15:40", "عصر", "ASR", "Afternoon"), ("18:20", "مغرب", "MAGHRIB", "Sunset")]


def b64(path):
    return base64.b64encode(open(path, "rb").read()).decode()


SYM = open(os.path.join(ROOT, "src", "symbol.svg")).read()


def sym(size, ring=TERRA, bean="#FFFFFF", gold=GOLD):
    s = SYM.replace(f'fill="{TERRA}"', f'fill="{ring}"').replace('stroke="#A65A3F"', f'stroke="{ring}"')
    s = s.replace('fill="#FFFFFF"', f'fill="{bean}"').replace(f'fill="{GOLD}"', f'fill="{gold}"')
    return s.replace('width="2000" height="2000"', f'width="{size}" height="{size}"')


CSS = f"""
@font-face{{font-family:Kufi;src:url(data:font/ttf;base64,{b64(F+'NotoKufiArabic-VF.ttf')});font-weight:100 900}}
@font-face{{font-family:Sans;src:url(data:font/ttf;base64,{b64(F+'DMSans[opsz,wght].ttf')});font-weight:100 1000}}
@font-face{{font-family:Serif;src:url(data:font/ttf;base64,{b64(F+'CormorantGaramond-VF.ttf')});font-weight:300 700}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{background:transparent}}
.k{{font-family:Kufi;font-weight:800}} .s{{font-family:Sans}} .r{{font-family:Serif}}
.num{{font-family:Sans;font-weight:800;font-variant-numeric:tabular-nums;letter-spacing:-0.04em;line-height:.85}}
.cap{{font-family:Sans;font-weight:700;letter-spacing:.28em;text-transform:uppercase}}
"""


def shadow(angle, length, col, op=1.0):
    """Sundial shadow: a long tapering wedge cast at the hour's sun angle."""
    return (f'<svg viewBox="-100 -100 200 200" width="{length}" height="{length}" style="position:absolute;overflow:visible">'
            f'<g transform="rotate({angle})"><path d="M0,-3 L96,-14 L96,14 L0,3 Z" fill="{col}" opacity="{op}"/></g></svg>')


ART = {}

# 1. hour labels (bag / cup labels), full bleed, one per blend
for i, (t, ar, en, gloss) in enumerate(HOURS):
    bg, ink = [(CREAM, ESP), (TERRA, CREAM), (CLAY, CREAM), (ESP, CREAM)][i]
    ang = [200, 235, 305, 340][i]
    ART[f"label_{en.lower()}"] = ((900, 1200), f"""
<div style="width:900px;height:1200px;background:{bg};color:{ink};position:relative;overflow:hidden;padding:70px">
 <div style="position:absolute;left:450px;top:760px">{shadow(ang, 1400, ink, .12)}</div>
 <div style="display:flex;justify-content:space-between;align-items:center">{sym(110, ring=TERRA if bg!=TERRA else CREAM, bean='#FFFFFF' if bg!=TERRA else TERRA)}
   <div class="cap" style="font-size:22px;opacity:.8">Awane · Nairobi</div></div>
 <div class="num" style="font-size:290px;margin-top:120px">{t}</div>
 <div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:40px">
   <div class="cap" style="font-size:46px">{en}<div class="s" style="font-weight:400;letter-spacing:0;text-transform:none;font-size:30px;opacity:.75;margin-top:10px">{gloss} blend</div></div>
   <div class="k" dir="rtl" style="font-size:150px;line-height:1">{ar}</div></div>
 <div style="position:absolute;left:70px;right:70px;bottom:70px;border-top:3px solid {ink};padding-top:22px;display:flex;justify-content:space-between" class="cap">
   <span style="font-size:22px">Kenyan beans · roasted in Nairobi</span><span style="font-size:22px">250 g</span></div>
</div>""")

# 2. cup sleeve band (wraps a cup): hour slits = thin cream lines at the four sun angles
slits = "".join(f'<div style="position:absolute;left:{690+j*95}px;top:-40px;width:6px;height:420px;background:{CREAM};transform:rotate({a}deg);transform-origin:top"></div>'
                for j, a in enumerate([28, 14, -14, -28, 0]))
ART["cup_sleeve"] = ((1800, 340), f"""
<div style="width:1800px;height:340px;background:{TERRA};color:{CREAM};position:relative;overflow:hidden;display:flex;align-items:center;justify-content:space-between;padding:0 90px">
 {slits}
 <div style="position:relative;display:flex;align-items:center;gap:30px">{sym(150, ring=CREAM, bean=TERRA)}
  <div class="k" dir="rtl" style="font-size:110px;line-height:1">أوان</div></div>
 <div style="position:relative;text-align:right"><div class="num" style="font-size:150px">05:12</div>
  <div class="cap" style="font-size:24px;margin-top:14px">Fajr · the time has come</div></div>
</div>""")

# 3. chest print, transparent: ink variants for dark and light garments
for name, ink, ring, bean in (("chest_cream", CREAM, CREAM, TERRA), ("chest_espresso", ESP, TERRA, "#FFFFFF")):
    ART[name] = ((1000, 1000), f"""
<div style="width:1000px;height:1000px;color:{ink};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:24px">
 {sym(300, ring=ring, bean=bean)}
 <div class="k" dir="rtl" style="font-size:230px;line-height:1.05">أوان</div>
 <div class="cap" style="font-size:44px">Awane · Nairobi</div>
</div>""")

# 4. back print, transparent: the four hours as a timetable
rows = "".join(f'<div style="display:flex;justify-content:space-between;align-items:baseline;border-top:4px solid {CREAM};padding:22px 0">'
               f'<span class="num" style="font-size:120px">{t}</span><span class="cap" style="font-size:40px">{en}</span>'
               f'<span class="k" dir="rtl" style="font-size:90px">{ar}</span></div>' for t, ar, en, g in HOURS)
ART["back_timetable"] = ((1100, 1300), f"""
<div style="width:1100px;height:1300px;color:{CREAM};padding:40px">
 <div class="cap" style="font-size:40px;margin-bottom:40px">Awane · every cup has its hour</div>{rows}
</div>""")

# 5. pen imprint strip, transparent, cream ink
ART["pen_imprint"] = ((2400, 200), f"""
<div style="width:2400px;height:200px;color:{CREAM};display:flex;align-items:center;justify-content:space-between;padding:0 60px">
 <div style="display:flex;align-items:center;gap:40px">{sym(150, ring=CREAM, bean=TERRA)}<span class="k" dir="rtl" style="font-size:120px">أوان</span>
 <span class="cap" style="font-size:64px">awane</span></div><span class="num" style="font-size:120px">05:12</span>
</div>""")

# 6. book cover (The Hours of Awane), full bleed, timetable grid + sundial shadow
grid = "".join(f'<div style="display:grid;grid-template-columns:260px 1fr auto;align-items:baseline;border-top:3px solid {CREAM}55;padding:26px 0">'
               f'<span class="num" style="font-size:86px">{t}</span><span class="cap" style="font-size:28px">{en} · {g}</span>'
               f'<span class="k" dir="rtl" style="font-size:64px">{ar}</span></div>' for t, ar, en, g in HOURS)
ART["book_cover"] = ((1400, 1900), f"""
<div style="width:1400px;height:1900px;background:{TERRA};color:{CREAM};position:relative;overflow:hidden;padding:110px">
 <div style="position:absolute;left:1180px;top:250px">{shadow(150, 2600, ESP, .22)}</div>
 <div style="position:relative">{sym(150, ring=CREAM, bean=TERRA)}</div>
 <div class="k" dir="rtl" style="position:relative;font-size:330px;line-height:1.1;margin-top:90px;text-align:right">أوان</div>
 <div class="r" style="position:relative;font-size:120px;font-weight:600;line-height:1;margin-top:10px">The Hours<br>of Awane</div>
 <div style="position:absolute;left:110px;right:110px;bottom:110px">{grid}</div>
</div>""")

# 7. menu as a departure board, full bleed
MENU = [("05:12", "فجر", "FAJR", [("Espresso", 250), ("Cortado", 320), ("V60 · Nyeri AA", 450)]),
        ("09:40", "ضحى", "DUHA", [("Flat white", 380), ("Cappuccino", 350), ("Batch brew", 280)]),
        ("15:40", "عصر", "ASR", [("Cold brew", 420), ("Iced latte", 400), ("Espresso tonic", 450)]),
        ("18:20", "مغرب", "MAGHRIB", [("Karak", 280), ("Kenyan chai", 200), ("Decaf pour-over", 420)])]
sect = ""
for t, ar, en, items in MENU:
    it = "".join(f'<div style="display:flex;justify-content:space-between;font-size:54px;padding:22px 0" class="s"><span>{n}</span>'
                 f'<span style="font-variant-numeric:tabular-nums;font-weight:700">{p}</span></div>' for n, p in items)
    sect += (f'<div style="border-top:4px solid {CREAM};padding:44px 0 34px;display:grid;grid-template-columns:400px 1fr;gap:60px">'
             f'<div><div class="num" style="font-size:130px;color:{GOLD if en=="FAJR" else CREAM}">{t}</div>'
             f'<div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:14px"><span class="cap" style="font-size:26px">{en}</span>'
             f'<span class="k" dir="rtl" style="font-size:56px">{ar}</span></div></div><div>{it}</div></div>')
ART["menu_board"] = ((1600, 2200), f"""
<div style="width:1600px;height:2200px;background:{ESP};color:{CREAM};padding:100px">
 <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:60px">
  <div style="display:flex;align-items:center;gap:36px">{sym(140)}<span class="k" dir="rtl" style="font-size:120px">أوان</span></div>
  <div class="cap" style="font-size:30px;text-align:right">Departures<br><span style="opacity:.6">prices in KES</span></div></div>
 {sect}
</div>""")

# 7b. landscape departure board for the photographed wall board (655 x 525 surface)
cells = ""
for t, ar, en, items in MENU:
    it = "".join(f'<div style="display:flex;justify-content:space-between;font-size:40px;padding:10px 0" class="s"><span>{n}</span>'
                 f'<span style="font-variant-numeric:tabular-nums;font-weight:700">{p}</span></div>' for n, p in items)
    cells += (f'<div style="border-top:4px solid {CREAM};padding-top:22px">'
              f'<div style="display:flex;justify-content:space-between;align-items:baseline">'
              f'<span class="num" style="font-size:96px;color:{GOLD if en=="FAJR" else CREAM}">{t}</span>'
              f'<span class="cap" style="font-size:24px">{en}</span><span class="k" dir="rtl" style="font-size:48px">{ar}</span></div>'
              f'<div style="margin-top:12px">{it}</div></div>')
ART["menu_board_wide"] = ((1600, 1282), f"""
<div style="width:1600px;height:1282px;background:{ESP};color:{CREAM};padding:150px 90px 80px">
 <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:46px">
  <div style="display:flex;align-items:center;gap:30px">{sym(110)}<span class="k" dir="rtl" style="font-size:96px">أوان</span></div>
  <div class="cap" style="font-size:26px;text-align:right">Departures<br><span style="opacity:.6">prices in KES</span></div></div>
 <div style="display:grid;grid-template-columns:1fr 1fr;column-gap:90px;row-gap:40px">{cells}</div>
</div>""")

# 8. receipt: ordered -> ready, full bleed white thermal paper
ART["receipt"] = ((700, 1300), f"""
<div style="width:700px;height:1300px;background:#FFFFFF;color:{ESP};padding:70px 60px" class="s">
 <div style="display:flex;flex-direction:column;align-items:center;gap:14px">{sym(110, ring=ESP, bean='#FFFFFF', gold=ESP)}
  <div class="k" dir="rtl" style="font-size:80px">أوان</div><div class="cap" style="font-size:20px">Awane · Nairobi</div></div>
 <div style="border-top:3px dashed {ESP};margin:40px 0 30px"></div>
 <div style="display:flex;justify-content:space-between;font-size:30px"><span>Flat white</span><b>380</b></div>
 <div style="display:flex;justify-content:space-between;font-size:30px;margin-top:14px"><span>Cardamom bun</span><b>220</b></div>
 <div style="border-top:3px dashed {ESP};margin:30px 0"></div>
 <div style="display:flex;justify-content:space-between;font-size:34px;font-weight:800"><span>Total KES</span><span>600</span></div>
 <div style="display:grid;grid-template-columns:1fr 1fr;margin-top:60px;text-align:center">
  <div><div class="cap" style="font-size:18px">Ordered</div><div class="num" style="font-size:96px;margin-top:10px">08:41</div></div>
  <div><div class="cap" style="font-size:18px">Ready</div><div class="num" style="font-size:96px;margin-top:10px">08:45</div></div></div>
 <div class="r" style="font-size:44px;text-align:center;margin-top:60px;font-style:italic">Your cup took four minutes.<br>It was worth its time.</div>
 <div class="cap" style="font-size:18px;text-align:center;margin-top:60px">آن الأوان · the time has come</div>
</div>""")

# 9. shopfront fascia, full bleed
ART["fascia"] = ((3000, 600), f"""
<div style="width:3000px;height:600px;background:{ESP};color:{CREAM};display:flex;align-items:center;justify-content:space-between;padding:0 160px">
 <div class="cap" style="font-size:44px;line-height:1.6">Coffee<br>at its hour</div>
 <div style="display:flex;align-items:center;gap:80px">{sym(360)}<div><div class="k" dir="rtl" style="font-size:250px;line-height:1">أوان</div>
  <div class="cap" style="font-size:70px;text-align:center;letter-spacing:.5em;margin-top:70px">awane</div></div></div>
 <div class="num" style="font-size:200px;color:{GOLD}">05:12</div>
</div>""")

# 9b. shopfront sign box sized for the photographed sign (348 x 153 surface)
ART["fascia_box"] = ((1400, 615), f"""
<div style="width:1400px;height:615px;background:{ESP};color:{CREAM};display:flex;align-items:center;justify-content:center;gap:90px">
 {sym(330)}
 <div style="display:flex;flex-direction:column;align-items:center">
  <div class="k" dir="rtl" style="font-size:230px;line-height:1.05">أوان</div>
  <div class="cap" style="font-size:58px;letter-spacing:.5em;margin-top:30px;padding-left:.5em">awane</div></div>
</div>""")

# 6b. book cover sized for the photographed book (415 x 493 surface)
ART["book_cover_photo"] = ((1400, 1663), ART["book_cover"][1].replace("height:1900px", "height:1663px").replace("margin-top:90px", "margin-top:30px").replace("font-size:330px;line-height:1.1", "font-size:230px;line-height:1.1").replace("font-size:120px;font-weight:600", "font-size:96px;font-weight:600"))

# 2b. cup sleeve, visible front only (wrapped with a cylinder warp in the photo)
ART["sleeve_front"] = ((1000, 760), f"""
<div style="width:1000px;height:760px;background:{TERRA};color:{CREAM};position:relative;overflow:hidden;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px">
 <div style="position:absolute;left:60px;top:-40px;width:8px;height:900px;background:{CREAM};transform:rotate(18deg);transform-origin:top"></div>
 <div style="position:absolute;right:60px;top:-40px;width:8px;height:900px;background:{CREAM};transform:rotate(-18deg);transform-origin:top"></div>
 <div style="display:flex;align-items:center;gap:30px">{sym(150, ring=CREAM, bean=TERRA)}<span class="k" dir="rtl" style="font-size:150px;line-height:1.1">أوان</span></div>
 <div class="num" style="font-size:190px;margin-top:10px">05:12</div>
 <div class="cap" style="font-size:30px;margin-top:14px">Fajr · the time has come</div>
</div>""")


def main():
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        for name, ((w, h), body) in ART.items():
            pg = br.new_page(viewport={"width": w, "height": h})
            pg.set_content(f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}</body></html>")
            pg.evaluate("document.fonts.ready")
            pg.screenshot(path=os.path.join(OUT, name + ".png"), omit_background=True, full_page=False)
            pg.close(); print("wrote", name)
        br.close()


if __name__ == "__main__":
    main()
