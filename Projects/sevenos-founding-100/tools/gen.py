# Generates index.html + compositions/*.html for the SevenOS Founding 100 Studios commercial.
# Every time below is a VO word time from Whisper (Output/founding-100/vo.json); the VO is the master clock.
import os, json, math

ROOT = os.path.join(os.path.dirname(__file__), "..")
COMP = os.path.join(ROOT, "compositions")
os.makedirs(COMP, exist_ok=True)
SCREENS = json.load(open(os.path.join(ROOT, "assets/shots/screens.json")))
TOTAL = 68.4
VO_DUR = 66.88
HEADS = {"c01": (541, 624), "c03": (703, 689), "c04": (561, 800), "c07": (678, 603), "c08": (543, 624), "c09": (466, 578),
         "c12": (455, 566), "c13": (690, 648), "c14": (651, 654), "c15": (493, 552), "c16": (512, 743),
         "c02": (300, 760), "c05": (560, 690), "c06": (648, 1035), "c10": (600, 640), "c11": (600, 640)}

# ---------------------------------------------------------------- helpers
def homography(w, h, q):
    """CSS matrix3d mapping the w×h box (origin 0 0) onto quad q = [tl, tr, br, bl]."""
    src = [(0, 0), (w, 0), (w, h), (0, h)]
    A, b = [], []
    for (x, y), (u, v) in zip(src, q):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    n = 8  # gaussian elimination
    M = [row[:] + [bb] for row, bb in zip(A, b)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c])); M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                M[r] = [a - f * bb for a, bb in zip(M[r], M[c])]
    h_ = [M[i][n] / M[i][i] for i in range(n)]
    a, b_, c, d, e, f, g, hh = h_
    return f"matrix3d({a:.6f},{d:.6f},0,{g:.8f},{b_:.6f},{e:.6f},0,{hh:.8f},0,0,1,0,{c:.3f},{f:.3f},0,1)"

def expand(q, px):
    cx = sum(p[0] for p in q) / 4; cy = sum(p[1] for p in q) / 4
    out = []
    for x, y in q:
        dx, dy = x - cx, y - cy; L = math.hypot(dx, dy) or 1
        out.append((x + dx / L * px, y + dy / L * px))
    return out

def ln(i, y, fs, text, cls="f-sans", lh=1.18, extra=""):
    H = round(fs * lh)
    return f'<div class="ln {cls}" id="{i}" style="top:{y}px;height:{H}px;font-size:{fs}px;line-height:{H}px;{extra}"><span>{text}</span></div>'

POSTER = ('<div class="poster"><div class="po-a">SEVENOS</div><div class="po-b">FOUNDING</div>'
          '<div class="po-c">100</div><div class="po-d">STUDIOS</div></div>')

def screen_content(p, sid):
    if sid == "c02":
        tiles = "".join(f'<img src="assets/images/p{k % 6 + 1}.webp" alt="" />' for k in range(12))
        return 640, 400, f'<div class="sc-dark"><div class="sc-grid" id="{p}-grid">{tiles}</div></div>'
    if sid == "c05":
        return 400, 250, '<div class="sc-white"><img src="assets/images/logo-sevenos.png" style="width:250px;height:250px;object-fit:contain" alt="SevenOS" /></div>'
    if sid == "c06":
        return 800, 494, f'<div class="sc-white"><img id="{p}-glogo" src="assets/images/logo-gallery.jpg" style="width:700px;height:350px;object-fit:contain" alt="SevenOS Gallery" /></div>'
    if sid in ("c10", "c11"):
        return 300, 660, POSTER
    raise KeyError(sid)

def shot(p, sid, dur, push=1.08, offset=0, settle=True):
    """Character still → 2.5D shot. Returns (html, js)."""
    hx, hy = HEADS[sid]
    org = f"{hx}px {hy}px"
    js = []
    if sid in SCREENS:
        q = expand(SCREENS[sid]["quad"], 5)
        w, h, inner = screen_content(p, sid)
        mx = homography(w, h, q)
        body = (f'<div class="lyr" id="{p}-in"><div class="scr" style="width:{w}px;height:{h}px;transform:{mx}">{inner}</div>'
                f'<img class="full" src="assets/shots/{sid}-key.webp" alt="" /></div>')
        js.append(f'tl.fromTo("#{p}-in", {{ scale: 1 }}, {{ scale: {push}, duration: {dur}, ease: "none", transformOrigin: "{org}" }}, 0);')
    else:
        body = (f'<div class="lyr" id="{p}-bg"><img class="full" src="assets/shots/{sid}-bg.jpg" alt="" /></div>'
                f'<div class="lyr" id="{p}-fg"><img class="full" src="assets/shots/{sid}-fg.webp" alt="" /></div>')
        js.append(f'tl.fromTo("#{p}-bg", {{ scale: 1 }}, {{ scale: {round(1 + (push - 1) * 0.45, 3)}, duration: {dur}, ease: "none", transformOrigin: "{org}" }}, 0);')
        js.append(f'tl.fromTo("#{p}-fg", {{ scale: 1, x: 0 }}, {{ scale: {push + 0.02}, x: -14, duration: {dur}, ease: "none", transformOrigin: "{org}" }}, 0);')
    if settle:
        js.append(f'tl.fromTo("#{p}-cam", {{ scale: 1.06 }}, {{ scale: 1, duration: 0.7, ease: "expo.out", transformOrigin: "{org}" }}, 0);')
    style = f' style="top:{offset}px"' if offset else ""
    cls = "cam off" if offset else "cam"
    html = f'<div class="{cls}"{style} data-layout-ignore><div class="cam-in" id="{p}-cam">{body}</div><div class="vig"></div></div>'
    return html, "\n    ".join(js)

HELPERS = '''const tl = gsap.timeline({ paused: true });
    const up = (s, t, d = 0.5) => tl.fromTo(s, { yPercent: 118 }, { yPercent: 0, duration: d, ease: "expo.out" }, t);
    const pop = (s, t, d = 0.45) => tl.fromTo(s, { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: d, ease: "back.out(1.8)" }, t);
    const fin = (s, t, d = 0.4) => tl.fromTo(s, { opacity: 0 }, { opacity: 1, duration: d, ease: "power2.out" }, t);
    const rise = (s, t, d = 0.5) => tl.fromTo(s, { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: d, ease: "power3.out" }, t);
    const out = (s, t, d = 0.25) => tl.to(s, { opacity: 0, duration: d, ease: "power2.in" }, t);'''

def write(cid, css, html, js):
    doc = f'''<template>
  <style>
    {css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920">
    {html}
  </div>
  <script>
    {HELPERS}
    {js}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
'''
    open(os.path.join(COMP, f"{cid}.html"), "w").write(doc)

def laurel(side, rx=230, ry=None, a0=265, a1=145, n=9):
    """Gold laurel branch along an ellipse, from angle a0 (bottom) to a1 (top), left (-1) or right (+1)."""
    ry = ry or rx; m = 1 if side < 0 else -1
    leaves, stem = [], []
    for k in range(n):
        a = math.radians(a0 + k * (a1 - a0) / (n - 1))
        x, y = rx * math.cos(a) * m, -ry * math.sin(a)
        tx, ty = rx * math.sin(a) * m, ry * math.cos(a)
        rot = math.degrees(math.atan2(tx, -ty))
        sz = 1 - k * 0.045
        for off in (-28, 28):
            leaves.append(f'<ellipse cx="0" cy="-26" rx="{11 * sz:.1f}" ry="{28 * sz:.1f}" transform="translate({x:.1f} {y:.1f}) rotate({rot + off:.1f})" />')
    for k in range(40):
        a = math.radians(a0 + k * (a1 - a0) / 39)
        stem.append(f"{rx * math.cos(a) * m:.1f},{-ry * math.sin(a):.1f}")
    return (f'<polyline points="{" ".join(stem)}" fill="none" stroke="url(#gg)" stroke-width="4" />'
            f'<g fill="url(#gg)">{"".join(leaves)}</g>')

