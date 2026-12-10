# SevenOS Gallery — Studio Branding reel (1080x1920, 30 fps). Generates index.html + compositions/*.html.
#   .venv/bin/python Projects/sevenos-branding-reel/tools/build.py
# Master timeline = the owner's Tamil voice-over, placed at 0.40 s after removing the read-out delivery directions
# (source 0–20.60 s, digital silence at the cut). Every time below is video time = source time − 20.20.
# Screens are the owner's real SevenOS Gallery screenshots (tools/prep_plates.py); nothing in the UI is redrawn.
import os, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOTAL = 45.6
W, H = 1080, 1920
CREAM, INK, PURPLE, LILAC, GOLD = "#F7F3EC", "#0B0A12", "#6B4FD8", "#A994FF", "#D9B27A"
SERIF = '"Serif Italic"'

FONTS = """
@font-face { font-family: "Inter"; src: url("assets/fonts/Inter-Variable.ttf") format("truetype"); font-weight: 100 900; }
@font-face { font-family: "Serif Italic"; src: url("assets/fonts/NotoSerifDisplay-Italic.ttf") format("truetype"); font-style: normal; font-weight: 400; }
"""

BASE_CSS = f"""
#root {{ position: absolute; inset: 0; overflow: hidden; font-family: "Inter", sans-serif; color: {CREAM}; }}
#root .abs {{ position: absolute; }}
#root .cap {{ position: absolute; left: 90px; width: 900px; text-align: center; }}
#root .sm {{ font-family: {SERIF}; font-size: 56px; line-height: 1.1; color: rgba(247,243,236,0.82); white-space: nowrap; }}
#root .bg {{ font-weight: 900; font-size: 86px; line-height: 1; letter-spacing: -0.03em; text-transform: uppercase; white-space: nowrap; }}
#root .mask {{ overflow: hidden; padding: 6px 0 10px; }}
#root .lil {{ color: {LILAC}; }}
#root .gold {{ color: {GOLD}; }}
#root .grad {{ background: linear-gradient(90deg, {LILAC}, #E9DFFF 50%, {GOLD}); -webkit-background-clip: text; background-clip: text; color: transparent; }}
#root .cam {{ position: absolute; left: 0; top: 0; transform-origin: 0 0; }}
#root .plate {{ position: absolute; left: 0; top: 0; display: block; }}
#root .hl {{ position: absolute; border: 8px solid {LILAC}; border-radius: 26px; box-shadow: 0 0 0 4px rgba(107,79,216,0.35), 0 0 60px rgba(169,148,255,0.55); opacity: 0; }}
#root .tap {{ position: absolute; width: 110px; height: 110px; margin: -55px 0 0 -55px; border-radius: 50%; background: rgba(169,148,255,0.35); border: 6px solid #fff; box-shadow: 0 0 30px rgba(169,148,255,0.9); opacity: 0; }}
#root .ring {{ position: absolute; width: 110px; height: 110px; margin: -55px 0 0 -55px; border-radius: 50%; border: 5px solid {LILAC}; opacity: 0; }}
#root .line {{ position: absolute; width: 3px; background: linear-gradient(180deg, rgba(169,148,255,0), {LILAC}); transform-origin: 50% 0; }}
#root .dot {{ position: absolute; width: 18px; height: 18px; margin: -9px 0 0 -9px; border-radius: 50%; background: {LILAC}; box-shadow: 0 0 20px {LILAC}; opacity: 0; }}
#root .logo {{ position: absolute; background: #fff url("assets/images/logo-gallery.jpg") center / 118% no-repeat; border-radius: 34px;
  box-shadow: 0 40px 90px rgba(0,0,0,0.55), 0 0 0 1px rgba(255,255,255,0.4); overflow: hidden; }}
#root .shine {{ position: absolute; top: -20%; width: 34%; height: 140%; left: -40%;
  background: linear-gradient(100deg, rgba(255,255,255,0), rgba(255,255,255,0.75) 50%, rgba(255,255,255,0)); }}
#root .spot {{ position: absolute; border-radius: 50%; background: radial-gradient(circle, rgba(120,96,230,0.30), rgba(120,96,230,0.10) 45%, rgba(0,0,0,0) 70%); }}
#root .pt {{ position: absolute; border-radius: 50%; background: #E9DFFF; }}
"""

scenes = []  # (id, start, dur, html_body, css, js)


def T(scene_start):
    return f"const S = {scene_start}; const T = (t) => Math.max(0, t - S);"


