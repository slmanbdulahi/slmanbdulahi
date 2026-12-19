#!/usr/bin/env python3
"""THIS Somalia 2026 — second artwork pass: venue front, partner stands, wayfinding, badges, lanyard, trophy,
screen run-of-show states, printed programme and social. Writes into art/ (3D textures) and flats/ (deck-only)."""
import os
from make_art import ART, HEAD, lockup, write

W = os.path.dirname(os.path.abspath(__file__))
FLAT = os.path.join(W, "flats"); os.makedirs(FLAT, exist_ok=True)
if not os.path.exists(os.path.join(FLAT, "assets")):
    os.symlink(os.path.join(ART, "assets"), os.path.join(FLAT, "assets"))

def lockup_navy(h="80px", fs="0.44em"):
    return (f'<div class="lockup" style="gap:.3em;font-size:{h}"><img src="assets/mark_navy.png" style="height:1em">'
            f'<div class="wm" style="font-size:{fs};color:var(--navy)">THIS SOMALIA <span style="font-weight:400;color:var(--gold-deep)">2026</span></div></div>')

# ---------------------------------------------------------------- venue front (12 x 6 m, tiled)
# Mogadishu coastal architecture: lime-washed plaster, a deep arcade of tall arches, a summit banner on every pier.
write(ART, "facade", """
body{position:relative;background:#EEE6D8}
.plaster{position:absolute;inset:0;background:linear-gradient(180deg,#F3ECE0 0%,#EDE4D5 60%,#E2D6C3 100%)}
.cornice{position:absolute;left:0;right:0;top:120px;height:26px;background:#E0D3BF;box-shadow:0 10px 18px rgba(80,60,30,.18)}
.base{position:absolute;left:0;right:0;bottom:0;height:70px;background:#D8CAB3}
.ar{position:absolute;bottom:70px;width:330px;height:760px;border-radius:165px 165px 0 0;
    background:linear-gradient(180deg,#0B2747 0%,#103A63 55%,#1A5684 100%);box-shadow:inset 0 0 0 14px #E5D9C6,inset 0 30px 60px rgba(0,0,0,.35)}
.ar::after{content:"";position:absolute;left:50%;top:40px;bottom:0;width:6px;transform:translateX(-50%);background:rgba(229,217,198,.9)}
.bn{position:absolute;top:220px;width:150px;height:600px;background:linear-gradient(180deg,#0B2E55,#0E3D6B 50%,#1B6FA8);
    display:flex;flex-direction:column;align-items:center;justify-content:space-between;padding:40px 0 34px;box-shadow:6px 10px 18px rgba(40,30,10,.25)}
""", """
<div class="plaster"></div><div class="cornice"></div>
""" + "".join(f'<div class="ar" style="left:{135 + i*600}px"></div>' for i in range(4)) + "".join(
    f'<div class="bn" style="left:{525 + i*600}px"><img src="assets/mark_white.png" style="width:96px">'
    f'<div class="h2 white" style="font-size:30px;text-align:center;line-height:1.05">THIS<br>SOMALIA<br><span class="gold">2026</span></div>'
    f'<div style="width:70px;height:6px;background:var(--gold);border-radius:9px"></div></div>' for i in range(3)) + """
<div class="base"></div>
""")

# ---------------------------------------------------------------- partner stand default (neighbours in the street)
write(ART, "neutral_back", """
body{display:flex;position:relative}
.p{width:33.3333%;height:100%;position:relative}
.p+.p{border-left:2px solid rgba(6,32,62,.08)}
""", f"""
<div class="sandbg" style="position:absolute;inset:0"></div>
<div class="rays" style="background-image:url(assets/rays_navy.svg);left:50%;transform:translateX(-50%);bottom:-260px;width:2000px;height:900px;opacity:.07"></div>
<div class="p"><div style="position:absolute;left:56px;top:130px" class="eyebrow"><span style="font-size:22px;color:var(--gold-deep)">Partner stand</span></div></div>
<div class="p"><div style="position:absolute;left:50%;top:48%;transform:translate(-50%,-50%);width:300px;height:470px;border:3px dashed rgba(6,32,62,.28);border-radius:150px 150px 0 0;
  display:flex;align-items:center;justify-content:center;text-align:center;font:600 24px/1.4 Inter;color:rgba(6,32,62,.55)">Partner<br>artwork<br>here</div></div>
<div class="p"><div style="position:absolute;right:56px;bottom:120px">{lockup_navy('56px')}</div></div>
""")
write(ART, "neutral_fascia", """
body{display:flex;align-items:center;justify-content:space-between;padding:0 70px;background:var(--navy)}
""", f"""
<div class="h2 white" style="font-size:84px;letter-spacing:.06em">PARTNER NAME</div>
<div>{lockup('84px','0.46em')}</div>
""")