def laurel_svg(cls, w, h, r, ry=None, a0=265, a1=145):
    return (f'<svg class="{cls}" width="{w}" height="{h}" viewBox="{-w/2} {-h/2} {w} {h}" xmlns="http://www.w3.org/2000/svg">'
            '<defs><linearGradient id="gg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F7E7A9"/>'
            '<stop offset="0.55" stop-color="#D4AF37"/><stop offset="1" stop-color="#9C7A1E"/></linearGradient></defs>'
            f'{laurel(-1, r, ry, a0, a1)}{laurel(1, r, ry, a0, a1)}</svg>')

def sparks(p, n, seed, x0, x1, y0, y1):
    s = seed; out = []
    for i in range(n):
        s = (s * 1103515245 + 12345) % 2147483648; x = x0 + (s / 2147483648) * (x1 - x0)
        s = (s * 1103515245 + 12345) % 2147483648; y = y0 + (s / 2147483648) * (y1 - y0)
        s = (s * 1103515245 + 12345) % 2147483648; z = 4 + (s / 2147483648) * 8
        out.append(f'<div class="spk {p}-spk" style="left:{x:.0f}px;top:{y:.0f}px;width:{z:.0f}px;height:{z:.0f}px"></div>')
    return "".join(out)

scenes = []  # (id, start, dur)

# ---------------------------------------------------------------- 01 hook  c01  0.00–3.02
def s01():
    S, D = 0.0, 3.02
    h, j = shot("a1", "c01", D, push=1.1)
    html = h + '<div class="shade-top"></div><div class="flash" id="a1-fl"></div>' + \
        ln("a1-l1", 300, 84, "PHOTOGRAPHERS") + ln("a1-l2", 400, 64, '<em class="gold-t">&amp;</em> STUDIO OWNERS') + \
        ln("a1-l3", 486, 60, "கவனத்திற்கு!", "f-ta gold-t", lh=1.5)
    js = j + '''
    tl.fromTo("#a1-fl", { opacity: 0 }, { opacity: 0.55, duration: 0.06 }, 0.16);
    tl.to("#a1-fl", { opacity: 0, duration: 0.35, ease: "power2.out" }, 0.22);
    tl.fromTo("#a1-l1 span", { scale: 1.12 }, { scale: 1, duration: 0.6, ease: "expo.out" }, 0); up("#a1-l2 span", 0.82, 0.45); up("#a1-l3 span", 2.0, 0.5);'''
    write("s01", "", html, js); scenes.append(("s01", S, D))

# ---------------------------------------------------------------- 02 c02  3.02–6.62  "after a wedding shoot … photo selection"
def s02():
    S, D = 3.02, 3.6
    h, j = shot("a2", "c02", D, push=1.12)
    html = h + '<div class="shade-top"></div>' + \
        ln("a2-t1", 300, 40, "ஒரு wedding shoot முடிந்த பிறகு…", "f-ta", lh=1.5) + \
        ln("a2-k1", 390, 120, "PHOTO") + ln("a2-k2", 520, 112, '<em class="cyan-t">SELECTION</em>')
    js = j + '''
    tl.fromTo("#a2-grid", { y: 0 }, { y: -170, duration: 3.6, ease: "none" }, 0);
    up("#a2-t1 span", 0.05); up("#a2-k1 span", 1.96, 0.45); up("#a2-k2 span", 2.24, 0.45);'''
    write("s02", ".sc-grid img { width: 213px; height: 170px; object-fit: cover; display: block; float: left; border: 3px solid #111; }", html, js)
    scenes.append(("s02", S, D))

# ---------------------------------------------------------------- 03 c03  6.62–8.40  "album designing, corrections"
def s03():
    S, D = 6.62, 1.78
    h, j = shot("a3", "c03", D, push=1.08)
    bubbles = ('<div class="bub" id="a3-b1">Which photos for the album?</div>'
               '<div class="bub" id="a3-b2" style="top:676px">Can we add a few more?</div>'
               '<div class="bub" id="a3-b3" style="top:752px">Please make some changes…</div>')
    html = h + '<div class="shade-top"></div>' + ln("a3-k1", 300, 76, "ALBUM DESIGNING") + \
        ln("a3-k2", 396, 100, '<em class="gold-t">CORRECTIONS</em>') + bubbles
    js = j + '''
    up("#a3-k1 span", 0.06, 0.4); up("#a3-k2 span", 1.08, 0.4);
    rise("#a3-b1", 0.08, 0.3); rise("#a3-b2", 0.3, 0.3); rise("#a3-b3", 0.55, 0.3);'''
    css = ".bub { position: absolute; left: 120px; top: 600px; padding: 10px 22px; border-radius: 22px 22px 22px 6px; background: rgba(255,255,255,0.94); color: #102542; font: 600 30px/40px Inter, sans-serif; white-space: nowrap; box-shadow: 0 10px 30px rgba(0,0,0,0.35); }"
    write("s03", css, html, js); scenes.append(("s03", S, D))

# ---------------------------------------------------------------- 04 c04  8.40–11.60  "final approval … how many difficulties"
def s04():
    S, D = 8.40, 3.2
    h, j = shot("a4", "c04", D, push=1.1)
    chips = "".join(f'<div class="rv" id="a4-v{i}" style="left:{120 + (i - 1) * 260}px">{t}</div>'
                    for i, t in ((1, "v1"), (2, "v2"), (3, "v3 — FINAL?")))
    html = h + '<div class="shade-top"></div>' + ln("a4-k1", 300, 92, "FINAL APPROVAL", extra="letter-spacing:-0.03em;") + chips + \
        ln("a4-t1", 520, 64, "எத்தனை சிரமங்கள்?", "f-ta gold-t", lh=1.5)
    js = j + '''
    up("#a4-k1 span", 0.0, 0.45);
    pop("#a4-v1", 0.6, 0.3); pop("#a4-v2", 0.95, 0.3); pop("#a4-v3", 1.3, 0.3);
    up("#a4-t1 span", 1.38, 0.5);'''
    css = ".rv { position: absolute; top: 420px; width: 240px; height: 70px; border-radius: 14px; border: 3px solid rgba(255,255,255,0.75); color: #fff; font: 800 32px/64px Inter, sans-serif; text-align: center; background: rgba(16,37,66,0.6); } #a4-v3 { width: 248px; border-color: #F2D58A; color: #F2D58A; }"
    write("s04", css, html, js); scenes.append(("s04", S, D))

# ---------------------------------------------------------------- 05 c05  11.60–14.20  "to make all this simple we created…"
def s05():
    S, D = 11.6, 2.6
    h, j = shot("a5", "c05", D, push=1.1)
    html = h + '<div class="shade-top"></div>' + \
        ln("a5-t1", 300, 46, "இவை அனைத்தையும்", "f-ta", lh=1.5) + \
        ln("a5-t2", 372, 46, "எளிமையாக்கத்தான்", "f-ta cyan-t", lh=1.5) + \
        ln("a5-t3", 444, 46, "உருவாக்கியிருக்கோம்…", "f-ta", lh=1.5)
    js = j + '''
    up("#a5-t1 span", 0.0); up("#a5-t2 span", 0.8); up("#a5-t3 span", 1.68);'''
    write("s05", "", html, js); scenes.append(("s05", S, D))