def cap(cid, t_in, t_out, small, big, cls="", y=330, js=None):
    """Kinetic caption: serif-italic lead-in + heavy keyword (reference grammar). Returns html; appends tweens."""
    html = f'<div id="{cid}" class="cap" data-layout-allow-overlap style="top:{y}px"><div class="sm" id="{cid}-s">{small}</div>' \
           f'<div class="mask"><div class="bg {cls}" id="{cid}-b">{big}</div></div></div>'
    js.append(f'tl.set("#{cid}", {{ opacity: 0 }}, 0); tl.set("#{cid}", {{ opacity: 1, y: 0 }}, T({t_in}));')
    js.append(f'tl.fromTo("#{cid}-s", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }}, T({t_in}));')
    js.append(f'tl.fromTo("#{cid}-b", {{ yPercent: 110 }}, {{ yPercent: 0, duration: 0.45, ease: "expo.out" }}, T({t_in + 0.12}));')
    js.append(f'tl.to("#{cid}", {{ opacity: 0, y: -26, duration: 0.25, ease: "power2.in" }}, T({t_out - 0.25}));')
    return html


def particles(prefix, n, seed, area=(0, 0, W, H), t0=0.0, dur=10.0):
    """Seeded floating dust (deterministic)."""
    s = seed; html = []; js = []
    def rnd():
        nonlocal s
        s = s * 16807 % 2147483647
        return s / 2147483647
    x0, y0, x1, y1 = area
    for i in range(n):
        x = x0 + rnd() * (x1 - x0); y = y0 + rnd() * (y1 - y0); r = 2 + rnd() * 5; o = 0.15 + rnd() * 0.45
        dy = -(40 + rnd() * 120); dx = (rnd() - 0.5) * 60
        html.append(f'<div class="pt" id="{prefix}{i}" style="left:{x:.0f}px;top:{y:.0f}px;width:{r:.1f}px;height:{r:.1f}px;opacity:0"></div>')
        js.append(f'tl.fromTo("#{prefix}{i}", {{ opacity: 0, x: 0, y: 0 }}, {{ opacity: {o:.2f}, x: {dx:.0f}, y: {dy:.0f}, duration: {dur}, ease: "none" }}, {t0});')
    return "".join(html), js


def cam_xy(cx, cy, z, base, ax=540, ay=960):
    s = base * z
    return round(ax - cx * s, 1), round(ay - cy * s, 1), round(s, 4)


def cam_moves(sel, keys, base, ay, js, S):
    """keys: (t, cx, cy, z, dur, ease). First key is a set."""
    for i, k in enumerate(keys):
        t, cx, cy, z, dur = k[:5]; ease = k[5] if len(k) > 5 else "power3.inOut"
        x, y, s = cam_xy(cx, cy, z, base, ay=ay)
        if i == 0:
            js.append(f'tl.set("{sel}", {{ x: {x}, y: {y}, scale: {s} }}, 0);')
        else:
            js.append(f'tl.to("{sel}", {{ x: {x}, y: {y}, scale: {s}, duration: {dur}, ease: "{ease}" }}, T({t}));')


def hl(hid, rect, t_in, t_out, js, pad=10):
    x0, y0, x1, y1 = rect
    js.append(f'tl.fromTo("#{hid}", {{ opacity: 0, scale: 1.08 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)" }}, T({t_in}));')
    js.append(f'tl.to("#{hid}", {{ opacity: 0, duration: 0.3 }}, T({t_out - 0.3}));')
    return f'<div class="hl" id="{hid}" style="left:{x0 - pad}px;top:{y0 - pad}px;width:{x1 - x0 + 2 * pad}px;height:{y1 - y0 + 2 * pad}px"></div>'


def tap(tid, x, y, t, js):
    js.append(f'tl.fromTo("#{tid}", {{ opacity: 0, scale: 1.6 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "power3.out" }}, T({t - 0.45}));')
    js.append(f'tl.to("#{tid}", {{ scale: 0.82, duration: 0.1, ease: "power2.in" }}, T({t - 0.1}));')
    js.append(f'tl.to("#{tid}", {{ scale: 1, opacity: 0, duration: 0.45, ease: "power2.out" }}, T({t}));')
    js.append(f'tl.fromTo("#{tid}r", {{ opacity: 0.9, scale: 1 }}, {{ opacity: 0, scale: 2.6, duration: 0.6, ease: "power2.out", immediateRender: false }}, T({t}));')
    return f'<div class="tap" id="{tid}" style="left:{x}px;top:{y}px"></div><div class="ring" id="{tid}r" style="left:{x}px;top:{y}px"></div>'


