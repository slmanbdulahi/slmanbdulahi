#!/usr/bin/env python3
"""THIS Somalia 2026 — Event Production Kit deck (1920x1080 pages)."""
import os, json
W = os.path.dirname(os.path.abspath(__file__))
P = []           # pages
def page(cls, body, foot=True, num=True):
    P.append((cls, body, foot, num))

R  = "renders/%s.png"
RG = "renders_gala/%s.png"
T  = "tex/%s.png"
TG = "tex_gala/%s.png"
A  = "assets/%s"

def mark(h):   return f'<img src="assets/mark_white.png" style="height:{h}px;display:block">'
def lock(h=40):
    return (f'<div class="lockup" style="gap:12px"><img src="assets/mark_white.png" style="height:{h}px">'
            f'<div class="wm" style="font-size:{int(h*0.44)}px;letter-spacing:.02em">THIS SOMALIA '
            f'<span class="yr" style="font-weight:400">2026</span></div></div>')
def eyebrow(t, s=17): return f'<div class="eyebrow" style="font-size:{s}px">{t}</div>'
def h1(t, s=96, c="white"): return f'<div class="h1 {c}" style="font-size:{s}px">{t}</div>'
def h2(t, s=46, c="white"): return f'<div class="h2 {c}" style="font-size:{s}px">{t}</div>'
def body(t, s=21, w=760): return f'<div class="body" style="font-size:{s}px;max-width:{w}px">{t}</div>'
def rule(w=86):  return f'<div class="rule" style="height:5px;width:{w}px"></div>'
def cap(t):      return f'<div class="capt">{t}</div>'

# ---------------------------------------------------------------- 01 cover
page("night", f"""
<img class="full" src="{R%'stage'}">
<div class="scrim"></div>
<div class="rays white" style="left:50%;transform:translateX(-50%);bottom:-340px;width:2600px;height:1100px;opacity:.06"></div>
<div style="position:absolute;left:120px;top:150px">{lock(62)}</div>
<div style="position:absolute;left:120px;bottom:190px;right:120px">
  {eyebrow('Event Production Kit &middot; Edition 01', 20)}
  <div class="h1 white" style="font-size:150px;margin-top:26px;line-height:.92">Build the room<br>that opens<br><span class="gold">the country.</span></div>
  <div style="display:flex;gap:56px;align-items:flex-end;margin-top:54px">
    {rule(120)}
    <div class="body" style="font-size:23px">Somali Tourism &amp; Hospitality Investment Summit<br>2&ndash;3 December 2026 &middot; Amara Hotel, Mogadishu</div>
  </div>
</div>
<div style="position:absolute;right:120px;top:150px;text-align:right">
  {eyebrow('Invest &middot; Develop &middot; Experience Somalia', 18)}
</div>
""", foot=False, num=False)

# ---------------------------------------------------------------- 02 contents
TOC = [("01","The summit, in one page","03"),("02","The idea: The Open Arch","04"),
       ("03","Identity in the room","05"),("04","Two looks: Forum day, Gala night","06"),
       ("05","Arrival and registration","08"),("06","Media wall and flags","09"),
       ("07","The Opportunity Pavilion: plan","11"),("08","Pavilion render","12"),
       ("09","Pavilion artwork, flat","13"),("10","The expo street","14"),
       ("11","Partner shell stand 3&times;2","15"),("12","Outdoor and tents","17"),
       ("13","Forum stage","19"),("14","Stage anatomy","20"),
       ("15","Forum screen content","21"),("16","AV and technical","22"),
       ("17","Awards gala stage","24"),("18","Gala banquet","25"),
       ("19","Gala screens and lounge","26"),("20","Seating families","27"),
       ("21","Build plan and run of show","28"),("22","Contacts","29")]
half = (len(TOC)+1)//2
def toc_col(items):
    return "".join(f'<div class="trow"><span class="num gold" style="font-size:16px">{n}</span>'
                   f'<span class="tt">{t}</span><span class="num gold" style="font-size:16px">{p}</span></div>'
                   for n,t,p in items)
page("day weave", f"""
<div class="rays white" style="left:-420px;bottom:-420px;width:1800px;height:900px;opacity:.05"></div>
<div style="position:absolute;left:120px;top:120px">{eyebrow('Contents')}
  {h1('What is in this kit', 78)}</div>
<div style="position:absolute;left:120px;right:120px;top:330px;display:flex;gap:120px">
  <div style="flex:1">{toc_col(TOC[:half])}</div>
  <div style="flex:1">{toc_col(TOC[half:])}</div>
</div>
""")

# ---------------------------------------------------------------- 03 at a glance
STATS = [("2","event days","2&ndash;3 December"),("100&ndash;150","target delegates","invitation-led"),
         ("1+1","forum + gala","two distinct nights"),("3","high-level panels","Day 1"),
         ("7","summit objectives","one mission"),("6","opportunity areas","investment showcase")]