# ---------------------------------------------------------------- wayfinding totems 0.8 x 2.1 m
TOT_CSS = """body{position:relative}
.top{position:absolute;left:70px;right:70px;top:90px}
.row{display:flex;align-items:center;justify-content:space-between;padding:30px 0;border-bottom:2px solid rgba(255,255,255,.18)}
.row .n{font:700 46px/1.05 Archivo;color:#fff}.row .s{font:400 26px/1.3 Inter;color:rgba(255,255,255,.7);margin-top:6px}
.arw{font:800 72px/1 Archivo;color:var(--gold)}
"""
write(ART, "totem_1", TOT_CSS, f"""
<div class="bg day weave" style="position:absolute;inset:0"></div>
<div class="rays gold" style="left:50%;transform:translateX(-50%);bottom:-140px;width:1300px;height:620px;opacity:.15"></div>
<div class="top">{lockup('84px','0.40em')}
  <div class="eyebrow" style="font-size:26px;margin-top:150px">Soo dhawoow</div>
  <div class="h1 white" style="font-size:118px;margin-top:22px">Welcome.</div>
  <div class="rule" style="font-size:56px;margin:44px 0 70px"></div>
  <div class="row"><div><div class="n">Registration</div><div class="s">Diiwaangelinta</div></div><div class="arw">&uarr;</div></div>
  <div class="row"><div><div class="n">Forum hall</div><div class="s">Panels &amp; keynote</div></div><div class="arw">&rarr;</div></div>
  <div class="row"><div><div class="n">Opportunity Pavilion</div><div class="s">Six investment areas</div></div><div class="arw">&larr;</div></div>
</div>""")
write(ART, "totem_2", TOT_CSS + ".t{font:800 40px/1 Archivo;color:var(--gold);width:150px;flex:none}.r2{display:flex;padding:24px 0;border-bottom:2px solid rgba(255,255,255,.16)}.r2 div{font:600 32px/1.2 Archivo}", f"""
<div class="bg day weave" style="position:absolute;inset:0"></div>
<div class="top">
  <div class="eyebrow" style="font-size:24px">Today &middot; Wed 2 Dec</div>
  <div class="h1 white" style="font-size:96px;margin:26px 0 50px">Forum<br>programme</div>
  {''.join(f'<div class="r2"><span class="t">{a}</span><div>{b}</div></div>' for a,b in [("08:00","Registration"),("09:00","Opening"),("09:50","Keynote"),("11:20","Panel 1"),("12:10","Showcase"),("13:50","Panel 2"),("14:35","Panel 3"),("15:35","Meetings"),("17:00","Close")])}
</div>
<div style="position:absolute;left:70px;bottom:80px">{lockup('64px','0.42em')}</div>""")
write(ART, "totem_3", TOT_CSS, f"""
<div class="bg day weave" style="position:absolute;inset:0"></div>
<div class="arch" style="position:absolute;left:70px;right:70px;top:90px;height:820px"><img src="assets/photo_coast_hero.jpg"></div>
<div style="position:absolute;left:70px;right:70px;top:980px">
  <div class="eyebrow" style="font-size:24px">The Opportunity Pavilion</div>
  <div class="h1 white" style="font-size:92px;margin-top:24px">Walk<br>through it.</div>
  <div class="body" style="font-size:30px;margin-top:34px">Six areas ready for investment dialogue, with the people who can answer.</div>
  <div class="arw" style="margin-top:60px;font-size:110px">&larr;</div>
</div>
<div style="position:absolute;left:70px;bottom:80px">{lockup('60px','0.42em')}</div>""")