# ======================================================================= s1 OPENING 0 – 7.6
def s1():
    S = 0.0; js = []; css = """
#s1-head { position: absolute; left: 0; width: 1080px; top: 330px; }
#s1-head .row { position: absolute; left: 0; width: 1080px; text-align: center; }
#s1-head .bg { font-size: 128px; }
#s1-head .sm { font-size: 56px; }
#s1-line { position: absolute; left: 140px; top: 1190px; width: 800px; height: 2px; background: linear-gradient(90deg, rgba(169,148,255,0), #A994FF, rgba(169,148,255,0)); transform-origin: 50% 50%; }
#s1-sweep { position: absolute; left: -500px; top: 0; width: 420px; height: 1920px; background: linear-gradient(100deg, rgba(169,148,255,0), rgba(169,148,255,0.16) 50%, rgba(169,148,255,0)); }
#s1-tag { position: absolute; left: 0; width: 1080px; top: 1130px; text-align: center; font-weight: 800; font-size: 40px; letter-spacing: 0.32em; color: #A994FF; }
"""
    p_html, p_js = particles("s1p", 36, 7, (60, 300, 1020, 1600), 0.0, 7.6)
    html = f"""
<div class="spot" id="s1-spot" style="left:40px;top:460px;width:1000px;height:1000px"></div>
{p_html}
<div id="s1-head">
  <div class="row" style="top:0"><div class="sm" id="s1-a1">your</div><div class="mask"><div class="bg" id="s1-a2">STUDIO.</div></div></div>
  <div class="row" style="top:250px"><div class="sm" id="s1-b1">your</div><div class="mask"><div class="bg" id="s1-b2">BRAND.</div></div></div>
  <div class="row" style="top:500px"><div class="sm" id="s1-c1">your</div><div class="mask"><div class="bg grad" id="s1-c2">IDENTITY.</div></div></div>
</div>
<div id="s1-line"></div>
<div class="logo" id="s1-logo" style="left:240px;top:640px;width:600px;height:300px"><div class="shine" id="s1-shine"></div></div>
<div id="s1-tag">STUDIO BRANDING</div>
"""
    js += p_js
    js.append('tl.fromTo("#s1-spot", { opacity: 0.5, scale: 0.8 }, { opacity: 1, scale: 1, duration: 1.4, ease: "power2.out" }, 0);')
    js.append('tl.fromTo("#s1-line", { scaleX: 0, opacity: 1 }, { scaleX: 1, duration: 0.8, ease: "expo.out" }, 0.25);')
    # word-synced headline: "உங்கள் Studio" 0.72, "உங்கள் Brand" 2.16, "உங்கள் Identity" 3.49
    for k, t in (("a", 0.0), ("b", 2.0), ("c", 3.35)):
        js.append(f'tl.fromTo("#s1-{k}1", {{ opacity: {0.5 if k == "a" else 0}, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power3.out" }}, {t});')
        y0 = 45 if k == "a" else 110
        js.append(f'tl.fromTo("#s1-{k}2", {{ yPercent: {y0} }}, {{ yPercent: 0, duration: 0.7, ease: "expo.out" }}, {t + (0.12 if k == "a" else 0.32)});')
    js.append('tl.fromTo("#s1-head", { scale: 1 }, { scale: 1.05, duration: 4.4, ease: "none", transformOrigin: "50% 40%" }, 0.6);')
    js.append('tl.to("#s1-head", { opacity: 0, y: -80, filter: "blur(8px)", duration: 0.45, ease: "power2.in" }, 4.75);')
    js.append('tl.to("#s1-line", { opacity: 0, duration: 0.3 }, 4.8);')
    # "SevenOS Gallery-யில்" 5.01
    js.append('tl.fromTo("#s1-logo", { opacity: 0, scale: 0.82, y: 40, filter: "blur(12px)" }, { opacity: 1, scale: 1, y: 0, filter: "blur(0px)", duration: 0.7, ease: "expo.out" }, 5.0);')
    js.append('tl.fromTo("#s1-shine", { x: 0 }, { x: 1000, duration: 0.9, ease: "power2.inOut" }, 5.45);')
    js.append('tl.fromTo("#s1-tag", { opacity: 0, scale: 1.25 }, { opacity: 1, scale: 1, duration: 0.8, ease: "power3.out" }, 5.7);')
    js.append('tl.to(["#s1-logo", "#s1-tag", "#s1-spot"], { opacity: 0, scale: 0.9, duration: 0.4, ease: "power2.in" }, 7.15);')
    scenes.append(("s1", S, 7.6, html, css, js))