page("day weave", f"""
<div class="rays white" style="left:50%;transform:translateX(-50%);bottom:-520px;width:2400px;height:1100px;opacity:.05"></div>
<div style="position:absolute;left:120px;top:110px">{eyebrow('01 &middot; The summit, in one page')}
  {h1('A national platform.<br>Two distinct experiences.', 72)}</div>
<div style="position:absolute;left:120px;right:120px;top:400px;display:grid;grid-template-columns:repeat(3,1fr);gap:28px">
  {''.join(f'<div class="card"><div class="num gold" style="font-size:68px">{a}</div><div class="h2 white" style="font-size:24px;margin-top:12px">{b}</div><div class="body" style="font-size:18px;margin-top:6px">{c}</div></div>' for a,b,c in STATS)}
</div>
<div style="position:absolute;left:120px;right:120px;bottom:120px" class="band">
  <div>{eyebrow('Lead organisers', 15)}<div class="h2 white" style="font-size:28px;margin-top:10px">Maamuus Event Management &nbsp;&middot;&nbsp; Somali Institute of Tourism and Hospitality (SITAH)</div></div>
  <div style="text-align:right">{eyebrow('Venue', 15)}<div class="h2 sand" style="font-size:28px;margin-top:10px">Amara Hotel, Mogadishu</div></div>
</div>
""")

# ---------------------------------------------------------------- 04 the idea
page("day weave", f"""
<div class="arch" style="position:absolute;right:120px;top:110px;width:600px;height:810px"><img src="{A%'photo_coast_hero.jpg'}"></div>
<div class="rays white" style="left:-360px;bottom:-360px;width:1700px;height:850px;opacity:.07"></div>
<div style="position:absolute;left:120px;top:130px;width:1000px">
  {eyebrow('02 &middot; The idea')}
  <div class="h1 white" style="font-size:112px;margin-top:24px;line-height:.95">The Open<br><span class="gold">Arch.</span></div>
  {rule(120)}
  {body('Your mark is already the right idea: an arch with the sun rising behind it. An arch is not a logo &mdash; it is a door. So in the room we stop printing it and start building it.', 25, 940)}
  <div style="height:22px"></div>
  {body('Every delegate walks <b>through</b> the arch: at registration, into the pavilion, onto the stage. The ray fan becomes light, not decoration &mdash; it rises from behind the screen, from under the counter, from the floor of the booth. Photography of Somalia is always framed inside the arch, so the country is literally what you see through the door.', 25, 940)}
  <div style="margin-top:46px;display:flex;gap:14px">
    <span class="pill" style="font-size:15px;padding:10px 20px">Walk through it</span>
    <span class="pill" style="font-size:15px;padding:10px 20px">Light, not pattern</span>
    <span class="pill" style="font-size:15px;padding:10px 20px">Somalia in the opening</span>
  </div>
</div>
""")

# ---------------------------------------------------------------- 05 identity in the room
SW = [("#06203E","Deep sea","navy base"),("#0E3D6B","Summit blue","lead"),("#1B6FA8","Day sea","gradient"),
      ("#E8BD63","Sun gold","highlight only"),("#EDE3D2","Coast sand","warmth"),("#FFFFFF","Paper","type")]
page("day weave", f"""
<div style="position:absolute;left:120px;top:110px">{eyebrow('03 &middot; Identity in the room')}{h1('The three devices', 72)}</div>
<div style="position:absolute;left:120px;right:120px;top:330px;display:grid;grid-template-columns:repeat(3,1fr);gap:28px">
  <div class="card" style="padding:0;overflow:hidden;height:320px;position:relative">
    <div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center">{mark(150)}</div>
    <div class="tag">01 &middot; The mark</div></div>
  <div class="card" style="padding:0;overflow:hidden;height:320px;position:relative">
    <div class="arch" style="position:absolute;left:50%;transform:translateX(-50%);top:36px;width:200px;height:250px"><img src="{A%'photo_sunset.jpg'}"></div>
    <div class="tag">02 &middot; The arch window</div></div>
  <div class="card" style="padding:0;overflow:hidden;height:320px;position:relative">
    <div class="rays white" style="left:50%;transform:translateX(-50%);bottom:-60px;width:620px;height:320px;opacity:.5"></div>
    <div class="tag">03 &middot; The ray fan as light</div></div>
</div>
<div style="position:absolute;left:120px;right:120px;top:700px;display:flex;gap:16px">
  {''.join(f'<div style="flex:1"><div style="height:74px;border-radius:10px;background:{h};border:1px solid rgba(255,255,255,.14)"></div><div class="h2 white" style="font-size:18px;margin-top:12px">{n}</div><div class="body" style="font-size:15px">{u} &middot; {h}</div></div>' for h,n,u in SW)}
</div>
<div style="position:absolute;left:120px;right:120px;bottom:118px;display:flex;gap:60px;align-items:flex-end">
  <div><div class="h1 white" style="font-size:52px">Archivo</div>{body('Headlines, numbers, wayfinding. Wide, institutional, reads at 30 m.',17,420)}</div>
  <div><div class="serif gold" style="font-size:52px">Fraunces</div>{body('Gala night only: award categories and honouree names.',17,420)}</div>
  <div><div class="h2 white" style="font-size:36px;font-family:Inter">Inter</div>{body('Body copy, agendas, badges, signage detail.',17,420)}</div>
</div>
""")

