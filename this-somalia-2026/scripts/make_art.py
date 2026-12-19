#!/usr/bin/env python3
"""Write the THIS Somalia 2026 artwork HTML (forum set + gala set)."""
import os

W = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(W, "art"); GALA = os.path.join(W, "art_gala")
os.makedirs(ART, exist_ok=True); os.makedirs(GALA, exist_ok=True)

HEAD = ('<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="assets/style.css">'
        '<style>%s</style>')

MARK = '<img src="assets/mark_white.png" style="height:%s;display:block">'
def lockup(h="100px", fs="0.44em", gap="0.30em", col="#fff", yr="var(--gold)"):
    """Arch mark + THIS SOMALIA wordmark + 2026."""
    return (f'<div class="lockup" style="gap:{gap};font-size:{h}">'
            f'<img src="assets/mark_white.png" style="height:1em;display:block">'
            f'<div class="wm" style="font-size:{fs};color:{col};letter-spacing:.02em">THIS SOMALIA '
            f'<span class="yr" style="font-size:1em;color:{yr};font-weight:400">2026</span></div></div>')

def write(d, name, css, body):
    open(os.path.join(d, name + ".html"), "w").write(HEAD % css + body)

# =====================================================================  FORUM SET
# ---- island_wall 1368x1200 : the Opportunity Pavilion feature wall (3.42 x 3.0 m face)
write(ART, "island_wall", """
body{display:block;position:relative}
.ph{position:absolute;right:80px;top:80px;width:520px;height:780px;overflow:hidden;border-radius:47% 47% 0 0 / 55% 55% 0 0}
.tx{position:absolute;left:96px;top:150px;width:640px}
""", f"""
<div class="bg day weave" style="position:absolute;inset:0"></div>
<div class="rays gold" style="left:-300px;bottom:-200px;width:1300px;height:650px;opacity:.13"></div>
<div class="arch ph"><img src="assets/photo_coast_hero.jpg"></div>
<div class="tx">
  <div class="eyebrow" style="font-size:24px">Mogadishu &middot; 2&ndash;3 Dec 2026</div>
  <div class="h1 white" style="font-size:108px;margin-top:30px">Unlocking<br>Somalia&rsquo;s<br><span class="gold">potential.</span></div>
  <div class="rule" style="font-size:70px;margin:40px 0 30px"></div>
  <div class="body" style="font-size:30px;line-height:1.35">Somali Tourism &amp; Hospitality<br>Investment Summit</div>
</div>
<div style="position:absolute;left:96px;bottom:84px">{lockup('76px')}</div>
<div class="eyebrow" style="position:absolute;right:80px;bottom:96px;font-size:22px">Invest &middot; Develop &middot; Experience</div>
""")

# ---- island_side 880x1200 : side wall of the pavilion (2.2 x 3.0 m)
write(ART, "island_side", """
body{display:block;position:relative}
.col{position:absolute;left:70px;right:70px;top:120px}
""", f"""
<div class="bg day weave" style="position:absolute;inset:0"></div>
<div class="rays gold" style="left:50%;transform:translateX(-50%);bottom:-120px;width:1200px;height:520px;opacity:.10"></div>
<div class="col">
  <div class="eyebrow" style="font-size:22px">Six opportunity areas</div>
  <div class="hair" style="margin:24px 0 0"></div>
  {''.join(f'<div style="padding:22px 0;border-bottom:1px solid rgba(255,255,255,.16)"><span class="num gold" style="font-size:22px">0{i}</span><div class="h2 white" style="font-size:40px;margin-top:6px">{t}</div></div>' for i,t in enumerate(["Coastal &amp; beach","Hotels &amp; resorts","Heritage &amp; culture","Nature &amp; eco","Tours &amp; transport","Skills &amp; training"],1))}
</div>
""")

# ---- tower 700x3600 : lightbox totem beside the pavilion
write(ART, "tower", """
body{display:block;position:relative;background:var(--navy)}
.v{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%) rotate(-90deg);
   white-space:nowrap;font:800 140px/1 "Archivo",sans-serif;letter-spacing:.04em}
""", f"""
<div class="bg day weave" style="position:absolute;inset:0"></div>
<div class="rays gold" style="left:-400px;bottom:-200px;width:1500px;height:700px;opacity:.16"></div>
<div style="position:absolute;left:50%;transform:translateX(-50%);top:200px">{lockup('150px','0.40em')}</div>
<div class="v">INVEST &middot; <span class="gold">DEVELOP</span> &middot; EXPERIENCE</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:26px" class="goldbar"></div>
""")

