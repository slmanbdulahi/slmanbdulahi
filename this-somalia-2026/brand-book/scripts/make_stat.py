#!/usr/bin/env python3
"""Stationery, merchandise and digital artwork for the brand book 3D scenes (textures for render3d.py)."""
import os
W = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(W, "art_stat")
HEAD = '<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="assets/style.css"><style>body{position:relative}%s</style>'
LG = "assets/logos/%s.png"

def w(name, size, css, body):
    open(os.path.join(D, f"{name}@{size[0]}x{size[1]}.html"), "w").write(HEAD % css + body)

def img(f, st): return f'<img src="{LG % f}" style="position:absolute;{st}">'
RAYS = lambda c, st: f'<div class="rays {c}" style="{st}"></div>'

# ---- business card 85x55
w("card_front", (1700, 1100), "", f"""<div class="night weave" style="position:absolute;inset:0"></div>
{RAYS('white','left:50%;transform:translateX(-50%);bottom:-330px;width:2100px;height:1000px;opacity:.10')}
{img('logo_horizontal_reverse','left:50%;top:50%;transform:translate(-50%,-56%);width:1060px')}
<div class="goldbar" style="position:absolute;left:0;right:0;bottom:0;height:22px"></div>""")
w("card_back", (1700, 1100), "", f"""<div class="sandbg" style="position:absolute;inset:0"></div>
{img('symbol_navy','right:130px;top:120px;width:230px')}
<div style="position:absolute;left:130px;top:140px;color:#0B1A2A">
 <div class="h1" style="font-size:96px;color:#0E3D6B">Name Surname</div>
 <div class="eyebrow" style="font-size:30px;margin-top:26px;color:#A8813B">Job title &middot; Summit office</div></div>
<div class="rule" style="position:absolute;left:130px;top:430px;font-size:80px"></div>
<div style="position:absolute;left:130px;bottom:130px;font:400 40px/1.6 Inter;color:#0B1A2A">
 +252 61 000 0000<br>name@thissomalia.so<br>thissomalia.so &middot; Mogadishu</div>""")

# ---- letterhead A4
w("letterhead", (1240, 1754), "", f"""<div class="paperbg" style="position:absolute;inset:0"></div>
{img('logo_descriptor_full','left:110px;top:110px;width:520px')}
<div style="position:absolute;right:110px;top:132px;text-align:right;font:400 19px/1.65 Inter;color:#0B1A2A">
 Amara Hotel, Mogadishu<br>+252 61 000 0000<br>info@thissomalia.so<br>thissomalia.so</div>
<div style="position:absolute;left:110px;right:110px;top:330px;height:2px;background:#E8BD63"></div>
<div style="position:absolute;left:110px;top:400px;width:760px;font:400 20px/1.9 Inter;color:#2A3A4E">
 2 December 2026<br><br>Dear Partner,<br><br>Thank you for joining the Somali Tourism and Hospitality Investment Summit.
 Over two days we bring investors, government and operators into one room to turn the country's coast, heritage and hospitality into bankable projects.<br><br>
 Your delegate pack, programme and venue guide follow with this letter. Our team is on hand at the summit office from 08:00 each day.<br><br>With regards,<br><br><b>Name Surname</b><br>Summit Director</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:120px;background:#06203E;overflow:hidden">
 {RAYS('white','left:50%;transform:translateX(-50%);bottom:-180px;width:1400px;height:520px;opacity:.12')}
 <div style="position:absolute;left:110px;top:46px" class="eyebrow"><span style="font-size:17px">Invest &middot; Develop &middot; Experience Somalia</span></div></div>""")

# ---- envelope DL (2.2:1.1)
w("envelope", (2200, 1100), "", f"""<div class="paperbg" style="position:absolute;inset:0"></div>
{img('logo_horizontal_full','left:120px;top:110px;width:560px')}
<div style="position:absolute;left:120px;top:300px;font:400 24px/1.6 Inter;color:#2A3A4E">Amara Hotel &middot; Mogadishu &middot; Somalia</div>
<div style="position:absolute;right:0;top:0;bottom:0;width:520px;background:#06203E;overflow:hidden">
 {RAYS('gold','left:50%;transform:translateX(-50%);bottom:-140px;width:1000px;height:480px;opacity:.85')}</div>""")