# ---------------------------------------------------------------- badges A6-ish (105 x 148 mm), lanyard
ROLES = [("VIP", "Protocol", "#E8BD63", "#06203E"), ("Delegate", "Investor &amp; operator", "#1B6FA8", "#FFFFFF"),
         ("Media", "Press &amp; photo", "#EDE3D2", "#06203E"), ("Crew", "Production", "#FFFFFF", "#06203E")]
for i, (role, sub, band, ink) in enumerate(ROLES, 1):
    write(ART, f"badge_{i}", """body{position:relative;background:#fff;color:var(--ink)}
.hd{position:absolute;left:0;right:0;top:0;height:560px;overflow:hidden}
.nm{position:absolute;left:80px;right:80px;top:640px}
.band{position:absolute;left:0;right:0;bottom:0;height:250px;display:flex;align-items:center;justify-content:space-between;padding:0 80px}
.qr{width:150px;height:150px;background:
 linear-gradient(90deg,#06203E 50%,transparent 0) 0 0/30px 30px,linear-gradient(#06203E 50%,transparent 0) 0 0/30px 30px;opacity:.85;border:10px solid #fff;outline:4px solid #06203E}
""", f"""
<div class="hd day weave"><div class="rays gold" style="left:50%;transform:translateX(-50%);bottom:-150px;width:1400px;height:640px;opacity:.18"></div>
  <div style="position:absolute;left:80px;top:90px">{lockup('92px','0.44em')}</div>
  <div class="eyebrow" style="position:absolute;left:80px;bottom:80px;font-size:28px">2&ndash;3 Dec 2026 &middot; Amara Hotel</div></div>
<div class="nm"><div class="h1" style="font-size:104px;color:var(--navy)">Name<br>Surname</div>
  <div style="font:500 40px/1.3 Inter;color:#4A5868;margin-top:34px">Organisation<br>Job title</div></div>
<div class="band" style="background:{band}"><div><div class="h1" style="font-size:96px;color:{ink}">{role.upper()}</div>
  <div style="font:600 30px/1 Inter;color:{ink};opacity:.8;margin-top:12px;letter-spacing:.06em">{sub}</div></div><div class="qr"></div></div>
""")
write(ART, "lanyard", """body{display:flex;align-items:center;justify-content:space-around;background:var(--navy)}""",
      "".join('<div style="display:flex;align-items:center;gap:14px"><img src="assets/mark_gold.png" style="height:60px"><span style="font:800 40px/1 Archivo;color:#fff;letter-spacing:.06em">THIS SOMALIA <span style="color:var(--gold);font-weight:400">2026</span></span></div>' for _ in range(3)))

# ---------------------------------------------------------------- trophy: etched mark + engraved plate
write(ART, "trophy_mark", """html,body{background:transparent!important}body{display:flex;align-items:center;justify-content:center}""",
      '<img src="assets/mark_navy.png" style="width:640px;opacity:.9">')
write(ART, "trophy_plate", """body{display:flex;flex-direction:column;align-items:center;justify-content:center;background:linear-gradient(180deg,#0A1E36,#04162C)}""",
      '<div class="serif gold" style="font-size:96px;line-height:1">Sector Leadership</div>'
      '<div style="font:600 34px/1 Archivo;letter-spacing:.3em;color:#E9DCC0;margin-top:26px">THIS SOMALIA AWARDS 2026</div>')

# ---------------------------------------------------------------- screen run-of-show (flats, 1920 x 1080)
SCR = "body{position:relative}"
def screen(name, body, night=False):
    open(os.path.join(FLAT, name + "@1920x1080.html"), "w").write(HEAD % SCR + f'<div class="bg {"night" if night else "day weave"}" style="position:absolute;inset:0"></div>' + body)