# ---------------------------------------------------------------- 06 two looks
page("day weave", f"""
<div style="position:absolute;left:120px;top:100px">{eyebrow('04 &middot; Two looks, one summit')}{h1('Day is the sea.<br>Night is the sun.', 68)}</div>
<div style="position:absolute;left:120px;right:120px;top:380px;display:flex;gap:30px;height:470px">
  <div style="flex:1;border-radius:16px;overflow:hidden;position:relative" class="day">
    <div class="rays white" style="left:50%;transform:translateX(-50%);bottom:-120px;width:1000px;height:480px;opacity:.10"></div>
    <div style="position:absolute;left:46px;top:46px">{eyebrow('Day 01 &middot; Wednesday 2 December',15)}
      <div class="h1 white" style="font-size:62px;margin-top:16px">Investment<br>Forum</div></div>
    <div style="position:absolute;left:46px;bottom:46px;right:46px">
      {body('Blue field, sand accents, white moulded chairs, daylight wash. Gold stays a thin line only.',19,520)}</div>
  </div>
  <div style="flex:1;border-radius:16px;overflow:hidden;position:relative" class="night">
    <div style="position:absolute;left:50%;bottom:-180px;transform:translateX(-50%);width:900px;height:520px;border-radius:50%;
      background:radial-gradient(closest-side,rgba(232,189,99,.40),rgba(232,189,99,.10) 55%,transparent 72%)"></div>
    <div class="rays white" style="left:50%;transform:translateX(-50%);bottom:-120px;width:1000px;height:480px;opacity:.07"></div>
    <div style="position:absolute;left:46px;top:46px">{eyebrow('Day 02 &middot; Thursday 3 December',15)}
      <div class="serif gold" style="font-size:62px;margin-top:16px;line-height:1.02">Awards<br>Gala</div></div>
    <div style="position:absolute;left:46px;bottom:46px;right:46px">
      {body('Near-black room, gold chiavari, warm pools of light, a sunrise glow behind the screen. Gold becomes the material.',19,520)}</div>
  </div>
</div>
<div style="position:absolute;left:120px;right:120px;bottom:118px" class="band">
  <div class="body" style="font-size:19px">One rule keeps them one brand: the arch and the ray fan never change shape. Only the light changes.</div>
  <div class="eyebrow" style="font-size:15px">Colour ratio &nbsp;&middot;&nbsp; 70 navy / 20 blue / 7 sand / 3 gold</div>
</div>
""")

# ---------------------------------------------------------------- divider helper
def divider(no, title, sub, img, gala=False, pale=False):
    page("night", f"""
<img class="full" src="{img}">
<div class="{'scrim-studio' if pale else 'scrim'}"></div>
<div style="position:absolute;left:120px;bottom:150px;right:120px">
  {eyebrow(no, 20)}
  <div class="{'serif gold' if gala else 'h1 white'}" style="font-size:{104 if gala else 112}px;margin-top:20px">{title}</div>
  <div style="display:flex;gap:40px;align-items:center;margin-top:30px">{rule(96)}{body(sub,23,900)}</div>
</div>
""", foot=True, num=True)

divider("Section A", "Arrival", "The first ninety seconds: flags on the approach, the arch at the door, a desk that already knows your name.", R%'registration', pale=True)

# ---------------------------------------------------------------- 08 registration
page("day weave", f"""
<img class="right-img" src="{R%'registration'}">
<div style="position:absolute;left:120px;top:140px;width:720px">
  {eyebrow('05 &middot; Arrival and registration')}
  {h1('Four lanes,<br>one door.', 74)}
  {rule(96)}
  <div style="height:28px"></div>
  {''.join(f'<div class="lrow"><span class="num gold" style="font-size:16px">{i:02d}</span><div><div class="h2 white" style="font-size:25px">{t}</div><div class="body" style="font-size:17px;margin-top:4px">{d}</div></div></div>' for i,(t,d) in enumerate([("VIP and institution","Protocol lane, hosted escort, no queue."),("Investor and operator","Badge, delegate pack, meeting scheduler."),("Technical and sector","Badge and programme."),("Media and support","Accreditation, shot list, photo call times.")],1))}
</div>
{cap('3D render &middot; registration desk 4.0 &times; 0.9 m, media wall 4.0 &times; 2.4 m, two teardrop flags 3.0 m')}
""")

# ---------------------------------------------------------------- 09 media wall + flags artwork
page("day weave", f"""
<div style="position:absolute;left:120px;top:110px">{eyebrow('06 &middot; Arrival artwork')}{h1('Media wall and flags', 66)}</div>
<div style="position:absolute;left:120px;right:120px;top:320px;display:flex;gap:34px;align-items:flex-start">
  <div style="flex:0 0 880px">
    <img src="{T%'media_wall'}" class="flat" style="width:880px">
    <div class="flatcap">media_wall &middot; 4.0 &times; 2.4 m &middot; print at 150 dpi &middot; repeat pitch 1.0 m</div>
    <div style="height:26px"></div>
    <img src="{T%'desk_front'}" class="flat" style="width:880px">
    <div class="flatcap">desk_front &middot; 4.0 &times; 0.9 m</div>
  </div>
  <div style="flex:0 0 200px">
    <img src="{T%'flag'}" class="flat" style="width:200px">
    <div class="flatcap">flag &middot; 0.9 &times; 3.0 m</div>
  </div>
  <div style="flex:1">
    <div class="card">{eyebrow('Artwork rules',14)}
      <div class="body" style="font-size:17px;margin-top:12px;line-height:1.6">
      Safe area 60 mm on every printed edge.<br>Logo never below 90 mm tall.<br>
      Nothing readable in the bottom 150 mm of a media wall &mdash; bodies block it.<br>
      CMYK at 150 dpi for print, RGB at native pixels for LED.</div></div>
    <div style="height:22px"></div>
    <div class="card">{eyebrow('Flag placement',14)}
      <div class="body" style="font-size:17px;margin-top:12px;line-height:1.6">
      Two flags per approach, 4 m apart, mark side facing the arriving guest.
      Ballast plates, never pegs, on hotel paving.</div></div>
  </div>
</div>
""")

divider("Section B", "The Opportunity Pavilion", "Not a booth. A 4 &times; 4 m island with a real arch you walk through, a lightbox totem and a ring banner you can find from the far end of the hall.", R%'booth', pale=True)