# ---- notebooks 1.5x2.1
w("notebook_primary", (1500, 2100), ".ph{position:absolute;left:50%;transform:translateX(-50%);top:330px;width:820px;height:1080px}", f"""
<div class="night weave" style="position:absolute;inset:0"></div>
<div class="arch ph"><img src="assets/photo_coast_hero.jpg"></div>
{img('logo_horizontal_reverse','left:50%;transform:translateX(-50%);bottom:230px;width:820px')}""")
w("notebook_white", (1500, 2100), "", f"""<div class="sandbg" style="position:absolute;inset:0"></div>
{img('symbol_navy','left:50%;transform:translateX(-50%);top:640px;width:700px')}
<div class="eyebrow" style="position:absolute;left:0;right:0;bottom:240px;text-align:center;font-size:40px;color:#0E3D6B">This Somalia 2026</div>""")

# ---- mugs wrap 2048x754
w("mug_primary", (2048, 754), "", f"""<div style="position:absolute;inset:0;background:#0E3D6B"></div>
{img('symbol_gold','left:330px;top:150px;width:430px')}
{img('logo_stacked_reverse','left:1300px;top:120px;width:470px')}""")
w("mug_white", (2048, 754), "", f"""<div class="paperbg" style="position:absolute;inset:0"></div>
{RAYS('navy','left:540px;bottom:-60px;width:1000px;height:470px;opacity:.95')}
<div class="eyebrow" style="position:absolute;left:1360px;top:300px;font-size:44px;color:#0E3D6B;line-height:1.5">Invest<br>Develop<br>Experience</div>""")

# ---- phones 0.75x1.55  -> 900x1860
APP = ".top{position:absolute;left:0;right:0;top:0;height:150px;display:flex;align-items:center;padding:60px 56px 0}"
w("screen_1", (900, 1860), APP + ".ph{position:absolute;left:56px;right:56px;top:220px;height:900px}", f"""
<div class="night" style="position:absolute;inset:0"></div><div class="top">{img('logo_horizontal_reverse','left:56px;top:80px;width:330px')}</div>
<div class="arch ph"><img src="assets/photo_coast_hero.jpg"></div>
<div style="position:absolute;left:56px;right:56px;top:1170px"><div class="eyebrow" style="font-size:24px">2&ndash;3 Dec &middot; Mogadishu</div>
<div class="h1 white" style="font-size:84px;margin-top:22px">Unlocking<br>Somalia&rsquo;s <span class="gold">potential.</span></div></div>
<div style="position:absolute;left:56px;right:56px;bottom:90px;height:110px;border-radius:99px;background:#E8BD63;color:#06203E;font:800 34px/110px Archivo;text-align:center">Register interest</div>""")
w("screen_2", (900, 1860), APP + ".r{display:grid;grid-template-columns:150px 1fr;padding:30px 0;border-bottom:1px solid rgba(255,255,255,.14)}", f"""
<div class="day" style="position:absolute;inset:0"></div><div class="top">{img('logo_horizontal_reverse','left:56px;top:80px;width:330px')}</div>
<div style="position:absolute;left:56px;right:56px;top:230px"><div class="eyebrow" style="font-size:24px">Day 01 &middot; Forum</div>
<div class="h1 white" style="font-size:80px;margin:20px 0 40px">Programme</div>
{''.join(f'<div class="r"><div class="num gold" style="font-size:32px">{t}</div><div class="h2 white" style="font-size:34px">{s}</div></div>' for t,s in [('08:00','Registration'),('09:00','Opening session'),('09:50','Keynote'),('11:20','Panel 1 &middot; Investment'),('13:00','Lunch &amp; networking'),('14:30','Panel 2 &middot; Heritage'),('16:15','Panel 3 &middot; Skills'),('17:00','Close')])}</div>""")
w("screen_3", (900, 1860), APP, f"""
<div class="sandbg" style="position:absolute;inset:0"></div><div class="top">{img('logo_horizontal_full','left:56px;top:80px;width:330px')}</div>
<div style="position:absolute;left:56px;right:56px;top:230px;bottom:120px;border-radius:40px;background:#06203E;overflow:hidden">
 {RAYS('gold','left:50%;transform:translateX(-50%);top:-40px;width:1100px;height:520px;opacity:.9;transform:translateX(-50%) rotate(180deg)')}
 <div style="position:absolute;left:60px;top:470px"><div class="eyebrow" style="font-size:24px">Delegate pass</div>
 <div class="h1 white" style="font-size:72px;margin-top:20px">Name<br>Surname</div>
 <div class="body" style="font-size:30px;margin-top:20px">Organisation</div></div>
 <div style="position:absolute;left:60px;right:60px;bottom:60px;height:360px;border-radius:24px;background:#fff;display:grid;place-items:center">
  <div style="width:280px;height:280px;background:repeating-conic-gradient(#06203E 0 25%,#fff 0 50%) 0 0/40px 40px"></div></div></div>""")

