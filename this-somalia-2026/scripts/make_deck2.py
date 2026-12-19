#!/usr/bin/env python3
"""THIS Somalia 2026 — Event Production Kit deck, edition 2 (1920x1080 pages).
Section numbers and the contents page are generated, so pages can be added without renumbering by hand."""
import os
W = os.path.dirname(os.path.abspath(__file__))
P = []                      # (cls, body, foot)
TOC = []                    # (no, title, page)
SEC = [0]

R  = "renders/%s.png"
RG = "renders_gala/%s.png"
T  = "tex/%s.png"
TG = "tex_gala/%s.png"
F  = "flats_png/%s.png"
A  = "assets/%s"

def page(cls, body, foot=True):
    P.append((cls, body, foot))

def sec(title, toc=None):
    """Eyebrow with the next section number; records the contents entry for the page about to be added."""
    SEC[0] += 1; n = f"{SEC[0]:02d}"
    TOC.append((n, toc or title, len(P) + 1))
    return eyebrow(f"{n} &middot; {title}")

def mark(h):   return f'<img src="assets/mark_white.png" style="height:{h}px;display:block">'
def lock(h=40):
    return (f'<div class="lockup" style="gap:12px"><img src="assets/mark_white.png" style="height:{h}px">'
            f'<div class="wm" style="font-size:{int(h*0.44)}px;letter-spacing:.02em">THIS SOMALIA '
            f'<span class="yr" style="font-weight:400">2026</span></div></div>')
def eyebrow(t, s=19): return f'<div class="eyebrow" style="font-size:{s}px">{t}</div>'
def h1(t, s=96, c="white"): return f'<div class="h1 {c}" style="font-size:{s}px">{t}</div>'
def body(t, s=24, w=760): return f'<div class="body" style="font-size:{s}px;max-width:{w}px">{t}</div>'
def rule(w=86):  return f'<div class="rule" style="height:5px;width:{w}px"></div>'
def cap(t, dark=False): return f'<div class="capt{" dark" if dark else ""}">{t}</div>'
def krows(rows, kw=210): return "".join(f'<div class="krow" style="grid-template-columns:{kw}px 1fr"><div class="kk">{k}</div><div class="kv">{v}</div></div>' for k, v in rows)
def lrows(rows): return "".join(f'<div class="lrow"><span class="num gold" style="font-size:19px">{i:02d}</span><div><div class="h2 white" style="font-size:28px">{t}</div><div class="body" style="font-size:20px;margin-top:5px">{d}</div></div></div>' for i, (t, d) in enumerate(rows, 1))
def card(title, txt, s=20): return f'<div class="card">{eyebrow(title,16)}<div class="body" style="font-size:{s}px;margin-top:14px;line-height:1.6">{txt}</div></div>'
def flat(src, w=None, h=None, c=""):
    st = f"width:{w}px" if w else f"height:{h}px"
    return f'<div><img src="{src}" class="flat" style="{st}"><div class="flatcap">{c}</div></div>'

def framed(src, c):
    return (f'<div style="position:absolute;left:880px;right:120px;top:50%;transform:translateY(-50%)">'
            f'<img src="{src}" class="flat" style="width:920px;border-radius:12px"><div class="flatcap">{c}</div></div>')

def divider(no, title, sub, img, gala=False, pale=False):
    page("night", f"""
<img class="full" src="{img}">
<div class="{'scrim-studio' if pale else 'scrim'}"></div>
<div style="position:absolute;left:120px;bottom:150px;right:120px">
  {eyebrow(no, 21)}
  <div class="{'serif gold' if gala else 'h1 white'}" style="font-size:{108 if gala else 116}px;margin-top:20px">{title}</div>
  <div style="display:flex;gap:40px;align-items:center;margin-top:30px">{rule(96)}{body(sub,25,960)}</div>
</div>""")

# ================================================================= 01 cover
page("night", f"""
<img class="full" src="{R%'stage'}">
<div class="scrim"></div>
<div style="position:absolute;left:120px;top:140px">{lock(64)}</div>
<div style="position:absolute;right:120px;top:160px;text-align:right">{eyebrow('Invest &middot; Develop &middot; Experience Somalia', 19)}</div>
<div style="position:absolute;left:120px;bottom:170px;right:120px">
  {eyebrow('Event Production Kit &middot; Edition 02', 21)}
  <div class="h1 white" style="font-size:156px;margin-top:26px;line-height:.92">Build the room<br>that opens<br><span class="gold">the country.</span></div>
  <div style="display:flex;gap:56px;align-items:flex-end;margin-top:54px">
    {rule(120)}
    <div class="body" style="font-size:26px">Somali Tourism &amp; Hospitality Investment Summit<br>2&ndash;3 December 2026 &middot; Amara Hotel, Mogadishu</div>
  </div>
</div>""", foot=False)

# ================================================================= 02 contents (filled at the end)
page("day weave", "%%TOC%%")

# ================================================================= 03 at a glance
STATS = [("2","event days","2&ndash;3 December"),("100&ndash;150","target delegates","invitation-led"),
         ("1+1","forum + gala","two distinct experiences"),("3","high-level panels","Day 1"),
         ("7","summit objectives","one mission"),("5","recognition themes","Day 2")]
