#!/usr/bin/env python3
"""THIS Somalia 2026 — Brand Identity Book (40 pages, 1920x1080). Direction: The Open Arch."""
import os, sys, math
W = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/tmp/claude-0/s/986947737407/scratchpad/thisbook/scripts")
import mark as MK

P, TOC, SEC = [], [], [0]
B = "bimg/%s.png"                     # finished renders (post-processed)
F = "flats_png/%s.png"
TX = "tex/%s.png"
A = "assets/%s"
LG = "assets/logos/%s.png"

COL = [("#06203E", "Deep Sea", "Base and backgrounds"), ("#0E3D6B", "Summit Blue", "Lead colour, logo"),
       ("#1B6FA8", "Day Sea", "Gradients, links, the year"), ("#E8BD63", "Sun Gold", "Highlight only"),
       ("#EDE3D2", "Coast Sand", "Warm support, paper"), ("#FFFFFF", "Paper White", "Type on dark")]


def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def cmyk(h):
    r, g, b = [v / 255 for v in rgb(h)]; k = 1 - max(r, g, b)
    if k >= 1: return (0, 0, 0, 100)
    return tuple(round(v * 100) for v in ((1 - r - k) / (1 - k), (1 - g - k) / (1 - k), (1 - b - k) / (1 - k), k))
def lum(h):
    c = [v / 255 for v in rgb(h)]; c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + 0.05) / (lb + 0.05)


def page(cls, body, foot=True): P.append((cls, body, foot))
def sec(no, title):
    TOC.append((no, title, len(P) + 1))
def eb(t, s=19, c=""): return f'<div class="eyebrow {c}" style="font-size:{s}px">{t}</div>'
def h1(t, s=96, c="white"): return f'<div class="h1 {c}" style="font-size:{s}px">{t}</div>'
def h2(t, s=34, c="white"): return f'<div class="h2 {c}" style="font-size:{s}px">{t}</div>'
def bd(t, s=24, w=760): return f'<div class="body" style="font-size:{s}px;max-width:{w}px">{t}</div>'
def rule(w=96): return f'<div class="rule" style="height:5px;width:{w}px"></div>'
def logo(f, st): return f'<img src="{LG % f}" style="{st}">'
def head(no, t, title, s=78, c="white", top=100):
    return f'<div style="position:absolute;left:120px;top:{top}px;right:120px">{eb(no + " &middot; " + t)}<div style="height:22px"></div>{h1(title, s, c)}</div>'
def cap(t): return f'<div class="capt">{t}</div>'
def img(src, st, r=14, fit="cover"):
    return f'<div style="position:absolute;{st};border-radius:{r}px;overflow:hidden"><img src="{src}" style="width:100%;height:100%;object-fit:{fit};display:block"></div>'


def divider(no, title, sub, src=None, light=False, art=""):
    bg = f'<img class="full" src="{src}"><div class="scrim"></div>' if src else ""
    page("night weave" if not light else "sandbg", f"""{bg}{art}
<div style="position:absolute;left:120px;bottom:150px;right:120px">
  <div class="num gold" style="font-size:150px;line-height:1">{no}</div>
  <div class="h1 {'white' if not light else 'navy'}" style="font-size:120px;margin-top:10px">{title}</div>
  <div style="display:flex;gap:40px;align-items:center;margin-top:34px">{rule(110)}{bd(sub, 26, 980)}</div>
</div>""", foot=False)


def mark_svg(fill="#0E3D6B", extra="", w=600, vb="0 0 1514 1480"):
    return (f'<svg viewBox="{vb}" style="width:{w}px;display:block;overflow:visible">' +
            "".join(f'<path d="{d}" fill="{fill}"/>' for d in MK.paths()) + extra + "</svg>")


# ================================================================ 01 cover
page("night weave", f"""
<div class="rays gold" style="left:50%;transform:translateX(-50%);bottom:-330px;width:2900px;height:1300px;opacity:.95"></div>
<div style="position:absolute;inset:0;background:radial-gradient(60% 70% at 72% 62%, rgba(4,22,44,0) 0%, rgba(4,22,44,.6) 60%, rgba(4,22,44,.95) 100%)"></div>
<div class="arch" style="position:absolute;right:220px;bottom:0;width:640px;height:820px;border-radius:47% 47% 0 0 / 40% 40% 0 0"><img src="{A % 'photo_coast_hero.jpg'}"></div>
<div style="position:absolute;left:120px;top:120px">{logo('logo_horizontal_reverse', 'height:110px')}</div>
<div style="position:absolute;left:120px;bottom:160px;width:900px">
  {eb('Brand Identity Book &middot; Edition 01', 22)}
  <div class="h1 white" style="font-size:150px;margin-top:28px;line-height:.92">The door<br>is <span class="gold">open.</span></div>
  <div style="display:flex;gap:44px;align-items:center;margin-top:50px">{rule(120)}
  <div class="body" style="font-size:25px">Somali Tourism &amp; Hospitality Investment Summit<br>2&ndash;3 December 2026 &middot; Mogadishu</div></div>
</div>""", foot=False)

# ================================================================ 02 contents
page("paperbg ink", "%%TOC%%")

# ================================================================ 03 foreword
page("sandbg ink", f"""
<div style="position:absolute;right:120px;top:120px;opacity:.9">{mark_svg('#0E3D6B', w=520)}</div>
<div style="position:absolute;left:120px;top:130px;width:900px">
  {eb('Foreword')}<div style="height:26px"></div>
  {h1('A summit with<br>a door in it.', 96, 'navy')}<div style="height:40px"></div>{rule(110)}<div style="height:36px"></div>
  {bd('Somalia has the longest coastline of mainland Africa, a heritage that reaches back thousands of years, and a hospitality tradition every visitor talks about. What it has lacked is a room where that potential meets capital, policy and skills at the same table.', 27, 880)}
  <div style="height:22px"></div>
  {bd('THIS Somalia is that room. This book sets out how the summit looks, sounds and behaves, so every badge, screen, letter and stage tells the same story: the door is open, and the light is rising behind it.', 27, 880)}
  <div style="height:44px"></div>{h2('The THIS Somalia brand team', 26, 'navy')}{bd('Edition 01 &middot; 2026', 20)}
</div>""")

# ================================================================ SECTION 01 THE BRAND
sec("01", "The brand")
divider("01", "The brand", "Why the summit exists, what it promises and how it speaks.", A % "photo_coast_2.jpg")