# ---------------------------------------------------------------- 11 pavilion plan
KIT = [("Platform","4.0 &times; 4.0 m, 100 mm raised, sand finish, LED edge strip"),
       ("Feature wall","3.7 &times; 3.0 m, printed fabric in frame, arch window cut"),
       ("Side wall","2.2 &times; 3.0 m, the six opportunity areas"),
       ("Totem","0.7 &times; 3.6 m lightbox, internally lit, both faces"),
       ("Ring banner","&Oslash; 3.2 m, hung at 3.25 m to the underside"),
       ("Counter","1.0 &times; 1.0 m, printed front, sand top"),
       ("Furniture","3 bar stools, 1 brochure rail, lockable store in the wall"),
       ("Power","4 &times; 13 A sockets, 1 data drop, 2 track spots per wall")]
page("day weave", f"""
<div style="position:absolute;left:120px;top:110px">{eyebrow('07 &middot; Pavilion plan')}{h1('4 &times; 4 m island', 72)}</div>
<div style="position:absolute;left:120px;top:330px;width:830px;height:600px" class="plan">
  <svg viewBox="0 0 830 600" width="830" height="600">
    <rect x="60" y="80" width="700" height="440" fill="rgba(255,255,255,.05)" stroke="rgba(255,255,255,.35)" stroke-width="2"/>
    <rect x="60" y="80" width="700" height="28" fill="#0E3D6B" stroke="#E8BD63" stroke-width="2"/>
    <text x="410" y="100" fill="#fff" font-size="15" font-family="Archivo" text-anchor="middle">FEATURE WALL 3.7 m</text>
    <rect x="60" y="108" width="28" height="300" fill="#0E3D6B" stroke="#E8BD63" stroke-width="2"/>
    <text x="74" y="265" fill="#fff" font-size="13" font-family="Archivo" text-anchor="middle" transform="rotate(-90 74 265)">SIDE WALL 2.2 m</text>
    <rect x="640" y="150" width="54" height="54" fill="#1B6FA8" stroke="#E8BD63" stroke-width="2"/>
    <text x="667" y="226" fill="#E8BD63" font-size="13" font-family="Archivo" text-anchor="middle">TOTEM</text>
    <rect x="300" y="380" width="200" height="60" fill="#0E3D6B" stroke="#E8BD63" stroke-width="2"/>
    <text x="400" y="417" fill="#fff" font-size="14" font-family="Archivo" text-anchor="middle">COUNTER 1.0 m</text>
    <circle cx="400" cy="300" r="150" fill="none" stroke="#E8BD63" stroke-width="2" stroke-dasharray="8 8"/>
    <text x="400" y="300" fill="#E8BD63" font-size="13" font-family="Archivo" text-anchor="middle">RING BANNER &#8960; 3.2 m</text>
    <circle cx="250" cy="470" r="16" fill="none" stroke="#fff" stroke-width="2"/><circle cx="400" cy="490" r="16" fill="none" stroke="#fff" stroke-width="2"/><circle cx="550" cy="470" r="16" fill="none" stroke="#fff" stroke-width="2"/>
    <text x="400" y="548" fill="rgba(255,255,255,.7)" font-size="13" font-family="Archivo" text-anchor="middle">3 STOOLS &middot; OPEN ON THREE SIDES</text>
    <line x1="60" y1="56" x2="760" y2="56" stroke="#E8BD63" stroke-width="1"/>
    <text x="410" y="46" fill="#E8BD63" font-size="14" font-family="Archivo" text-anchor="middle">4.0 m</text>
  </svg>
</div>
<div style="position:absolute;right:120px;top:330px;width:760px">
  {''.join(f'<div class="krow"><div class="kk">{k}</div><div class="kv">{v}</div></div>' for k,v in KIT)}
  <div class="body" style="font-size:15px;margin-top:18px;opacity:.7">Dimensions are this proposal, not a confirmed venue allocation. Confirm the hall grid and rigging points with Amara Hotel before build.</div>
</div>
""")

# ---------------------------------------------------------------- 12 pavilion render
page("night", f"""
<img class="full" src="{R%'booth'}">
<div class="scrim-studio"></div>
<div style="position:absolute;left:120px;top:140px;width:660px">{eyebrow('08 &middot; The Opportunity Pavilion')}
  {h1('Walk<br>through it.', 86)}{rule(96)}
  <div style="height:24px"></div>
  {body('Three open sides, one closed corner for storage. The arch window in the feature wall shows the coast, so the stand frames the country rather than describing it.',21,600)}</div>
{cap('3D render &middot; island pavilion, studio light')}
""")