# ---- ring 2940x210 : hanging ring banner over the pavilion
write(ART, "ring", """
body{display:flex;align-items:center;justify-content:space-around;background:var(--navy-deep)}
.u{display:flex;align-items:center;gap:26px}
""", f"""
<div class="bg day" style="position:absolute;inset:0;opacity:.9"></div>
{''.join(f'<div class="u" style="position:relative">{lockup("96px","0.44em")}</div>' for _ in range(4))}
""")

# ---- counter 1000x1000 : pavilion welcome counter front
write(ART, "counter", """
body{display:block;position:relative}
""", f"""
<div class="bg day weave" style="position:absolute;inset:0"></div>
<div class="rays gold" style="left:-250px;bottom:-250px;width:1500px;height:700px;opacity:.14"></div>
<div style="position:absolute;left:70px;top:300px">{lockup('150px','0.42em')}</div>
<div class="eyebrow" style="position:absolute;left:70px;top:520px;font-size:30px">Welcome &middot; Soo dhawoow</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:22px" class="goldbar"></div>
""")

# ---- booth_back 1475x1200 : partner stand in the expo street (295 x 240 cm; 3 panels of 95 cm)
#      one column per panel so nothing crosses a joint
write(ART, "booth_back", """
body{display:flex;position:relative}
.p{width:33.3333%;height:100%;position:relative;padding:120px 56px;display:flex;flex-direction:column;justify-content:space-between}
.p+.p{border-left:1px solid rgba(255,255,255,.10)}
""", f"""
<div class="bg day weave" style="position:absolute;inset:0"></div>
<div class="rays gold" style="left:50%;transform:translateX(-50%);bottom:-200px;width:2000px;height:900px;opacity:.10"></div>
<div class="p" style="position:relative">
  <div class="eyebrow" style="font-size:22px">Partner stand</div>
  <div><div class="h2 white" style="font-size:64px">Invest in Somalia</div>
  <div class="rule" style="font-size:52px;margin-top:26px"></div></div>
</div>
<div class="p" style="position:relative;padding:0">
  <div class="arch" style="position:absolute;left:50%;transform:translateX(-50%);top:150px;width:330px;height:560px"><img src="assets/photo_coast_2.jpg"></div>
  <div style="position:absolute;left:0;right:0;bottom:150px;text-align:center" class="body">
    <div class="num gold" style="font-size:96px">100&ndash;150</div>
    <div style="font-size:26px;margin-top:14px">delegates</div></div>
</div>
<div class="p" style="position:relative">
  <div class="eyebrow" style="font-size:22px">2&ndash;3 Dec 2026</div>
  <div>{lockup('78px','0.46em')}<div class="body" style="font-size:24px;margin-top:22px">Amara Hotel<br>Mogadishu</div></div>
</div>
""")

# ---- booth_side 983x1200 : 195 x 240 cm, 2 panels of 95 cm
write(ART, "booth_side", """
body{display:flex;position:relative}
.p{width:50%;height:100%;position:relative;padding:120px 52px;display:flex;flex-direction:column;justify-content:center}
.p+.p{border-left:1px solid rgba(255,255,255,.10)}
""", f"""
<div class="bg day weave" style="position:absolute;inset:0"></div>
<div class="p" style="position:relative">
  <div class="eyebrow" style="font-size:22px">The theme</div>
  <div class="h2 white" style="font-size:58px;margin-top:26px">Unlocking<br>Somalia&rsquo;s<br><span class="gold">potential</span></div>
</div>
<div class="p" style="position:relative;padding:0">
  <div class="arch" style="position:absolute;inset:150px 60px"><img src="assets/photo_sunset.jpg"></div>
</div>
""")

# ---- fascia 2950x200
write(ART, "fascia", """
body{display:flex;align-items:center;justify-content:space-between;padding:0 70px}
""", f"""
<div class="bg day" style="position:absolute;inset:0"></div>
<div style="position:relative">{lockup('96px','0.46em')}</div>
<div class="eyebrow" style="position:relative;font-size:34px">Invest &middot; Develop &middot; Experience Somalia</div>
""")