page("day weave", f"""
<div class="rays white" style="left:50%;transform:translateX(-50%);bottom:-520px;width:2400px;height:1100px;opacity:.05"></div>
<div style="position:absolute;left:120px;top:110px">{sec('The summit, in one page')}
  {h1('A national platform.<br>Two distinct experiences.', 76)}</div>
<div style="position:absolute;left:120px;right:120px;top:400px;display:grid;grid-template-columns:repeat(3,1fr);gap:28px">
  {''.join(f'<div class="card"><div class="num gold" style="font-size:72px">{a}</div><div class="h2 white" style="font-size:28px;margin-top:14px">{b}</div><div class="body" style="font-size:21px;margin-top:6px">{c}</div></div>' for a,b,c in STATS)}
</div>
<div style="position:absolute;left:120px;right:120px;bottom:118px" class="band">
  <div>{eyebrow('Lead organisers', 16)}<div class="h2 white" style="font-size:30px;margin-top:10px">Maamuus Event Management &nbsp;&middot;&nbsp; Somali Institute of Tourism and Hospitality</div></div>
  <div style="text-align:right">{eyebrow('Venue', 16)}<div class="h2 sand" style="font-size:30px;margin-top:10px">Amara Hotel, Mogadishu</div></div>
</div>""")

# ================================================================= 04 the idea
page("day weave", f"""
<div class="arch" style="position:absolute;right:120px;top:110px;width:600px;height:810px"><img src="{A%'photo_coast_hero.jpg'}"></div>
<div class="rays white" style="left:-360px;bottom:-360px;width:1700px;height:850px;opacity:.07"></div>
<div style="position:absolute;left:120px;top:120px;width:1000px">
  {sec('The idea', 'The idea: The Open Arch')}
  <div class="h1 white" style="font-size:116px;margin:24px 0 30px;line-height:.95">The Open<br><span class="gold">Arch.</span></div>
  {rule(120)}<div style="height:28px"></div>
  {body('Your mark is already the right idea: an arch with the sun rising behind it. An arch is not a logo, it is a door. So in the room we stop printing it and start building it.', 27, 960)}
  <div style="height:24px"></div>
  {body('Every delegate walks <b>through</b> the arch: at the hotel front, at registration, into the pavilion, up to the stage. The ray fan becomes light, rising from behind every screen. Photography of Somalia is always framed inside the arch, so the country is what you see through the door.', 25, 960)}
  <div style="margin-top:44px;display:flex;gap:14px">
    <span class="pill" style="font-size:16px;padding:11px 22px">Walk through it</span>
    <span class="pill" style="font-size:16px;padding:11px 22px">Light, not pattern</span>
    <span class="pill" style="font-size:16px;padding:11px 22px">Somalia in the opening</span>
  </div>
</div>""")

# ================================================================= 05 devices, colour, type
SW = [("#06203E","Deep sea","navy base"),("#0E3D6B","Summit blue","lead"),("#1B6FA8","Day sea","gradient"),
      ("#E8BD63","Sun gold","highlight only"),("#EDE3D2","Coast sand","warmth"),("#FFFFFF","Paper","type")]
page("day weave", f"""
<div style="position:absolute;left:120px;top:100px">{sec('Identity in the room')}{h1('The three devices', 76)}</div>
<div style="position:absolute;left:120px;right:120px;top:300px;display:grid;grid-template-columns:repeat(3,1fr);gap:28px">
  <div class="card" style="padding:0;overflow:hidden;height:320px;position:relative">
    <div style="position:absolute;inset:0 0 50px;display:flex;align-items:center;justify-content:center">{mark(150)}</div>
    <div class="tag">01 &middot; The mark</div></div>
  <div class="card" style="padding:0;overflow:hidden;height:320px;position:relative">
    <div class="arch" style="position:absolute;left:50%;transform:translateX(-50%);top:30px;width:190px;height:230px"><img src="{A%'photo_sunset.jpg'}"></div>
    <div class="tag">02 &middot; The arch window</div></div>
  <div class="card" style="padding:0;overflow:hidden;height:320px;position:relative">
    <div class="rays white" style="left:50%;transform:translateX(-50%);bottom:-10px;width:620px;height:300px;opacity:.5"></div>
    <div class="tag">03 &middot; The ray fan as light</div></div>
</div>
<div style="position:absolute;left:120px;right:120px;top:670px;display:flex;gap:16px">
  {''.join(f'<div style="flex:1"><div style="height:76px;border-radius:10px;background:{h};border:1px solid rgba(255,255,255,.14)"></div><div class="h2 white" style="font-size:21px;margin-top:12px">{n}</div><div class="body" style="font-size:17px">{u} &middot; {h}</div></div>' for h,n,u in SW)}
</div>
<div style="position:absolute;left:120px;right:120px;bottom:110px;display:flex;gap:70px;align-items:flex-end">
  <div><div class="h1 white" style="font-size:54px">Archivo</div>{body('Headlines, numbers, wayfinding. Reads at 30 m.',19,430)}</div>
  <div><div class="serif gold" style="font-size:54px">Fraunces</div>{body('Gala night only: categories and honouree names.',19,430)}</div>
  <div><div class="h2 white" style="font-size:40px;font-family:Inter">Inter</div>{body('Body copy, agendas, badges, signage detail.',19,430)}</div>
</div>""")

