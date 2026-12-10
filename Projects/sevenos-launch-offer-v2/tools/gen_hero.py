# Generates compositions/hero.html — the Stage 1 split-screen (spread on top, photo grid below).
# All numbers derive from one album definition so every counter stays consistent.
import os, json
OUT = os.path.join(os.path.dirname(__file__), "..", "compositions", "hero.html")
SHEETS, MIN = 50, 2
SPREADS = SHEETS - 1                       # 49 full spreads + opening half + closing half
def cap(mx): return SPREADS * mx + 1 + 1    # opening half 1–1, closing half 1–1
MAXES = [6, 7, 8]                           # studio raises the max 6 → 7 → 8 during the limits beat

imgs = [("p1","50% 30%"),("p5","50% 50%"),("p3","50% 25%"),("p4","50% 40%"),("p6","20% 50%"),
        ("p2","50% 40%"),("p6","75% 50%"),("p5","80% 50%"),("p1","80% 60%"),("p3","50% 80%"),
        ("p4","20% 30%"),("p2","20% 60%"),("p5","30% 30%"),("p1","20% 40%"),("p6","50% 80%"),
        ("p3","20% 40%"),("p2","80% 40%"),("p4","70% 60%"),("p6","30% 30%"),("p1","70% 20%")]
TW, TH = 168, 126
def tpos(i): return 100 + (i % 5) * 178, 1150 + (i // 5) * 136
picks = [(0, 1, 0), (2, 1, 1), (3, 1, 2), (1, 2, 0), (4, 2, 1), (7, 2, 2)]  # tile, spread, slot
pick_t = [0.35, 0.8, 1.25, 2.15, 2.6, 3.05]
NAV_T = 1.7
SPX, SPY = 100, 625                       # spread origin at rest (global)
slots = {0: (20, 20, 400, 360), 1: (460, 20, 400, 360), 2: (460, 20, 400, 360)}
centers = {0: (SPX + 220, SPY + 200, 2.5), 1: (SPX + 660, SPY + 200, 2.5), 2: (SPX + 660, SPY + 293, 1.8)}

def stack(prefix, texts, cls, first_on=True):
    return "".join(f'<span class="{cls}{" on" if (i == 0 and first_on) else ""}" id="{prefix}{i}">{t}</span>' for i, t in enumerate(texts))

head = [f"{n} of {cap(6)} selected" for n in range(7)] + [f"6 of {cap(7)} selected", f"6 of {cap(8)} selected"]
navc = [f"{n} of 6 photos (at least {MIN})" for n in range(4)] * 2 + [f"3 of 7 photos (at least {MIN})", f"3 of 8 photos (at least {MIN})"]
chip = [f"{n}/6" for n in range(4)] + ["3/7", "3/8"]
chip3 = ["0/6", "0/7", "0/8"]

heart = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#5B3AA6" stroke-width="2.4"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg>'
tiles = []
for i, (im, pos) in enumerate(imgs):
    x, y = tpos(i)
    pk = next((p for p in picks if p[0] == i), None)
    badge = f'<div class="hr-badge" id="hr-tb{i}">{pk[1]}</div>' if pk else ""
    tiles.append(f'<div class="hr-tile" id="hr-t{i}" style="left:{x}px;top:{y}px"><img src="assets/images/{im}.webp" style="object-position:{pos}" alt="" /><div class="hr-heart">{heart}</div><div class="hr-sel" id="hr-ts{i}"></div>{badge}</div>')

def spread_html(s):
    ph = ""
    for k, (t, sp, slot) in enumerate(picks):
        if sp != s: continue
        im, pos = imgs[t]
        x, y, w, h = slots[slot]
        ph += f'<div class="hr-sp" id="hr-p{k}" style="left:{x}px;top:{y}px"><img src="assets/images/{im}.webp" style="object-position:{pos}" alt="" /></div>'
    return (f'<div class="hr-spread" id="hr-s{s}">'
            f'<div class="hr-pg hr-pgl"><div class="hr-empty" id="hr-e{s}l">No photos on this sheet yet</div></div>'
            f'<div class="hr-pg hr-pgr"><div class="hr-empty" id="hr-e{s}r">No photos on this sheet yet</div></div>'
            f'{ph}<div class="hr-fold"></div></div>')

flies = []
for k, (t, sp, slot) in enumerate(picks):
    x, y = tpos(t); im, pos = imgs[t]
    flies.append(f'<div class="hr-fly" id="hr-f{k}" style="left:{x}px;top:{y}px"><img src="assets/images/{im}.webp" style="object-position:{pos}" alt="" /></div>')
fl = []
for k, (t, sp, slot) in enumerate(picks):
    x, y = tpos(t); cx, cy, s = centers[slot]
    fl.append([pick_t[k], t, sp, slot, k, round(cx - (x + TW / 2), 1), round(cy - (y + TH / 2), 1), s])

chips = [("Opening", ["0/1"], "hr-co"), ("Spread 1", chip, "hr-c1-"), ("Spread 2", chip, "hr-c2-"), ("Spread 3", chip3, "hr-c3-")]
chip_html = ""
for j, (name, vals, pre) in enumerate(chips):
    chip_html += f'<div class="hr-chip" id="hr-chip{j}" style="left:{120 + j * 144}px"><b>{name}</b><span class="hr-cv">{stack(pre, vals, "hr-cvs")}</span></div>'
chip_html += '<div class="hr-dots" style="left:696px">···</div>'
chip_html += f'<div class="hr-chip" id="hr-chip4" style="left:744px"><b>Closing</b><span class="hr-cv">{stack("hr-cc", ["0/1"], "hr-cvs")}</span></div>'

html = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: "Inter", sans-serif; color: #2a211c; overflow: hidden; }}
    #hr-cam {{ position: absolute; inset: 0; }}
    #hr-panel {{ position: absolute; left: 60px; top: 280px; width: 960px; height: 1460px; border-radius: 44px; background: #f8f4ef; box-shadow: 0 60px 140px rgba(0, 0, 0, 0.55); }}
    #hr-title {{ position: absolute; left: 120px; top: 298px; font-family: "Playfair Display", serif; font-size: 54px; line-height: 64px; }}
    #hr-stage {{ position: absolute; left: 640px; top: 306px; width: 248px; height: 50px; border-radius: 999px; background: #ece5f6; color: #5b3aa6; font-size: 28px; font-weight: 700; display: flex; align-items: center; justify-content: center; }}
    #hr-sub {{ position: absolute; left: 120px; top: 370px; font-family: "Playfair Display", serif; font-style: italic; font-size: 30px; color: #7d7168; line-height: 40px; }}
    #hr-bar {{ position: absolute; left: 120px; top: 424px; width: 768px; height: 10px; border-radius: 5px; background: #e9e1d8; overflow: hidden; }}
    #hr-fill {{ position: absolute; left: 0; top: 0; width: 768px; height: 10px; background: linear-gradient(90deg, #5b3aa6, #8b5e3c); }}
    .hr-stk {{ position: absolute; height: 40px; }}
    .hr-stk span {{ position: absolute; left: 0; top: 0; white-space: nowrap; opacity: 0; line-height: 40px; }}
    .hr-stk span.on {{ opacity: 1; }}
    #hr-cnt {{ left: 120px; top: 446px; width: 420px; font-size: 32px; font-weight: 800; }}
    #hr-spn {{ position: absolute; left: 540px; top: 450px; width: 348px; text-align: right; font-size: 28px; color: #7d7168; line-height: 36px; }}
    #hr-navt {{ left: 120px; top: 506px; width: 600px; font-size: 32px; font-weight: 800; }}
    #hr-navc {{ left: 120px; top: 548px; width: 640px; font-size: 28px; color: #7d7168; }}
    .hr-arw {{ position: absolute; top: 512px; width: 56px; height: 56px; border-radius: 14px; border: 2px solid #e3d9ce; background: #fff; display: flex; align-items: center; justify-content: center; }}
    #hr-view {{ position: absolute; left: 60px; top: 610px; width: 960px; height: 420px; overflow: hidden; perspective: 1600px; }}
    .hr-spread {{ position: absolute; left: 40px; top: 15px; width: 880px; height: 400px; border-radius: 10px; box-shadow: 0 30px 60px rgba(42, 33, 28, 0.25); }}
    .hr-pg {{ position: absolute; top: 0; width: 440px; height: 400px; overflow: hidden; }}
    .hr-pgl {{ left: 0; border-radius: 10px 0 0 10px; background: linear-gradient(270deg, #ebe4dc, #fffdfa 18%); }}
    .hr-pgr {{ left: 440px; border-radius: 0 10px 10px 0; background: linear-gradient(90deg, #ebe4dc, #fffdfa 18%); }}
    .hr-empty {{ position: absolute; left: 70px; top: 150px; width: 300px; text-align: center; font-size: 28px; line-height: 38px; color: #a39689; }}
    .hr-fold {{ position: absolute; left: 400px; top: 0; width: 80px; height: 400px; background: linear-gradient(90deg, rgba(0,0,0,0), rgba(70,50,35,0.30) 50%, rgba(0,0,0,0)); }}
    .hr-sp {{ position: absolute; width: 400px; height: 360px; overflow: hidden; border-radius: 4px; opacity: 0; }}
    .hr-sp img, .hr-tile img, .hr-fly img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
    .hr-chip {{ position: absolute; top: 1044px; width: 136px; height: 92px; border-radius: 16px; background: #fff; border: 2px solid #e6ddd3; text-align: center; }}
    .hr-chip b {{ display: block; margin-top: 8px; font-size: 28px; font-weight: 700; letter-spacing: -0.02em; line-height: 36px; }}
    .hr-cv {{ position: relative; display: block; height: 36px; }}
    .hr-cvs {{ position: absolute; left: 0; top: 0; width: 132px; text-align: center; font-size: 28px; font-weight: 800; color: #8a7f76; line-height: 36px; opacity: 0; }}
    .hr-cvs.on {{ opacity: 1; }}
    #hr-c1-2, #hr-c1-3, #hr-c1-4, #hr-c1-5, #hr-c2-2, #hr-c2-3, #hr-c2-4, #hr-c2-5 {{ color: #2f8a57; }}
    .hr-dots {{ position: absolute; top: 1064px; width: 40px; text-align: center; font-size: 34px; font-weight: 900; color: #978b7f; line-height: 40px; }}
    #hr-ring {{ position: absolute; left: 262px; top: 1042px; width: 140px; height: 96px; border-radius: 18px; border: 4px solid #5b3aa6; }}
    .hr-tile {{ position: absolute; width: {TW}px; height: {TH}px; border-radius: 12px; overflow: hidden; background: #ddd; }}
    .hr-heart {{ position: absolute; right: 8px; top: 8px; width: 34px; height: 34px; border-radius: 50%; background: rgba(255,255,255,0.92); display: flex; align-items: center; justify-content: center; }}
    .hr-sel {{ position: absolute; inset: 0; border: 6px solid #5b3aa6; border-radius: 12px; background: rgba(91, 58, 166, 0.2); opacity: 0; }}
    .hr-badge {{ position: absolute; left: 24px; top: 8px; width: 44px; height: 44px; border-radius: 50%; background: #5b3aa6; color: #fff; font-size: 28px; font-weight: 900; display: flex; align-items: center; justify-content: center; opacity: 0; }}
    .hr-fly {{ position: absolute; width: {TW}px; height: {TH}px; border-radius: 8px; overflow: hidden; opacity: 0; box-shadow: 0 30px 50px rgba(42, 33, 28, 0.45); }}
  </style>
  <div id="root" data-composition-id="hero" data-width="1080" data-height="1920">
    <div id="hr-cam" data-layout-allow-overlap>
      <div id="hr-panel"></div>
      <div id="hr-title">Premium Album</div>
      <div id="hr-stage">Stage 1 of 3</div>
      <div id="hr-sub">Photo Selection &amp; Spread Assignment</div>
      <div id="hr-bar"><div id="hr-fill"></div></div>
      <div class="hr-stk" id="hr-cnt">{stack("hr-h", head, "")}</div>
      <div id="hr-spn">{SPREADS + 1} spreads ({SHEETS * 2} pages)</div>
      <div class="hr-stk" id="hr-navt">{stack("hr-nt", ["Spread 1 (pages 2–3)", "Spread 2 (pages 4–5)"], "")}</div>
      <div class="hr-stk" id="hr-navc">{stack("hr-n", navc, "")}</div>
      <div class="hr-arw" id="hr-prev" style="left: 764px"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#a39689" stroke-width="2.6" stroke-linecap="round"><path d="M15 5l-7 7 7 7"/></svg></div>
      <div class="hr-arw" id="hr-next" style="left: 832px"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#2a211c" stroke-width="2.6" stroke-linecap="round"><path d="M9 5l7 7-7 7"/></svg></div>
      <div id="hr-view" data-layout-allow-overflow>{spread_html(1)}{spread_html(2)}</div>
      {chip_html}
      <div id="hr-ring"></div>
      {"".join(tiles)}
      {"".join(flies)}
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const sw = (from, to, t) => {{
      tl.set(from, {{ opacity: 0 }}, t);
      tl.fromTo(to, {{ opacity: 0, y: -10 }}, {{ opacity: 1, y: 0, duration: 0.2, ease: "back.out(3)" }}, t);
    }};
    const CAP0 = {cap(6)};
    tl.set("#hr-s2", {{ x: 960 }}, 0);
    tl.set("#hr-fill", {{ scaleX: 0, transformOrigin: "0% 50%" }}, 0);
    tl.set("#hr-cam", {{ scale: 1, opacity: 1, filter: "blur(0px)", transformOrigin: "50% 45%" }}, 0);

    // The app arrives out of the album (11.6)
    tl.fromTo("#hr-cam", {{ opacity: 0, scale: 0.86, y: 120, rotationX: 12, transformPerspective: 1800 }}, {{ opacity: 1, scale: 1, y: 0, rotationX: 0, duration: 0.45, ease: "power3.out" }}, 0.0);
    tl.fromTo(".hr-tile", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power3.out", stagger: 0.015 }}, 0.1);

    // Taps: each photo is assigned to the active spread and flies into its page
    const FL = {json.dumps(fl)};
    const count = {{ 1: 0, 2: 0 }};
    let total = 0;
    FL.forEach(([t, tile, sp, slot, k, dx, dy, s]) => {{
      tl.fromTo("#hr-t" + tile, {{ scale: 1 }}, {{ scale: 0.92, duration: 0.08, yoyo: true, repeat: 1, ease: "power2.out" }}, t);
      tl.fromTo("#hr-ts" + tile, {{ opacity: 0 }}, {{ opacity: 1, duration: 0.1 }}, t);
      tl.fromTo("#hr-tb" + tile, {{ opacity: 0, scale: 0.3 }}, {{ opacity: 1, scale: 1, duration: 0.25, ease: "back.out(3)" }}, t + 0.02);
      tl.fromTo("#hr-f" + k, {{ opacity: 0 }}, {{ opacity: 1, duration: 0.01 }}, t + 0.05);
      tl.fromTo("#hr-f" + k, {{ x: 0, y: 0, scale: 1 }}, {{ x: dx, y: dy, scale: s, duration: 0.5, ease: "power3.inOut" }}, t + 0.05);
      tl.fromTo("#hr-f" + k, {{ rotation: 0 }}, {{ rotation: -7, duration: 0.25, ease: "sine.out", yoyo: true, repeat: 1 }}, t + 0.05);
      const land = t + 0.55;
      const n = ++count[sp];
      if (n === 1) {{
        tl.fromTo("#hr-p" + k, {{ opacity: 0 }}, {{ opacity: 1, duration: 0.1 }}, land);
        tl.to("#hr-e" + sp + "l", {{ opacity: 0, duration: 0.15 }}, land);
      }} else if (n === 2) {{
        tl.fromTo("#hr-p" + k, {{ opacity: 0 }}, {{ opacity: 1, duration: 0.1 }}, land);
        tl.to("#hr-e" + sp + "r", {{ opacity: 0, duration: 0.15 }}, land);
      }} else {{
        // Third photo: the right page re-flows into two stacked frames
        tl.fromTo("#hr-p" + (k - 1), {{ clipPath: "inset(0px 0px 0px 0px)" }}, {{ clipPath: "inset(0px 0px 186px 0px)", duration: 0.3, ease: "power3.inOut" }}, land - 0.2);
        tl.fromTo("#hr-p" + k, {{ opacity: 0, clipPath: "inset(186px 0px 0px 0px)" }}, {{ opacity: 1, clipPath: "inset(186px 0px 0px 0px)", duration: 0.1 }}, land);
      }}
      tl.to("#hr-f" + k, {{ opacity: 0, duration: 0.08 }}, land + 0.02);
      tl.fromTo("#hr-s" + sp, {{ scale: 1 }}, {{ scale: 1.015, duration: 0.1, yoyo: true, repeat: 1, ease: "power2.out" }}, land);
      // counters
      const navBase = sp === 1 ? 0 : 4;
      sw("#hr-n" + (navBase + n - 1), "#hr-n" + (navBase + n), land);
      sw("#hr-c" + sp + "-" + (n - 1), "#hr-c" + sp + "-" + n, land);
      total++;
      sw("#hr-h" + (total - 1), "#hr-h" + total, land);
      tl.to("#hr-fill", {{ scaleX: total / CAP0, duration: 0.25, ease: "power2.out" }}, land);
    }});

    // Navigate to the next spread (13.3)
    tl.fromTo("#hr-next", {{ scale: 1, backgroundColor: "#ffffff" }}, {{ scale: 0.88, backgroundColor: "#ece5f6", duration: 0.08, yoyo: true, repeat: 1 }}, {NAV_T});
    tl.to("#hr-s1", {{ x: -960, duration: 0.45, ease: "power3.inOut" }}, {NAV_T + 0.05});
    tl.to("#hr-s2", {{ x: 0, duration: 0.45, ease: "power3.inOut" }}, {NAV_T + 0.05});
    sw("#hr-nt0", "#hr-nt1", {NAV_T + 0.15});
    sw("#hr-n3", "#hr-n4", {NAV_T + 0.15});
    tl.to("#hr-ring", {{ x: 144, duration: 0.4, ease: "power3.inOut" }}, {NAV_T + 0.05});

    // Camera: slow push toward the spread while photos land
    tl.fromTo("#hr-cam", {{ scale: 1 }}, {{ scale: 1.03, duration: 3.4, ease: "sine.inOut", immediateRender: false }}, 0.45);

    // Limits beat (15.48): the app steps back in depth behind the settings panel
    tl.to("#hr-cam", {{ scale: 0.9, opacity: 0.35, filter: "blur(8px)", duration: 0.4, ease: "power3.inOut" }}, 3.9);
    // Studio raises the max: 6 → 7 (18.3) → 8 (18.6); every counter follows
    [[6.72, 0], [7.02, 1]].forEach(([t, j]) => {{
      sw("#hr-h" + (6 + j), "#hr-h" + (7 + j), t);
      sw(j === 0 ? "#hr-n7" : "#hr-n8", j === 0 ? "#hr-n8" : "#hr-n9", t);
      sw("#hr-c1-" + (3 + j + (j ? 0 : 0)) , "#hr-c1-" + (4 + j), t);
      sw("#hr-c2-" + (3 + j), "#hr-c2-" + (4 + j), t);
      sw("#hr-c3-" + j, "#hr-c3-" + (j + 1), t);
    }});
    tl.to("#hr-fill", {{ scaleX: 6 / {cap(8)}, duration: 0.25 }}, 7.02);
    // ...and the app comes forward again to show the new numbers (19.3)
    tl.to("#hr-cam", {{ scale: 1, opacity: 1, filter: "blur(0px)", duration: 0.3, ease: "power3.out" }}, 7.72);
    tl.fromTo(["#hr-cnt", "#hr-navc", "#hr-chip1", "#hr-chip2", "#hr-chip3"], {{ scale: 1 }}, {{ scale: 1.06, duration: 0.12, yoyo: true, repeat: 1, ease: "power2.out", immediateRender: false }}, 7.86);
    // Out
    tl.to("#hr-cam", {{ opacity: 0, scale: 0.94, filter: "blur(10px)", duration: 0.2, ease: "power2.in" }}, 8.12);
    window.__timelines["hero"] = tl;
  </script>
</template>
'''
open(OUT, "w").write(html)
print("cap(6..8):", cap(6), cap(7), cap(8))