# ---------------------------------------------------------------- 13 pavilion artwork flat
page("day weave", f"""
<div style="position:absolute;left:120px;top:100px">{eyebrow('09 &middot; Pavilion artwork, flat')}{h1('Printed at size', 62)}</div>
<div style="position:absolute;left:120px;right:120px;top:290px;display:flex;gap:30px;align-items:flex-start">
  <div style="flex:0 0 900px">
    <img src="{T%'island_wall'}" class="flat" style="width:900px">
    <div class="flatcap">island_wall &middot; 3.7 &times; 3.0 m &middot; 2400 &times; 1200 px</div>
    <div style="height:24px"></div>
    <img src="{T%'ring'}" class="flat" style="width:900px">
    <div class="flatcap">ring &middot; 10.0 m around &times; 0.7 m</div>
    <div style="height:24px"></div>
    <div style="display:flex;gap:24px;align-items:flex-start">
      <div><img src="{T%'island_side'}" class="flat" style="width:420px"><div class="flatcap">island_side &middot; 2.2 &times; 3.0 m</div></div>
      <div><img src="{T%'counter'}" class="flat" style="width:210px"><div class="flatcap">counter &middot; 1.0 &times; 1.0 m</div></div>
    </div>
  </div>
  <div style="flex:0 0 130px"><img src="{T%'tower'}" class="flat" style="width:130px">
    <div class="flatcap">tower &middot; 0.7 &times; 3.6 m</div></div>
  <div style="flex:1">
    <div class="card">{eyebrow('Eye level',14)}
      <div class="body" style="font-size:17px;margin-top:12px;line-height:1.6">
      Headline band sits 1.2&ndash;1.8 m from the floor.<br>Nothing readable below 0.6 m.<br>
      QR codes at 1.4 m, 80 mm square minimum.</div></div>
    <div style="height:22px"></div>
    <div class="card">{eyebrow('Build notes',14)}
      <div class="body" style="font-size:17px;margin-top:12px;line-height:1.6">
      Fabric prints with a silicone edge, tensioned in frame &mdash; no visible fixings.
      The tower is lit from inside; keep its artwork above 55&#37; brightness or it reads grey.</div></div>
  </div>
</div>
""")

# ---------------------------------------------------------------- 14 expo street
page("night", f"""
<img class="full" src="{R%'expo_street'}">
<div class="scrim-top"></div>
<div style="position:absolute;left:120px;top:120px">{eyebrow('10 &middot; The expo street')}
  {h1('Partner stands,<br>one street.', 68)}
  <div style="margin-top:26px">{body('The pavilion anchors the row. Partner shells keep the same blue field and the same fascia band, so the street reads as one summit and not as a market.',21,700)}</div></div>
{cap('3D render &middot; shell-scheme row with the pavilion at the head')}
""")

# ---------------------------------------------------------------- 15 partner shell spec
page("day weave", f"""
<div style="position:absolute;left:120px;top:100px">{eyebrow('11 &middot; Partner shell stand')}{h1('3 &times; 2 m standard shell', 62)}</div>
<div style="position:absolute;left:120px;right:120px;top:290px;display:flex;gap:32px;align-items:flex-start">
  <div style="flex:0 0 620px">
    <img src="{T%'booth_back'}" class="flat" style="width:620px">
    <div class="flatcap">booth_back &middot; 2.95 &times; 2.40 m &middot; three 95 cm panels &middot; nothing readable crosses a joint</div>
    <div style="height:22px"></div>
    <img src="{T%'fascia'}" class="flat" style="width:620px">
    <div class="flatcap">fascia &middot; 2.95 &times; 0.20 m</div>
  </div>
  <div style="flex:0 0 300px">
    <img src="{T%'booth_side'}" class="flat" style="width:300px">
    <div class="flatcap">booth_side &middot; 1.95 &times; 2.40 m &middot; two panels</div>
  </div>
  <div style="flex:1">
    {''.join(f'<div class="krow" style="grid-template-columns:110px 1fr"><div class="kk" style="font-size:14px">{k}</div><div class="kv" style="font-size:16px">{v}</div></div>' for k,v in [("Panels","95 cm module, 240 cm high"),("Fascia","295 &times; 20 cm name board"),("Frame","aluminium octanorm"),("Included","1 counter, 2 stools, 2 spots, 1 socket, carpet")])}
    <div class="body" style="font-size:15px;margin-top:16px;opacity:.7">Standard shell-scheme sizes from the organiser's own stock.</div>
  </div>
</div>
""")

divider("Section C", "Outdoor", "Pagoda tents for arrival, coffee and the opportunity showcase, in the same blue so the forecourt belongs to the summit.", R%'tents')

# ---------------------------------------------------------------- 17 tents
page("day weave", f"""
<img class="right-img" src="{R%'tents'}">
<div style="position:absolute;left:120px;top:140px;width:720px">
  {eyebrow('12 &middot; Tents and forecourt')}
  {h1('Shade that<br>carries the mark.', 64)}
  {rule(96)}
  <div style="height:26px"></div>
  {''.join(f'<div class="krow"><div class="kk">{k}</div><div class="kv">{v}</div></div>' for k,v in [("Tent","3 &times; 3 m and 5 &times; 5 m pagoda, standard sizes"),("Valance","printed eave, 2.4 m per side"),("Flags","teardrop 3.0 m, 2 per tent at the approach"),("Floor","carpet deck, cable ramps at every crossing"),("Weather","ballast on all legs; wind plan signed before doors")])}
  <div style="height:22px"></div>
  <img src="{T%'valance'}" class="flat" style="width:100%"><div class="flatcap">valance &middot; 2.4 &times; 0.24 m per side</div>
</div>
{cap('3D render &middot; pagoda run in daylight')}
""")

divider("Section D", "Forum stage", "Day 1 is a working stage: a wide screen that stays readable from row 12, two portrait flanks for the brand, and nothing on the deck that competes with the panel.", R%'stage')

# ---------------------------------------------------------------- 19 stage render
page("night", f"""
<img class="full" src="{R%'stage'}">
<div style="position:absolute;left:120px;top:120px">{eyebrow('13 &middot; Forum stage')}{h1('Wednesday, 08:00&ndash;17:15', 60)}</div>
{cap('3D render &middot; 8 &times; 3 m LED, two 1.5 &times; 3 m flanks, 0.6 m deck')}
""")