# ======================================================================= s2 SETTINGS 7.3 – 22.2
# settings.png = Gallery branding card only (1372 x 1106). Field rects in plate px.
R_HEAD = (40, 40, 1320, 175)
R_NAME = (54, 240, 1314, 326)
R_LOGO = (54, 380, 540, 538)
R_CHANGE = (300, 430, 538, 520)
R_EMAIL = (54, 612, 666, 698)
R_PHONE = (700, 612, 1314, 698)
R_WEB = (54, 772, 1314, 858)
R_SAVED = (54, 895, 866, 932)
R_SAVE = (54, 964, 344, 1052)


def s2():
    S = 7.3; js = []; base = 1000 / 1372; ay = 1030
    css = """
#s2-shadow { position: absolute; left: -40px; top: -30px; width: 1452px; height: 1186px; border-radius: 60px; background: rgba(0,0,0,0.55); filter: blur(40px); }
#s2-card { position: absolute; left: 0; top: 0; width: 1372px; height: 1106px; border-radius: 30px; overflow: hidden; }
#s2-3d { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; perspective: 1800px; }
#s2-band { position: absolute; left: 0; top: 0; width: 1080px; height: 720px; background: linear-gradient(180deg, #0B0A12 0%, rgba(11,10,18,0.96) 62%, rgba(11,10,18,0) 100%); }
"""
    caps = []
    caps.append(cap("s2c1", 7.65, 12.55, "set up your own", "STUDIO BRANDING", "grad", js=js))
    caps.append(cap("s2c2", 12.9, 15.8, "upload your", "STUDIO LOGO", "lil", js=js))
    caps.append(cap("s2c3", 15.96, 17.15, "add your", "STUDIO NAME", "lil", js=js))
    caps.append(cap("s2c4", 17.25, 18.72, "your contact", "EMAIL", "lil", js=js))
    caps.append(cap("s2c5", 18.83, 19.6, "your", "WEBSITE", "lil", js=js))
    caps.append(cap("s2c6", 19.62, 21.0, "and your", "CONTACT PHONE", "lil", js=js))
    caps.append(cap("s2c7", 21.05, 22.15, "add once &amp;", "SAVE BRANDING", "gold", js=js))
    inner = []
    inner.append(hl("s2h0", R_HEAD, 8.6, 12.4, js, pad=6))
    inner.append(hl("s2h1", R_LOGO, 13.45, 15.75, js))
    inner.append(tap("s2t1", 419, 475, 14.75, js))
    inner.append(hl("s2h2", R_NAME, 15.96, 17.15, js))
    inner.append(hl("s2h3", R_EMAIL, 17.3, 18.75, js))
    inner.append(hl("s2h4", R_WEB, 18.86, 19.6, js))
    inner.append(hl("s2h5", R_PHONE, 19.95, 21.05, js))
    inner.append(tap("s2t2", 199, 1008, 21.3, js))
    inner.append(hl("s2h6", R_SAVED, 21.5, 22.3, js, pad=8))
    html = f"""
<div id="s2-3d"><div class="cam" id="s2-cam">
  <div id="s2-shadow"></div>
  <div id="s2-card"><img class="plate" src="assets/plates/settings.png" width="1372" height="1106" alt="Gallery branding settings"></div>
  {''.join(inner)}
</div></div>
<div id="s2-band"></div>
{''.join(caps)}
<div class="line" id="s2-l" style="left:539px;top:560px;height:330px"></div><div class="dot" id="s2-d" style="left:540px;top:890px"></div>
"""
    # card entrance (3D tilt settle), then camera through the fields, synced to the VO words
    keys = [(7.3, 686, 553, 1.0, 0),
            (10.3, 686, 520, 1.06, 2.1, "sine.inOut"),
            (12.55, 300, 470, 1.55, 0.85),       # Studio logo  (லோகோ 13.55, upload 14.75)
            (15.75, 686, 284, 1.04, 0.5),        # Studio Name 15.96
            (16.95, 360, 655, 1.4, 0.5),         # Contact Details 17.21 -> email
            (18.45, 686, 815, 1.04, 0.45),       # Website 18.83
            (19.45, 1005, 655, 1.4, 0.5),        # mobile number 20.0 -> Contact phone
            (20.75, 686, 760, 1.0, 0.55)]        # pull out: Save branding / Branding saved
    cam_moves("#s2-cam", keys, base, ay, js, S)
    js.insert(0, 'tl.fromTo("#s2-3d", { opacity: 0, rotationX: 28, y: 420, scale: 0.86 }, { opacity: 1, rotationX: 0, y: 0, scale: 1, duration: 1.0, ease: "expo.out", transformOrigin: "50% 60%" }, 0);')
    # connector line + dot from caption to the field (only while the camera holds a field)
    for t0, t1 in ((13.4, 15.6), (16.1, 16.95), (17.45, 18.45), (19.0, 19.45), (20.1, 20.75)):
        js.append(f'tl.fromTo("#s2-l", {{ scaleY: 0, opacity: 1 }}, {{ scaleY: 1, duration: 0.3, ease: "power2.out", immediateRender: false }}, T({t0}));')
        js.append(f'tl.fromTo("#s2-d", {{ opacity: 0, scale: 0 }}, {{ opacity: 1, scale: 1, duration: 0.25, ease: "back.out(3)", immediateRender: false }}, T({t0 + 0.25}));')
        js.append(f'tl.to(["#s2-l", "#s2-d"], {{ opacity: 0, duration: 0.2 }}, T({t1 - 0.2}));')
    js.append('tl.set(["#s2-l", "#s2-d"], { opacity: 0 }, 0);')
    js.append('tl.to("#s2-3d", { opacity: 0, y: -520, rotationX: -22, scale: 0.9, duration: 0.55, ease: "power3.in" }, T(21.85));')
    scenes.append(("s2", S, 22.45 - S, html, css, js))


