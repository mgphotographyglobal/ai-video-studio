# Generates compositions/hero.html (static markup; all motion is a GSAP timeline)
import os
OUT = os.path.join(os.path.dirname(__file__), "..", "compositions", "hero.html")
tiles = [("p1","50% 30%"),("p6","50% 50%"),("p3","50% 25%"),("p4","50% 50%"),
         ("p5","30% 50%"),("p2","50% 40%"),("p1","85% 60%"),("p3","50% 75%"),
         ("p6","15% 50%"),("p4","30% 25%"),("p5","75% 50%"),("p2","25% 65%")]
TW, TH, GX, GY, X0, Y0 = 182, 118, 192, 128, 126, 868
def tpos(i): return X0 + (i % 4) * GX, Y0 + (i // 4) * GY
# card slots relative to the card's left/top (card at left L, top 540); page box at top 46
slots_rel = [(8, 54, 164, 194), (188, 54, 164, 93), (188, 155, 164, 93)]
cards_left = [126, 506]
sel = [(0, 0, 0), (2, 0, 1), (5, 0, 2), (3, 1, 0), (8, 1, 1), (10, 1, 2)]  # tile, card, slot
sel_t = [2.6, 3.05, 3.5, 3.95, 4.4, 4.85]
sheets = [1, 2, 3, 4, 5, 6, 7, 48, 49, 50]

def heart():
    return '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#5B3AA6" stroke-width="2.4"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg>'

tile_html = []
for i, (img, pos) in enumerate(tiles):
    x, y = tpos(i)
    num = next((k + 1 for k, s in enumerate(sel) if s[0] == i), None)
    badge = f'<div class="t-badge" id="hr-tb{i}">{num}</div>' if num else ""
    tile_html.append(
        f'    <div class="tile" id="hr-t{i}" style="left:{x}px;top:{y}px">'
        f'<img src="assets/images/{img}.webp" style="object-position:{pos}" alt="" />'
        f'<div class="t-heart">{heart()}</div><div class="t-sel" id="hr-ts{i}"></div>{badge}</div>')

card_html = []
for ci, n in enumerate(sheets):
    slots = ""
    for si, (sx, sy, sw, sh) in enumerate(slots_rel):
        img = ""
        for k, (t, c, s) in enumerate(sel):
            if c == ci and s == si:
                im, pos = tiles[t]
                img = f'<img id="hr-si{k}" src="assets/images/{im}.webp" style="object-position:{pos}" alt="" />'
        slots += f'<div class="slot" style="left:{sx}px;top:{sy}px;width:{sw}px;height:{sh}px">{img}</div>'
    if ci < 2:
        cnt = "".join(f'<span class="cnt" id="hr-c{ci}n{v}">{v} / 3{" ✓" if v == 3 else ""}</span>' for v in range(4))
    else:
        cnt = '<span class="cnt" style="opacity:1">0 / 3</span>'
    card_html.append(
        f'      <div class="card" id="hr-card{ci}" style="left:{ci*380}px"' + (' data-layout-ignore' if ci > 1 else '') + '>'
        f'<div class="c-head"><span class="c-name">Sheet {n}</span><span class="c-cnt">{cnt}</span></div>'
        f'<div class="page"><div class="gutter"></div></div>{slots}</div>')

fly_html = []
for k, (t, c, s) in enumerate(sel):
    x, y = tpos(t)
    im, pos = tiles[t]
    fly_html.append(f'    <div class="fly" id="hr-f{k}" style="left:{x}px;top:{y}px"><img src="assets/images/{im}.webp" style="object-position:{pos}" alt="" /></div>')

# flight targets (dx, dy, sx, sy)
fl = []
for k, (t, c, s) in enumerate(sel):
    x, y = tpos(t)
    sx, sy, sw, sh = slots_rel[s]
    tx, ty = cards_left[c] + sx, 540 + sy
    fl.append([sel_t[k], t, c, k, tx - x, ty - y, round(sw / TW, 4), round(sh / TH, 4)])

counts = "".join(f'<span class="sc" id="hr-sc{v}">{v} selected</span>' for v in range(7))

html = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: "Inter", sans-serif; color: #fff; }}
    .hl {{ position: absolute; left: 120px; top: 296px; width: 768px; }}
    .hl .a {{ display: block; font-size: 56px; font-weight: 900; line-height: 1.05; letter-spacing: -0.03em; }}
    .hl .b {{ display: block; font-family: "Playfair Display", serif; font-style: italic; font-weight: 700; font-size: 72px; line-height: 1.08; color: #06b6d4; text-shadow: 0 0 36px rgba(6, 182, 212, 0.4); }}
    #hr-panel {{ position: absolute; left: 110px; top: 460px; width: 790px; height: 785px; border-radius: 28px; background: #f9f5f1; box-shadow: 0 40px 100px rgba(0, 0, 0, 0.45); }}
    #hr-title {{ position: absolute; left: 140px; top: 476px; font-family: "Playfair Display", serif; font-size: 40px; color: #2a211c; line-height: 50px; }}
    #hr-stage {{ position: absolute; left: 640px; top: 478px; width: 232px; height: 48px; border-radius: 999px; background: #ece5f6; color: #5b3aa6; font-size: 28px; font-weight: 700; display: flex; align-items: center; justify-content: center; }}
    #hr-win {{ position: absolute; left: 126px; top: 540px; width: 758px; height: 262px; overflow: hidden; }}
    #hr-track {{ position: absolute; left: 0; top: 0; width: 3800px; height: 262px; }}
    .card {{ position: absolute; top: 0; width: 360px; height: 258px; }}
    .c-head {{ position: absolute; left: 0; top: 0; width: 360px; height: 40px; display: flex; justify-content: space-between; align-items: center; }}
    .c-name {{ font-size: 28px; font-weight: 700; color: #2a211c; }}
    .c-cnt {{ position: relative; width: 130px; height: 36px; }}
    .cnt {{ position: absolute; right: 0; top: 0; font-size: 28px; font-weight: 700; color: #8a7f76; opacity: 0; white-space: nowrap; }}
    #hr-c0n3, #hr-c1n3 {{ color: #2f8a57; }}
    #hr-c0n0, #hr-c1n0 {{ opacity: 1; }}
    .page {{ position: absolute; left: 0; top: 46px; width: 360px; height: 210px; background: #fff; border: 2px solid #e6ddd3; border-radius: 14px; }}
    .gutter {{ position: absolute; left: 179px; top: 0; width: 2px; height: 206px; background: linear-gradient(#e6ddd3, #cfc4b8, #e6ddd3); }}
    .slot {{ position: absolute; border-radius: 8px; background: #f1ebe4; overflow: hidden; }}
    .slot img {{ width: 100%; height: 100%; object-fit: cover; display: block; opacity: 0; }}
    #hr-ring0, #hr-ring1 {{ position: absolute; top: 584px; width: 364px; height: 214px; border: 4px solid #5b3aa6; border-radius: 16px; opacity: 0; }}
    #hr-ring0 {{ left: 124px; }}
    #hr-ring1 {{ left: 504px; }}
    #hr-chip {{ position: absolute; left: 132px; top: 812px; height: 46px; padding: 0 20px; border-radius: 999px; border: 2px solid #5b3aa6; color: #5b3aa6; font-size: 28px; font-weight: 700; display: flex; align-items: center; }}
    #hr-ind {{ position: absolute; left: 520px; top: 812px; width: 360px; height: 46px; text-align: right; font-size: 30px; font-weight: 900; color: #5b3aa6; line-height: 46px; }}
    #hr-sel {{ position: absolute; left: 520px; top: 812px; width: 360px; height: 46px; }}
    .sc {{ position: absolute; right: 0; top: 0; line-height: 46px; font-size: 30px; font-weight: 900; color: #5b3aa6; opacity: 0; white-space: nowrap; }}
    #hr-sc0 {{ opacity: 1; }}
    .tile {{ position: absolute; width: {TW}px; height: {TH}px; border-radius: 12px; overflow: hidden; background: #ddd; }}
    .tile img, .fly img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
    .t-heart {{ position: absolute; right: 8px; top: 8px; width: 36px; height: 36px; border-radius: 50%; background: rgba(255,255,255,0.92); display: flex; align-items: center; justify-content: center; }}
    .t-sel {{ position: absolute; inset: 0; border: 6px solid #5b3aa6; border-radius: 12px; background: rgba(91, 58, 166, 0.18); opacity: 0; }}
    .t-badge {{ position: absolute; left: 8px; top: 8px; width: 44px; height: 44px; border-radius: 50%; background: #5b3aa6; color: #fff; font-size: 28px; font-weight: 900; display: flex; align-items: center; justify-content: center; opacity: 0; }}
    .fly {{ position: absolute; width: {TW}px; height: {TH}px; border-radius: 10px; overflow: hidden; opacity: 0; box-shadow: 0 20px 40px rgba(42, 33, 28, 0.35); }}
  </style>
  <div id="root" data-composition-id="hero" data-width="1080" data-height="1920">
    <div id="hr-h1" class="hl"><span class="a">Even a</span><span class="b">50-sheet album.</span></div>
    <div id="hr-h2" class="hl"><span class="a">Clients pick photos</span><span class="b">sheet by sheet.</span></div>

    <div id="hr-panel"></div>
    <div id="hr-ui">
    <div id="hr-title">Premium Album</div>
    <div id="hr-stage">Stage 1 of 3</div>
    <div id="hr-win" data-layout-allow-overflow>
      <div id="hr-track">
{chr(10).join(card_html)}
      </div>
    </div>
    <div id="hr-ring0"></div>
    <div id="hr-ring1"></div>
    <div id="hr-chip">All photos</div>
    <div id="hr-ind">Sheet 1 of 50</div>
    <div id="hr-sel">{counts}</div>
{chr(10).join(tile_html)}
{chr(10).join(fly_html)}
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const $ = (s) => document.querySelector(s);

    // Headline 1: "Even a 50-sheet album" (9.16)
    tl.fromTo("#hr-h1 .a", {{ opacity: 0, y: 24, filter: "blur(8px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.3, ease: "power3.out" }}, 0.0);
    tl.fromTo("#hr-h1 .b", {{ opacity: 0, y: 24, filter: "blur(8px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.35, ease: "expo.out" }}, 0.12);
    // The app builds inside the panel the logo card became
    tl.fromTo("#hr-ui", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.25, ease: "power2.out" }}, 0.0);
    tl.fromTo(".tile", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power3.out", stagger: 0.025 }}, 0.05);

    // 50 sheets: the spread strip races to Sheet 50 and whips back
    const ind = {{ n: 1 }};
    const setInd = () => {{ $("#hr-ind").textContent = "Sheet " + Math.round(ind.n) + " of 50"; }};
    tl.fromTo("#hr-track", {{ x: 0 }}, {{ x: -3040, duration: 1.2, ease: "power3.inOut" }}, 0.25);
    tl.fromTo(ind, {{ n: 1 }}, {{ n: 50, duration: 1.2, ease: "power3.inOut", onUpdate: setInd }}, 0.25);
    tl.fromTo("#hr-track", {{ filter: "blur(0px)" }}, {{ filter: "blur(6px)", duration: 0.6, ease: "power2.in", yoyo: true, repeat: 1 }}, 0.25);
    tl.to("#hr-track", {{ x: 0, duration: 0.5, ease: "power3.inOut" }}, 1.62);
    tl.to(ind, {{ n: 1, duration: 0.5, ease: "power3.inOut", onUpdate: setInd }}, 1.62);
    tl.to("#hr-ind", {{ opacity: 0, duration: 0.15 }}, 2.3);

    // Headline 2: "clients select photos for each sheet" (11.62)
    tl.to("#hr-h1", {{ opacity: 0, filter: "blur(10px)", duration: 0.15, ease: "power2.in" }}, 2.32);
    tl.fromTo("#hr-h2 .a", {{ opacity: 0, filter: "blur(10px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.18, ease: "power2.out" }}, 2.47);
    tl.fromTo("#hr-h2 .b", {{ opacity: 0, y: 24, filter: "blur(8px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.35, ease: "expo.out" }}, 2.55);
    tl.fromTo("#hr-sel", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.15 }}, 2.4);

    // Each tap: tile is selected, the photo flies into its sheet, counters update
    const FL = {fl};
    let prevSheet = -1;
    FL.forEach(([t, tile, card, k, dx, dy, sx, sy]) => {{
      tl.fromTo("#hr-t" + tile, {{ scale: 1 }}, {{ scale: 0.92, duration: 0.08, ease: "power2.out", yoyo: true, repeat: 1 }}, t);
      tl.fromTo("#hr-ts" + tile, {{ opacity: 0 }}, {{ opacity: 1, duration: 0.1 }}, t);
      tl.fromTo("#hr-tb" + tile, {{ opacity: 0, scale: 0.3 }}, {{ opacity: 1, scale: 1, duration: 0.25, ease: "back.out(3)" }}, t + 0.02);
      tl.fromTo("#hr-f" + k, {{ opacity: 0 }}, {{ opacity: 1, duration: 0.01 }}, t + 0.05);
      tl.fromTo("#hr-f" + k, {{ x: 0, y: 0, scaleX: 1, scaleY: 1 }},
        {{ x: dx, y: dy, scaleX: sx, scaleY: sy, duration: 0.5, ease: "power3.inOut", transformOrigin: "0% 0%" }}, t + 0.05);
      tl.fromTo("#hr-f" + k, {{ rotation: 0 }}, {{ rotation: -6, duration: 0.25, ease: "sine.out", yoyo: true, repeat: 1 }}, t + 0.05);
      tl.fromTo("#hr-si" + k, {{ opacity: 0 }}, {{ opacity: 1, duration: 0.08 }}, t + 0.53);
      tl.to("#hr-f" + k, {{ opacity: 0, duration: 0.08 }}, t + 0.55);
      if (card !== prevSheet) {{
        tl.fromTo("#hr-ring" + card, {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2 }}, t);
        if (prevSheet >= 0) tl.to("#hr-ring" + prevSheet, {{ opacity: 0, duration: 0.2 }}, t);
        prevSheet = card;
      }}
      const v = (k % 3) + 1;
      tl.set("#hr-c" + card + "n" + (v - 1), {{ opacity: 0 }}, t + 0.55);
      tl.fromTo("#hr-c" + card + "n" + v, {{ opacity: 0, y: -10 }}, {{ opacity: 1, y: 0, duration: 0.2, ease: "back.out(3)" }}, t + 0.55);
      tl.set("#hr-sc" + k, {{ opacity: 0 }}, t + 0.55);
      tl.fromTo("#hr-sc" + (k + 1), {{ opacity: 0, scale: 1.3 }}, {{ opacity: 1, scale: 1, duration: 0.2, ease: "back.out(3)", transformOrigin: "100% 50%" }}, t + 0.55);
    }});
    tl.to("#hr-ring1", {{ opacity: 0, duration: 0.3 }}, 5.6);

    // Out: content blurs away on the same stage; the panel stays for the next scene
    tl.to(["#hr-ui", "#hr-h2"], {{ opacity: 0, filter: "blur(10px)", duration: 0.18, ease: "power2.in" }}, 6.13);
    window.__timelines["hero"] = tl;
  </script>
</template>
'''
open(OUT, "w").write(html)
print("ok")