# ---------------------------------------------------------------- 20 stage anatomy
CALL = [(1120,250,"01","8 &times; 3 m LED wall, 3.9 mm pitch"),
        (960,300,"02","1.5 &times; 3 m portrait flanks"),
        (700,170,"03","Goal-post truss, 8 m span"),
        (1180,560,"04","0.6 m deck, gold edge strip"),
        (700,660,"05","Lectern with printed front"),
        (1150,790,"06","Row 1 at 3.0 m, 1.05 m pitch")]
page("night", f"""
<img class="full" src="{R%'stage'}" style="opacity:.62">
<div style="position:absolute;left:120px;top:110px">{eyebrow('14 &middot; Stage anatomy')}{h1('What is in the rig', 56)}</div>
{''.join(f'<div class="callout" style="left:{x}px;top:{y}px"><span class="cnum">{n}</span><span class="ctxt">{t}</span></div>' for x,y,n,t in CALL)}
""")

# ---------------------------------------------------------------- 21 forum screens
page("day weave", f"""
<div style="position:absolute;left:120px;top:100px">{eyebrow('15 &middot; Forum screen content')}{h1('What the screens say', 62)}</div>
<div style="position:absolute;left:120px;top:290px;width:1230px">
  <img src="{T%'led_main'}" class="flat" style="width:1230px"><div class="flatcap">led_main &middot; 8 &times; 3 m &middot; 3200 &times; 1200 px &middot; opening and holding slide</div>
</div>
<div class="card" style="position:absolute;right:120px;top:290px;width:400px">{eyebrow('Screen rules',14)}
  <div class="body" style="font-size:16px;margin-top:12px;line-height:1.6">Smallest text is 1/20 of screen height.
  Session titles change at every break, never mid-session. The holding slide returns within 10 seconds of a speaker
  leaving. No deck is accepted after 18:00 the night before.</div></div>
<div style="position:absolute;left:120px;bottom:120px;display:flex;gap:26px;align-items:flex-start">
  <div><img src="{T%'led_side'}" class="flat" style="height:240px"><div class="flatcap">led_side &middot; 1.5 &times; 3 m</div></div>
  <div><img src="{T%'confidence'}" class="flat" style="height:240px"><div class="flatcap">confidence &middot; session, speaker, countdown</div></div>
  <div><img src="{T%'podium'}" class="flat" style="height:240px"><div class="flatcap">podium &middot; 0.75 &times; 1.15 m</div></div>
</div>
""")

# ---------------------------------------------------------------- 22 AV
AV = [("Screens","8 &times; 3 m main LED, 2 &times; portrait flanks, 1 confidence monitor, 1 comfort monitor at the lectern"),
      ("Audio","Line array L/R, 4 &times; front fill, 6 &times; handheld, 4 &times; lapel, 2 &times; lectern gooseneck"),
      ("Control","FOH at the rear centre, video switcher with 4 inputs, audio desk, comms to stage and registration"),
      ("Lighting","Front wash on the panel, two key lights at the lectern, uplighters on the side walls"),
      ("Record","2 &times; camera, clean programme feed, isolated audio record for the report"),
      ("Power","Separate circuits for audio, video and lighting; UPS on the switcher and the record machine")]
page("day weave", f"""
<img class="right-img" src="{R%'av_rig'}">
<div style="position:absolute;left:120px;top:130px;width:780px">
  {eyebrow('16 &middot; AV and technical')}{h1('The rig behind<br>the dialogue', 60)}{rule(96)}
  <div style="height:24px"></div>
  {''.join(f'<div class="krow"><div class="kk">{k}</div><div class="kv">{v}</div></div>' for k,v in AV)}
  <div class="body" style="font-size:15px;margin-top:16px;opacity:.7">A standard specification for a 150-seat ballroom. Final counts follow the venue walk-through.</div>
</div>
{cap('3D render &middot; control position and confidence screen')}
""")

divider("Section E", "Awards Gala", "Day 2 turns the room over: the sea becomes night, the sun becomes gold, and the arch is lit from behind for the walk to the stage.", RG%'stage', gala=True)

# ---------------------------------------------------------------- 24 gala stage
page("night", f"""
<img class="full" src="{RG%'stage'}">
<div style="position:absolute;left:120px;top:120px">{eyebrow('17 &middot; Awards gala stage')}
  <div class="serif gold" style="font-size:72px;margin-top:18px">Thursday, 17:30&ndash;21:30</div></div>
{cap('3D render &middot; same rig, re-dressed: gold chiavari, warm wash, sunrise glow behind the screen')}
""")

# ---------------------------------------------------------------- 25 banquet
page("night", f"""
<img class="full" src="{RG%'banquet'}">
<div class="scrim-top"></div>
<div style="position:absolute;left:120px;top:120px">{eyebrow('18 &middot; Gala banquet')}
  <div class="serif gold" style="font-size:70px;margin-top:16px">Dinner, then recognition</div>
  <div style="margin-top:24px">{body('Round tables of ten, navy linen with a gold runner, low centrepieces so people can see across. Honourees seated on the two front tables so the walk to the stage is short and visible.',21,760)}</div></div>
{cap('3D render &middot; banquet set for approximately 150 covers')}
""")