# ======================================================================= s3 CLIENT GALLERY 22.0 – 30.0
# client.png = hero + grid + footer (2048 x 3724), client photos privacy-blurred.
R_BRAND = (52, 40, 420, 134)        # studio logo + "MG Photography"
R_TITLE = (52, 420, 880, 540)
R_FOOT = (500, 3570, 1548, 3690)    # footer: contact email · phone · website · Powered by SevenOS Gallery


def s3():
    S = 22.0; js = []; fw, fx, fy, fh = 920, 80, 590, 1180; base = fw / 2048
    css = f"""
#s3-dev {{ position: absolute; left: {fx - 22}px; top: {fy - 22}px; width: {fw + 44}px; height: {fh + 44}px; border-radius: 64px; background: linear-gradient(145deg, #2a2835, #121119); box-shadow: 0 60px 120px rgba(0,0,0,0.6), inset 0 0 0 2px rgba(255,255,255,0.10); }}
#s3-win {{ position: absolute; left: {fx}px; top: {fy}px; width: {fw}px; height: {fh}px; border-radius: 44px; overflow: hidden; background: #F8F4EF; }}
#s3-grad {{ position: absolute; left: {fx}px; top: {fy + fh - 160}px; width: {fw}px; height: 160px; border-radius: 0 0 44px 44px; background: linear-gradient(180deg, rgba(11,10,18,0), rgba(11,10,18,0.35)); }}
"""
    caps = [cap("s3c1", 22.35, 25.05, "every client who opens", "YOUR GALLERY", "lil", y=300, js=js),
            cap("s3c2", 25.17, 26.85, "sees your studio's", "BRAND", "grad", y=300, js=js),
            cap("s3c3", 26.91, 29.95, "and your", "IDENTITY", "gold", y=300, js=js)]
    inner = [hl("s3h1", R_BRAND, 25.35, 26.9, js, pad=12), hl("s3h2", R_FOOT, 28.45, 29.9, js, pad=14)]
    html = f"""
<div id="s3-all">
<div id="s3-dev"></div>
<div id="s3-win"><div class="cam" id="s3-cam">
  <img class="plate" src="assets/plates/client.png" width="2048" height="3724" alt="Client gallery page">
  {''.join(inner)}
</div></div>
<div id="s3-grad"></div>
</div>
{''.join(caps)}
"""
    ay = fh / 2  # camera anchor is inside the window
    keys = [(22.0, 1024, 560, 1.0, 0),
            (22.3, 1024, 470, 1.12, 2.6, "sine.inOut"),     # hero breathes in
            (25.05, 260, 110, 2.5, 0.75, "power3.inOut"),   # push to studio logo + name ("Brand" 26.2)
            (26.85, 1024, 1500, 1.0, 1.1, "power2.inOut"),  # pull out & glide down the grid ("Identity")
            (27.95, 1024, 3340, 1.0, 0.9, "power2.inOut"),  # down to the footer
            (28.85, 1024, 3560, 1.35, 0.9, "power2.out")]   # settle on studio contacts + Powered by
    for i, k in enumerate(keys):
        t, cx, cy, z, dur = k[:5]; ease = k[5] if len(k) > 5 else "power3.inOut"
        x, y, s = cam_xy(cx, cy, z, base, ax=fw / 2, ay=ay)
        x = round(min(0, max(fw - 2048 * s, x)), 1); y = round(min(0, max(fh - 3724 * s, y)), 1)
        if i == 0:
            js.append(f'tl.set("#s3-cam", {{ x: {x}, y: {y}, scale: {s} }}, 0);')
        else:
            js.append(f'tl.to("#s3-cam", {{ x: {x}, y: {y}, scale: {s}, duration: {dur}, ease: "{ease}" }}, T({t}));')
    js.insert(0, 'tl.fromTo("#s3-all", { opacity: 0, y: 700, rotation: 6, scale: 0.9 }, { opacity: 1, y: 0, rotation: 0, scale: 1, duration: 0.9, ease: "expo.out", transformOrigin: "50% 50%" }, 0);')
    js.append('tl.to("#s3-all", { opacity: 0, scale: 0.7, filter: "blur(14px)", duration: 0.5, ease: "power3.in", transformOrigin: "50% 50%" }, T(29.6));')
    scenes.append(("s3", S, 30.2 - S, html, css, js))