page("night weave", f"""
{head('01', 'The opportunity', 'Coast, heritage,<br><span class="gold">welcome.</span>', 84)}
<div class="arch" style="position:absolute;right:120px;top:110px;width:560px;height:780px"><img src="{A % 'photo_sunset.jpg'}"></div>
<div style="position:absolute;left:120px;top:430px;width:1040px;display:grid;grid-template-columns:repeat(3,1fr);gap:26px">
  {''.join(f'<div class="card" style="height:330px"><div class="num gold" style="font-size:64px">{a}</div><div class="h2 white" style="font-size:28px;margin-top:16px">{b}</div><div class="body" style="font-size:20px;margin-top:10px;line-height:1.5">{c}</div></div>' for a, b, c in [
    ('01', 'The coast', 'The longest coastline of mainland Africa: beaches, islands and harbours still waiting for hotels and operators.'),
    ('02', 'The heritage', 'Ancient rock art, old trading towns and coral-stone architecture: stories a visitor can walk through.'),
    ('03', 'The welcome', 'Somali hospitality is the product. The summit turns it into skills, standards and investment.')])}
</div>
<div style="position:absolute;left:120px;bottom:120px;width:1040px">{bd('The summit brings investors, government and operators into one room, over two days, to move from potential to projects.', 24, 1000)}</div>""")

page("day weave", f"""
<div class="rays white" style="left:50%;transform:translateX(-50%);bottom:-520px;width:2600px;height:1150px;opacity:.06"></div>
<div style="position:absolute;left:120px;top:110px">{eb('01 &middot; Purpose')}</div>
<div style="position:absolute;left:120px;right:120px;top:210px;display:grid;grid-template-columns:1fr 1fr;gap:80px">
  <div>{eb('Mission', 17)}<div style="height:18px"></div>{h1('Unlock Somalia&rsquo;s tourism and hospitality investment potential.', 60)}</div>
  <div>{eb('Vision', 17)}<div style="height:18px"></div>{h2('A Somalia where visitors arrive, investors build and Somalis lead the industry that welcomes them.', 40)}</div>
</div>
<div style="position:absolute;left:120px;right:120px;bottom:130px">
  {eb('Brand line', 17)}<div style="height:22px"></div>
  <div class="h1 white" style="font-size:150px;letter-spacing:-.03em">Invest. Develop. <span class="gold">Experience.</span></div>
</div>""")

PIL = [("Invest", "Bankable projects, clear policy, verified partners. We promote opportunities, not unverified deals.", "photo_coast_hero.jpg"),
       ("Develop", "Skills, standards and infrastructure: hotels, transport, training and the people who run them.", "photo_coast_2.jpg"),
       ("Experience", "The coast, the culture, the welcome. Every touchpoint should feel like arriving somewhere worth staying.", "photo_sunset.jpg")]
page("night weave", f"""
{head('01', 'Three pillars', 'One line, three promises.', 76)}
<div style="position:absolute;left:120px;right:120px;top:330px;display:grid;grid-template-columns:repeat(3,1fr);gap:34px">
 {''.join(f'<div><div class="arch" style="height:400px"><img src="{A % p}"></div><div class="num gold" style="font-size:22px;margin-top:28px">0{i}</div><div class="h1 white" style="font-size:56px;margin-top:10px">{t}</div><div class="body" style="font-size:21px;margin-top:14px;line-height:1.5">{d}</div></div>' for i, (t, d, p) in enumerate(PIL, 1))}
</div>""")

AUD = [("Investors and developers", "Need: verified projects, numbers, a credible host."), ("Government and regulators", "Need: a national stage for policy and partnerships."),
       ("Hotels and operators", "Need: partners, skills and visibility."), ("Development partners", "Need: aligned programmes and measurable outcomes."),
       ("Diaspora", "Need: a trusted way to invest at home."), ("Media", "Need: stories, access and clear facts.")]
page("paperbg ink", f"""
{head('01', 'Who we speak to', 'Six audiences.<br>One room.', 78, 'navy')}
<div style="position:absolute;left:880px;right:120px;top:110px;display:grid;grid-template-columns:1fr 1fr;gap:22px">
 {''.join(f'<div class="lcard"><div class="num" style="font-size:20px;color:#A8813B">0{i}</div><div class="h2 navy" style="font-size:30px;margin-top:14px">{t}</div><div class="body" style="font-size:20px;margin-top:10px">{d}</div></div>' for i, (t, d) in enumerate(AUD, 1))}
</div>
<div style="position:absolute;left:120px;bottom:130px;width:640px">{bd('Speak to the investor first. If a sentence convinces a careful investor, it will also convince a minister, a hotelier and a journalist.', 24, 640)}</div>""")

PAIRS = [("Confident", "Boastful", "Somalia is ready for investment.", "Somalia is the world's best-kept secret!"),
         ("Clear", "Vague", "Three panels. One day. Real projects.", "A dynamic convergence of synergies."),
         ("Warm", "Casual", "Welcome to Mogadishu.", "Hey guys, come hang out!"),
         ("Honest", "Overpromising", "Opportunities with documented partners.", "Guaranteed returns for every investor.")]
page("night weave", f"""
{head('01', 'Voice', 'Speak like a good host.', 76)}
<div style="position:absolute;left:120px;right:120px;top:320px">
 <div class="vrow" style="opacity:.7"><div class="eyebrow" style="font-size:15px">We are</div><div class="eyebrow" style="font-size:15px">Not</div><div class="eyebrow" style="font-size:15px">We write</div><div class="eyebrow" style="font-size:15px;color:#9FB2C8">We never write</div></div>
 {''.join(f'<div class="vrow"><div class="h2 gold" style="font-size:34px">{a}</div><div class="h2" style="font-size:28px;color:#7F93AA">{b}</div><div class="body" style="font-size:23px;color:#fff">&ldquo;{c}&rdquo;</div><div class="body" style="font-size:23px;color:#7F93AA;text-decoration:line-through">&ldquo;{d}&rdquo;</div></div>' for a, b, c, d in PAIRS)}
</div>
<div style="position:absolute;left:120px;bottom:110px">{bd('Short sentences. Real numbers. No unverified claims about money, partners or results.', 22, 1100)}</div>""")