screen("scr_holding", f"""
<div class="rays gold" style="left:50%;transform:translateX(-50%);bottom:-200px;width:2000px;height:900px;opacity:.16"></div>
<div style="position:absolute;left:0;right:0;top:250px;text-align:center"><img src="assets/mark_white.png" style="height:170px">
<div class="h1 white" style="font-size:120px;margin-top:40px">THIS SOMALIA <span class="gold">2026</span></div>
<div class="eyebrow" style="font-size:30px;margin-top:44px">Please take your seats &middot; We begin at 09:00</div></div>""")
screen("scr_speaker", f"""
<div class="arch" style="position:absolute;right:130px;top:110px;width:540px;height:860px;background:linear-gradient(180deg,#2A5B8A,#123A63)"><div style="position:absolute;inset:0;display:flex;align-items:flex-end;justify-content:center;padding-bottom:60px;font:600 26px Inter;color:rgba(255,255,255,.5)">speaker photo</div></div>
<div style="position:absolute;left:130px;top:150px">{lockup('64px','0.46em')}</div>
<div style="position:absolute;left:130px;top:400px;width:1000px"><div class="eyebrow" style="font-size:30px">Keynote &middot; 09:50</div>
<div class="h1 white" style="font-size:96px;margin-top:30px">Somalia as an<br>investment destination</div>
<div class="rule" style="font-size:64px;margin:46px 0 34px"></div>
<div class="h2 sand" style="font-size:44px">Speaker Name</div><div class="body" style="font-size:30px;margin-top:10px">Title, Institution</div></div>""")
screen("scr_break", f"""
<div class="arch" style="position:absolute;left:50%;transform:translateX(-50%);top:120px;width:520px;height:640px"><img src="assets/photo_sunset.jpg"></div>
<div style="position:absolute;left:0;right:0;top:800px;text-align:center"><div class="h1 white" style="font-size:90px">Refreshments &amp; networking</div>
<div class="eyebrow" style="font-size:30px;margin-top:30px">Back at 10:35 &middot; Session: Destinations, heritage and coastal tourism</div></div>""")
screen("scr_winner", f"""
<div style="position:absolute;left:50%;bottom:-380px;transform:translateX(-50%);width:2600px;height:1300px;border-radius:50%;background:radial-gradient(closest-side,rgba(232,189,99,.45),rgba(232,189,99,.1) 55%,transparent 72%)"></div>
<div class="rays white" style="left:50%;transform:translateX(-50%);bottom:-240px;width:2200px;height:1000px;opacity:.085"></div>
<div style="position:absolute;left:0;right:0;top:190px;text-align:center"><div class="eyebrow" style="font-size:30px">Sector Leadership &middot; Honouree</div>
<div class="serif gold" style="font-size:150px;line-height:1;margin-top:46px">Honouree Name</div>
<div class="body" style="font-size:40px;margin-top:40px">Organisation &middot; for contribution to the sector</div>
<div style="width:120px;height:6px;background:var(--gold);border-radius:9px;margin:60px auto 0"></div>
<div class="h2 white" style="font-size:40px;margin-top:60px;letter-spacing:.14em">THIS SOMALIA AWARDS 2026</div></div>""", night=True)

# ---------------------------------------------------------------- printed programme A5 (148 x 210) cover + agenda
AG = [("08:00","Registration, refreshments and networking"),("09:00","Official opening and organisers&rsquo; welcome"),("09:25","Government and institutional remarks"),
      ("09:50","Keynote: Somalia as an investment destination"),("10:15","Refreshments"),("10:35","Destinations, heritage and coastal tourism"),
      ("11:20","Panel 1: Enabling conditions for investment"),("12:10","Opportunity showcase"),("12:50","Lunch and networking"),
      ("13:50","Panel 2: Financing tourism and hospitality"),("14:35","Panel 3: Sustainable destinations, skills &amp; innovation"),
      ("15:20","Refreshments"),("15:35","Business networking and investment meetings"),("16:25","Regional case studies"),("17:00","Priority actions and close")]