# ---------------------------------------------------------------- 06 c06  14.20–15.38  "SevenOS Gallery" — push into the laptop
def s06():
    S, D = 14.2, 1.18
    h, j = shot("a6", "c06", D, push=1.0, settle=False)
    html = h + '<div class="flash" id="a6-fl"></div>'
    js = j + '''
    tl.fromTo("#a6-glogo", { opacity: 0, scale: 0.8 }, { opacity: 1, scale: 1, duration: 0.4, ease: "expo.out" }, 0.0);
    tl.fromTo("#a6-cam", { scale: 1 }, { scale: 2.35, duration: 1.18, ease: "power3.in", transformOrigin: "648px 1035px" }, 0);
    tl.fromTo("#a6-fl", { opacity: 0 }, { opacity: 0.9, duration: 0.2, ease: "power2.in" }, 0.98);'''
    write("s06", "", html, js); scenes.append(("s06", S, D))

# ---------------------------------------------------------------- 07 features 15.38–19.28 (real product footage + flipbook card)
def s07():
    S, D = 15.38, 3.9
    flip = ('<div id="f7-book" data-layout-ignore>'
            '<div class="bk-page bk-l"><img src="assets/images/p2.webp" alt="" /></div>'
            '<div class="bk-page bk-r"><img src="assets/images/p4.webp" alt="" /></div>'
            '<div class="bk-flip" id="f7-flip"><div class="bk-face"><img src="assets/images/p1.webp" alt="" /></div>'
            '<div class="bk-face bk-back"><img src="assets/images/p6.webp" alt="" /></div></div>'
            '<div class="bk-spine"></div></div>')
    html = f'''<div class="bg-navy"></div><div class="glow-c"></div>
    <div class="ftg" id="f7-w1" data-layout-ignore><video id="f7-v1" class="clip" data-start="0" data-duration="1.0" muted playsinline src="assets/video/share.mp4" style="top:-400px"></video></div>
    <div class="ftg ftg-hero" id="f7-w2" data-layout-ignore><video id="f7-v2" class="clip" data-start="1.0" data-duration="1.8" muted playsinline src="assets/video/sheet.mp4" style="top:-470px"></video></div>
    {flip}
    <div class="fade-top"></div>
    {ln("f7-k0", 300, 30, "SEVENOS GALLERY", extra="letter-spacing:0.3em;color:#22D3EE;")}
    {ln("f7-a", 356, 82, "PHOTO SHARING")}
    {ln("f7-b1", 350, 84, '<em class="cyan-t">SHEET-BY-SHEET</em>', extra="letter-spacing:-0.03em;")}
    {ln("f7-b2", 456, 48, "ALBUM PHOTO SELECTION")}
    {ln("f7-c", 356, 78, "DIGITAL FLIPBOOK", extra="letter-spacing:-0.03em;")}
    <div class="flash" id="f7-fl"></div>'''
    css = '''.ftg { position: absolute; left: 0; top: 560px; width: 1080px; height: 1360px; overflow: hidden; }
    .ftg video { position: absolute; left: 0; width: 1080px; height: 1920px; }
    .ftg-hero { box-shadow: inset 0 0 0 4px rgba(34,211,238,0.9); }
    .fade-top { position: absolute; left: 0; top: 520px; width: 1080px; height: 80px; background: linear-gradient(180deg, #08182D, rgba(8,24,45,0)); }
    #f7-book { position: absolute; left: 90px; top: 700px; width: 900px; height: 600px; perspective: 2200px; }
    .bk-page, .bk-face { position: absolute; top: 0; width: 450px; height: 600px; overflow: hidden; background: #fff; border: 10px solid #fff; }
    .bk-page img, .bk-face img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .bk-l { left: 0; border-radius: 10px 0 0 10px; } .bk-r { left: 450px; border-radius: 0 10px 10px 0; }
    .bk-flip { position: absolute; left: 450px; top: 0; width: 450px; height: 600px; transform-style: preserve-3d; }
    .bk-face { left: 0; backface-visibility: hidden; } .bk-back { transform: rotateY(180deg); }
    .bk-spine { position: absolute; left: 440px; top: 0; width: 20px; height: 600px; background: linear-gradient(90deg, rgba(0,0,0,0), rgba(0,0,0,0.35), rgba(0,0,0,0)); }'''
    js = '''tl.fromTo("#f7-fl", { opacity: 0.9 }, { opacity: 0, duration: 0.35, ease: "power2.out" }, 0);
    up("#f7-k0 span", 0.0, 0.4); up("#f7-a span", 0.0, 0.4);
    tl.fromTo("#f7-w1", { opacity: 0, y: 120 }, { opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }, 0);
    out("#f7-a", 0.95, 0.12); tl.set("#f7-w1", { opacity: 0 }, 1.0);
    // 16.38 Sheet by Sheet Album Photo Selection — the hero feature: bigger label, cyan frame, gentle push
    up("#f7-b1 span", 1.0, 0.4); up("#f7-b2 span", 1.22, 0.4);
    tl.fromTo("#f7-w2", { opacity: 0, scale: 0.9 }, { opacity: 1, scale: 1, duration: 0.4, ease: "expo.out" }, 1.0);
    tl.fromTo("#f7-w2", { scale: 1 }, { scale: 1.04, duration: 1.4, ease: "none", immediateRender: false }, 1.4);
    out("#f7-b1", 2.75, 0.12); out("#f7-b2", 2.75, 0.12); tl.set("#f7-w2", { opacity: 0 }, 2.8);
    // 18.18 Digital Flipbook (illustration only: no Flipbook screen recording was supplied)
    up("#f7-c span", 2.8, 0.4);
    tl.fromTo("#f7-book", { opacity: 0, y: 140 }, { opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }, 2.8);
    tl.fromTo("#f7-flip", { rotationY: 0 }, { rotationY: -180, duration: 0.75, ease: "power2.inOut", transformOrigin: "0px 300px" }, 3.05);'''
    write("s07", css, html, js); scenes.append(("s07", S, D))

# ---------------------------------------------------------------- 08 c07  19.28–21.38  "all in one platform"
def s08():
    S, D = 19.28, 2.1
    h, j = shot("a8", "c07", D, push=1.07)
    chips = "".join(f'<div class="chip" id="a8-c{i}" style="top:{1000 + (i - 1) * 82}px">{t}</div>'
                    for i, t in ((1, "PHOTO SHARING"), (2, "SHEET-BY-SHEET SELECTION"), (3, "DIGITAL FLIPBOOK")))
    html = h + '<div class="shade-top"></div><div class="shade-low"></div>' + \
        ln("a8-t1", 300, 44, "அனைத்தும் ஒரே platform-ல்!", "f-ta", lh=1.5) + \
        ln("a8-k1", 376, 78, "ALL IN ONE") + ln("a8-k2", 466, 78, '<em class="cyan-t">PLATFORM</em>') + chips
    js = j + '''
    up("#a8-t1 span", 0.3); pop("#a8-c1", 0.05, 0.35); pop("#a8-c2", 0.2, 0.35); pop("#a8-c3", 0.35, 0.35);
    up("#a8-k1 span", 1.0, 0.4); up("#a8-k2 span", 1.24, 0.4);'''
    css = ".chip { position: absolute; left: 190px; width: 628px; height: 66px; border-radius: 33px; background: rgba(8,24,45,0.78); border: 2px solid #22D3EE; color: #fff; font: 800 30px/62px Inter, sans-serif; text-align: center; letter-spacing: 0.04em; }"
    write("s08", css, html, js); scenes.append(("s08", S, D))

# ---------------------------------------------------------------- 09 c08  21.38–25.70  "now, from the beginning of SevenOS's growth…"
def s09():
    S, D = 21.38, 4.32
    h, j = shot("a9", "c08", D, push=1.12)
    html = h + '<div class="goldlight" id="a9-gl"></div><div class="shade-top"></div>' + \
        ln("a9-t1", 300, 46, "இப்போது,", "f-ta gold-t", lh=1.5) + \
        ln("a9-t2", 372, 46, "SevenOS வளர்ச்சியில்", "f-ta", lh=1.5) + \
        ln("a9-t3", 444, 46, "ஆரம்பத்திலிருந்தே", "f-ta", lh=1.5) + \
        ln("a9-t4", 516, 46, "எங்களுடன் இணையும்…", "f-ta gold-t", lh=1.5)
    js = j + '''
    tl.fromTo("#a9-gl", { opacity: 0, x: -500 }, { opacity: 1, x: 0, duration: 3.5, ease: "power1.inOut" }, 0.2);
    up("#a9-t1 span", 0.0); up("#a9-t2 span", 0.42); up("#a9-t3 span", 2.5); up("#a9-t4 span", 3.38);'''
    write("s09", "", html, js); scenes.append(("s09", S, D))