# ================================================================ SECTION 02 THE LOGO
sec("02", "The logo")
divider("02", "The Open Arch", "An arch is not a picture. It is a door. Our mark is a gateway with the sun rising behind it.",
        art=f'<div style="position:absolute;right:150px;top:110px;opacity:.95">{mark_svg("#E8BD63", w=760)}</div>')

CALL = [(470, 180, "11 rays", "A new day: the sun rising behind the door."), (1010, 500, "The arch", "Mogadishu's coral-stone gateways. A way in."),
        (120, 900, "Two waves", "The Indian Ocean coast that frames the country.")]
page("sandbg ink", f"""
{head('02', 'Meaning', 'Three parts,<br>one welcome.', 76, 'navy')}
<div style="position:absolute;left:760px;top:120px">{mark_svg('#0E3D6B', w=840)}</div>
<div style="position:absolute;left:120px;top:440px;width:560px">
 {''.join(f'<div class="lrow2"><div class="dot">{i}</div><div><div class="h2 navy" style="font-size:30px">{t}</div><div class="body" style="font-size:21px;margin-top:6px">{d}</div></div></div>' for i, (x, y, t, d) in enumerate(CALL, 1))}
 <div style="height:26px"></div>{bd('Draw nothing new. Always use the master files.', 20, 560)}
</div>
<div class="callout" style="left:1200px;top:110px"><div class="cnum">1</div></div>
<div class="callout" style="left:1560px;top:560px"><div class="cnum">2</div></div>
<div class="callout" style="left:1560px;top:930px"><div class="cnum">3</div></div>""")

# construction: guides over the mark
cx, cy = MK.CX, MK.CY
guides = (f'<circle cx="{cx}" cy="{cy}" r="362" fill="none" stroke="#E8BD63" stroke-width="4" stroke-dasharray="14 12"/>'
          f'<circle cx="{cx}" cy="{cy}" r="820" fill="none" stroke="#E8BD63" stroke-width="3" stroke-dasharray="14 12" opacity=".7"/>'
          + "".join(f'<line x1="{cx}" y1="{cy}" x2="{2 * cx - x if m else x}" y2="{y}" stroke="#E8BD63" stroke-width="2.5" opacity=".75"/>'
                    for (p0, (x, y), w0, w1) in MK.RAYS2 for m in (0, 1))
          + f'<line x1="-60" y1="1228" x2="1574" y2="1228" stroke="#fff" stroke-width="2.5" stroke-dasharray="8 8" opacity=".6"/>'
          + f'<line x1="{cx}" y1="-40" x2="{cx}" y2="1520" stroke="#fff" stroke-width="2.5" stroke-dasharray="8 8" opacity=".6"/>'
          + '<rect x="435" y="1250" width="138" height="34" fill="#E8BD63"/><text x="504" y="1340" fill="#E8BD63" font-family="Archivo" font-weight="800" font-size="60" text-anchor="middle">x</text>')
page("night weave", f"""
{head('02', 'Construction', 'Built on one centre.', 76)}
<div style="position:absolute;left:880px;top:110px">{mark_svg('rgba(255,255,255,.92)', guides, 820, '-80 -60 1680 1620')}</div>
<div style="position:absolute;left:120px;top:360px;width:640px">
 <div class="krow" style="grid-template-columns:220px 1fr"><div class="kk">Centre</div><div class="kv">Every ray points back to the heart of the arch.</div></div>
 <div class="krow" style="grid-template-columns:220px 1fr"><div class="kk">Rays</div><div class="kv">11 tapered rays, wider at the tip. Lower rays shorter, so the fan settles on the horizon.</div></div>
 <div class="krow" style="grid-template-columns:220px 1fr"><div class="kk">Arch</div><div class="kv">Pointed arch with soft shoulders. Leg width = <b>x</b>, the unit for clear space.</div></div>
 <div class="krow" style="grid-template-columns:220px 1fr"><div class="kk">Waves</div><div class="kv">Two tapered arcs under the arch: the coastline the door opens onto.</div></div>
 <div class="krow" style="grid-template-columns:220px 1fr"><div class="kk">Symmetry</div><div class="kv">Mirrored on the vertical axis. Redrawn as clean vector for this edition.</div></div>
</div>""")

page("paperbg ink", f"""
{head('02', 'Primary logo', 'The horizontal lockup.', 72, 'navy')}
<div style="position:absolute;left:120px;right:120px;top:330px;height:470px;border-radius:18px;background:#fff;border:1px solid #E5DED2;display:grid;place-items:center">
  {logo('logo_horizontal_full', 'height:250px')}</div>
<div style="position:absolute;left:120px;right:120px;bottom:110px;display:grid;grid-template-columns:repeat(3,1fr);gap:40px">
 <div>{h2('First choice', 26, 'navy')}{bd('Use it everywhere there is room: covers, letters, screens, stage.', 20, 480)}</div>
 <div>{h2('Mark + name', 26, 'navy')}{bd('THIS SOMALIA in Archivo ExtraBold, the year set lighter in Day Sea or Sun Gold.', 20, 480)}</div>
 <div>{h2('Fixed', 26, 'navy')}{bd('Never re-type, re-space or move the parts. Use the master artwork.', 20, 480)}</div>
</div>""")

page("night weave", f"""
{head('02', 'Logo family', 'Stacked, descriptor, symbol.', 72)}
<div style="position:absolute;left:120px;right:120px;top:320px;display:grid;grid-template-columns:1fr 1.25fr 0.8fr;gap:28px;height:520px">
 <div class="card" style="display:grid;place-items:center">{logo('logo_stacked_gold', 'width:330px')}</div>
 <div class="card" style="display:grid;place-items:center">{logo('logo_descriptor_reverse', 'width:560px')}</div>
 <div class="card" style="display:grid;place-items:center">{logo('symbol_gold', 'width:230px')}</div>
</div>
<div style="position:absolute;left:120px;right:120px;bottom:110px;display:grid;grid-template-columns:1fr 1.25fr 0.8fr;gap:28px">
 <div>{h2('Stacked', 26)}{bd('Square and tall spaces: badges, roll-ups, gift boxes.', 19, 460)}</div>
 <div>{h2('With descriptor', 26)}{bd('First contact and official documents, where the full summit name must be read.', 19, 560)}</div>
 <div>{h2('Symbol', 26)}{bd('Small or repeated use: app icon, favicon, pins, trophy etch.', 19, 380)}</div>
</div>""")