# ================================================================= 06 two looks
page("day weave", f"""
<div style="position:absolute;left:120px;top:100px">{sec('Two looks, one summit', 'Two looks: Forum day, Gala night')}{h1('Day is the sea.<br>Night is the sun.', 72)}</div>
<div style="position:absolute;left:120px;right:120px;top:370px;display:flex;gap:30px;height:480px">
  <div style="flex:1;border-radius:16px;overflow:hidden;position:relative"><img src="{R%'stage'}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">
    <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,32,62,.85),rgba(6,32,62,.1) 45%,rgba(6,32,62,.85))"></div>
    <div style="position:absolute;left:44px;top:42px">{eyebrow('Day 01 &middot; Wednesday 2 December',16)}
      <div class="h1 white" style="font-size:64px;margin-top:16px">Investment Forum</div></div>
    <div style="position:absolute;left:44px;bottom:40px;right:44px">{body('Blue field, sand accents, white moulded chairs, daylight wash. Gold stays a thin line.',21,620)}</div>
  </div>
  <div style="flex:1;border-radius:16px;overflow:hidden;position:relative"><img src="{RG%'stage'}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">
    <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(4,10,20,.85),rgba(4,10,20,.1) 45%,rgba(4,10,20,.85))"></div>
    <div style="position:absolute;left:44px;top:42px">{eyebrow('Day 02 &middot; Thursday 3 December',16)}
      <div class="serif gold" style="font-size:66px;margin-top:14px;line-height:1.02">Awards Gala</div></div>
    <div style="position:absolute;left:44px;bottom:40px;right:44px">{body('Near-black room, gold chiavari, candlelight, a sunrise glow behind the screen. Gold becomes the material.',21,620)}</div>
  </div>
</div>
<div style="position:absolute;left:120px;right:120px;bottom:112px" class="band">
  <div class="body" style="font-size:21px">One rule keeps them one brand: the arch and the ray fan never change shape. Only the light changes.</div>
  <div class="eyebrow" style="font-size:16px">70 navy &middot; 20 blue &middot; 7 sand &middot; 3 gold</div>
</div>""")

# ================================================================= A  arrival
divider("Section A", "Arrival", "The first ninety seconds: the hotel front carries the mark, flags line the approach, and the desk already knows your name.", R%'tents')

page("day weave", f"""
<img class="right-img" src="{R%'registration'}">
<div style="position:absolute;left:120px;top:130px;width:740px">
  {sec('Arrival and registration')}
  {h1('Four lanes,<br>one door.', 78)}{rule(96)}<div style="height:26px"></div>
  {lrows([("VIP and institution","Protocol lane, hosted escort, no queue."),("Investor and operator","Badge, delegate pack, meeting scheduler."),("Technical and sector","Badge and programme."),("Media and support","Accreditation, shot list, photo call times.")])}
</div>
{cap('3D render &middot; registration desk 2.6 m, media wall 4.0 &times; 2.4 m, two teardrop flags 3.0 m', True)}""")

page("day weave", f"""
<div style="position:absolute;left:120px;top:100px">{sec('Arrival artwork', 'Media wall and flags')}{h1('Media wall and flags', 70)}</div>
<div style="position:absolute;left:120px;right:120px;top:300px;display:flex;gap:34px;align-items:flex-start">
  <div style="flex:0 0 540px;display:flex;flex-direction:column;gap:22px">
    {flat(T%'media_wall', 540, c='media_wall &middot; 4.0 &times; 2.4 m &middot; 150 dpi')}
    {flat(T%'desk_front', 540, c='desk_front &middot; registration desk')}
  </div>
  {flat(T%'flag', 190, c='flag &middot; 0.9 &times; 3.0 m')}
  <div style="flex:1;display:flex;flex-direction:column;gap:22px">
    {card('Artwork rules','Safe area 60 mm on every printed edge.<br>Logo never below 90 mm tall.<br>Nothing readable in the bottom 150 mm of a media wall: bodies block it.<br>CMYK at 150 dpi for print, RGB at native pixels for LED.')}
    {card('Flag placement','Two flags per approach, 4 m apart, mark side facing the arriving guest. Ballast plates, never pegs, on hotel paving.')}
  </div>
</div>""")

page("day weave", f"""
{framed(R%'wayfinding', '3D render &middot; three 0.8 &times; 2.1 m totems on gold plinths')}
<div style="position:absolute;left:120px;top:110px;width:700px">
  {sec('Wayfinding')}
  {h1('Signs that<br>say one thing.', 74)}{rule(96)}<div style="height:24px"></div>
  {body('Three freestanding totems: welcome and directions, today&rsquo;s programme, and the pavilion. Bilingual where a guest needs to act; English for the programme.', 22, 700)}
  <div style="display:flex;gap:18px;margin-top:34px">
    {flat(T%'totem_1', h=400, c='welcome')}{flat(T%'totem_2', h=400, c='programme')}{flat(T%'totem_3', h=400, c='pavilion')}
  </div>
</div>""")

page("day weave", f"""
{framed(R%'badges', '3D render &middot; badges on lanyards')}
<div style="position:absolute;left:120px;top:110px;width:700px">
  {sec('Badges and lanyards')}
  {h1('Read the role<br>from 5 metres.', 74)}{rule(96)}<div style="height:24px"></div>
  {body('Same badge for everyone; only the colour band changes. The name is the biggest thing on it. The QR on the band opens the meeting scheduler.', 22, 700)}
  <div style="display:flex;gap:16px;margin-top:34px">
    {''.join(flat(T%f'badge_{i}', 160, c=r) for i,r in enumerate(['VIP &middot; gold','Delegate &middot; blue','Media &middot; sand','Crew &middot; white'],1))}
  </div>
  <div class="flatcap" style="margin-top:16px">105 &times; 148 mm, 300 gsm, matt lamination &middot; navy lanyard 20 mm, gold mark repeat</div>
</div>""")