# ---------------------------------------------------------------- 26 gala screens + lounge
page("night", f"""
<div style="position:absolute;left:120px;top:100px">{eyebrow('19 &middot; Gala screens and lounge')}
  <div class="serif gold" style="font-size:62px;margin-top:14px">Gold is the material</div></div>
<div style="position:absolute;left:120px;right:120px;top:290px;display:flex;gap:28px;align-items:flex-start">
  <div style="flex:0 0 1000px">
    <img src="{TG%'led_main'}" class="flat" style="width:1000px"><div class="flatcap">led_main, gala &middot; 8 &times; 3 m</div>
    <div style="height:24px"></div>
    <div style="display:flex;gap:24px">
      <div><img src="{RG%'vip'}" class="flat" style="width:600px"><div class="flatcap">3D render &middot; honouree lounge and photo wall</div></div>
      <div><img src="{TG%'media_wall'}" class="flat" style="width:376px"><div class="flatcap">media_wall, gala</div></div>
    </div>
  </div>
  <div style="flex:1">
    <img src="{TG%'confidence'}" class="flat" style="width:100%"><div class="flatcap">category card &middot; one per award</div>
    <div style="height:24px"></div>
    <div class="card">{eyebrow('Recognition themes',14)}
      <div class="body" style="font-size:17px;margin-top:12px;line-height:1.85">Sector Leadership<br>Hospitality Excellence<br>Tourism Enterprise<br>Innovation &amp; Visibility<br>Emerging Talent &amp; Skills</div>
      <div class="body" style="font-size:14px;margin-top:14px;opacity:.65">Final categories and names to be confirmed by the organisers.</div></div>
  </div>
</div>
""")

# ---------------------------------------------------------------- 27 seating
page("day weave", f"""
<img class="right-img" src="{R%'seating'}">
<div style="position:absolute;left:120px;top:150px;width:720px">
  {eyebrow('20 &middot; Seating families')}{h1('Three chairs,<br>three jobs.', 64)}{rule(96)}
  <div style="height:26px"></div>
  {''.join(f'<div class="lrow"><span class="num gold" style="font-size:16px">{i:02d}</span><div><div class="h2 white" style="font-size:25px">{t}</div><div class="body" style="font-size:17px;margin-top:4px">{d}</div></div></div>' for i,(t,d) in enumerate([("Forum &mdash; moulded modern, sand","Theatre rows, 1.05 m pitch, gold legs. Light, stackable, quiet to move during a session."),("Gala &mdash; chiavari, gold","Round tables of ten, white seat pad. The only furniture that is allowed to shine."),("Pavilion &mdash; bar stool, navy","Counter height, three per stand, no backs so the stand stays open.")],1))}
  <div style="height:16px"></div>
  {body('Lounge seating &mdash; sand armchairs with a navy cushion in the forum, navy sofas with gold cushions at the gala. Same frames, different dress.',19,720)}
</div>
<div class="capt dark">3D render &middot; chair family lineup</div>
""")

# ---------------------------------------------------------------- 28 build plan
PLAN = [("D&minus;30","Design freeze","Artwork signed, print files released, rigging points confirmed with the venue."),
        ("D&minus;7","Print and pre-build","All panels printed and checked; pavilion dry-built in the workshop."),
        ("D&minus;2","Load-in","Rigging, truss, LED, power. Floor marked for every stand before anything is stood up."),
        ("D&minus;1","Dress and test","Artwork on, full AV test, all slides loaded, a complete run of Day 1 with mics live."),
        ("D1 06:00","Pre-doors","Lights to level, screens on holding slide, desks staffed, cable ramps checked, bins empty."),
        ("D1 17:15","Turnover","Forum out, gala in: chairs changed, tables set, lighting re-focused, screens swapped to the gala set."),
        ("D2 21:30","Close and load-out","Photos of every set before strike. Artwork archived for next edition.")]
CHECK = ["Every cable crossing ramped","Fire exits clear and lit","Spare mics charged and on the desk",
         "Holding slide up on all screens","Water on the stage, not on the deck edge","Registration list printed as a backup"]
page("day weave", f"""
<div style="position:absolute;left:120px;top:100px">{eyebrow('21 &middot; Build plan')}{h1('Brief to load-out', 64)}</div>
<div style="position:absolute;left:120px;top:290px;width:1130px">
  {''.join(f'<div class="prow"><div class="pt">{a}</div><div><div class="h2 white" style="font-size:24px">{b}</div><div class="body" style="font-size:17px;margin-top:3px">{c}</div></div></div>' for a,b,c in PLAN)}
</div>
<div style="position:absolute;right:120px;top:290px;width:520px" class="card">
  {eyebrow('Pre-doors checklist',15)}
  <div style="margin-top:16px">{''.join(f'<div class="check"><span class="box"></span><span>{c}</span></div>' for c in CHECK)}</div>
</div>
""")

# ---------------------------------------------------------------- 29 closing
page("night", f"""
<div style="position:absolute;left:50%;bottom:-420px;transform:translateX(-50%);width:2200px;height:1200px;border-radius:50%;
  background:radial-gradient(closest-side,rgba(232,189,99,.30),rgba(232,189,99,.08) 55%,transparent 72%)"></div>
<div class="rays white" style="left:50%;transform:translateX(-50%);bottom:-300px;width:2200px;height:1000px;opacity:.06"></div>
<div style="position:absolute;left:0;right:0;top:170px;text-align:center">
  {mark(140).replace('display:block','display:inline-block')}
  <div class="h1 white" style="font-size:104px;margin-top:46px;line-height:.98">Invest in possibility.<br><span class="gold">Build Somalia&rsquo;s future.</span></div>
  <div style="display:flex;justify-content:center;margin-top:40px">{rule(140)}</div>
</div>
<div style="position:absolute;left:120px;right:120px;bottom:150px;display:flex;justify-content:space-between;align-items:flex-end">
  <div>{eyebrow('The gathering',15)}<div class="h2 white" style="font-size:30px;margin-top:12px">2&ndash;3 December 2026<br>Amara Hotel, Mogadishu</div></div>
  <div style="text-align:center">{eyebrow('Joint lead organisers',15)}<div class="h2 white" style="font-size:26px;margin-top:12px">Maamuus Event Management<br>Somali Institute of Tourism &amp; Hospitality</div></div>
  <div style="text-align:right">{eyebrow('Production',15)}<div class="h2 sand" style="font-size:26px;margin-top:12px">Event Production Kit<br>Edition 01 &middot; December 2026</div></div>
</div>
""", foot=False)