WAYS = [("logo_horizontal_full", "#FFFFFF", "Full colour on white"), ("logo_horizontal_reverse", "#0E3D6B", "Reverse on Summit Blue"),
        ("logo_horizontal_gold", "#04162C", "Gold mark on Deep Sea (gala)"), ("logo_horizontal_ongold", "#E8BD63", "Navy on Sun Gold"),
        ("logo_horizontal_navy", "#EDE3D2", "One colour on Coast Sand"), ("logo_horizontal_black", "#FFFFFF", "Black, for fax and stamps")]
page("paperbg ink", f"""
{head('02', 'Colourways', 'Six approved versions.', 72, 'navy')}
<div style="position:absolute;left:120px;right:120px;top:300px;display:grid;grid-template-columns:repeat(3,1fr);gap:22px">
 {''.join(f'<div><div style="height:250px;border-radius:14px;background:{bg};border:1px solid #E5DED2;display:grid;place-items:center">{logo(f, "height:96px")}</div><div class="body" style="font-size:19px;margin-top:12px">{t}</div></div>' for f, bg, t in WAYS)}
</div>""")

page("sandbg ink", f"""
{head('02', 'Clear space and size', 'Give it room.', 72, 'navy')}
<div style="position:absolute;left:120px;top:330px;width:1000px;height:560px;border-radius:18px;background:#fff;display:grid;place-items:center">
  <div style="position:relative;padding:70px;border:3px dashed #E8BD63">{logo('logo_horizontal_full', 'height:190px;display:block')}
   {''.join(f'<div style="position:absolute;{s};width:70px;height:70px;background:rgba(232,189,99,.28);display:grid;place-items:center;font:800 26px Archivo;color:#A8813B">x</div>' for s in ('left:0;top:0', 'right:0;top:0', 'left:0;bottom:0', 'right:0;bottom:0'))}
  </div></div>
<div style="position:absolute;left:1200px;right:120px;top:330px">
 {bd('Keep a clear zone of <b>x</b> on every side, where x is the width of the arch leg. Nothing enters it: no text, edges or other logos.', 23, 600)}
 <div style="height:44px"></div>{eb('Minimum size', 17, 'deep')}<div style="height:22px"></div>
 <div style="display:flex;gap:44px;align-items:flex-end">
  <div>{logo('logo_horizontal_full', 'height:46px;display:block')}<div class="body" style="font-size:18px;margin-top:12px">Lockup<br><b>35 mm</b> / 140 px wide</div></div>
  <div>{logo('symbol_full', 'height:40px;display:block')}<div class="body" style="font-size:18px;margin-top:12px">Symbol<br><b>8 mm</b> / 24 px</div></div>
 </div></div>""")

page("night", f"""
<img class="full" src="{A % 'photo_coast_hero.jpg'}">
<div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(6,32,62,.92) 0%,rgba(6,32,62,.55) 45%,rgba(6,32,62,0) 70%)"></div>
{head('02', 'On photography', 'Calm sky, dark side.', 72)}
<div style="position:absolute;left:120px;top:400px">{logo('logo_horizontal_reverse', 'height:130px')}</div>
<div style="position:absolute;left:120px;bottom:120px;width:720px">{bd('Place the reverse logo on the calmest, darkest part of the photo, or over a Deep Sea gradient. If the logo has to fight the picture, move it or add the gradient.', 23, 700)}</div>""")

MIS = [("transform:scaleX(1.45)", "Don&rsquo;t stretch"), ("transform:rotate(-14deg)", "Don&rsquo;t rotate"),
       ("filter:hue-rotate(150deg) saturate(2.6)", "Don&rsquo;t recolour"), ("filter:drop-shadow(10px 12px 6px rgba(0,0,0,.55))", "Don&rsquo;t add shadows"),
       ("opacity:.3", "Don&rsquo;t fade it"), ("filter:blur(2.5px)", "Don&rsquo;t blur or pixelate"), ("", "Don&rsquo;t use gold on white"), ("", "Don&rsquo;t place on busy photos")]
def mis(i, st, t):
    if i == 6: inner = logo('logo_horizontal_gold', 'height:70px'); bg = "#fff"
    elif i == 7: inner = logo('logo_horizontal_full', 'height:70px'); bg = f"url({A % 'photo_coast_2.jpg'}) center/cover"
    else: inner = logo('logo_horizontal_full', f'height:70px;{st}'); bg = "#fff"
    return (f'<div><div style="height:200px;border-radius:12px;background:{bg};border:1px solid #E5DED2;display:grid;place-items:center;position:relative;overflow:hidden">{inner}'
            f'<div style="position:absolute;right:14px;top:12px;width:34px;height:34px;border-radius:50%;background:#C0392B;color:#fff;font:800 22px/34px Archivo;text-align:center">&times;</div></div>'
            f'<div class="h2 navy" style="font-size:21px;margin-top:12px">{t}</div></div>')
page("paperbg ink", f"""
{head('02', 'Misuse', 'Eight things we never do.', 72, 'navy')}
<div style="position:absolute;left:120px;right:120px;top:300px;display:grid;grid-template-columns:repeat(4,1fr);gap:26px 22px">
 {''.join(mis(i, s, t) for i, (s, t) in enumerate(MIS))}
</div>""")

page("night weave", f"""
{head('02', 'Partners', 'Side by side, equal height.', 72)}
<div style="position:absolute;left:120px;right:120px;top:330px;height:300px;border-radius:18px;background:#fff;display:flex;align-items:center;justify-content:center;gap:70px">
 {logo('logo_horizontal_full', 'height:120px')}<div style="width:2px;height:150px;background:#CDBCA2"></div>
 {''.join('<div style="width:300px;height:120px;border:2px dashed #CDBCA2;border-radius:10px;display:grid;place-items:center;font:600 18px Archivo;letter-spacing:.14em;color:#A8996F">PARTNER LOGO</div>' for _ in range(2))}
</div>
<div style="position:absolute;left:120px;right:120px;bottom:110px;display:grid;grid-template-columns:repeat(3,1fr);gap:40px">
 <div>{h2('THIS Somalia leads', 26)}{bd('Our logo comes first, on the left or on top, on every summit item.', 19, 480)}</div>
 <div>{h2('Same height', 26)}{bd('Partner logos match the height of our mark, separated by a thin Coast Sand rule.', 19, 480)}</div>
 <div>{h2('Organisers', 26)}{bd('Lead organisers sit in the first row; sponsors and partners in a second row, smaller.', 19, 480)}</div>
</div>""")