# ================================================================= B  pavilion
divider("Section B", "The Opportunity Pavilion", "Not a booth. A 6 &times; 4 m island with the arch built into its feature wall, a lightbox totem and a ring banner you can find from the far end of the hall.", R%'booth', pale=True)

KIT = [("Platform","6.0 &times; 4.0 m, 100 mm raised, navy finish, gold LED edge"),
       ("Feature wall","3.4 &times; 3.0 m, printed fabric in frame, arch photograph"),
       ("Side wall","2.2 &times; 3.0 m, the six opportunity areas"),
       ("Totem","0.7 &times; 3.6 m lightbox, lit from inside, two faces"),
       ("Ring banner","&Oslash; 3.2 m, 0.7 m deep, hung at 3.25 m"),
       ("Counter","1.05 &times; 1.05 m, printed front, sand top"),
       ("Furniture","2 navy bar stools, brochure rail, lockable store"),
       ("Power","4 &times; 13 A sockets, 1 data drop, track spots")]
page("day weave", f"""
<div style="position:absolute;left:120px;top:100px">{sec('Pavilion plan', 'The Opportunity Pavilion: plan')}{h1('6 &times; 4 m island', 76)}</div>
<div style="position:absolute;left:120px;top:300px;width:860px;height:620px" class="plan">
  <svg viewBox="0 0 860 620" width="860" height="620" font-family="Archivo">
    <line x1="70" y1="60" x2="790" y2="60" stroke="#E8BD63"/><text x="430" y="48" fill="#E8BD63" font-size="17" text-anchor="middle">6.0 m</text>
    <line x1="40" y1="90" x2="40" y2="570" stroke="#E8BD63"/><text x="28" y="330" fill="#E8BD63" font-size="17" text-anchor="middle" transform="rotate(-90 28 330)">4.0 m</text>
    <rect x="70" y="90" width="720" height="480" fill="rgba(255,255,255,.05)" stroke="rgba(255,255,255,.4)" stroke-width="2"/>
    <rect x="70" y="570" width="720" height="5" fill="#E8BD63"/>
    <rect x="106" y="96" width="410" height="36" fill="#0E3D6B" stroke="#E8BD63" stroke-width="2"/>
    <text x="311" y="120" fill="#fff" font-size="16" text-anchor="middle">FEATURE WALL 3.4 m</text>
    <rect x="70" y="96" width="36" height="276" fill="#0E3D6B" stroke="#E8BD63" stroke-width="2"/>
    <text x="88" y="234" fill="#fff" font-size="15" text-anchor="middle" transform="rotate(-90 88 234)">SIDE WALL 2.2 m</text>
    <rect x="676" y="114" width="84" height="84" fill="#1B6FA8" stroke="#E8BD63" stroke-width="2"/>
    <text x="718" y="222" fill="#E8BD63" font-size="15" text-anchor="middle">TOTEM</text>
    <circle cx="478" cy="330" r="192" fill="none" stroke="#E8BD63" stroke-width="2" stroke-dasharray="9 9"/>
    <text x="478" y="300" fill="#E8BD63" font-size="15" text-anchor="middle">RING BANNER &#8960; 3.2 m (overhead)</text>
    <rect x="478" y="440" width="126" height="72" fill="#0E3D6B" stroke="#E8BD63" stroke-width="2"/>
    <text x="541" y="482" fill="#fff" font-size="15" text-anchor="middle">COUNTER</text>
    <circle cx="370" cy="360" r="20" fill="none" stroke="#fff" stroke-width="2"/><circle cx="442" cy="350" r="20" fill="none" stroke="#fff" stroke-width="2"/>
    <text x="430" y="604" fill="rgba(255,255,255,.75)" font-size="15" text-anchor="middle">OPEN ON THREE SIDES &middot; AISLE FRONT</text>
  </svg>
</div>
<div style="position:absolute;right:120px;top:300px;width:760px">
  {krows(KIT, 190)}
  <div class="body" style="font-size:18px;margin-top:18px;opacity:.72">A proposal, not a confirmed allocation. Confirm the hall grid and rigging points with Amara Hotel before build.</div>
</div>""")

page("night", f"""
<img class="full" src="{R%'booth'}">
<div class="scrim-studio"></div>
<div style="position:absolute;left:120px;top:130px;width:680px">{sec('The Opportunity Pavilion', 'Pavilion render')}
  {h1('Walk<br>through it.', 92)}{rule(96)}<div style="height:26px"></div>
  {body('Three open sides and one closed corner for storage. The arch in the feature wall shows the coast, so the stand frames the country instead of describing it.',24,620)}</div>
{cap('3D render &middot; island pavilion, studio light')}""")