# ================================================================= write
CSS = """
<link rel="stylesheet" href="assets/style.css">
<style>
html,body{width:1920px;overflow:visible}
section{position:relative;width:1920px;height:1080px;overflow:hidden;page-break-after:always}
img.full{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.scrim{position:absolute;inset:0;background:linear-gradient(90deg,rgba(4,14,28,.93) 0%,rgba(4,14,28,.78) 42%,rgba(4,14,28,.25) 78%,rgba(4,14,28,.45) 100%)}
.scrim-studio{position:absolute;inset:0;background:linear-gradient(105deg,rgba(4,16,32,.92) 0%,rgba(4,16,32,.80) 34%,rgba(4,16,32,.34) 64%,rgba(4,16,32,.58) 100%)}
.scrim-top{position:absolute;inset:0;background:linear-gradient(180deg,rgba(4,14,28,.90) 0%,rgba(4,14,28,.45) 38%,transparent 62%)}
img.right-img{position:absolute;right:0;top:0;width:900px;height:1080px;object-fit:cover}
.capt.dark{background:rgba(4,16,32,.78);padding:9px 16px;border-radius:8px}
.capt{position:absolute;right:120px;bottom:88px;font:400 15px/1.3 "Inter",sans-serif;color:rgba(255,255,255,.72);
  letter-spacing:.02em;text-align:right;max-width:620px}
.card{background:rgba(255,255,255,.055);border:1px solid rgba(255,255,255,.13);border-radius:14px;padding:26px 28px}
.tag{position:absolute;left:0;right:0;bottom:0;padding:14px 20px;font:600 13px/1 "Archivo",sans-serif;
  letter-spacing:.16em;text-transform:uppercase;color:var(--gold);background:rgba(4,16,32,.55)}
.band{display:flex;justify-content:space-between;align-items:flex-end;border-top:1px solid rgba(255,255,255,.18);padding-top:24px}
.trow{display:grid;grid-template-columns:40px 1fr 40px;align-items:center;gap:18px;padding:17px 0;
  border-bottom:1px solid rgba(255,255,255,.13)}
.trow .tt{font:600 21px/1.2 "Archivo",sans-serif;color:#fff}
.lrow{display:flex;gap:20px;align-items:flex-start;padding:17px 0;border-bottom:1px solid rgba(255,255,255,.13)}
.krow{display:grid;grid-template-columns:200px 1fr;gap:20px;padding:13px 0;border-bottom:1px solid rgba(255,255,255,.12)}
.kk{font:600 16px/1.3 "Archivo",sans-serif;letter-spacing:.1em;text-transform:uppercase;color:var(--gold)}
.kv{font:400 17px/1.4 "Inter",sans-serif;color:rgba(255,255,255,.86)}
.prow{display:grid;grid-template-columns:150px 1fr;gap:26px;padding:14px 0;border-bottom:1px solid rgba(255,255,255,.12)}
.pt{font:700 20px/1.2 "Archivo",sans-serif;color:var(--gold);font-variant-numeric:tabular-nums}
.check{display:flex;gap:14px;align-items:center;padding:12px 0;font:400 17px/1.3 "Inter",sans-serif;color:rgba(255,255,255,.86)}
.check .box{width:18px;height:18px;border:1.5px solid var(--gold);border-radius:4px;flex:0 0 auto}
.flat{border-radius:8px;box-shadow:0 10px 36px rgba(0,0,0,.38);display:block}
.flatcap{font:400 14px/1.3 "Inter",sans-serif;color:rgba(255,255,255,.62);margin-top:9px;letter-spacing:.02em}
.plan{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.13);border-radius:14px}
.callout{position:absolute;display:flex;align-items:center;gap:12px}
.callout .cnum{width:36px;height:36px;border-radius:50%;background:var(--gold);color:#06203E;
  font:800 16px/36px "Archivo",sans-serif;text-align:center;flex:0 0 auto}
.callout .ctxt{font:600 17px/1.25 "Archivo",sans-serif;color:#fff;background:rgba(4,16,32,.80);
  padding:9px 16px;border-radius:99px;white-space:nowrap}
.pfoot{position:absolute;left:120px;right:120px;bottom:48px;display:flex;justify-content:space-between;
  align-items:center;font:400 14px/1 "Inter",sans-serif;color:rgba(255,255,255,.55);letter-spacing:.04em}
</style>
"""
out = ['<!doctype html><meta charset="utf-8"><title>THIS Somalia 2026 — Event Production Kit</title>', CSS]
for i, (cls, b, foot, num) in enumerate(P, 1):
    f = (f'<div class="pfoot"><span>THIS Somalia 2026 &middot; Event Production Kit</span>'
         f'<span>{i:02d} / {len(P)}</span></div>') if foot else ""
    out.append(f'<section class="{cls}">{b}{f}</section>')
open(os.path.join(W, "deck.html"), "w").write("\n".join(out))
print("pages:", len(P))