# ======================================================================= s4 FREE 29.8 – 38.4
def s4():
    S = 29.8; js = []
    css = f"""
#s4-a {{ position: absolute; left: 0; width: 1080px; top: 560px; text-align: center; }}
#s4-a .bg {{ font-size: 118px; }}
#s4-a, #s4-b {{ }}
#s4-strike {{ position: absolute; left: 340px; top: 1112px; width: 400px; height: 12px; border-radius: 7px; background: {GOLD}; transform-origin: 0 50%; box-shadow: 0 0 30px rgba(217,178,122,0.8); }}
#s4-b {{ position: absolute; left: 0; width: 1080px; top: 380px; text-align: center; }}
#s4-pct {{ font-weight: 900; font-size: 230px; line-height: 1; letter-spacing: -0.05em; }}
#s4-free {{ font-weight: 900; font-size: 205px; line-height: 1; letter-spacing: -0.04em; }}
#s4-burst {{ position: absolute; left: 540px; top: 950px; width: 900px; height: 900px; margin: -450px 0 0 -450px; border-radius: 50%; border: 6px solid {GOLD}; opacity: 0; }}
#s4-glow {{ position: absolute; left: 540px; top: 950px; width: 1300px; height: 1300px; margin: -650px 0 0 -650px; border-radius: 50%; background: radial-gradient(circle, rgba(217,178,122,0.35), rgba(107,79,216,0.18) 40%, rgba(0,0,0,0) 70%); opacity: 0; }}
"""
    p_html, p_js = particles("s4p", 40, 11, (60, 300, 1020, 1700), 6.8, 2.0)
    html = f"""
<div id="s4-glow"></div>
{p_html}
<div id="s4-a" data-layout-allow-overlap>
  <div class="mask"><div class="bg" id="s4-a1">YOUR</div></div>
  <div class="mask"><div class="bg grad" id="s4-a2">BRANDING.</div></div>
  <div class="sm" id="s4-a3" style="margin-top:28px">no additional</div>
  <div class="mask"><div class="bg gold" id="s4-a4">COST.</div></div>
</div>
<div id="s4-strike"></div>
<div id="s4-yes" class="abs" data-layout-allow-overlap style="left:0;top:700px;width:1080px;text-align:center"><div class="mask"><div class="bg lil" id="s4-yes1" style="font-size:200px">YES.</div></div></div>
<div id="s4-b" data-layout-allow-overlap>
  <div class="sm" id="s4-b1">your studio branding</div>
  <div class="mask"><div id="s4-pct" class="grad"><span id="s4-num">0</span>%</div></div>
  <div class="sm" id="s4-b2" style="margin-top:10px">absolutely</div>
  <div class="mask"><div id="s4-free" class="gold">FREE.</div></div>
</div>
<div id="s4-burst"></div>
"""
    js += p_js
    # "இதற்காக எந்த additional cost-உம் கிடையாது" 29.82–32.27; impact on கிடையாது 31.82
    js.append('tl.fromTo("#s4-a1", { yPercent: 110 }, { yPercent: 0, duration: 0.45, ease: "expo.out" }, T(29.95));')
    js.append('tl.fromTo("#s4-a2", { yPercent: 110 }, { yPercent: 0, duration: 0.45, ease: "expo.out" }, T(30.15));')
    js.append('tl.fromTo("#s4-a3", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, T(30.76));')
    js.append('tl.fromTo("#s4-a4", { yPercent: 110 }, { yPercent: 0, duration: 0.4, ease: "expo.out" }, T(31.3));')
    js.append('tl.fromTo("#s4-a", { scale: 1.06 }, { scale: 1, duration: 0.35, ease: "power4.out", transformOrigin: "50% 50%", immediateRender: false }, T(31.82));')
    js.append('tl.fromTo("#s4-strike", { scaleX: 0 }, { scaleX: 1, duration: 0.35, ease: "expo.out" }, T(31.85));')
    js.append('tl.set("#s4-strike", { scaleX: 0 }, 0);')
    js.append('tl.to(["#s4-a", "#s4-strike"], { opacity: 0, y: -160, filter: "blur(10px)", duration: 0.45, ease: "power3.in" }, T(32.6));')
    js.append('tl.fromTo("#s4-yes1", { yPercent: 110 }, { yPercent: 0, duration: 0.45, ease: "expo.out" }, T(32.97));')
    js.append('tl.to("#s4-yes", { opacity: 0, y: -120, scale: 0.9, duration: 0.35, ease: "power3.in" }, T(33.62));')
    # "ஆம், உங்கள் Studio branding முழுவதுமே Absolutely Free." 32.97–37.46
    js.append('tl.fromTo("#s4-b1", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, T(33.85));')
    js.append('tl.fromTo("#s4-pct", { yPercent: 110 }, { yPercent: 0, duration: 0.5, ease: "expo.out" }, T(34.25));')
    js.append('const num = { v: 0 }; tl.fromTo(num, { v: 0 }, { v: 100, duration: 1.5, ease: "power2.out", onUpdate: () => { document.querySelector("#s4-num").textContent = Math.round(num.v); } }, T(34.3));')
    js.append('tl.fromTo("#s4-b2", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, T(36.3));')
    js.append('tl.fromTo("#s4-free", { yPercent: 110, scale: 1.25 }, { yPercent: 0, scale: 1, duration: 0.5, ease: "expo.out" }, T(36.9));')
    js.append('tl.fromTo("#s4-burst", { opacity: 0.9, scale: 0.3 }, { opacity: 0, scale: 1.5, duration: 0.9, ease: "power2.out", immediateRender: false }, T(36.98));')
    js.append('tl.fromTo("#s4-glow", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.8, ease: "power2.out" }, T(36.95));')
    js.append('tl.fromTo("#s4-b", { scale: 1 }, { scale: 1.04, duration: 1.3, ease: "none", transformOrigin: "50% 50%", immediateRender: false }, T(37.0));')
    js.append('tl.to(["#s4-b", "#s4-glow"], { opacity: 0, scale: 0.92, duration: 0.4, ease: "power2.in" }, T(38.05));')
    scenes.append(("s4", S, 38.5 - S, html, css, js))