# ---------------------------------------------------------------- 10 c09  25.70–28.84  "a special opportunity for the first 100 studios"
def s10():
    S, D = 25.7, 3.14
    h, j = shot("b0", "c09", D, push=1.1)
    html = h + '<div class="goldlight" style="opacity:1"></div><div class="shade-top"></div><div class="shade-low"></div>' + \
        ln("b0-t1", 300, 40, "THE FIRST", extra="letter-spacing:0.3em;") + \
        ln("b0-t2", 360, 58, "PHOTOGRAPHY STUDIOS") + \
        ln("b0-t3", 446, 46, "ஒரு பிரத்யேக வாய்ப்பு!", "f-ta gold-t", lh=1.5) + \
        ln("b0-k", 985, 220, '<em class="goldgrad">100</em>', lh=1.0, extra="letter-spacing:-0.04em;") + \
        sparks("b0", 16, 77, 180, 900, 1010, 1220)
    js = j + '''
    up("#b0-t1 span", 0.0, 0.4); up("#b0-t2 span", 0.5, 0.45); up("#b0-t3 span", 1.86, 0.5);
    tl.fromTo("#b0-k span", { yPercent: 118, scale: 1 }, { yPercent: 0, duration: 0.55, ease: "expo.out" }, 0.36);
    tl.fromTo(".b0-spk", { opacity: 0, scale: 0 }, { opacity: 1, scale: 1, duration: 0.4, stagger: 0.05, ease: "back.out(2)" }, 0.6);
    tl.to(".b0-spk", { opacity: 0.2, duration: 0.5, stagger: 0.05, yoyo: true, repeat: 2, ease: "sine.inOut" }, 1.4);'''
    write("s10", "", html, js); scenes.append(("s10", S, D))

# ---------------------------------------------------------------- 11 Founding reveal  28.84–32.30
def s11():
    S, D = 28.84, 3.46
    html = f'''<div class="bg-navy"></div><div class="rays" id="f11-rays"></div>
    {laurel_svg("f11-lau", 800, 460, 340, 205, 238, 140).replace('class="f11-lau"', 'class="f11-lau" id="f11-lau"')}
    {ln("f11-a", 300, 64, "SEVENOS", extra="letter-spacing:0.32em;")}
    {ln("f11-b", 384, 112, '<em class="goldgrad">FOUNDING</em>', extra="letter-spacing:0.02em;")}
    {ln("f11-c", 500, 330, '<em class="goldgrad">100</em>', lh=1.0, extra="letter-spacing:-0.05em;")}
    {ln("f11-d", 836, 110, "STUDIOS", extra="letter-spacing:0.14em;")}
    {ln("f11-e", 980, 52, "Be part of our beginning.", "f-serif", lh=1.3)}
    <div class="note" id="f11-f">EXCLUSIVE TO THE FIRST 100 ELIGIBLE<br />PHOTOGRAPHY STUDIOS.</div>
    {sparks("f11", 26, 4242, 140, 940, 470, 860)}
    <div class="flash gold" id="f11-fl"></div>'''
    css = '''.f11-lau { position: absolute; left: 140px; top: 435px; }
    .rays { position: absolute; left: -460px; top: -300px; width: 2000px; height: 2000px; background: repeating-conic-gradient(from 0deg at 50% 50%, rgba(212,175,55,0.16) 0deg 5deg, rgba(212,175,55,0) 5deg 15deg); -webkit-mask-image: radial-gradient(circle at 50% 50%, #000 0, rgba(0,0,0,0) 62%); mask-image: radial-gradient(circle at 50% 50%, #000 0, rgba(0,0,0,0) 62%); }
    .note { position: absolute; left: 120px; top: 1090px; width: 768px; text-align: center; color: #fff; font: 700 32px/44px Inter, sans-serif; letter-spacing: 0.04em; }'''
    js = '''tl.fromTo("#f11-fl", { opacity: 0.85 }, { opacity: 0, duration: 0.5, ease: "power2.out" }, 0);
    up("#f11-a span", 0.0, 0.45); up("#f11-b span", 0.56, 0.45);
    tl.fromTo("#f11-c span", { yPercent: 118 }, { yPercent: 0, duration: 0.5, ease: "expo.out" }, 1.04);
    tl.fromTo("#f11-lau", { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.6, ease: "back.out(1.6)" }, 1.1);
    tl.fromTo("#f11-rays", { opacity: 0, rotation: 0 }, { opacity: 1, rotation: 24, duration: 3.4, ease: "none" }, 0.9);
    tl.fromTo(".f11-spk", { opacity: 0, scale: 0 }, { opacity: 1, scale: 1, duration: 0.35, stagger: 0.03, ease: "back.out(2)" }, 1.15);
    up("#f11-d span", 1.24, 0.45);
    up("#f11-e span", 1.66, 0.5); rise("#f11-f", 1.75, 0.45);'''
    write("s11", css, html, js); scenes.append(("s11", S, D))