# ================================================================ SECTION 03 COLOUR
sec("03", "Colour")
divider("03", "Colour", "Day is the sea. Night is the sun. Sand is the coast between them.",
        art='<div style="position:absolute;inset:0;display:flex">' + "".join(f'<div style="flex:{f};background:{h}"></div>' for h, f in (("#06203E", 7), ("#0E3D6B", 5), ("#1B6FA8", 3), ("#EDE3D2", 2), ("#E8BD63", 1))) + '</div><div style="position:absolute;inset:0;background:linear-gradient(0deg,rgba(4,16,32,.92) 0%,rgba(4,16,32,.2) 55%)"></div>')

page("paperbg ink", f"""
{head('03', 'Palette', 'Six colours.', 72, 'navy')}
<div style="position:absolute;left:120px;right:120px;top:290px;bottom:110px;display:grid;grid-template-columns:repeat(6,1fr);gap:16px">
 {''.join(f'<div style="display:flex;flex-direction:column"><div style="flex:1;border-radius:14px;background:{h};border:1px solid #E5DED2"></div><div class="h2 navy" style="font-size:25px;margin-top:18px">{n}</div><div class="body" style="font-size:16px;margin-top:4px">{u}</div><div class="code">HEX {h}<br>RGB {" ".join(map(str, rgb(h)))}<br>CMYK {" ".join(map(str, cmyk(h)))}</div></div>' for h, n, u in COL)}
</div>""")

page("night weave", f"""
{head('03', 'Proportion and gradients', 'Mostly sea. A little sun.', 72)}
<div style="position:absolute;left:120px;right:120px;top:320px;height:120px;border-radius:14px;overflow:hidden;display:flex">
 {''.join(f'<div style="flex:{f};background:{h};box-shadow:inset 0 0 0 1px rgba(255,255,255,.16);display:flex;align-items:flex-end;padding:14px 18px;font:700 20px Archivo;color:{c}">{f}%</div>' for h, f, c in (("#06203E", 60, "#fff"), ("#0E3D6B", 20, "#fff"), ("#1B6FA8", 8, "#fff"), ("#EDE3D2", 9, "#0B1A2A"), ("#E8BD63", 3, "#0B1A2A")))}
</div>
<div style="position:absolute;left:120px;right:120px;top:520px;display:grid;grid-template-columns:repeat(3,1fr);gap:26px">
 {''.join(f'<div><div style="height:250px;border-radius:14px;background:{g};border:1px solid rgba(255,255,255,.18)"></div><div class="h2 white" style="font-size:26px;margin-top:16px">{t}</div><div class="body" style="font-size:19px;margin-top:6px">{d}</div></div>' for g, t, d in (
   ("linear-gradient(160deg,#0B2E55 0%,#0E3D6B 42%,#1B6FA8 100%)", "Day sea", "Forum, digital, daytime print."),
   ("radial-gradient(120% 95% at 50% 108%,#123A63 0%,#071F3A 45%,#04162C 100%)", "Night", "Gala, stage, premium pieces."),
   ("linear-gradient(90deg,#A8813B,#E8BD63 38%,#F6DFA8 55%,#E8BD63 72%,#A8813B)", "Gold bar", "Thin rules and awards only. Never a background.")))}
</div>""")

PAIR = [("#FFFFFF", "#06203E"), ("#FFFFFF", "#0E3D6B"), ("#E8BD63", "#06203E"), ("#0E3D6B", "#EDE3D2"), ("#0E3D6B", "#FFFFFF"), ("#06203E", "#E8BD63"), ("#FFFFFF", "#1B6FA8"), ("#E8BD63", "#FFFFFF")]
def pr(fg, bg):
    c = contrast(fg, bg); ok = "AAA" if c >= 7 else "AA" if c >= 4.5 else "AA large" if c >= 3 else "Fail"
    col = "#2E8B57" if c >= 4.5 else "#B9770E" if c >= 3 else "#C0392B"
    return (f'<div style="height:250px;border-radius:12px;background:{bg};border:1px solid #E5DED2;padding:22px 24px;position:relative">'
            f'<div class="h1" style="font-size:84px;color:{fg}">Aa</div><div style="font:600 16px Inter;color:{fg};margin-top:8px;opacity:.9">{fg} on {bg}</div>'
            f'<div style="position:absolute;right:18px;top:18px;padding:6px 12px;border-radius:99px;background:{col};color:#fff;font:700 15px Archivo">{c:.1f} &middot; {ok}</div></div>')
page("paperbg ink", f"""
{head('03', 'Accessible pairs', 'Readable first.', 72, 'navy')}
<div style="position:absolute;left:120px;right:120px;top:290px;display:grid;grid-template-columns:repeat(4,1fr);gap:20px">{''.join(pr(a, b) for a, b in PAIR)}</div>
<div style="position:absolute;left:120px;bottom:110px">{bd('Contrast ratios follow WCAG 2.2. Body text needs AA (4.5) or better. Gold on white fails: use gold only on navy.', 21, 1300)}</div>""")

# ================================================================ SECTION 04 TYPE
sec("04", "Typography")
page("night weave", f"""
{head('04', 'Typefaces', 'Three voices.', 72)}
<div style="position:absolute;left:120px;right:120px;top:300px;display:grid;grid-template-columns:1.2fr 1fr 1fr;gap:28px">
 <div class="card" style="height:600px;position:relative"><div class="h1 white" style="font-size:190px;line-height:1">Aa</div>
  <div class="h2 white" style="font-size:40px;margin-top:20px">Archivo</div>{bd('Headlines, numbers, wayfinding. ExtraBold for display, Bold for headings.', 20, 460)}
  <div class="h1 gold" style="position:absolute;left:28px;bottom:26px;font-size:30px;letter-spacing:.02em">ABCDEFGHIJKLM 0123456789</div></div>
 <div class="card" style="height:600px;position:relative"><div style="font:400 190px/1 Inter;color:#fff">Aa</div>
  <div class="h2 white" style="font-size:40px;margin-top:20px">Inter</div>{bd('Body copy, agendas, badges, forms. Regular and SemiBold.', 20, 400)}
  <div style="position:absolute;left:28px;bottom:26px;font:400 24px Inter;color:#E8BD63">abcdefghijklm 0123456789</div></div>
 <div class="card" style="height:600px;position:relative"><div class="serif gold" style="font-size:190px;line-height:1">Aa</div>
  <div class="h2 white" style="font-size:40px;margin-top:20px">Fraunces</div>{bd('Gala night only: award categories and honouree names.', 20, 400)}
  <div class="serif" style="position:absolute;left:28px;bottom:26px;font-size:28px;color:#E8BD63">Sector Leadership 2026</div></div>
</div>""")