open(os.path.join(FLAT, "prog_cover@1480x2100.html"), "w").write(HEAD % "body{position:relative}" + f"""
<div class="bg day weave" style="position:absolute;inset:0"></div>
<div class="rays gold" style="left:50%;transform:translateX(-50%);bottom:-200px;width:2000px;height:900px;opacity:.15"></div>
<div class="arch" style="position:absolute;left:50%;transform:translateX(-50%);top:150px;width:760px;height:1060px"><img src="assets/photo_coast_hero.jpg"></div>
<div style="position:absolute;left:120px;right:120px;top:1300px;text-align:center">
<div class="eyebrow" style="font-size:30px">Programme &middot; 2&ndash;3 December 2026</div>
<div class="h1 white" style="font-size:136px;margin-top:34px">THIS SOMALIA <span class="gold">2026</span></div>
<div class="body" style="font-size:36px;margin-top:34px">Somali Tourism &amp; Hospitality Investment Summit<br>Amara Hotel, Mogadishu</div></div>""")
open(os.path.join(FLAT, "prog_inside@1480x2100.html"), "w").write(HEAD % """body{position:relative;background:#fff;color:var(--ink)}
.r{display:flex;padding:22px 0;border-bottom:2px solid #E4DCCD}.r b{font:800 34px/1.2 Archivo;color:var(--blue);width:170px;flex:none}.r span{font:500 33px/1.3 Inter;color:#14263A}""" + f"""
<div class="sandbg" style="position:absolute;left:0;right:0;top:0;height:420px"></div>
<div style="position:absolute;left:120px;top:110px"><div class="eyebrow" style="font-size:28px;color:var(--gold-deep)">Day 01 &middot; Wednesday 2 December</div>
<div class="h1" style="font-size:110px;color:var(--navy);margin-top:26px">Investment Forum</div></div>
<div style="position:absolute;left:120px;right:120px;top:500px">{''.join(f'<div class="r"><b>{a}</b><span>{b}</span></div>' for a,b in AG)}</div>
<div style="position:absolute;left:120px;right:120px;bottom:90px;display:flex;justify-content:space-between;align-items:center">{lockup_navy('64px')}<span style="font:500 26px Inter;color:#6A7684">Timings indicative</span></div>""")

# ---------------------------------------------------------------- social 4:5
open(os.path.join(FLAT, "social_1@1080x1350.html"), "w").write(HEAD % "body{position:relative}" + f"""
<div class="bg day weave" style="position:absolute;inset:0"></div>
<div class="arch" style="position:absolute;left:50%;transform:translateX(-50%);top:90px;width:620px;height:760px"><img src="assets/photo_coast_hero.jpg"></div>
<div style="position:absolute;left:90px;right:90px;top:900px"><div class="eyebrow" style="font-size:24px">2&ndash;3 December &middot; Mogadishu</div>
<div class="h1 white" style="font-size:84px;margin-top:22px">The door<br>is <span class="gold">open.</span></div></div>
<div style="position:absolute;left:90px;bottom:70px">{lockup('52px','0.44em')}</div>""")
open(os.path.join(FLAT, "social_2@1080x1350.html"), "w").write(HEAD % "body{position:relative}" + f"""
<div class="bg night" style="position:absolute;inset:0"></div>
<div style="position:absolute;left:50%;bottom:-300px;transform:translateX(-50%);width:1600px;height:1100px;border-radius:50%;background:radial-gradient(closest-side,rgba(232,189,99,.45),rgba(232,189,99,.1) 55%,transparent 72%)"></div>
<div class="rays white" style="left:50%;transform:translateX(-50%);bottom:-160px;width:1400px;height:700px;opacity:.085"></div>
<div style="position:absolute;left:0;right:0;top:220px;text-align:center"><img src="assets/mark_white.png" style="height:150px">
<div class="serif gold" style="font-size:130px;line-height:1;margin-top:60px">Awards<br>Gala</div>
<div class="eyebrow" style="font-size:26px;margin-top:50px">Thursday 3 December &middot; Amara Hotel</div>
<div class="h2 white" style="font-size:38px;margin-top:30px;letter-spacing:.14em">THIS SOMALIA 2026</div></div>""")
print("art2 done")