# ======================================================================= s5 END 38.2 – 45.6
def s5():
    S = 38.2; js = []
    css = f"""
#s5-tl {{ position: absolute; left: 0; width: 1080px; top: 900px; text-align: center; }}
#s5-tl .ln {{ font-weight: 800; font-size: 54px; line-height: 1.18; letter-spacing: -0.02em; }}
#s5-cta {{ position: absolute; left: 240px; top: 1166px; width: 600px; height: 96px; border-radius: 48px; background: linear-gradient(90deg, {PURPLE}, #8B6FF0); text-align: center; line-height: 96px; font-weight: 800; font-size: 38px; color: #fff; box-shadow: 0 20px 50px rgba(107,79,216,0.5); overflow: hidden; }}
#s5-url {{ position: absolute; left: 0; width: 1080px; top: 1288px; text-align: center; font-weight: 600; font-size: 44px; color: {GOLD}; letter-spacing: 0.01em; }}
"""
    p_html, p_js = particles("s5p", 30, 19, (60, 280, 1020, 1500), 0.0, 7.4)
    html = f"""
<div class="spot" id="s5-spot" style="left:40px;top:220px;width:1000px;height:1000px"></div>
{p_html}
<div class="logo" id="s5-logo" style="left:240px;top:420px;width:600px;height:300px"><div class="shine" id="s5-shine"></div></div>
<div id="s5-tl">
  <div class="mask"><div class="ln" id="s5-l1">Your Photography Business.</div></div>
  <div class="mask"><div class="ln lil" id="s5-l2">Your Brand.</div></div>
  <div class="mask"><div class="ln gold" id="s5-l3">Your Gallery.</div></div>
</div>
<div id="s5-cta">Explore SevenOS Gallery<div class="shine" id="s5-cshine"></div></div>
<div id="s5-url">gallery.sevenos.app</div>
"""
    js += p_js
    js.append('tl.fromTo("#s5-spot", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 1.2, ease: "power2.out" }, 0);')
    # "SevenOS Gallery" 38.30
    js.append('tl.fromTo("#s5-logo", { opacity: 0, scale: 0.7, filter: "blur(14px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.8, ease: "expo.out" }, T(38.3));')
    js.append('tl.fromTo("#s5-shine", { x: 0 }, { x: 1000, duration: 1.0, ease: "power2.inOut" }, T(38.85));')
    # "உங்கள் Photography Business-க்கான Smart Gallery solution" 40.12–43.35
    for i, t in ((1, 40.3), (2, 41.2), (3, 42.0)):
        js.append(f'tl.fromTo("#s5-l{i}", {{ yPercent: 110 }}, {{ yPercent: 0, duration: 0.5, ease: "expo.out" }}, T({t}));')
    js.append('tl.fromTo("#s5-cta", { opacity: 0, scale: 0.7, y: 30 }, { opacity: 1, scale: 1, y: 0, duration: 0.55, ease: "back.out(1.8)" }, T(42.85));')
    js.append('tl.fromTo("#s5-url", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }, T(43.2));')
    js.append('tl.fromTo("#s5-cshine", { x: 0 }, { x: 1000, duration: 0.9, ease: "power2.inOut" }, T(43.6));')
    js.append('tl.fromTo("#s5-shine", { x: 0 }, { x: 1000, duration: 1.0, ease: "power2.inOut", immediateRender: false }, T(44.1));')
    js.append('tl.fromTo("#s5-logo", { scale: 1 }, { scale: 1.04, duration: 6.0, ease: "none", immediateRender: false }, T(39.2));')
    scenes.append(("s5", S, TOTAL - S, html, css, js))