HIER = [("Display", "Archivo ExtraBold", "96&ndash;150 px", "The door is open.", 96, 800), ("H1", "Archivo ExtraBold", "64&ndash;80 px", "Unlocking Somalia&rsquo;s potential", 64, 800),
        ("H2", "Archivo Bold", "32&ndash;40 px", "Panel 1 &middot; Investment climate", 38, 700), ("Eyebrow", "Archivo SemiBold caps +26%", "16&ndash;22 px", "DAY 01 &middot; FORUM", 20, 600),
        ("Body", "Inter Regular", "20&ndash;26 px / 1.45", "Investors, government and operators in one room.", 24, 400)]
page("paperbg ink", f"""
{head('04', 'Hierarchy', 'One scale for everything.', 72, 'navy')}
<div style="position:absolute;left:120px;right:120px;top:300px">
 {''.join(f'<div class="hrow"><div><div class="eyebrow deep" style="font-size:15px">{a}</div><div class="body" style="font-size:16px;margin-top:6px">{b}<br>{c}</div></div><div style="font-family:{"Inter" if w == 400 else "Archivo"};font-weight:{w};font-size:{s}px;line-height:1.05;color:#0E3D6B;{"letter-spacing:.26em;color:#A8813B" if a == "Eyebrow" else ""}">{t}</div></div>' for a, b, c, t, s, w in HIER)}
</div>""")

# ================================================================ SECTION 05 GRAPHIC LANGUAGE
sec("05", "Graphic language")
page("night weave", f"""
{head('05', 'The arch window', 'Somalia, seen through the door.', 70)}
<div style="position:absolute;left:120px;right:120px;top:330px;display:flex;gap:28px;align-items:flex-end;height:560px">
 <div class="arch" style="flex:1.1;height:560px"><img src="{A % 'photo_coast_hero.jpg'}"></div>
 <div class="arch" style="flex:.8;height:440px"><img src="{A % 'photo_sunset.jpg'}"></div>
 <div class="arch" style="flex:.6;height:330px"><img src="{A % 'photo_coast_2.jpg'}"></div>
 <div style="flex:1.2;padding-left:30px">{bd('Photography of Somalia is cut into the arch shape: the same proportion as the mark&rsquo;s opening. One arch per layout, big and calm. The arch always stands on a baseline; it never floats or rotates.', 22, 540)}</div>
</div>""")

page("day weave", f"""
<div class="rays white" style="left:50%;transform:translateX(-50%);bottom:-260px;width:2300px;height:1020px;opacity:.16"></div>
{head('05', 'Ray fan and weave', 'Light, not pattern.', 72)}
<div style="position:absolute;left:120px;top:360px;width:720px">
 <div class="krow" style="grid-template-columns:200px 1fr"><div class="kk">Ray fan</div><div class="kv">The mark&rsquo;s rays enlarged and cropped, always rising from the bottom edge, like light behind a stage.</div></div>
 <div class="krow" style="grid-template-columns:200px 1fr"><div class="kk">Tone</div><div class="kv">White at 6&ndash;16% on blue, solid gold or navy on sand. Never faded gold on navy: it turns olive.</div></div>
 <div class="krow" style="grid-template-columns:200px 1fr"><div class="kk">Weave</div><div class="kv">Fine vertical lines from the original cover: a quiet texture on dark backgrounds.</div></div>
 <div class="krow" style="grid-template-columns:200px 1fr"><div class="kk">Horizon</div><div class="kv">A thin gold rule: the line the sun rises from. Under headlines and on badges.</div></div>
</div>""")

page("night weave", f"""
{head('05', 'Photography', 'Bright, open, true.', 72)}
{img(A % 'photo_coast_hero.jpg', 'left:120px;top:300px;width:900px;height:600px')}
{img(A % 'photo_sunset.jpg', 'left:1050px;top:300px;width:360px;height:285px')}
{img(A % 'photo_coast_2.jpg', 'left:1050px;top:615px;width:360px;height:285px')}
<div style="position:absolute;left:1450px;right:120px;top:300px">
 {''.join(f'<div style="padding:14px 0;border-bottom:1px solid rgba(255,255,255,.14)"><div class="h2 gold" style="font-size:24px">{t}</div><div class="body" style="font-size:18px;margin-top:6px">{d}</div></div>' for t, d in [('Real places', 'Mogadishu, the coast, real venues. No stock skylines.'), ('Wide and high', 'Aerials and horizons. Space for the arch and type.'), ('Warm light', 'Morning and golden hour. Lift shadows, keep blues clean.'), ('Real people', 'Hosts, delegates, staff. Faces with permission.')])}
</div>""")

ICONS = {"Hotels": '<path d="M12 52V22l20-12 20 12v30M24 52V36h16v16M8 52h48"/>', "Coast": '<path d="M6 40c6-6 12-6 18 0s12 6 18 0 12-6 16 0M6 50c6-6 12-6 18 0s12 6 18 0 12-6 16 0M32 30a10 10 0 1 0-0.1 0"/>',
         "Flights": '<path d="M8 38l48-18-6 10-20 8 6 16-6 2-10-14-10 4z"/>', "Heritage": '<path d="M14 54V28c0-10 8-18 18-18s18 8 18 18v26M24 54V32a8 8 0 0 1 16 0v22M8 54h48"/>',
         "Partnership": '<path d="M6 30l12-10 14 8 14-8 12 10M18 20l14 14a4 4 0 0 0 6-6M24 40l6 6M30 34l8 8"/>', "Growth": '<path d="M8 54h48M14 46l12-12 10 8 18-20M42 22h12v12"/>',
         "Skills": '<path d="M6 24l26-12 26 12-26 12zM16 29v12c6 6 26 6 32 0V29M58 24v14"/>', "Tours": '<path d="M32 8a16 16 0 0 1 16 16c0 14-16 32-16 32S16 38 16 24A16 16 0 0 1 32 8zM32 30a6 6 0 1 0-.1 0"/>'}