# ---------------------------------------------------------------- 12 Pricing  32.30–47.70 (c10, then c11 from 41.44)
def s12():
    S, D = 32.3, 15.4
    L = lambda g: round(g - S, 2)
    h10, j10 = shot("p0", "c10", L(41.44), push=1.06, offset=560, settle=False)
    h11, j11 = shot("p1", "c11", D - L(41.44), push=1.06, offset=560, settle=False)
    j11 = j11.replace(", 0);", f", {L(41.44)});")
    def card(i, label, sub, old, new, extra=""):
        return f'''<div class="pc" id="pc{i}">
      <div class="pc-l">{label}</div><div class="pc-s">{sub}</div>
      <div class="pc-o" id="pc{i}-o"><span class="old">{old}<i class="strike" id="pc{i}-x"></i></span></div>
      {extra}<div class="pc-n" id="pc{i}-n"><em class="goldgrad">{new}</em></div>
    </div>'''
    cards = card(1, "MONTHLY", "1 MONTH", "₹599", "₹100") + card(2, "QUARTERLY", "3 MONTHS", "₹1,500", "₹500") + \
        card(3, "HALF-YEARLY", "6 MONTHS", "₹2,850", "₹1,000") + \
        card(4, "YEARLY", "ONE FULL YEAR", "₹5,400", "₹1,500", '<div class="pc-j" id="pc4-j">just</div>').replace(
            '</div>\n    </div>', '</div>\n      <div class="save" id="pc4-s">SAVE ₹3,900</div>\n    </div>')
    mini = "".join(f'<div class="mc" id="mc{i}"><div class="mc-l">{l}</div><div class="mc-o">{o}</div><div class="mc-n">{n}</div></div>'
                   for i, (l, o, n) in enumerate((("MONTHLY", "₹599", "₹100"), ("QUARTERLY", "₹1,500", "₹500"), ("HALF-YEARLY", "₹2,850", "₹1,000")), 1))
    grid = f'''<div id="pgrid" data-layout-ignore>{mini}
      <div class="yc" id="yc"><div class="yc-l">YEARLY · ONE FULL YEAR</div><div class="yc-o">₹5,400</div>
      <div class="yc-j">just</div><div class="yc-n"><em class="goldgrad">₹1,500</em></div><div class="save" style="left:214px;top:300px">SAVE ₹3,900</div></div></div>'''
    html = f'''<div class="bg-navy"></div><div class="glow-g"></div>
    <div id="p-c10">{h10}</div><div id="p-c11">{h11}</div>
    <div class="chip-g" id="p-chip">FIRST SUBSCRIPTION ONLY</div>
    <div id="p-cards" data-layout-ignore>{cards}</div>
    {grid}
    <div class="disc" id="p-disc">Special prices apply to the first purchased subscription period only. Exclusive to the first 100 eligible studios across all subscription durations.</div>'''
    css = '''.off { -webkit-mask-image: linear-gradient(180deg, rgba(0,0,0,0) 0, #000 380px); mask-image: linear-gradient(180deg, rgba(0,0,0,0) 0, #000 380px); }
    .chip-g { position: absolute; left: 260px; top: 296px; width: 488px; height: 56px; border-radius: 28px; border: 2px solid #D4AF37; background: rgba(8,24,45,0.85); color: #F2D58A; font: 800 28px/52px Inter, sans-serif; letter-spacing: 0.1em; text-align: center; }
    .pc { position: absolute; left: 120px; top: 376px; width: 768px; height: 590px; border-radius: 40px; background: linear-gradient(160deg, #102542, #08182D 70%); border: 3px solid rgba(212,175,55,0.85); box-shadow: 0 30px 90px rgba(0,0,0,0.55), 0 0 70px rgba(212,175,55,0.18); text-align: center; color: #fff; overflow: hidden; }
    .pc-l { position: absolute; left: 0; top: 40px; width: 768px; font: 900 46px/56px Inter, sans-serif; letter-spacing: 0.22em; color: #D4AF37; }
    .pc-s { position: absolute; left: 0; top: 104px; width: 768px; font: 800 36px/44px Inter, sans-serif; letter-spacing: 0.06em; color: rgba(255,255,255,0.85); }
    .pc-o { position: absolute; left: 0; top: 166px; width: 768px; font: 800 86px/100px Inter, sans-serif; color: rgba(255,255,255,0.62); }
    .old { position: relative; display: inline-block; }
    .strike { position: absolute; left: -8%; top: 48%; width: 116%; height: 8px; border-radius: 4px; background: #E5484D; }
    .pc-n { position: absolute; left: 0; top: 290px; width: 768px; font: 900 210px/230px Inter, sans-serif; letter-spacing: -0.04em; }
    #pc4 .pc-n { top: 318px; font-size: 176px; line-height: 196px; }
    .pc-j { position: absolute; left: 0; top: 266px; width: 768px; font: italic 700 52px/60px "Playfair Display", serif; color: #F2D58A; }
    .save { position: absolute; left: 214px; top: 512px; width: 340px; height: 60px; border-radius: 30px; background: linear-gradient(90deg, #22D3EE, #2563EB); color: #fff; font: 900 34px/60px Inter, sans-serif; letter-spacing: 0.04em; }
    #pgrid { position: absolute; left: 120px; top: 376px; width: 768px; height: 590px; }
    .mc { position: absolute; top: 0; width: 244px; height: 196px; border-radius: 26px; background: rgba(16,37,66,0.92); border: 2px solid rgba(212,175,55,0.5); text-align: center; color: #fff; }
    #mc1 { left: 0; } #mc2 { left: 262px; } #mc3 { left: 524px; }
    .mc-l { margin-top: 18px; font: 900 28px/34px Inter, sans-serif; letter-spacing: 0.04em; color: #D4AF37; }
    .mc-o { margin-top: 8px; font: 700 30px/36px Inter, sans-serif; color: rgba(255,255,255,0.6); text-decoration: line-through; text-decoration-color: #E5484D; text-decoration-thickness: 4px; }
    .mc-n { margin-top: 6px; font: 900 66px/76px Inter, sans-serif; color: #fff; }
    .yc { position: absolute; left: 0; top: 214px; width: 768px; height: 376px; border-radius: 34px; background: linear-gradient(160deg, #1a2f52, #08182D); border: 4px solid #D4AF37; box-shadow: 0 0 80px rgba(212,175,55,0.45); text-align: center; color: #fff; }
    .yc-l { position: absolute; left: 0; top: 26px; width: 768px; font: 900 34px/42px Inter, sans-serif; letter-spacing: 0.1em; color: #D4AF37; }
    .yc-o { position: absolute; left: 0; top: 78px; width: 768px; font: 800 50px/60px Inter, sans-serif; color: rgba(255,255,255,0.6); text-decoration: line-through; text-decoration-color: #E5484D; text-decoration-thickness: 6px; }
    .yc-j { position: absolute; left: 0; top: 136px; width: 768px; font: italic 700 44px/50px "Playfair Display", serif; color: #F2D58A; }
    .yc-n { position: absolute; left: 0; top: 176px; width: 768px; font: 900 120px/130px Inter, sans-serif; letter-spacing: -0.03em; }
    .disc { position: absolute; left: 120px; top: 988px; width: 768px; text-align: center; color: rgba(255,255,255,0.92); font: 500 28px/38px Inter, sans-serif; }'''
    js = [j10, j11]
    js.append(f'tl.set("#p-c11", {{ opacity: 0 }}, 0); tl.set("#p-c11", {{ opacity: 1 }}, {L(41.44)}); tl.set("#p-c10", {{ opacity: 0 }}, {L(41.44)});')
    js.append('fin("#p-c10", 0, 0.5); pop("#p-chip", 0.1, 0.4); fin("#p-disc", 0.5, 0.6);')
    # card timings: (in, old-price in, strike, new price)
    T = {1: (32.3, 33.44, 34.78, 35.9), 2: (36.64, 36.64, 37.4, 38.12), 3: (39.1, 39.1, 39.7, 40.5), 4: (41.44, 41.44, 43.3, 44.98)}
    for i, (a, o, x, n) in T.items():
        js.append(f'tl.fromTo("#pc{i}", {{ opacity: 0, x: 320 }}, {{ opacity: 1, x: 0, duration: 0.45, ease: "power3.out" }}, {L(a)});')
        js.append(f'fin("#pc{i}-o", {L(o) + (0.15 if o == a else 0)}, 0.3);')
        js.append(f'tl.fromTo("#pc{i}-x", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.3, ease: "power2.out", transformOrigin: "0% 50%" }}, {L(x)});')
        js.append(f'tl.fromTo("#pc{i}-n", {{ opacity: 0, scale: 1.8 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "expo.out" }}, {L(n)});')
        nxt = {1: 36.64, 2: 39.1, 3: 41.44, 4: 45.9}[i]
        js.append(f'tl.to("#pc{i}", {{ opacity: 0, x: -320, duration: 0.3, ease: "power2.in" }}, {L(nxt) - 0.3});')
    js.append(f'fin("#pc4-j", {L(44.6)}, 0.3); pop("#pc4-s", {L(45.36)}, 0.4);')
    js.append(f'tl.fromTo("#pgrid", {{ opacity: 0, scale: 0.92 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "expo.out" }}, {L(45.9)});')
    js.append(f'tl.fromTo(".mc", {{ y: -40, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.35, stagger: 0.08, ease: "power3.out" }}, {L(45.95)});')
    js.append(f'tl.fromTo("#yc", {{ scale: 1 }}, {{ scale: 1.03, duration: 0.5, yoyo: true, repeat: 2, ease: "sine.inOut" }}, {L(46.4)});')
    write("s12", css, html, "\n    ".join(js)); scenes.append(("s12", S, D))