page("day weave", f"""
<div style="position:absolute;left:120px;top:100px">{sec('Pavilion artwork, flat')}{h1('Printed at size', 66)}</div>
<div style="position:absolute;left:120px;right:120px;top:290px;display:flex;gap:28px;align-items:flex-start">
  {flat(T%'island_wall', h=430, c='island_wall &middot; 3.42 &times; 3.0 m')}
  {flat(T%'island_side', h=430, c='island_side &middot; 2.2 &times; 3.0 m')}
  {flat(T%'tower', h=430, c='tower &middot; 0.7 &times; 3.6 m')}
  <div style="flex:1;display:flex;flex-direction:column;gap:20px">
    {flat(T%'counter', 200, c='counter &middot; 1.05 m')}
    {card('Build notes','Fabric with silicone edge, tensioned in frame: no visible fixings. Keep tower artwork above 55% brightness or it reads grey when lit.', 19)}
  </div>
</div>
<div style="position:absolute;left:120px;right:120px;bottom:120px">{flat(T%'ring', 1680, c='ring &middot; 10.0 m around &times; 0.7 m &middot; four lockups, one always faces you')}</div>""")

page("night", f"""
<img class="full" src="{R%'expo_street'}">
<div class="scrim"></div>
<div style="position:absolute;left:120px;top:110px">{sec('The expo street')}
  {h1('Partner stands,<br>one street.', 72)}
  <div style="margin-top:26px">{body('The summit stand leads the row. Partner shells get a sand default and a navy name board, so the street reads as one summit even before partners add their own artwork. The hotel front carries the banners behind.',23,760)}</div></div>
{cap('3D render &middot; shell-scheme row under pagoda tents, Amara forecourt')}""")

page("day weave", f"""
<div style="position:absolute;left:120px;top:100px">{sec('Shell stands 3 &times; 2 m', 'Partner shell stand 3&times;2')}{h1('3 &times; 2 m shell stands', 66)}</div>
<div style="position:absolute;left:120px;right:120px;top:290px;display:flex;gap:30px;align-items:flex-start">
  <div style="flex:0 0 560px;display:flex;flex-direction:column;gap:20px">
    {flat(T%'booth_back', 560, c='summit stand &middot; back 2.95 &times; 2.40 m, three 95 cm panels')}
    {flat(T%'fascia', 560, c='fascia &middot; 2.95 &times; 0.20 m')}
  </div>
  <div style="flex:0 0 470px;display:flex;flex-direction:column;gap:20px">
    {flat(T%'neutral_back', 470, c='partner default &middot; sand, artwork area marked')}
    {flat(T%'neutral_fascia', 470, c='partner fascia &middot; name in white on navy')}
  </div>
  <div style="flex:1">
    {krows([("Panels","95 cm module, 240 cm high"),("Fascia","295 &times; 20 cm"),("Frame","aluminium octanorm"),("Included","counter, 2 stools, 2 spots, socket, carpet"),("Rule","nothing readable crosses a panel joint")],120)}
  </div>
</div>""")

# ================================================================= C  outdoor
divider("Section C", "Outdoor", "Pagoda tents for arrival, coffee and the showcase, set against the hotel arcade: the building already speaks in arches.", R%'tents')

page("day weave", f"""
<img class="right-img" src="{R%'tents'}">
<div style="position:absolute;left:120px;top:130px;width:740px">
  {sec('Tents and forecourt', 'Outdoor and tents')}
  {h1('Shade that<br>carries the mark.', 68)}{rule(96)}<div style="height:24px"></div>
  {krows([("Tent","3 &times; 3 m and 5 &times; 5 m pagoda"),("Valance","printed eave, every side"),("Flags","teardrop 3.0 m along the carpet"),("Facade","vertical banners on the arcade piers"),("Floor","carpet run, cable ramps at crossings"),("Weather","ballast on all legs; wind plan signed")],170)}
  <div style="display:flex;gap:18px;margin-top:26px;align-items:flex-start">
    {flat(T%'facade', 470, c='facade &middot; arcade with pier banners')}
    {flat(T%'valance', 250, c='valance &middot; 2.4 m per side')}
  </div>
</div>
{cap('3D render &middot; pagoda run on the forecourt, daylight', True)}""")

# ================================================================= D  forum stage
divider("Section D", "Forum stage", "Day 1 is a working stage: a wide screen that stays readable from the back row, two portrait flanks for the brand, nothing on the deck that competes with the panel.", R%'stage')

page("night", f"""
<img class="full" src="{R%'stage'}">
<div class="scrim-top"></div>
<div style="position:absolute;left:120px;top:110px">{sec('Forum stage')}{h1('Wednesday, 08:00&ndash;17:15', 64)}</div>
{cap('3D render &middot; 8 &times; 3 m LED, two 1.5 &times; 3 m flanks, 0.8 m deck')}""")

CALL = [(1120,250,"01","8 &times; 3 m LED wall, 3.9 mm pitch"),(960,310,"02","1.5 &times; 3 m portrait flanks"),
        (700,170,"03","Goal-post truss, 13 m span"),(1180,560,"04","0.8 m deck, gold edge strip"),
        (650,650,"05","Lectern with printed front"),(1150,800,"06","Theatre rows, 1.05 m pitch")]
page("night", f"""
<img class="full" src="{R%'stage'}" style="opacity:.6">
<div style="position:absolute;left:120px;top:110px">{sec('Stage anatomy')}{h1('What is in the rig', 60)}</div>
{''.join(f'<div class="callout" style="left:{x}px;top:{y}px"><span class="cnum">{n}</span><span class="ctxt">{t}</span></div>' for x,y,n,t in CALL)}""")