def write_scene(sid, S, dur, html, css, js):
    body = f"""<template>
  <style>
{BASE_CSS}
{css}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
{html}
  </div>
  <script>
    (function () {{
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
    {T(S)}
    {chr(10).join('    ' + l for l in js)}
    window.__timelines["{sid}"] = tl;
    }})();
  </script>
</template>
"""
    open(os.path.join(ROOT, "compositions", f"{sid}.html"), "w").write(body)


def main():
    for f in (s1, s2, s3, s4, s5):
        f()
    hosts = []
    for i, (sid, S, dur, html, css, js) in enumerate(scenes):
        write_scene(sid, S, dur, html, css, js)
        hosts.append(f'      <div id="h-{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{S}" '
                     f'data-duration="{round(dur, 3)}" data-track-index="{1 + i % 2}" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index: {i + 2}"></div>')
    index = f"""<!doctype html>
<!-- SevenOS Gallery — Studio Branding reel (1080x1920, {TOTAL} s). Generated by tools/build.py — edit there.
     Master timeline = the owner's Tamil voice-over (directions read-out removed); audio is mixed after render (tools/finish.sh).
     Screens: the owner's real SevenOS Gallery screenshots (tools/prep_plates.py); client photos privacy-blurred. -->
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
{FONTS}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: {INK}; }}
      #root {{ width: 100%; height: 100%; font-family: "Inter", sans-serif; background: {INK}; }}
      #bg {{ position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 38%, #1b1630 0%, #100e1a 45%, {INK} 75%); }}
      #halftone {{ position: absolute; inset: 0; background-image: radial-gradient(rgba(169,148,255,0.10) 1.6px, transparent 2px); background-size: 22px 22px;
        -webkit-mask-image: radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0.9), rgba(0,0,0,0) 70%); mask-image: radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0.9), rgba(0,0,0,0) 70%); }}
      #vig {{ position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%); pointer-events: none; z-index: 90; }}
      #grain {{ position: absolute; left: -96px; top: -96px; width: 1272px; height: 2112px; background-image: url("assets/images/grain.png"); background-size: 512px 512px; mix-blend-mode: overlay; opacity: 0.07; pointer-events: none; z-index: 100; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
      <div id="bg" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="0" style="z-index: 0"></div>
      <div id="halftone" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="3" style="z-index: 1"></div>
{chr(10).join(hosts)}
      <div id="vig" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="4"></div>
      <div id="grain" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="5"></div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
    open(os.path.join(ROOT, "index.html"), "w").write(index)
    json.dump({"total": TOTAL, "scenes": [(s[0], s[1], round(s[2], 3)) for s in scenes]}, open(os.path.join(ROOT, "work", "timeline.json"), "w"), indent=1)
    print("built", [(s[0], s[1], round(s[2], 2)) for s in scenes])


main()
