"""Brand style for the event kit, read from kit.json. Every script sets KIT_JSON and KIT_WORK before importing this.

Gives: colour constants, CSS, and the shared HTML components (background motif, glow line, contact bar, pills, arrow rows).
"""
import json, os

KIT = json.load(open(os.environ["KIT_JSON"]))
WORK = os.path.abspath(os.environ["KIT_WORK"])
A = "file://" + os.path.join(WORK, "assets") + "/"

C = KIT["colors"]
RED = C["primary"]                      # main brand colour (named RED for history; any hue works)
DEEP = C.get("deep", RED)
SIGNAL = C.get("signal", RED)
BLACK = C.get("dark", "#0E0E10")
INK = C.get("ink", "#1A1A1C")
GREY = C.get("light", "#F2F1F1")
GOLD = C.get("accent", "#C9A24A")
SOFT = C.get("soft", "#FF8A93")        # light tint of primary, readable on dark (eyebrows, script words)
F = KIT.get("fonts", {})
HEAD, BODY, SCRIPT = F.get("head", "Sora"), F.get("body", "Inter"), F.get("script", "Great Vibes")
MOTIF = KIT.get("motif", "ripple")
CT = KIT.get("contact", {})
NAME = KIT["name"]


def _mix(h, t, k):
    a = [int(h[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(t[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * k):02X}" for x, y in zip(a, b))


MID = _mix(RED, BLACK, 0.35)
CSS = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:'{BODY}',sans-serif;color:{INK};-webkit-font-smoothing:antialiased}}
.h{{font-family:'{HEAD}',sans-serif;font-weight:800;letter-spacing:-0.035em;line-height:.98}}
.s{{font-family:'{HEAD}',sans-serif;font-weight:600;letter-spacing:-0.01em}}
.script{{font-family:'{SCRIPT}',cursive;font-weight:400;letter-spacing:0}}
.eyebrow{{font-family:'{BODY}';font-weight:600;letter-spacing:.28em;text-transform:uppercase;font-size:15px}}
.light{{background:#fff}}
.night{{background:radial-gradient(120% 120% at 88% 8%, {SIGNAL} 0%, {MID} 26%, {_mix(RED, BLACK, .7)} 52%, {BLACK} 78%)}}
.redp{{background:linear-gradient(155deg,{_mix(RED, '#FFFFFF', .06)} 0%,{RED} 45%,{_mix(RED, BLACK, .18)} 100%)}}
.bar{{background:linear-gradient(90deg,{_mix(RED, '#FFFFFF', .05)} 0%,{RED} 34%,{_mix(RED, BLACK, .75)} 70%,{BLACK} 100%)}}
.grad{{background:linear-gradient(90deg,{RED} 0%,{BLACK} 100%)}}
"""


def ripple(cx="72%", cy="45%", step=46, op=1.0, dark=False):
    """Background motif. 'ripple' = soft concentric rings; 'plain' = nothing (clean brands)."""
    if MOTIF == "plain":
        return ""
    if dark:
        c1, c2 = "rgba(255,255,255,0)", "rgba(255,255,255,.045)"
    else:
        c1, c2 = "rgba(255,255,255,1)", "rgba(232,231,231,1)"
    return (f'<div style="position:absolute;inset:0;opacity:{op};background:repeating-radial-gradient(circle at {cx} {cy},'
            f'{c1} 0,{c1} {step*0.30:.0f}px,{c2} {step*0.62:.0f}px,{c1} {step:.0f}px);filter:blur({step*0.16:.1f}px)"></div>'
            + ('' if dark else f'<div style="position:absolute;inset:0;background:radial-gradient(ellipse at {cx} {cy},rgba(255,255,255,0) 20%,rgba(255,255,255,.85) 90%)"></div>'))


def glow_swirl(x=-200, y=300, w=1400, op=.55):
    r, g, b = (int(SIGNAL[i:i + 2], 16) for i in (1, 3, 5))
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{w*0.45:.0f}px;border-radius:50%;'
            f'border-top:3px solid rgba({min(255,r+40)},{min(255,g+50)},{min(255,b+60)},{op});filter:blur(1.5px);transform:rotate(-8deg);box-shadow:0 -14px 40px -12px rgba({r},{g},{b},{op*0.8})"></div>')


GLOBE = '<svg viewBox="0 0 24 24" width="60%" height="60%" fill="none" stroke="{c}" stroke-width="1.6"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.2 3 14.8 0 18M12 3c-3 3.2-3 14.8 0 18"/></svg>'
CHAT = '<svg viewBox="0 0 24 24" width="58%" height="58%" fill="none" stroke="{c}" stroke-width="1.7"><path d="M4.5 19.5l1.2-3.6A8 8 0 1 1 8.3 18.6z"/></svg>'
ARROW = '<svg viewBox="0 0 24 24" width="55%" height="55%" fill="none" stroke="{c}" stroke-width="2.2" stroke-linecap="round"><path d="M5 12h13M13 6l6 6-6 6"/></svg>'


def icon(svg, size, bg="#fff", fg=None):
    return f'<span style="display:inline-flex;align-items:center;justify-content:center;width:{size}px;height:{size}px;border-radius:50%;background:{bg};flex:none">{svg.format(c=fg or RED)}</span>'


def contact_bar(w=1100, h=None, radius=None):
    """Gradient bar that closes posts and pages: wordmark, social + website, phone."""
    h = h or round(w * 0.135); r = radius if radius is not None else round(h * 0.17); f = h / 148
    return (f'<div class="bar" style="width:{w}px;height:{h}px;border-radius:{r}px;display:flex;align-items:center;padding:0 {44*f:.0f}px;gap:{38*f:.0f}px;color:#fff">'
            f'<img src="{A}wordmark_white.png" style="height:{50*f:.0f}px;max-width:{w*0.3:.0f}px;object-fit:contain">'
            f'<div style="flex:1"></div>'
            f'<div style="display:flex;align-items:center;gap:{14*f:.0f}px">{icon(GLOBE, round(58*f))}<div style="font:700 {20*f:.1f}px/1.15 {BODY}">{CT.get("handle","")}<br>{CT.get("website","")}</div></div>'
            f'<div style="display:flex;align-items:center;gap:{14*f:.0f}px">{icon(CHAT, round(58*f))}<div style="font:700 {20*f:.1f}px/1.15 {BODY}">Talk to us<br>{CT.get("phone","")}</div></div></div>')


def pill(text, size=20, col="#fff", border=None, fill=None):
    b = border or col
    return (f'<span style="display:inline-flex;align-items:center;gap:{size*0.6:.0f}px;border:{max(1.5,size*0.09):.1f}px solid {b};border-radius:{size*0.5:.0f}px;'
            f'padding:{size*0.55:.0f}px {size*1.1:.0f}px;font:700 {size}px {BODY};letter-spacing:.06em;text-transform:uppercase;color:{col};background:{fill or "transparent"}">{text} '
            f'<svg width="{size*0.7:.0f}" height="{size*0.7:.0f}" viewBox="0 0 24 24" fill="none" stroke="{col}" stroke-width="3"><path d="M8 4l8 8-8 8"/></svg></span>')


def arrow_row(text, size=22, w=None):
    return (f'<div style="display:flex;align-items:center;gap:{size*0.7:.0f}px;border:2px solid rgba(255,255,255,.92);border-radius:{size*1.4:.0f}px;'
            f'padding:{size*0.45:.0f}px {size*0.7:.0f}px;{f"width:{w}px;" if w else ""}color:#fff;font:700 {size}px {BODY}">'
            f'{icon(ARROW, round(size*1.55), "#fff", RED)}<span>{text}</span></div>')


def tent_glow(h=500, op=1):
    """The brand symbol in white with a soft glow (name kept from the first brand: works for any symbol)."""
    return f'<img src="{A}symbol_white.png" style="height:{h}px;opacity:{op};filter:drop-shadow(0 0 40px {SIGNAL}88)">'


def esc(t):
    return str(t).replace("&", "&amp;")