# ---- valance 2400x240 : pagoda tent eave
write(ART, "valance", """
body{display:flex;align-items:center;justify-content:space-around}
""", f"""
<div class="bg day" style="position:absolute;inset:0"></div>
{''.join(f'<div style="position:relative">{lockup("110px","0.44em")}</div>' for _ in range(3))}
""")

# ---- flag 600x2000 : teardrop flag at the arrival
write(ART, "flag", """
body{display:block;position:relative}
""", f"""
<div class="bg day weave" style="position:absolute;inset:0"></div>
<div class="rays gold" style="left:-450px;bottom:120px;width:1500px;height:700px;opacity:.18"></div>
<div style="position:absolute;left:50%;transform:translateX(-50%);top:300px;text-align:center">
  <img src="assets/mark_white.png" style="height:300px">
  <div class="h1 white" style="font-size:88px;margin-top:50px;letter-spacing:.01em">THIS<br>SOMALIA</div>
  <div class="num gold" style="font-size:110px;margin-top:22px">2026</div>
  <div class="rule" style="font-size:70px;margin:46px auto 0"></div>
  <div class="body" style="font-size:34px;margin-top:40px;line-height:1.3">2&ndash;3 Dec<br>Mogadishu</div>
</div>
""")

# ---- led_main 3200x1200 : forum keynote wall (8 x 3 m)
write(ART, "led_main", """
body{display:block;position:relative}
""", f"""
<div class="bg day weave" style="position:absolute;inset:0"></div>
<div class="rays gold" style="left:50%;transform:translateX(-50%);bottom:-280px;width:3000px;height:1300px;opacity:.16"></div>
<div class="arch" style="position:absolute;right:150px;top:95px;width:660px;height:1010px"><img src="assets/photo_coast_hero.jpg"></div>
<div style="position:absolute;left:160px;top:180px;width:1950px">
  <div class="eyebrow" style="font-size:40px">Day 01 &middot; Investment Forum</div>
  <div class="h1 white" style="font-size:210px;margin-top:40px">THIS SOMALIA <span class="gold">2026</span></div>
  <div class="rule" style="font-size:130px;margin:52px 0 42px"></div>
  <div class="h2 sand" style="font-size:62px;line-height:1.15">Unlocking Somalia&rsquo;s tourism and<br>hospitality investment potential</div>
</div>
<div class="footbar" style="height:120px;padding:0 160px">
  <div class="body" style="font-size:38px">Amara Hotel &middot; Mogadishu</div>
  <div class="eyebrow" style="font-size:32px">Invest &middot; Develop &middot; Experience Somalia</div>
</div>
""")

# ---- led_side 800x1600 : portrait screens flanking the stage
write(ART, "led_side", """
body{display:block;position:relative}
""", f"""
<div class="bg day weave" style="position:absolute;inset:0"></div>
<div class="rays gold" style="left:50%;transform:translateX(-50%);bottom:-160px;width:1400px;height:700px;opacity:.15"></div>
<div style="position:absolute;left:0;right:0;top:170px;text-align:center">
  <img src="assets/mark_white.png" style="height:250px">
  <div class="h1 white" style="font-size:96px;margin-top:56px;line-height:1">THIS<br>SOMALIA</div>
  <div class="num gold" style="font-size:118px;margin-top:20px">2026</div>
</div>
<div style="position:absolute;left:70px;right:70px;bottom:190px;text-align:center">
  <div class="hair" style="margin-bottom:40px"></div>
  <div class="eyebrow" style="font-size:30px;line-height:1.9">Invest<br>Develop<br>Experience</div>
</div>
""")

# ---- podium 750x1150 : lectern front
write(ART, "podium", """
body{display:block;position:relative}
""", f"""
<div class="bg day weave" style="position:absolute;inset:0"></div>
<div class="rays gold" style="left:50%;transform:translateX(-50%);bottom:-200px;width:1200px;height:600px;opacity:.16"></div>
<div style="position:absolute;left:0;right:0;top:250px;text-align:center">
  <img src="assets/mark_white.png" style="height:230px">
  <div class="h1 white" style="font-size:78px;margin-top:46px;line-height:1.02">THIS<br>SOMALIA <span class="gold">2026</span></div>
</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:20px" class="goldbar"></div>
""")