page("paperbg ink", f"""
{head('05', 'Icons', 'Drawn like the mark.', 72, 'navy')}
<div style="position:absolute;left:120px;right:120px;top:300px;display:grid;grid-template-columns:repeat(4,1fr);gap:22px">
 {''.join(f'<div class="lcard" style="display:flex;align-items:center;gap:26px;height:180px"><svg viewBox="0 0 64 64" style="width:96px;height:96px;fill:none;stroke:#0E3D6B;stroke-width:3.6;stroke-linecap:round;stroke-linejoin:round">{p}</svg><div class="h2 navy" style="font-size:28px">{n}</div></div>' for n, p in ICONS.items())}
</div>
<div style="position:absolute;left:120px;bottom:110px">{bd('Single line weight, rounded ends, arches where a shape allows. Summit Blue on light, white or gold on dark.', 21, 1300)}</div>""")

# ================================================================ SECTION 06 IN USE
sec("06", "The brand in use")
divider("06", "In use", "Stationery, digital, print, event and gala: one door, every touchpoint.", B % "f_stage")

def scene(no, t, title, src, text, light=False):
    page("night", f"""<img class="full" src="{src}">
<div class="scrim-top"></div><div style="position:absolute;left:0;right:0;top:0;height:380px;background:linear-gradient(180deg,rgba(4,16,32,.92),rgba(4,16,32,0))"></div>
<div style="position:absolute;left:120px;top:100px;right:120px">{eb(no + ' &middot; ' + t)}<div style="height:18px"></div>{h1(title, 66)}</div>
{cap(text)}""")

def split(no, t, title, src, text, note):
    page("night weave", f"""{head(no, t, title, 66)}
{img(src, 'left:760px;right:120px;top:110px;bottom:110px', 16)}
<div style="position:absolute;left:120px;top:420px;width:560px">{bd(text, 22, 560)}<div style="height:24px"></div><div class="flatcap">{note}</div></div>""")
split("06", "Stationery", "Letters that<br>open doors.", B % "s_stationery", "Letterhead with the descriptor lockup and a gold horizon rule; a Deep Sea footer band with the brand line. The DL envelope carries the ray fan on its flap side.", "Letterhead A4, DL envelope and business card &middot; 3D render")
page("sandbg ink", f"""
{head('06', 'Business card', '85 &times; 55 mm.', 72, 'navy')}
{img(B % 's_cards', 'left:120px;top:300px;width:1060px;height:660px')}
<div style="position:absolute;left:1230px;right:120px;top:300px">
 <img src="tex_stat/card_front.png" style="width:100%;border-radius:10px;box-shadow:0 12px 30px rgba(0,0,0,.25)">
 <div style="height:22px"></div><img src="tex_stat/card_back.png" style="width:100%;border-radius:10px;box-shadow:0 12px 30px rgba(0,0,0,.25)">
 <div class="body" style="font-size:18px;margin-top:16px">Front: reverse lockup on night with gold edge. Back: Coast Sand, name in Summit Blue.</div></div>""")
page("night weave", f"""
{head('06', 'Merchandise', 'Gifts worth keeping.', 72)}
{img(B % 's_notebook', 'left:120px;top:300px;width:540px;height:620px')}
{img(B % 's_mugs', 'left:690px;top:300px;width:540px;height:620px')}
{img(B % 's_giftbox', 'left:1260px;top:300px;width:540px;height:620px')}
<div style="position:absolute;left:120px;right:120px;bottom:70px;display:grid;grid-template-columns:repeat(3,1fr);gap:30px">
 <div class="body" style="font-size:18px">Notebooks: arch window cover and a sand edition.</div><div class="body" style="font-size:18px">Mugs: gold symbol on Summit Blue, ray fan on white.</div><div class="body" style="font-size:18px">VIP gift box and bag: night and sand.</div></div>""")
split("06", "Digital", "The summit<br>in your pocket.", B % "s_phones", "Home screen with the arch window, the live programme in Day Sea, and a delegate pass in night and gold. One gold button per screen.", "Event app or mobile site &middot; 3D render")
page("night weave", f"""
{head('06', 'Social media', 'One object, one line.', 72)}
<div style="position:absolute;left:120px;right:120px;top:300px;display:flex;gap:26px;align-items:flex-start">
 <img src="{F % 'social_1'}" style="height:620px;border-radius:12px;box-shadow:0 14px 34px rgba(0,0,0,.4)">
 <img src="{F % 'social_2'}" style="height:620px;border-radius:12px;box-shadow:0 14px 34px rgba(0,0,0,.4)">
 <div style="flex:1;padding-left:20px">{bd('Feed posts are 4:5. One photo in the arch or one big number, one headline, the logo bottom-left. Gold is the highlight, never the background.', 22, 560)}
 <div style="height:30px"></div><img src="{F % 'scr_holding'}" style="width:100%;border-radius:10px"><div class="flatcap">Stage screen, holding state</div></div>
</div>""")
def duo(no, t, title, a, b, ca, cb):
    page("night weave", f"""{head(no, t, title, 72)}
{img(a, 'left:120px;top:300px;width:830px;height:600px')}{img(b, 'left:970px;top:300px;width:830px;height:600px')}
<div style="position:absolute;left:120px;top:920px" class="flatcap">{ca}</div><div style="position:absolute;left:970px;top:920px" class="flatcap">{cb}</div>""")
duo("06", "Out of home", "The coast is open.", B % "s_billboards", B % "s_rollups", "City billboards, 3 &times; 4.2 m &middot; 3D render", "Roll-ups 80 &times; 200 cm, night and sand &middot; 3D render")
page("night weave", f"""
{head('06', 'Event print', 'Passes and programmes.', 72)}
{img(B % 'f_badges', 'left:120px;top:300px;width:1000px;height:620px')}
<div style="position:absolute;left:1160px;right:120px;top:300px;display:flex;gap:20px">
 <img src="{F % 'prog_cover'}" style="width:48%;border-radius:10px;box-shadow:0 12px 30px rgba(0,0,0,.4)">
 <img src="{F % 'prog_inside'}" style="width:48%;border-radius:10px;box-shadow:0 12px 30px rgba(0,0,0,.4)"></div>
<div style="position:absolute;left:1160px;right:120px;bottom:160px">{bd('Four badge roles by colour: VIP gold, Delegate blue, Media sand, Crew white. Programme A5 with the full Day 1 agenda.', 20, 600)}</div>""")
duo("06", "Event environment", "The room that opens the country.", B % "f_stage", B % "f_booth", "Forum stage: 8 &times; 3 m LED wall, side screens, panel seating &middot; 3D render", "Opportunity Pavilion, 6 &times; 4 m island &middot; 3D render")
scene("06", "Gala night", "Night is the sun.", B % "g_banquet", "Awards gala: navy linen, gold settings, arch-shaped trophies &middot; 3D render")