page("day weave", f"""
<div style="position:absolute;left:120px;top:100px">{sec('Forum screen content')}{h1('What the screens say', 66)}</div>
<div style="position:absolute;left:120px;top:290px">{flat(T%'led_main', 980, c='led_main &middot; 8 &times; 3 m &middot; 3200 &times; 1200 px &middot; opening slide')}</div>
<div style="position:absolute;right:120px;top:290px;width:640px">{card('Screen rules','Smallest text is 1/20 of screen height. Titles change at breaks, never mid-session. The holding slide returns within 10 seconds of a speaker leaving. No deck accepted after 18:00 the night before.', 19)}</div>
<div style="position:absolute;left:120px;bottom:110px;display:flex;gap:26px;align-items:flex-end">
  {flat(T%'led_side', h=215, c='led_side &middot; 1.5 &times; 3 m')}
  {flat(T%'confidence', h=215, c='confidence &middot; session, countdown')}
  {flat(T%'podium', h=215, c='podium &middot; 0.75 &times; 1.15 m')}
</div>""")

page("day weave", f"""
<div style="position:absolute;left:120px;top:90px">{sec('Run of show on screen')}{h1('Four states, all day', 62)}</div>
<div style="position:absolute;left:50%;transform:translateX(-50%);top:250px;display:grid;grid-template-columns:580px 580px;gap:26px 40px">
  {flat(F%'scr_holding', 580, c='01 &middot; Holding: doors, breaks between sessions')}
  {flat(F%'scr_speaker', 580, c='02 &middot; Speaker: title, name, role, arch portrait')}
  {flat(F%'scr_break', 580, c='03 &middot; Break: what is next and when')}
  {flat(F%'scr_winner', 580, c='04 &middot; Gala honouree: category, name, organisation')}
</div>""")

AV = [("Screens","8 &times; 3 m main LED, 2 portrait flanks, confidence and comfort monitors"),
      ("Audio","Line array L/R, front fill, 6 handheld, 4 lapel, 2 lectern goosenecks"),
      ("Control","FOH rear centre, 4-input switcher, audio desk, comms to stage and desk"),
      ("Lighting","Front wash on the panel, two keys at the lectern, side-wall uplights"),
      ("Record","2 cameras, clean programme feed, isolated audio for the report"),
      ("Power","Separate circuits for audio, video, light; UPS on switcher and record")]
page("day weave", f"""
{framed(R%'av_rig', '3D render &middot; control position in front of the LED wall')}
<div style="position:absolute;left:120px;top:120px;width:700px">
  {sec('AV and technical')}{h1('The rig behind<br>the dialogue', 64)}{rule(96)}<div style="height:22px"></div>
  {krows(AV, 150)}
  <div class="body" style="font-size:18px;margin-top:16px;opacity:.72">A standard specification for a 150-seat ballroom. Final counts follow the venue walk-through.</div>
</div>""")

# ================================================================= E  gala
divider("Section E", "Awards Gala", "Day 2 turns the room over: the sea becomes night, the sun becomes gold, and the arch is lit from behind for the walk to the stage.", RG%'stage', gala=True)

page("night", f"""
<img class="full" src="{RG%'stage'}">
<div class="scrim-top"></div>
<div style="position:absolute;left:120px;top:110px">{sec('Awards gala stage')}
  <div class="serif gold" style="font-size:76px;margin-top:18px">Thursday, 17:30&ndash;21:30</div></div>
{cap('3D render &middot; same rig, re-dressed: gold chiavari, warm wash, sunrise glow behind the screen')}""")

page("night", f"""
<img class="full" src="{RG%'banquet'}">
<div class="scrim-top"></div>
<div style="position:absolute;left:120px;top:110px">{sec('Gala banquet')}
  <div class="serif gold" style="font-size:74px;margin-top:16px">Dinner, then recognition</div>
  <div style="margin-top:24px">{body('Round tables of ten, navy linen and a gold runner. Tall slim centrepieces and low candles keep every sightline open. Honourees sit at the two front tables, so the walk to the stage is short and seen.',23,820)}</div></div>
{cap('3D render &middot; banquet for about 150 covers, gold wall washers')}""")

page("night", f"""
<img class="full" src="{RG%'trophy'}">
<div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(4,8,14,.9) 0%,rgba(4,8,14,.55) 34%,transparent 60%)"></div>
<div style="position:absolute;left:120px;top:130px;width:620px">{sec('The award')}
  <div class="serif gold" style="font-size:80px;margin-top:16px;line-height:1">The arch,<br>in your hands.</div>
  <div style="height:30px"></div>
  {body('Solid brass arch, 300 mm tall, the mark engraved through the face. A navy plinth carries the category in gold. Five categories, one form; only the plate changes.', 23, 600)}
  <div style="margin-top:30px">{flat(T%'trophy_plate', 420, c='plate &middot; 216 &times; 70 mm, gold on navy')}</div>
</div>
{cap('3D render &middot; award, three sizes shown')}""")