# ---------------------------------------------------------------- 13 Privileges  47.70–55.92 (c12)
def s13():
    S, D = 47.7, 8.22
    L = lambda g: round(g - S, 2)
    h, j = shot("q0", "c12", D, push=1.06, offset=660, settle=False)
    rows = [("q1", "★", "LIFETIME FOUNDING STUDIO RECOGNITION", "நிரந்தர Founding Studio அங்கீகாரம்", ""),
            ("q2", "↻", "EXCLUSIVE FUTURE RENEWAL BENEFITS", "எதிர்கால Renewal-களில் பிரத்யேக சலுகைகள்", ""),
            ("q3", "", "UPCOMING SEVENOS BUSINESS OS — FREE STARTER PACK", "SevenOS Business OS-ன் இலவச Starter Pack", '<div class="soon" id="q3-soon">COMING SOON</div>')]
    rh = ""
    for k, (i, ic, t, ta, ex) in enumerate(rows):
        icon = (f'<div class="ic">{ic}</div>' if ic else '<div class="ic ic-logo"><img src="assets/images/logo-sevenos.png" alt="SevenOS" /></div>')
        rh += f'<div class="row" id="{i}" style="top:{604 + k * 205}px">{icon}<div class="rt">{t}</div><div class="rta">{ta}</div>{ex}</div>'
    emb = (f'<div id="q-emb" data-layout-ignore>{laurel_svg("q-lau", 470, 300, 140)}<div class="emb"><div class="emb-in">'
           '<div class="e1">★</div><div class="e2">SEVENOS</div><div class="e3">FOUNDING</div><div class="e3">STUDIO</div></div></div></div>')
    html = f'<div class="bg-navy"></div><div class="glow-g"></div>{h}{emb}{rh}'
    css = '''.off { -webkit-mask-image: linear-gradient(180deg, rgba(0,0,0,0) 0, #000 380px); mask-image: linear-gradient(180deg, rgba(0,0,0,0) 0, #000 380px); }
    #q-emb { position: absolute; left: 305px; top: 286px; width: 470px; height: 300px; }
    .q-lau { position: absolute; left: 0; top: 30px; }
    .emb { position: absolute; left: 100px; top: 16px; width: 270px; height: 270px; border-radius: 50%; background: conic-gradient(from 210deg, #9C7A1E, #F7E7A9, #D4AF37, #9C7A1E, #F7E7A9, #9C7A1E); padding: 9px; box-shadow: 0 0 60px rgba(212,175,55,0.5); }
    .emb-in { width: 252px; height: 252px; border-radius: 50%; background: radial-gradient(circle at 50% 35%, #1a2f52, #08182D 70%); border: 2px solid rgba(247,231,169,0.6); text-align: center; color: #fff; padding-top: 30px; }
    .e1 { font: 900 38px/42px Inter, sans-serif; color: #F2D58A; }
    .e2 { font: 800 28px/36px Inter, sans-serif; letter-spacing: 0.22em; margin-top: 6px; }
    .e3 { font: 900 36px/42px Inter, sans-serif; color: #D4AF37; letter-spacing: 0.04em; }
    .row { position: absolute; left: 120px; width: 768px; height: 180px; border-radius: 26px; background: rgba(16,37,66,0.88); border: 2px solid rgba(212,175,55,0.45); }
    .ic { position: absolute; left: 20px; top: 48px; width: 84px; height: 84px; border-radius: 50%; border: 3px solid #D4AF37; color: #F2D58A; font: 900 44px/78px Inter, sans-serif; text-align: center; }
    .ic-logo { background: #fff; overflow: hidden; } .ic-logo img { width: 78px; height: 78px; object-fit: contain; display: block; }
    .rt { position: absolute; left: 124px; top: 18px; width: 620px; color: #fff; font: 900 31px/38px Inter, sans-serif; }
    .rta { position: absolute; left: 124px; top: 100px; width: 624px; color: #F2D58A; font: 700 28px/36px "Noto Sans Tamil", sans-serif; }
    
    .soon { position: absolute; left: 520px; top: -26px; width: 230px; height: 46px; border-radius: 23px; background: #22D3EE; color: #08182D; font: 900 28px/46px Inter, sans-serif; text-align: center; letter-spacing: 0.06em; box-shadow: 0 6px 20px rgba(0,0,0,0.4); }'''
    js = [j, 'fin("#q0-cam", 0, 0.5);',
          'tl.fromTo("#q-emb", { opacity: 0, scale: 0.4, rotation: -25 }, { opacity: 1, scale: 1, rotation: 0, duration: 0.7, ease: "back.out(1.6)" }, 0.0);',
          'tl.fromTo("#q-emb", { scale: 1 }, { scale: 1.04, duration: 0.8, yoyo: true, repeat: 7, ease: "sine.inOut", immediateRender: false }, 1.0);']
    for i, t in (("q1", 47.76), ("q2", 49.74), ("q3", 51.98)):
        js.append(f'tl.fromTo("#{i}", {{ opacity: 0, x: 260 }}, {{ opacity: 1, x: 0, duration: 0.45, ease: "power3.out" }}, {max(0.2, L(t))});')
    js.append(f'pop("#q3-soon", {L(53.5)}, 0.45);')
    write("s13", css, html, "\n    ".join(js)); scenes.append(("s13", S, D))

# ---------------------------------------------------------------- 14 c13  55.92–57.94  "not just a price offer"
def s14():
    S, D = 55.92, 2.02
    h, j = shot("r0", "c13", D, push=1.08)
    html = h + '<div class="shade-top"></div>' + ln("r0-k1", 300, 70, "NOT JUST A") + \
        ln("r0-k2", 384, 92, '<em class="gold-t">SUBSCRIPTION.</em>', extra="letter-spacing:-0.03em;") + \
        ln("r0-t1", 500, 40, "இது வெறும் விலைச் சலுகை", "f-ta", lh=1.5) + ln("r0-t2", 560, 40, "மட்டும் அல்ல…", "f-ta", lh=1.5)
    js = j + '''
    up("#r0-k1 span", 0.0, 0.4); up("#r0-k2 span", 0.22, 0.45); up("#r0-t1 span", 0.45, 0.45); up("#r0-t2 span", 0.6, 0.45);'''
    write("s14", "", html, js); scenes.append(("s14", S, D))

# ---------------------------------------------------------------- 15 c14  57.94–60.36  "an opportunity to grow together with us"
def s15():
    S, D = 57.94, 2.42
    h, j = shot("r1", "c14", D, push=1.08)
    html = h + '<div class="flash" id="r1-fl"></div><div class="shade-top"></div>' + \
        ln("r1-a", 300, 46, "Be part of our beginning.", "f-serif", lh=1.3) + \
        ln("r1-b", 372, 52, "BUILT FOR PHOTOGRAPHERS.", extra="letter-spacing:-0.03em;") + \
        ln("r1-c", 440, 46, '<em class="cyan-t">GROWING WITH</em> PHOTOGRAPHERS.', extra="letter-spacing:-0.04em;") + \
        ln("r1-t", 504, 36, "எங்களுடன் இணைந்து", "f-ta gold-t", lh=1.5) + ln("r1-t2", 558, 36, "வளர்வதற்கான ஒரு வாய்ப்பு.", "f-ta gold-t", lh=1.5)
    js = j + '''
    tl.fromTo("#r1-fl", { opacity: 0 }, { opacity: 0.7, duration: 0.05 }, 0.1); tl.to("#r1-fl", { opacity: 0, duration: 0.3 }, 0.16);
    up("#r1-a span", 0.0, 0.45); up("#r1-b span", 0.4, 0.45); up("#r1-c span", 0.9, 0.45); up("#r1-t span", 1.15, 0.45); up("#r1-t2 span", 1.3, 0.45);'''
    write("s15", "", html, js); scenes.append(("s15", S, D))