# ---- confidence 1920x1080 : session / timer screen in the AV world
write(ART, "confidence", """
body{display:block;position:relative}
""", f"""
<div class="bg night" style="position:absolute;inset:0"></div>
<div style="position:absolute;left:90px;top:80px">{lockup('70px','0.46em')}</div>
<div style="position:absolute;left:90px;top:300px;right:90px">
  <div class="eyebrow" style="font-size:30px">Panel 1 &middot; 11:20&ndash;12:10</div>
  <div class="h1 white" style="font-size:112px;margin-top:30px">Enabling conditions<br>for investment</div>
</div>
<div style="position:absolute;left:90px;bottom:90px" class="num gold">
  <span style="font-size:150px">12</span><span style="font-size:80px">:00</span></div>
<div style="position:absolute;right:90px;bottom:100px;font-size:28px" class="eyebrow">Day 01 &middot; Forum</div>
""")

# ---- desk_front 2000x900 : registration desk
write(ART, "desk_front", """
body{display:flex;align-items:center;justify-content:space-between;padding:0 120px;position:relative}
""", f"""
<div class="bg day weave" style="position:absolute;inset:0"></div>
<div class="rays gold" style="left:50%;transform:translateX(-50%);bottom:-240px;width:2000px;height:900px;opacity:.12"></div>
<div style="position:relative">{lockup('130px','0.44em')}</div>
<div style="position:relative;text-align:right">
  <div class="eyebrow" style="font-size:36px">Registration</div>
  <div class="body" style="font-size:34px;margin-top:16px">Diiwaangelinta</div>
</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:18px" class="goldbar"></div>
""")

# ---- media_wall 2000x1200 : step-and-repeat at the forum entrance
write(ART, "media_wall", """
body{display:block;position:relative}
.grid{position:absolute;inset:0;display:grid;grid-template-columns:repeat(4,1fr);grid-template-rows:repeat(5,1fr);
      place-items:center}
.grid>div{transform:rotate(0deg)}
""", f"""
<div class="bg day weave" style="position:absolute;inset:0"></div>
<div class="grid">
{''.join(('<div>'+lockup('56px','0.46em')+'</div>') if (i//4+i)%2==0 else '<div><img src="assets/mark_white.png" style="height:56px;opacity:.55"></div>' for i in range(20))}
</div>
""")

# ---- vip_backdrop 2600x1000 : forum VIP lounge
write(ART, "vip_backdrop", """
body{display:block;position:relative}
""", f"""
<div class="bg day weave" style="position:absolute;inset:0"></div>
<div class="rays gold" style="left:50%;transform:translateX(-50%);bottom:-260px;width:2400px;height:1000px;opacity:.13"></div>
<div style="position:absolute;left:140px;top:290px">
  <div class="eyebrow" style="font-size:30px">Delegate lounge</div>
  <div class="h1 white" style="font-size:132px;margin-top:28px">The right people<br>in the <span class="gold">room.</span></div>
</div>
<div class="arch" style="position:absolute;right:170px;top:90px;width:520px;height:820px"><img src="assets/photo_sunset.jpg"></div>
""")

# =====================================================================  GALA SET
def gwrite(name, css, body): write(GALA, name, css, body)

GLOW = ('<div style="position:absolute;left:50%%;bottom:-%(h)spx;transform:translateX(-50%%);'
        'width:%(w)spx;height:%(h2)spx;border-radius:50%%;'
        'background:radial-gradient(closest-side,rgba(232,189,99,.42),rgba(232,189,99,.10) 55%%,transparent 72%%)"></div>')
def glow(w,h,h2): return GLOW % {"w":w,"h":h,"h2":h2}