page("night", f"""
<div style="position:absolute;left:120px;top:100px">{sec('Gala screens and lounge')}
  <div class="serif gold" style="font-size:66px;margin-top:14px">Gold is the material</div></div>
<div style="position:absolute;left:120px;right:120px;top:260px;display:flex;gap:28px;align-items:flex-start">
  <div style="flex:0 0 1000px;display:flex;flex-direction:column;gap:20px">
    {flat(TG%'led_main', 840, c='led_main, gala &middot; 8 &times; 3 m')}
    <div style="display:flex;gap:24px">{flat(RG%'vip', 500, c='3D render &middot; honouree lounge')}{flat(TG%'media_wall', 300, c='media_wall, gala')}</div>
  </div>
  <div style="flex:1;display:flex;flex-direction:column;gap:22px">
    {flat(TG%'confidence', 600, c='category card &middot; one per award')}
    {card('Recognition themes','Sector Leadership<br>Hospitality Excellence<br>Tourism Enterprise<br>Innovation &amp; Visibility<br>Emerging Talent &amp; Skills<div style="font-size:16px;opacity:.65;margin-top:10px">Final categories and names confirmed by the organisers.</div>', 20)}
  </div>
</div>""")

page("day weave", f"""
{framed(R%'seating', '3D render &middot; gala chiavari, forum chair, lounge armchair, side table')}
<div style="position:absolute;left:120px;top:130px;width:700px">
  {sec('Seating families')}{h1('Three chairs,<br>three jobs.', 68)}{rule(96)}<div style="height:22px"></div>
  {lrows([("Forum: moulded modern, sand","Theatre rows, 1.05 m pitch, gold legs. Light, stackable, quiet to move."),("Gala: chiavari, gold","Round tables of ten, white seat pad. The only furniture allowed to shine."),("Pavilion: bar stool, navy","Counter height, no backs, so the stand stays open.")])}
  <div style="height:16px"></div>
  {body('Lounge: sand armchairs with navy cushions in the forum, navy sofas with gold cushions at the gala. Same frames, different dress.',21,700)}
</div>""")

# ================================================================= print & digital
page("day weave", f"""
<div style="position:absolute;left:120px;top:100px">{sec('Print and social')}{h1('Same door, every format', 66)}</div>
<div style="position:absolute;left:120px;right:120px;top:290px;display:flex;gap:30px;align-items:flex-start">
  {flat(F%'prog_cover', h=600, c='programme A5 &middot; cover')}
  {flat(F%'prog_inside', h=600, c='programme &middot; Day 1 agenda')}
  {flat(F%'social_1', h=480, c='social 4:5 &middot; forum')}
  {flat(F%'social_2', h=480, c='social 4:5 &middot; gala')}
</div>""")

# ================================================================= build plan
PLAN = [("D&minus;30","Design freeze","Artwork signed, print files released, rigging points confirmed with the venue."),
        ("D&minus;7","Print and pre-build","All panels printed and checked; pavilion dry-built in the workshop."),
        ("D&minus;2","Load-in","Rigging, truss, LED, power. Floor marked for every stand before anything stands up."),
        ("D&minus;1","Dress and test","Artwork on, full AV test, all slides loaded, a complete run of Day 1 with live mics."),
        ("D1 06:00","Pre-doors","Lights to level, screens on holding, desks staffed, ramps checked, bins empty."),
        ("D1 17:15","Turnover","Forum out, gala in: chairs changed, tables set, light re-focused, screens to the gala set."),
        ("D2 21:30","Close and load-out","Photograph every set before strike. Archive artwork for the next edition.")]
CHECK = ["Every cable crossing ramped","Fire exits clear and lit","Spare mics charged on the desk",
         "Holding slide on all screens","Water on stage, not on the deck edge","Registration list printed as backup"]
page("day weave", f"""
<div style="position:absolute;left:120px;top:100px">{sec('Build plan', 'Build plan and run of show')}{h1('Brief to load-out', 68)}</div>
<div style="position:absolute;left:120px;top:280px;width:1100px">
  {''.join(f'<div class="prow"><div class="pt">{a}</div><div><div class="h2 white" style="font-size:26px">{b}</div><div class="body" style="font-size:20px;margin-top:4px">{c}</div></div></div>' for a,b,c in PLAN)}
</div>
<div style="position:absolute;right:120px;top:280px;width:520px" class="card">
  {eyebrow('Pre-doors checklist',16)}
  <div style="margin-top:16px">{''.join(f'<div class="check"><span class="box"></span><span>{c}</span></div>' for c in CHECK)}</div>
</div>""")

# ================================================================= closing
TOC.append(("", "Contacts", len(P) + 1))
page("night", f"""
<div style="position:absolute;left:50%;bottom:-420px;transform:translateX(-50%);width:2200px;height:1200px;border-radius:50%;
  background:radial-gradient(closest-side,rgba(232,189,99,.30),rgba(232,189,99,.08) 55%,transparent 72%)"></div>
<div class="rays white" style="left:50%;transform:translateX(-50%);bottom:-300px;width:2200px;height:1000px;opacity:.06"></div>
<div style="position:absolute;left:0;right:0;top:170px;text-align:center">
  {mark(140).replace('display:block','display:inline-block')}
  <div class="h1 white" style="font-size:108px;margin-top:46px;line-height:.98">Invest in possibility.<br><span class="gold">Build Somalia&rsquo;s future.</span></div>
  <div style="display:flex;justify-content:center;margin-top:40px">{rule(140)}</div>
</div>
<div style="position:absolute;left:120px;right:120px;bottom:150px;display:flex;justify-content:space-between;align-items:flex-end">
  <div>{eyebrow('The gathering',16)}<div class="h2 white" style="font-size:32px;margin-top:12px">2&ndash;3 December 2026<br>Amara Hotel, Mogadishu</div></div>
  <div style="text-align:center">{eyebrow('Joint lead organisers',16)}<div class="h2 white" style="font-size:28px;margin-top:12px">Maamuus Event Management<br>Somali Institute of Tourism &amp; Hospitality</div></div>
  <div style="text-align:right">{eyebrow('Production',16)}<div class="h2 sand" style="font-size:28px;margin-top:12px">Event Production Kit<br>Edition 02 &middot; December 2026</div></div>
</div>""", foot=False)