# ---------------------------------------------------------------- 16 c15  60.36–64.22  "be one of the first 100 studios — join today"
def s16():
    S, D = 60.36, 3.86
    h, j = shot("r2", "c15", D, push=1.08)
    html = h + '<div class="shade-top"></div><div class="shade-low"></div>' + ln("r2-a", 300, 72, "BE ONE OF") + \
        ln("r2-b", 386, 84, 'THE FIRST <em class="goldgrad">100.</em>') + \
        ln("r2-t", 490, 40, "முதல் 100 Studios-ல்", "f-ta", lh=1.5) + ln("r2-t3", 550, 40, "நீங்களும் ஒருவராகுங்கள்.", "f-ta", lh=1.5) + \
        '<div class="join" id="r2-j">JOIN NOW</div>' + ln("r2-t2", 1112, 40, "இன்றே இணையுங்கள்!", "f-ta gold-t", lh=1.5) + \
        '<div class="urls" id="r2-u">www.sevenos.app</div>'
    css = '''.join { position: absolute; left: 270px; top: 980px; width: 468px; height: 116px; border-radius: 58px; background: linear-gradient(180deg, #F7E7A9, #D4AF37); color: #08182D; font: 900 56px/116px Inter, sans-serif; text-align: center; letter-spacing: 0.06em; box-shadow: 0 0 60px rgba(212,175,55,0.6); }
    .urls { position: absolute; left: 120px; top: 1180px; width: 768px; text-align: center; color: #fff; font: 800 44px/56px Inter, sans-serif; }'''
    js = j + '''
    up("#r2-a span", 0.36, 0.45); up("#r2-b span", 0.62, 0.45); up("#r2-t span", 1.36, 0.45); up("#r2-t3 span", 1.5, 0.45);
    pop("#r2-j", 2.68, 0.45); up("#r2-t2 span", 2.9, 0.45); rise("#r2-u", 3.1, 0.4);
    tl.fromTo("#r2-j", { scale: 1 }, { scale: 1.05, duration: 0.3, yoyo: true, repeat: 1, ease: "sine.inOut", immediateRender: false }, 3.2);'''
    write("s16", css, html, js); scenes.append(("s16", S, D))

# ---------------------------------------------------------------- 17 End card c16  64.22–68.40  www.sevenos.app
def s17():
    S, D = 64.22, round(TOTAL - 64.22, 2)
    h, j = shot("e0", "c16", D, push=1.05, offset=250)
    html = h + '<div class="shade-top"></div><div class="shade-low"></div>' + \
        '<div class="lcard" id="e0-logo"><img src="assets/images/logo-sevenos.png" alt="SevenOS" /></div>' + \
        ln("e0-t", 512, 52, 'FOUNDING <em class="goldgrad">100</em> STUDIOS', extra="letter-spacing:0.02em;") + \
        ln("e0-b", 584, 40, "BE ONE OF THE FIRST 100.") + \
        '<div class="pill" id="e0-p"><div class="url">www.sevenos.app</div></div>' + \
        '<div class="join2" id="e0-j">JOIN NOW</div>'
    css = '''.lcard { position: absolute; left: 430px; top: 290px; width: 220px; height: 220px; border-radius: 40px; background: #fff; overflow: hidden; box-shadow: 0 30px 80px rgba(0,0,0,0.5), 0 0 60px rgba(34,211,238,0.35); }
    .lcard img { width: 220px; height: 220px; object-fit: contain; display: block; }
    .pill { position: absolute; left: 120px; top: 650px; width: 768px; height: 150px; border-radius: 75px; background: linear-gradient(90deg, #22D3EE, #2563EB); box-shadow: 0 0 0 4px rgba(255,255,255,0.2), 0 24px 80px rgba(34,211,238,0.6); }
    .url { position: absolute; left: 0; top: 0; width: 768px; height: 150px; text-align: center; color: #fff; font: 900 76px/150px Inter, sans-serif; letter-spacing: -0.03em; white-space: nowrap; }
    .off { -webkit-mask-image: linear-gradient(180deg, rgba(0,0,0,0) 0, #000 300px); mask-image: linear-gradient(180deg, rgba(0,0,0,0) 0, #000 300px); }
    .join2 { position: absolute; left: 340px; top: 826px; width: 328px; height: 90px; border-radius: 45px; background: linear-gradient(180deg, #F7E7A9, #D4AF37); color: #08182D; font: 900 42px/90px Inter, sans-serif; text-align: center; letter-spacing: 0.06em; }'''
    js = j + '''
    tl.fromTo("#e0-logo", { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.55, ease: "back.out(1.6)" }, 0.0);
    up("#e0-t span", 0.25, 0.45); up("#e0-b span", 0.35, 0.45);
    tl.fromTo("#e0-p", { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.8)" }, 0.0);
    pop("#e0-j", 0.5, 0.4);
    tl.fromTo("#e0-p", { scale: 1 }, { scale: 1.035, duration: 0.6, yoyo: true, repeat: 4, ease: "sine.inOut", immediateRender: false }, 1.2);'''
    write("s17", css, html, js); scenes.append(("s17", S, D))

for f in (s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17): f()

# ---------------------------------------------------------------- index
sfx = [  # id, file, global start, volume
    ("x-sh0", "shutter.wav", 0.14, 0.5), ("x-w1", "whoosh.mp3", 2.95, 0.22), ("x-n1", "notification.mp3", 6.85, 0.18),
    ("x-n2", "notification.mp3", 7.6, 0.16), ("x-v1", "click.mp3", 9.0, 0.4), ("x-v2", "click.mp3", 9.35, 0.4),
    ("x-v3", "click.mp3", 9.7, 0.45), ("x-wc", "whoosh-cinematic.mp3", 11.45, 0.22), ("x-sp1", "sparkle.mp3", 12.6, 0.14),
    ("x-ib1", "impact-bass-1.mp3", 14.2, 0.26), ("x-ws1", "whoosh-short.mp3", 15.1, 0.22), ("x-c1", "click-soft.mp3", 15.6, 0.45),
    ("x-ws2", "whoosh-short.mp3", 16.35, 0.2), ("x-c2", "click-soft.mp3", 16.7, 0.5), ("x-c3", "click-soft.mp3", 17.05, 0.5),
    ("x-c4", "click-soft.mp3", 17.45, 0.5), ("x-ws3", "whoosh-short.mp3", 18.15, 0.2), ("x-pg", "whoosh.mp3", 18.45, 0.16),
    ("x-p1", "pop.mp3", 19.33, 0.22), ("x-p2", "pop.mp3", 19.48, 0.22), ("x-p3", "pop.mp3", 19.63, 0.22), ("x-ch1", "chime.mp3", 20.3, 0.14),
    ("x-wc2", "whoosh-cinematic.mp3", 21.3, 0.16), ("x-sp2", "sparkle.mp3", 26.1, 0.16),
    ("x-ib2", "impact-bass-2.mp3", 28.84, 0.3), ("x-ib3", "impact-bass-2.mp3", 29.88, 0.3), ("x-sp3", "sparkle.mp3", 30.0, 0.18),
    ("x-w2", "whoosh.mp3", 32.25, 0.2), ("x-k1", "click.mp3", 33.44, 0.35), ("x-g1", "whoosh-short.mp3", 34.78, 0.22),
    ("x-ib4", "impact-bass-1.mp3", 35.9, 0.26), ("x-w3", "whoosh.mp3", 36.55, 0.2), ("x-g2", "whoosh-short.mp3", 37.4, 0.18),
    ("x-pp2", "pop.mp3", 38.12, 0.3), ("x-w4", "whoosh.mp3", 39.0, 0.2), ("x-g3", "whoosh-short.mp3", 39.7, 0.18),
    ("x-pp3", "pop.mp3", 40.5, 0.3), ("x-w5", "whoosh.mp3", 41.35, 0.2), ("x-g4", "whoosh-short.mp3", 43.3, 0.2),
    ("x-ib5", "impact-bass-2.mp3", 44.98, 0.3), ("x-ch2", "chime.mp3", 45.36, 0.16), ("x-w6", "whoosh.mp3", 45.85, 0.18),
    ("x-sp4", "sparkle.mp3", 47.7, 0.18), ("x-r1", "pop.mp3", 47.76, 0.24), ("x-r2", "pop.mp3", 49.74, 0.24),
    ("x-r3", "pop.mp3", 51.98, 0.24), ("x-pg2", "ping.mp3", 53.5, 0.16), ("x-wc3", "whoosh-cinematic.mp3", 55.8, 0.14),
    ("x-sh1", "shutter.wav", 58.04, 0.45), ("x-sh2", "shutter.wav", 58.42, 0.35), ("x-w7", "whoosh.mp3", 60.3, 0.18),
    ("x-pj", "pop.mp3", 63.04, 0.3), ("x-ib6", "impact-bass-1.mp3", 64.22, 0.26), ("x-sp5", "sparkle.mp3", 64.4, 0.16),
]
durs = {"shutter.wav": 0.42, "whoosh.mp3": 0.57, "notification.mp3": 2.45, "click.mp3": 0.36, "click-soft.mp3": 0.36,
        "whoosh-cinematic.mp3": 5.54, "sparkle.mp3": 1.8, "impact-bass-1.mp3": 2.11, "impact-bass-2.mp3": 2.59,
        "whoosh-short.mp3": 0.57, "pop.mp3": 0.72, "chime.mp3": 2.54, "ping.mp3": 1.32}