gwrite("led_main", """
body{display:block;position:relative}
""", f"""
<div class="bg night" style="position:absolute;inset:0"></div>
{glow(3400,420,1500)}\n<div class="rays white" style="left:50%;transform:translateX(-50%);bottom:-300px;width:3200px;height:1400px;opacity:.085"></div>
<div style="position:absolute;left:0;right:0;top:120px;text-align:center">
  <img src="assets/mark_white.png" style="height:230px">
  <div class="eyebrow" style="font-size:40px;margin-top:52px">Thursday 3 December &middot; Amara Hotel</div>
  <div class="serif gold" style="font-size:196px;line-height:1;margin-top:34px">Awards Gala</div>
  <div class="h2 white" style="font-size:66px;margin-top:30px;letter-spacing:.06em">THIS SOMALIA 2026</div>
</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:26px" class="goldbar"></div>
""")

gwrite("led_side", """
body{display:block;position:relative}
""", f"""
<div class="bg night" style="position:absolute;inset:0"></div>
{glow(1500,250,900)}\n<div class="rays white" style="left:50%;transform:translateX(-50%);bottom:-180px;width:1500px;height:760px;opacity:.085"></div>
<div style="position:absolute;left:0;right:0;top:220px;text-align:center">
  <img src="assets/mark_white.png" style="height:260px">
  <div class="serif gold" style="font-size:112px;margin-top:60px;line-height:1.05">Awards<br>Gala</div>
  <div class="hair" style="margin:60px 90px 0"></div>
  <div class="eyebrow" style="font-size:28px;margin-top:40px">Recognition<br>that carries<br>credibility</div>
</div>
""")

gwrite("podium", """
body{display:block;position:relative}
""", f"""
<div class="bg night" style="position:absolute;inset:0"></div>
{glow(1200,200,760)}\n<div class="rays white" style="left:50%;transform:translateX(-50%);bottom:-200px;width:1200px;height:620px;opacity:.085"></div>
<div style="position:absolute;left:0;right:0;top:270px;text-align:center">
  <img src="assets/mark_white.png" style="height:220px">
  <div class="serif gold" style="font-size:86px;margin-top:46px;line-height:1.05">Awards<br>Gala</div>
</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:20px" class="goldbar"></div>
""")

gwrite("vip_backdrop", """
body{display:block;position:relative}
""", f"""
<div class="bg night" style="position:absolute;inset:0"></div>
{glow(2700,380,1300)}\n<div class="rays white" style="left:50%;transform:translateX(-50%);bottom:-280px;width:2600px;height:1100px;opacity:.085"></div>
<div style="position:absolute;left:0;right:0;top:170px;text-align:center">
  <img src="assets/mark_white.png" style="height:180px">
  <div class="serif gold" style="font-size:150px;margin-top:44px;line-height:1">Awards Gala</div>
  <div class="h2 white" style="font-size:48px;margin-top:34px;letter-spacing:.14em">THIS SOMALIA 2026</div>
</div>
""")

gwrite("confidence", """
body{display:block;position:relative}
""", f"""
<div class="bg night" style="position:absolute;inset:0"></div>
<div style="position:absolute;left:90px;top:80px">{lockup('70px','0.46em')}</div>
<div style="position:absolute;left:0;right:0;top:330px;text-align:center">
  <div class="eyebrow" style="font-size:30px">Category 01</div>
  <div class="serif gold" style="font-size:124px;margin-top:28px">Sector Leadership</div>
  <div class="body" style="font-size:38px;margin-top:34px">And the honouree is&hellip;</div>
</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:18px" class="goldbar"></div>
""")

gwrite("media_wall", """
body{display:block;position:relative}
.grid{position:absolute;inset:0;display:grid;grid-template-columns:repeat(4,1fr);grid-template-rows:repeat(5,1fr);place-items:center}
""", f"""
<div class="bg night" style="position:absolute;inset:0"></div>
<div class="grid">
{''.join(('<div>'+lockup('56px','0.46em')+'</div>') if (i//4+i)%2==0 else '<div class="serif gold" style="font-size:38px">Awards Gala</div>' for i in range(20))}
</div>
""")

gwrite("desk_front", """
body{display:flex;align-items:center;justify-content:space-between;padding:0 120px;position:relative}
""", f"""
<div class="bg night" style="position:absolute;inset:0"></div>
<div style="position:relative">{lockup('130px','0.44em')}</div>
<div class="serif gold" style="position:relative;text-align:right;font-size:60px">Awards Gala</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:18px" class="goldbar"></div>
""")

print("forum:", len(os.listdir(ART)) - 1, "files;  gala:", len(os.listdir(GALA)), "files")