# ================================================================ closing
page("night weave", f"""
<div class="rays gold" style="left:50%;transform:translateX(-50%);bottom:-300px;width:2600px;height:1150px;opacity:.9"></div>
<div style="position:absolute;inset:0;background:radial-gradient(55% 60% at 50% 100%, rgba(4,22,44,.1), rgba(4,22,44,.92) 70%)"></div>
<div style="position:absolute;left:0;right:0;top:150px;display:flex;flex-direction:column;align-items:center">
 {logo('logo_stacked_gold', 'width:430px')}
 <div class="h1 white" style="font-size:84px;margin-top:70px;text-align:center">See you through the door.</div>
 <div class="body" style="font-size:24px;margin-top:30px;text-align:center">Brand questions and master files: brand@thissomalia.so &middot; thissomalia.so</div>
 <div class="eyebrow" style="font-size:18px;margin-top:40px">Invest &middot; Develop &middot; Experience Somalia</div>
</div>""", foot=False)

# ================================================================ contents
def toc_col(rows):
    return "".join(f'<div class="trow2"><div class="num" style="font-size:40px;color:#A8813B">{n}</div><div class="h2 navy" style="font-size:44px">{t}</div><div class="body" style="font-size:22px;text-align:right">{p:02d}</div></div>' for n, t, p in rows)
P[1] = (P[1][0], f"""
<div style="position:absolute;left:120px;top:110px">{eb('Contents')}<div style="height:22px"></div>{h1('Inside.', 96, 'navy')}</div>
<div style="position:absolute;right:120px;bottom:90px;opacity:.10">{mark_svg('#0E3D6B', w=300)}</div>
<div style="position:absolute;left:120px;right:120px;top:400px;display:grid;grid-template-columns:1fr 1fr;gap:0 90px">
 <div>{toc_col(TOC[:3])}</div><div>{toc_col(TOC[3:])}</div></div>""", True)

CSS = """
<link rel="stylesheet" href="assets/style.css">
<style>
html,body{width:1920px;overflow:visible}
.weave::after{z-index:0}.weave > *{z-index:1}
section{position:relative;width:1920px;height:1080px;overflow:hidden;page-break-after:always}
img.full{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.scrim{position:absolute;inset:0;background:linear-gradient(90deg,rgba(4,14,28,.93) 0%,rgba(4,14,28,.72) 45%,rgba(4,14,28,.2) 80%)}
.scrim-top{position:absolute;inset:0;background:linear-gradient(180deg,rgba(4,14,28,.88) 0%,rgba(4,14,28,.35) 28%,transparent 45%)}
.capt{position:absolute;right:120px;bottom:92px;font:400 17px/1.35 "Inter",sans-serif;color:rgba(255,255,255,.9);
  text-align:right;max-width:820px;background:rgba(4,16,32,.8);padding:10px 18px;border-radius:8px}
.card{background:rgba(255,255,255,.055);border:1px solid rgba(255,255,255,.13);border-radius:14px;padding:26px 28px}
.ink .body{color:#34485F}.ink .eyebrow{color:#A8813B}.navy{color:#0E3D6B}.deep{color:#A8813B}
.ink .pfoot{color:rgba(11,26,42,.55)}
.lcard{background:#fff;border:1px solid #E5DED2;border-radius:14px;padding:26px 28px}
.sandbg .lcard{background:rgba(255,255,255,.6)}
.krow{display:grid;gap:20px;padding:15px 0;border-bottom:1px solid rgba(255,255,255,.14)}
.kk{font:600 17px/1.3 "Archivo",sans-serif;letter-spacing:.1em;text-transform:uppercase;color:var(--gold)}
.kv{font:400 20px/1.45 "Inter",sans-serif;color:rgba(255,255,255,.88)}
.vrow{display:grid;grid-template-columns:230px 230px 1fr 1fr;gap:30px;align-items:center;padding:22px 0;border-bottom:1px solid rgba(255,255,255,.14)}
.lrow2{display:flex;gap:20px;align-items:flex-start;padding:18px 0;border-bottom:1px solid rgba(11,26,42,.14)}
.dot,.callout .cnum{width:44px;height:44px;border-radius:50%;background:var(--gold);color:#06203E;font:800 19px/44px "Archivo";text-align:center;flex:0 0 auto}
.callout{position:absolute}
.code{font:500 15px/1.6 "Inter",sans-serif;color:#34485F;margin-top:12px;font-variant-numeric:tabular-nums}
.hrow{display:grid;grid-template-columns:330px 1fr;gap:40px;align-items:center;padding:22px 0;border-bottom:1px solid rgba(11,26,42,.14)}
.trow2{display:grid;grid-template-columns:110px 1fr 60px;align-items:center;padding:26px 0;border-bottom:1px solid rgba(11,26,42,.16)}
.flatcap{font:400 16px/1.35 "Inter",sans-serif;color:rgba(255,255,255,.7);margin-top:10px}
.pfoot{position:absolute;left:120px;right:120px;bottom:44px;display:flex;justify-content:space-between;
  font:400 15px/1 "Inter",sans-serif;color:rgba(255,255,255,.6);letter-spacing:.04em}
</style>"""
out = ['<!doctype html><meta charset="utf-8"><title>THIS Somalia 2026 — Brand Identity Book</title>', CSS]
for i, (cls, b, foot) in enumerate(P, 1):
    f = f'<div class="pfoot"><span>THIS Somalia 2026 &middot; Brand Identity Book</span><span>{i:02d} / {len(P)}</span></div>' if foot else ""
    out.append(f'<section class="{cls}">{b}{f}</section>')
open(os.path.join(W, "book.html"), "w").write("\n".join(out))
print("pages:", len(P))