def sfx_vol(f, v):
    """Keep effects subtle under the voice: −9 dB overall, bass impacts a further −5 dB (measured on the stems)."""
    g = 0.35 * (0.55 if f.startswith("impact") or f.startswith("whoosh-cinematic") else 1.0)
    return round(v * g, 3)

hosts = "\n".join(
    f'      <div id="h-{n}" data-composition-id="{n}" data-composition-src="compositions/{n}.html" data-start="{s}" '
    f'data-duration="{d}" data-track-index="1" data-width="1080" data-height="1920" style="z-index: {i + 1}"></div>'
    for i, (n, s, d) in enumerate(scenes))
aud = "\n".join(
    f'      <audio id="{i}" class="clip" src="assets/audio/{f}" data-start="{s}" data-duration="{min(durs[f], round(TOTAL - s, 2))}" '
    f'data-track-index="{11 + k % 4}" data-volume="{sfx_vol(f, v)}"></audio>' for k, (i, f, s, v) in enumerate(sfx))
SHARED = '''
      @font-face { font-family: "Noto Sans Tamil"; src: url("assets/fonts/NotoSansTamil-Bold.ttf") format("truetype"); font-weight: 700; font-style: normal; }
      @font-face { font-family: "Noto Sans Tamil"; src: url("assets/fonts/NotoSansTamil-Regular.ttf") format("truetype"); font-weight: 400; font-style: normal; }
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #08182D; }
      #root { width: 100%; height: 100%; font-family: "Inter", sans-serif; }
      .cam { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; overflow: hidden; }
      .cam-in, .lyr { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }
      img.full { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; display: block; }
      .scr { position: absolute; left: 0; top: 0; transform-origin: 0 0; overflow: hidden; background: #000; }
      .sc-white, .sc-dark { width: 100%; height: 100%; display: flex; align-items: center; justify-content: center; background: #fff; overflow: hidden; }
      .sc-dark { background: #1b1b1b; display: block; }
      .poster { width: 300px; height: 660px; background: radial-gradient(circle at 50% 40%, #1a2f52, #08182D 75%); text-align: center; color: #fff; padding-top: 150px; font-family: Inter, sans-serif; }
      .po-a { font: 800 30px/36px Inter; letter-spacing: 0.2em; } .po-b { font: 900 44px/52px Inter; color: #D4AF37; }
      .po-c { font: 900 150px/160px Inter; color: #D4AF37; letter-spacing: -0.05em; } .po-d { font: 900 40px/48px Inter; letter-spacing: 0.1em; }
      .vig { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; background: radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.42)); }
      .shade-top { position: absolute; left: 0; top: 0; width: 1080px; height: 860px; background: linear-gradient(180deg, rgba(8,24,45,0.88), rgba(8,24,45,0.6) 48%, rgba(8,24,45,0)); }
      .shade-low { position: absolute; left: 0; top: 860px; width: 1080px; height: 560px; background: linear-gradient(180deg, rgba(8,24,45,0), rgba(8,24,45,0.7) 35%, rgba(8,24,45,0.7) 75%, rgba(8,24,45,0)); }
      .bg-navy { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; background: radial-gradient(ellipse at 50% 30%, #102542, #08182D 70%); }
      .glow-c { position: absolute; left: -200px; top: 200px; width: 1480px; height: 900px; background: radial-gradient(ellipse, rgba(34,211,238,0.25), rgba(34,211,238,0) 65%); }
      .glow-g { position: absolute; left: -200px; top: 250px; width: 1480px; height: 900px; background: radial-gradient(ellipse, rgba(212,175,55,0.22), rgba(212,175,55,0) 65%); }
      .goldlight { position: absolute; left: -200px; top: 0; width: 1480px; height: 1920px; background: radial-gradient(ellipse at 20% 40%, rgba(242,213,138,0.32), rgba(242,213,138,0) 55%); mix-blend-mode: screen; opacity: 0; }
      .flash { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; background: #fff; opacity: 0; }
      .flash.gold { background: #F2D58A; }
      .ln { position: absolute; left: 120px; width: 768px; overflow: hidden; white-space: nowrap; text-align: center; }
      .ln > span { display: inline-block; }
      .ln em { font-style: normal; }
      .f-sans { font-family: Inter, sans-serif; font-weight: 900; text-transform: uppercase; letter-spacing: -0.02em; color: #fff; text-shadow: 0 4px 24px rgba(0,0,0,0.45); }
      .f-serif { font-family: "Playfair Display", serif; font-style: italic; font-weight: 700; color: #F2D58A; text-shadow: 0 4px 24px rgba(0,0,0,0.45); }
      .f-ta { font-family: "Noto Sans Tamil", sans-serif; font-weight: 700; color: #fff; text-shadow: 0 4px 24px rgba(0,0,0,0.5); }
      .gold-t { color: #F2D58A; } .cyan-t { color: #22D3EE; }
      .goldgrad { background: linear-gradient(180deg, #F7E7A9, #D4AF37 55%, #9C7A1E); -webkit-background-clip: text; background-clip: text; color: transparent; text-shadow: none; }
      .spk { position: absolute; border-radius: 50%; background: #F7E7A9; box-shadow: 0 0 14px 4px rgba(242,213,138,0.8); opacity: 0; }
      #grain { position: absolute; left: -96px; top: -96px; width: 1272px; height: 2112px; background-image: url("assets/images/grain.png"); background-size: 512px 512px; mix-blend-mode: overlay; opacity: 0.12; pointer-events: none; z-index: 100; }'''
html = f'''<!doctype html>
<html lang="ta" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>{SHARED}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
{hosts}
      <div id="grain" data-layout-ignore></div>
      <!-- Master clock: the client's original Tamil voice-over, untouched (only decoded to WAV) -->
      <audio id="vo" class="clip" src="assets/audio/vo.wav" data-start="0" data-duration="{VO_DUR}" data-track-index="10" data-volume="1"></audio>
{aud}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      let seed = 24680;
      const rnd = () => ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648);
      for (let i = 0; i < {int(TOTAL * 8)}; i++) tl.set("#grain", {{ x: Math.round(rnd() * 96 - 48), y: Math.round(rnd() * 96 - 48) }}, i / 8);
      tl.to("#grain", {{ opacity: 0, duration: 0.5 }}, 64.0);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
open(os.path.join(ROOT, "index.html"), "w").write(html)
print("scenes", len(scenes), "sfx", len(sfx))
for n, s, d in scenes: print(f"  {n} {s:6.2f} → {s + d:6.2f}")