# ================================================================= contents
half = (len(TOC) + 1) // 2
def toc_col(items):
    return "".join(f'<div class="trow"><span class="num gold" style="font-size:18px">{n}</span><span class="tt">{t}</span>'
                   f'<span class="num gold" style="font-size:18px;text-align:right">{p:02d}</span></div>' for n, t, p in items)
cls, _, ft = P[1]
P[1] = (cls, f"""
<div class="rays white" style="left:-420px;bottom:-420px;width:1800px;height:900px;opacity:.05"></div>
<div style="position:absolute;left:120px;top:110px">{eyebrow('Contents')}{h1('What is in this kit', 80)}</div>
<div style="position:absolute;left:120px;right:120px;top:270px;display:flex;gap:110px">
  <div style="flex:1">{toc_col(TOC[:half])}</div><div style="flex:1">{toc_col(TOC[half:])}</div>
</div>""", ft)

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
.capt{position:absolute;right:120px;bottom:92px;font:400 17px/1.35 "Inter",sans-serif;color:rgba(255,255,255,.86);
  letter-spacing:.02em;text-align:right;max-width:700px;background:rgba(4,16,32,.8);padding:10px 18px;border-radius:8px}
.capt.dark{background:rgba(4,16,32,.8);padding:10px 18px;border-radius:8px}
.card{background:rgba(255,255,255,.055);border:1px solid rgba(255,255,255,.13);border-radius:14px;padding:26px 28px}
.tag{position:absolute;left:0;right:0;bottom:0;padding:16px 22px;font:600 15px/1 "Archivo",sans-serif;
  letter-spacing:.16em;text-transform:uppercase;color:var(--gold);background:rgba(4,16,32,.55)}
.band{display:flex;justify-content:space-between;align-items:flex-end;border-top:1px solid rgba(255,255,255,.18);padding-top:24px}
.trow{display:grid;grid-template-columns:44px 1fr 44px;align-items:center;gap:18px;padding:9px 0;border-bottom:1px solid rgba(255,255,255,.13)}
.trow .tt{font:600 23px/1.2 "Archivo",sans-serif;color:#fff}
.lrow{display:flex;gap:20px;align-items:flex-start;padding:17px 0;border-bottom:1px solid rgba(255,255,255,.13)}
.krow{display:grid;gap:20px;padding:13px 0;border-bottom:1px solid rgba(255,255,255,.12)}
.kk{font:600 17px/1.3 "Archivo",sans-serif;letter-spacing:.1em;text-transform:uppercase;color:var(--gold)}
.kv{font:400 20px/1.4 "Inter",sans-serif;color:rgba(255,255,255,.88)}
.prow{display:grid;grid-template-columns:150px 1fr;gap:26px;padding:14px 0;border-bottom:1px solid rgba(255,255,255,.12)}
.pt{font:700 22px/1.2 "Archivo",sans-serif;color:var(--gold);font-variant-numeric:tabular-nums}
.check{display:flex;gap:14px;align-items:center;padding:13px 0;font:400 20px/1.3 "Inter",sans-serif;color:rgba(255,255,255,.88)}
.check .box{width:20px;height:20px;border:1.5px solid var(--gold);border-radius:4px;flex:0 0 auto}
.flat{border-radius:8px;box-shadow:0 10px 36px rgba(0,0,0,.38);display:block}
.flatcap{font:400 16px/1.35 "Inter",sans-serif;color:rgba(255,255,255,.7);margin-top:10px;letter-spacing:.01em}
.plan{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.13);border-radius:14px}
.callout{position:absolute;display:flex;align-items:center;gap:12px}
.callout .cnum{width:40px;height:40px;border-radius:50%;background:var(--gold);color:#06203E;font:800 17px/40px "Archivo",sans-serif;text-align:center;flex:0 0 auto}
.callout .ctxt{font:600 19px/1.25 "Archivo",sans-serif;color:#fff;background:rgba(4,16,32,.82);padding:10px 18px;border-radius:99px;white-space:nowrap}
.pfoot{position:absolute;left:120px;right:120px;bottom:44px;display:flex;justify-content:space-between;
  align-items:center;font:400 15px/1 "Inter",sans-serif;color:rgba(255,255,255,.6);letter-spacing:.04em}
</style>
"""
out = ['<!doctype html><meta charset="utf-8"><title>THIS Somalia 2026 — Event Production Kit</title>', CSS]
for i, (cls, b, foot) in enumerate(P, 1):
    f = (f'<div class="pfoot"><span>THIS Somalia 2026 &middot; Event Production Kit</span><span>{i:02d} / {len(P)}</span></div>') if foot else ""
    out.append(f'<section class="{cls}">{b}{f}</section>')
open(os.path.join(W, "deck.html"), "w").write("\n".join(out))
print("pages:", len(P))