# ---- roll-ups 800x2000
w("rollup_1", (1000, 2500), ".ph{position:absolute;left:80px;right:80px;top:560px;height:1150px}", f"""
<div class="night weave" style="position:absolute;inset:0"></div>
{img('logo_horizontal_reverse','left:80px;top:140px;width:640px')}
<div class="h1 white" style="position:absolute;left:80px;top:330px;font-size:96px">Invest. Develop.<br><span class="gold">Experience.</span></div>
<div class="arch ph"><img src="assets/photo_coast_hero.jpg"></div>
<div style="position:absolute;left:80px;bottom:300px" class="eyebrow"><span style="font-size:34px">2&ndash;3 December 2026</span></div>
<div class="body" style="position:absolute;left:80px;bottom:220px;font-size:34px">Amara Hotel &middot; Mogadishu</div>""")
w("rollup_2", (1000, 2500), "", f"""<div class="sandbg" style="position:absolute;inset:0"></div>
{RAYS('navy','left:50%;transform:translateX(-50%);top:420px;width:1500px;height:700px;opacity:.9')}
{img('logo_stacked_full','left:50%;transform:translateX(-50%);top:1000px;width:640px')}
<div style="position:absolute;left:80px;right:80px;bottom:260px;text-align:center;font:700 46px/1.25 Archivo;color:#0E3D6B">Somali Tourism &amp; Hospitality<br>Investment Summit</div>""")

# ---- billboards 3x4.2
w("billboard_1", (1500, 2100), ".ph{position:absolute;inset:0}", f"""
<div class="ph"><img src="assets/photo_coast_hero.jpg" style="width:100%;height:100%;object-fit:cover"></div>
<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,32,62,.15) 30%,rgba(6,32,62,.95) 78%)"></div>
<div class="h1 white" style="position:absolute;left:100px;bottom:420px;font-size:170px">The coast<br>is <span class="gold">open.</span></div>
{img('logo_horizontal_reverse','left:100px;bottom:140px;width:720px')}""")
w("billboard_2", (1500, 2100), ".ph{position:absolute;left:150px;right:150px;top:640px;height:1000px}", f"""
<div class="night weave" style="position:absolute;inset:0"></div>
{RAYS('gold','left:50%;transform:translateX(-50%);top:300px;width:2000px;height:900px;opacity:.95')}
<div class="arch ph"><img src="assets/photo_sunset.jpg"></div>
{img('logo_horizontal_reverse','left:50%;transform:translateX(-50%);top:140px;width:820px')}
<div class="h1 white" style="position:absolute;left:0;right:0;bottom:160px;text-align:center;font-size:110px">2&ndash;3 Dec &middot; <span class="gold">Mogadishu</span></div>""")

# ---- gift box and bag
w("box_front", (800, 800), "", f"""<div class="night weave" style="position:absolute;inset:0"></div>
{img('logo_stacked_gold','left:50%;top:50%;transform:translate(-50%,-50%);width:430px')}""")
w("box_side", (800, 800), "", f"""<div style="position:absolute;inset:0;background:#0E3D6B"></div>
{RAYS('gold','left:50%;transform:translateX(-50%);bottom:-80px;width:1300px;height:620px;opacity:.9')}""")
w("box_top", (800, 800), "", f"""<div class="night" style="position:absolute;inset:0"></div>
{img('symbol_gold','left:50%;top:50%;transform:translate(-50%,-50%);width:420px')}""")
w("bag_front", (800, 1000), "", f"""<div class="sandbg" style="position:absolute;inset:0"></div>
{RAYS('navy','left:50%;transform:translateX(-50%);bottom:-40px;width:1300px;height:600px;opacity:.95')}
{img('logo_stacked_full','left:50%;transform:translateX(-50%);top:150px;width:420px')}""")
print("ok")
