# Generates compositions/select.html — the real 3-stage selection flow of SevenOS Gallery:
#   Stage 1 Photo Selection & Spread Assignment · Stage 2 Album Sheet / Spread Arrangement · Stage 3 Review & Confirm.
# Every number derives from one album definition so the counters stay consistent.
import os, json
OUT = os.path.join(os.path.dirname(__file__), "..", "compositions", "select.html")
SHEETS, MIN, MAX = 10, 2, 6
CAP = (SHEETS - 1) * MAX + 1 + 1          # 9 full spreads + opening half (max 1) + closing half (max 1) = 56
FINAL = 38                                 # reviewed total in Stage 3
ROWS = [("Opening page", 1, True), ("Spread 1", 3, False), ("Spread 2", 2, False), ("Spread 3", 4, False), ("Spread 4", 5, False)]
# remaining spreads 5–9 hold 4,5,4,5,4 = 22 ; closing 1  -> 1+3+2+4+5+22+1 = 38
assert 1 + 3 + 2 + 4 + 5 + (4 + 5 + 4 + 5 + 4) + 1 == FINAL

imgs = [("p1","50% 30%"),("p5","50% 50%"),("p3","50% 25%"),("p4","50% 40%"),("p6","20% 50%"),
        ("p2","50% 40%"),("p6","75% 50%"),("p5","80% 50%"),("p1","80% 60%"),("p3","50% 80%"),
        ("p4","20% 30%"),("p2","20% 60%"),("p5","30% 30%"),("p1","20% 40%"),("p6","50% 80%"),
        ("p3","20% 40%"),("p2","80% 40%"),("p4","70% 60%"),("p6","30% 30%"),("p1","70% 20%")]
TW, TH = 168, 126
def tpos(i): return 100 + (i % 5) * 178, 1262 + (i // 5) * 136
picks = [(0, 1, 0), (2, 1, 1), (3, 1, 2), (1, 2, 0), (4, 2, 1), (7, 3, 0)]   # tile, spread, slot — a different photo every time
pick_t = [0.2, 0.48, 0.76, 1.3, 1.58, 2.08]
FLY = 0.36
NAVS = [1.08, 1.86]                         # next-spread taps: Spread 1 → 2 → 3
NAV_T = NAVS[0]
S2_T, UP_T, S3_T = 2.7, 3.6, 5.1
TICKS = [5.5, 5.75, 6.0]
SUBMIT_T, OK_T, OUT_T = 6.5, 6.65, 7.35
SPX, SPY, SPW, SPH = 140, 770, 800, 340
slots = {0: (16, 16, 368, 308), 1: (416, 16, 368, 308), 2: (416, 16, 368, 308)}
centers = {0: (SPX + 200, SPY + 170, 2.2), 1: (SPX + 600, SPY + 170, 2.2), 2: (SPX + 600, SPY + 251, 1.7)}

def img(i, extra=""):
    im, pos = imgs[i]
    return f'<img src="assets/images/{im}.webp" style="object-position:{pos}{extra}" alt="" />'
def stack(prefix, texts, cls=""):
    return "".join(f'<span class="{cls}{" on" if i == 0 else ""}" id="{prefix}{i}">{t}</span>' for i, t in enumerate(texts))

head = [f"{n} of {CAP} selected" for n in range(7)]
navc = [f"{n} of {MAX} photos (at least {MIN})" for n in range(4)] + [f"{n} of {MAX} photos (at least {MIN})" for n in range(3)] + [f"{n} of {MAX} photos (at least {MIN})" for n in range(2)]
NAVBASE = {1: 0, 2: 4, 3: 7}
chip1 = [f"{n}/{MAX}" for n in range(4)]
chip2 = [f"{n}/{MAX}" for n in range(3)]
chip3 = [f"{n}/{MAX}" for n in range(2)]

heart = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#5B3AA6" stroke-width="2.4"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg>'
tiles = []
for i in range(20):
    x, y = tpos(i)
    pk = next((p for p in picks if p[0] == i), None)
    badge = f'<div class="sl-badge" id="sl-tb{i}">{pk[1]}</div>' if pk else ""
    tiles.append(f'<div class="sl-tile" id="sl-t{i}" style="left:{x}px;top:{y}px">{img(i)}<div class="sl-heart">{heart}</div><div class="sl-sel" id="sl-ts{i}"></div>{badge}</div>')

def spread_html(s):
    ph = ""
    for k, (t, sp, slot) in enumerate(picks):
        if sp != s: continue
        x, y, w, h = slots[slot]
        ph += f'<div class="sl-sp" id="sl-p{k}" style="left:{x}px;top:{y}px">{img(t)}</div>'
    return (f'<div class="sl-spread" id="sl-s{s}">'
            f'<div class="sl-pg sl-pgl"><div class="sl-empty" id="sl-e{s}l">No photos on this sheet yet</div></div>'
            f'<div class="sl-pg sl-pgr"><div class="sl-empty" id="sl-e{s}r">No photos on this sheet yet</div></div>'
            f'{ph}<div class="sl-fold"></div></div>')

flies, fl = [], []
for k, (t, sp, slot) in enumerate(picks):
    x, y = tpos(t); cx, cy, s = centers[slot]
    flies.append(f'<div class="sl-fly" id="sl-f{k}" style="left:{x}px;top:{y}px">{img(t)}</div>')
    fl.append([pick_t[k], t, sp, slot, k, round(cx - (x + TW / 2), 1), round(cy - (y + TH / 2), 1), s])

chips = [("Opening", ["0/1"], "sl-co"), ("Spread 1", chip1, "sl-c1-"), ("Spread 2", chip2, "sl-c2-"), ("Spread 3", chip3, "sl-c3-")]
chip_html = ""
for j, (name, vals, pre) in enumerate(chips):
    chip_html += f'<div class="sl-chip" id="sl-chip{j}" style="left:{120 + j * 144}px"><b>{name}</b><span class="sl-cv">{stack(pre, vals, "sl-cvs")}</span></div>'
chip_html += '<div class="sl-dots" style="left:696px">···</div>'
chip_html += '<div class="sl-chip" id="sl-chip4" style="left:744px"><b>Closing</b><span class="sl-cv"><span class="sl-cvs on">0/1</span></span></div>'

# Stage 2 rows
ROW_Y = [700 + i * 96 for i in range(len(ROWS))]
row_imgs = {0: [5], 1: [0, 2, 3], 2: [1, 4], 3: [7, 9, 12, 15], 4: [6, 10, 13, 16, 19]}
up = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#5b3aa6" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M6 15l6-6 6 6"/></svg>'
dn = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#5b3aa6" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9l6 6 6-6"/></svg>'
rows = ""
for r, (name, n, fixed) in enumerate(ROWS):
    th = "".join(f'<div class="sl-rth" style="left:{24 + j * 40}px">{img(i)}</div>' for j, i in enumerate(row_imgs[r][:4]))
    if r in (2, 3):  # these two swap places — their position label changes with them
        other = "Spread 3" if r == 2 else "Spread 2"
        label = f'<span class="sl-rnm">{stack(f"sl-rn{r}-", [name, other])}</span>'
    else:
        label = f'<span class="sl-rnm"><span class="on">{name}</span></span>'
    right = '<div class="sl-fixed">Fixed</div>' if fixed else f'<div class="sl-ud" id="sl-up{r}" style="left:690px">{up}</div><div class="sl-ud" style="left:746px">{dn}</div>'
    rows += (f'<div class="sl-row" id="sl-r{r}" style="top:{ROW_Y[r]}px">{th}{label}'
             f'<div class="sl-rsub">{n} photo{"s" if n > 1 else ""}</div>{right}</div>')

# Mini album spreads under the card (stages 2–3) mirror the arrangement: Spread 1–4
MS = [(90, 1380), (570, 1380), (90, 1590), (570, 1590)]
ms_imgs = [[0, 2, 3], [1, 4, 8], [7, 9, 12], [6, 10, 13]]
minis = ""
for m, (x, y) in enumerate(MS):
    a, b, c = ms_imgs[m]
    minis += (f'<div class="sl-ms" id="sl-ms{m}" style="left:{x}px;top:{y}px">'
              f'<div class="p" style="left:10px;top:10px;width:194px;height:160px">{img(a)}</div>'
              f'<div class="p" style="left:216px;top:10px;width:194px;height:75px">{img(b)}</div>'
              f'<div class="p" style="left:216px;top:95px;width:194px;height:75px">{img(c)}</div><div class="f"></div></div>')

check = '<svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7"/></svg>'
CB = [("cb0", 836, f"I have reviewed and confirmed my selected photographs ({FINAL} photos)."),
      ("cb1", 924, "I have reviewed and confirmed the album sheet arrangement and sequence."),
      ("cb2", 1012, "I understand that further changes after submission require approval from the photography studio.")]
cbs = "".join(f'<div class="sl-cb" style="top:{y}px"><div class="sl-box"><div class="sl-boxon" id="sl-{c}">{check}</div></div><div class="sl-cbt">{t}</div></div>' for c, y, t in CB)

tags_html = ""
for k, (t, sp, slot) in enumerate(picks):
    cx, cy, s_ = centers[slot]
    tags_html += f'<div class="sl-to" id="sl-to{k}" style="left:{round(cx - 92)}px;top:{SPY - 30}px">→ Spread {sp}</div>'
taps = []
for k, (t, tile, sp, slot, kk, dx, dy, s) in enumerate(fl):
    x, y = tpos(tile); taps.append((t, x + TW / 2, y + TH / 2))
for t in NAVS: taps.append((t, 860, 710))
taps.append((UP_T, 714, ROW_Y[3] + 42))
for t, (c, y, _) in zip(TICKS, CB): taps.append((t, 140, y + 20))
taps.append((SUBMIT_T, 540, 1196))
taps_html = "".join(f'<div class="sl-tap" id="sl-tap{i}" style="left:{round(x - 40)}px;top:{round(y - 40)}px"></div>' for i, (t, x, y) in enumerate(taps))
tap_js = json.dumps([[t, i] for i, (t, x, y) in enumerate(taps)])

html = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: "Inter", sans-serif; color: #2a211c; overflow: hidden; }}
    #sl-hd {{ position: absolute; left: 120px; top: 284px; width: 800px; height: 180px; color: #fff; }}
    .sl-h1 {{ position: absolute; left: 0; top: 0; font-size: 92px; font-weight: 900; letter-spacing: -0.045em; line-height: 104px; white-space: nowrap; }}
    #sl-h2 {{ position: absolute; left: 0; top: 104px; font-family: "Playfair Display", serif; font-style: italic; font-weight: 700; font-size: 60px; line-height: 72px; color: #22d3ee; text-shadow: 0 0 36px rgba(6, 182, 212, 0.45); white-space: nowrap; }}
    #sl-h3 {{ position: absolute; left: 0; top: 112px; font-size: 44px; font-weight: 800; letter-spacing: -0.02em; line-height: 56px; white-space: nowrap; }}
    #sl-h3 span {{ color: rgba(255, 255, 255, 0.35); margin-right: 14px; }}
    #sl-panel {{ position: absolute; left: 60px; top: 470px; width: 960px; height: 1410px; border-radius: 44px; background: #f8f4ef; box-shadow: 0 60px 140px rgba(0, 0, 0, 0.55); }}
    .sl-title {{ position: absolute; left: 120px; top: 488px; font-family: "Playfair Display", serif; font-size: 50px; line-height: 60px; }}
    .sl-stage {{ position: absolute; left: 640px; top: 494px; width: 248px; height: 50px; border-radius: 999px; background: #ece5f6; color: #5b3aa6; font-size: 28px; font-weight: 700; display: flex; align-items: center; justify-content: center; }}
    .sl-stage span {{ position: absolute; left: 0; top: 0; width: 248px; text-align: center; line-height: 50px; white-space: nowrap; opacity: 0; }}
    .sl-stage span.on {{ opacity: 1; }}
    #sl-sub {{ position: absolute; left: 120px; top: 552px; font-family: "Playfair Display", serif; font-style: italic; font-size: 28px; color: #7d7168; line-height: 38px; white-space: nowrap; }}
    #sl-bar {{ position: absolute; left: 120px; top: 602px; width: 768px; height: 10px; border-radius: 5px; background: #e9e1d8; overflow: hidden; }}
    #sl-fill {{ position: absolute; left: 0; top: 0; width: 768px; height: 10px; background: linear-gradient(90deg, #5b3aa6, #8b5e3c); }}
    .sl-stk {{ position: absolute; height: 40px; }}
    .sl-stk span, .sl-rnm span {{ position: absolute; left: 0; top: 0; white-space: nowrap; opacity: 0; }}
    .sl-stk span {{ line-height: 40px; }}
    .sl-stk span.on, .sl-rnm span.on {{ opacity: 1; }}
    #sl-cnt {{ left: 120px; top: 622px; width: 420px; font-size: 30px; font-weight: 800; }}
    #sl-spn {{ position: absolute; left: 540px; top: 626px; width: 348px; text-align: right; font-size: 28px; color: #7d7168; line-height: 36px; }}
    #sl-navt {{ left: 120px; top: 672px; width: 560px; font-size: 30px; font-weight: 800; }}
    #sl-navc {{ left: 120px; top: 712px; width: 600px; font-size: 28px; color: #7d7168; }}
    .sl-arw {{ position: absolute; top: 682px; width: 56px; height: 56px; border-radius: 14px; border: 2px solid #e3d9ce; background: #fff; display: flex; align-items: center; justify-content: center; }}
    #sl-view {{ position: absolute; left: 60px; top: {SPY}px; width: 960px; height: {SPH + 20}px; overflow: hidden; }}
    .sl-spread {{ position: absolute; left: {SPX - 60}px; top: 0; width: {SPW}px; height: {SPH}px; border-radius: 10px; box-shadow: 0 24px 50px rgba(42, 33, 28, 0.22); }}
    .sl-pg {{ position: absolute; top: 0; width: 400px; height: {SPH}px; overflow: hidden; }}
    .sl-pgl {{ left: 0; border-radius: 10px 0 0 10px; background: linear-gradient(270deg, #ebe4dc, #fffdfa 18%); }}
    .sl-pgr {{ left: 400px; border-radius: 0 10px 10px 0; background: linear-gradient(90deg, #ebe4dc, #fffdfa 18%); }}
    .sl-empty {{ position: absolute; left: 70px; top: 120px; width: 260px; text-align: center; font-size: 28px; line-height: 38px; color: #a39689; }}
    .sl-fold {{ position: absolute; left: 370px; top: 0; width: 60px; height: {SPH}px; background: linear-gradient(90deg, rgba(0,0,0,0), rgba(70,50,35,0.28) 50%, rgba(0,0,0,0)); }}
    .sl-sp {{ position: absolute; width: 368px; height: 308px; overflow: hidden; border-radius: 4px; opacity: 0; }}
    .sl-sp img, .sl-tile img, .sl-fly img, .sl-rth img, .sl-ms img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
    .sl-chip {{ position: absolute; top: 1150px; width: 136px; height: 88px; border-radius: 16px; background: #fff; border: 2px solid #e6ddd3; text-align: center; }}
    .sl-chip b {{ display: block; margin-top: 6px; font-size: 28px; font-weight: 700; letter-spacing: -0.02em; line-height: 36px; }}
    .sl-cv {{ position: relative; display: block; height: 36px; }}
    .sl-cvs {{ position: absolute; left: 0; top: 0; width: 132px; text-align: center; font-size: 28px; font-weight: 800; color: #8a7f76; line-height: 36px; opacity: 0; }}
    .sl-cvs.on {{ opacity: 1; }}
    #sl-c1-2, #sl-c1-3, #sl-c2-2 {{ color: #2f8a57; }}
    .sl-to {{ position: absolute; height: 52px; padding: 0 22px; border-radius: 999px; background: #06b6d4; color: #fff; font-size: 30px; font-weight: 900; line-height: 52px; white-space: nowrap; box-shadow: 0 12px 30px rgba(6, 182, 212, 0.5); opacity: 0; }}
    .sl-dots {{ position: absolute; top: 1168px; width: 40px; text-align: center; font-size: 34px; font-weight: 900; color: #978b7f; line-height: 40px; }}
    #sl-ring {{ position: absolute; left: 262px; top: 1148px; width: 140px; height: 92px; border-radius: 18px; border: 4px solid #5b3aa6; }}
    .sl-tile {{ position: absolute; width: {TW}px; height: {TH}px; border-radius: 12px; overflow: hidden; background: #ddd; }}
    .sl-heart {{ position: absolute; right: 8px; top: 8px; width: 34px; height: 34px; border-radius: 50%; background: rgba(255,255,255,0.92); display: flex; align-items: center; justify-content: center; }}
    .sl-sel {{ position: absolute; inset: 0; border: 6px solid #5b3aa6; border-radius: 12px; background: rgba(91, 58, 166, 0.2); opacity: 0; }}
    .sl-badge {{ position: absolute; left: 12px; top: 8px; width: 44px; height: 44px; border-radius: 50%; background: #5b3aa6; color: #fff; font-size: 28px; font-weight: 900; display: flex; align-items: center; justify-content: center; opacity: 0; }}
    .sl-fly {{ position: absolute; width: {TW}px; height: {TH}px; border-radius: 8px; overflow: hidden; opacity: 0; box-shadow: 0 30px 50px rgba(42, 33, 28, 0.45); }}
    /* Stage 2 */
    #sl-st2, #sl-st3 {{ position: absolute; inset: 0; opacity: 0; }}
    .sl-h {{ position: absolute; left: 120px; top: 556px; font-size: 34px; font-weight: 800; letter-spacing: -0.02em; line-height: 44px; white-space: nowrap; }}
    #sl-note {{ position: absolute; left: 120px; top: 604px; width: 768px; font-size: 28px; line-height: 36px; color: #7d7168; }}
    .sl-row {{ position: absolute; left: 100px; width: 880px; height: 84px; border-radius: 18px; background: #fff; border: 2px solid #e6ddd3; }}
    .sl-rth {{ position: absolute; top: 12px; width: 56px; height: 56px; border-radius: 10px; overflow: hidden; border: 3px solid #fff; box-shadow: 0 4px 10px rgba(0,0,0,0.18); }}
    .sl-rnm {{ position: absolute; left: 230px; top: 8px; width: 300px; height: 36px; font-size: 30px; font-weight: 800; line-height: 36px; }}
    .sl-rsub {{ position: absolute; left: 230px; top: 44px; font-size: 28px; line-height: 32px; color: #7d7168; white-space: nowrap; }}
    .sl-ud {{ position: absolute; top: 16px; width: 48px; height: 48px; border-radius: 12px; border: 2px solid #e3d9ce; background: #faf7f3; display: flex; align-items: center; justify-content: center; }}
    .sl-fixed {{ position: absolute; left: 670px; top: 20px; height: 44px; padding: 0 18px; border-radius: 999px; background: #efe9e2; color: #7d7168; font-size: 28px; font-weight: 700; line-height: 44px; }}
    #sl-rfade {{ position: absolute; left: 60px; top: 1180px; width: 960px; height: 140px; border-radius: 0 0 44px 44px; background: linear-gradient(180deg, rgba(248,244,239,0), #f8f4ef 70%); }}
    #sl-minis {{ position: absolute; inset: 0; perspective: 1600px; }}
    .sl-ms {{ position: absolute; width: 420px; height: 180px; background: #fdfbf8; border-radius: 6px; box-shadow: 0 30px 60px rgba(0, 0, 0, 0.5); opacity: 0; }}
    .sl-ms .p {{ position: absolute; overflow: hidden; }}
    .sl-ms .f {{ position: absolute; left: 190px; top: 0; width: 40px; height: 180px; background: linear-gradient(90deg, rgba(0,0,0,0), rgba(70,50,35,0.25) 50%, rgba(0,0,0,0)); }}
    #sl-seal {{ position: absolute; left: 470px; top: 1560px; width: 140px; height: 140px; border-radius: 50%; background: #16a34a; box-shadow: 0 0 0 10px rgba(22, 163, 74, 0.25), 0 20px 60px rgba(22, 163, 74, 0.6); display: flex; align-items: center; justify-content: center; opacity: 0; }}
    /* Stage 3 */
    .sl-stat {{ position: absolute; width: 372px; height: 96px; border-radius: 18px; background: #fff; border: 2px solid #e6ddd3; }}
    .sl-stat i {{ position: absolute; left: 18px; top: 10px; font-style: normal; font-size: 28px; line-height: 34px; color: #7d7168; white-space: nowrap; }}
    .sl-stat b {{ position: absolute; left: 18px; top: 46px; font-size: 28px; font-weight: 800; line-height: 36px; white-space: nowrap; }}
    .sl-cb {{ position: absolute; left: 120px; width: 768px; }}
    .sl-box {{ position: absolute; left: 0; top: 2px; width: 40px; height: 40px; border-radius: 10px; border: 3px solid #c9bdb0; background: #fff; overflow: hidden; }}
    .sl-boxon {{ position: absolute; inset: -3px; background: #5b3aa6; display: flex; align-items: center; justify-content: center; opacity: 0; }}
    .sl-cbt {{ position: absolute; left: 60px; top: 0; width: 708px; font-size: 28px; line-height: 36px; }}
    #sl-btn {{ position: absolute; left: 120px; top: 1158px; width: 768px; height: 76px; border-radius: 20px; background: #b9aecf; color: #fff; font-size: 30px; font-weight: 800; display: flex; align-items: center; justify-content: center; }}
    #sl-btnon {{ position: absolute; inset: 0; border-radius: 20px; background: linear-gradient(90deg, #5b3aa6, #7c4dbd); opacity: 0; display: flex; align-items: center; justify-content: center; }}
    #sl-done {{ position: absolute; left: 160px; top: 760px; width: 760px; height: 300px; border-radius: 34px; background: #fff; box-shadow: 0 40px 100px rgba(42, 33, 28, 0.45); opacity: 0; }}
    #sl-dic {{ position: absolute; left: 330px; top: 30px; width: 100px; height: 100px; border-radius: 50%; background: #16a34a; display: flex; align-items: center; justify-content: center; }}
    #sl-dt {{ position: absolute; left: 0; top: 146px; width: 760px; text-align: center; font-size: 40px; font-weight: 900; letter-spacing: -0.02em; line-height: 48px; }}
    #sl-dd {{ position: absolute; left: 60px; top: 200px; width: 640px; text-align: center; font-size: 28px; line-height: 36px; color: #7d7168; }}
    #sl-scrim {{ position: absolute; left: 60px; top: 470px; width: 960px; height: 850px; border-radius: 44px; background: rgba(42, 33, 28, 0.35); opacity: 0; }}
    .sl-tap {{ position: absolute; width: 80px; height: 80px; border-radius: 50%; background: rgba(6, 182, 212, 0.35); border: 4px solid #06b6d4; opacity: 0; }}
  </style>
  <div id="root" data-composition-id="select" data-width="1080" data-height="1920">
    <div id="sl-hd" data-layout-allow-overlap>
      <div class="sl-h1" id="sl-h1a">Choose photos.</div>
      <div class="sl-h1" id="sl-h1b">Arrange.</div>
      <div class="sl-h1" id="sl-h1c">Review.</div>
      <div class="sl-h1" id="sl-h1d">Submit.</div>
      <div id="sl-h2">Sheet by sheet.</div>
      <div id="sl-h3"><span id="sl-w0">Arrange.</span><span id="sl-w1">Review.</span><span id="sl-w2">Submit.</span></div>
    </div>

    <div id="sl-ui" data-layout-allow-overlap>
      <div id="sl-panel"></div>
      <div class="sl-title">Wedding Album</div>
      <div class="sl-stage">{stack("sl-stg", ["Stage 1 of 3", "Stage 2 of 3", "Stage 3 of 3"], "")}</div>

      <div id="sl-st1">
        <div id="sl-sub">Photo Selection &amp; Spread Assignment</div>
        <div id="sl-bar"><div id="sl-fill"></div></div>
        <div class="sl-stk" id="sl-cnt">{stack("sl-hc", head)}</div>
        <div id="sl-spn">{SHEETS} spreads ({SHEETS * 2} pages)</div>
        <div class="sl-stk" id="sl-navt">{stack("sl-nt", ["Spread 1 (pages 2–3)", "Spread 2 (pages 4–5)", "Spread 3 (pages 6–7)"])}</div>
        <div class="sl-stk" id="sl-navc">{stack("sl-n", navc)}</div>
        <div class="sl-arw" style="left: 764px"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#a39689" stroke-width="2.6" stroke-linecap="round"><path d="M15 5l-7 7 7 7"/></svg></div>
        <div class="sl-arw" id="sl-next" style="left: 832px"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#2a211c" stroke-width="2.6" stroke-linecap="round"><path d="M9 5l7 7-7 7"/></svg></div>
        <div id="sl-view" data-layout-allow-overflow>{spread_html(1)}{spread_html(2)}{spread_html(3)}</div>
        {chip_html}
        <div id="sl-ring"></div>
        {"".join(tiles)}
        {"".join(flies)}
        {tags_html}
      </div>

      <div id="sl-st2">
        <div class="sl-h">Album Sheet / Spread Arrangement</div>
        <div id="sl-note">Drag full spreads to reorder your album story. The opening and closing half spreads stay in place.</div>
        {rows}
        <div id="sl-rfade"></div>
      </div>

      <div id="sl-st3">
        <div class="sl-h">Review &amp; Confirm Your Album</div>
        <div class="sl-stat" style="left:120px;top:616px"><i>Album size</i><b>{SHEETS} spreads ({SHEETS * 2} pages)</b></div>
        <div class="sl-stat" style="left:516px;top:616px"><i>Selected Photos</i><b>{FINAL} of {CAP}</b></div>
        <div class="sl-stat" style="left:120px;top:724px"><i>Assigned Photos</i><b>{FINAL}</b></div>
        <div class="sl-stat" style="left:516px;top:724px"><i>Album Status</i><b style="color:#2f8a57">Ready to Submit</b></div>
        {cbs}
        <div id="sl-btn">Confirm &amp; Submit Selection<div id="sl-btnon">Confirm &amp; Submit Selection</div></div>
        <div id="sl-scrim"></div>
        <div id="sl-done"><div id="sl-dic"><svg width="60" height="60" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7"/></svg></div><div id="sl-dt">Selection submitted</div><div id="sl-dd">It can no longer be changed unless your photographer reopens it.</div></div>
      </div>

      <div id="sl-minis" data-layout-ignore>{minis}<div id="sl-seal">{check.replace('width="30" height="30"', 'width="80" height="80"')}</div></div>
      {taps_html}
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const sw = (from, to, t) => {{
      tl.set(from, {{ opacity: 0 }}, t);
      tl.fromTo(to, {{ opacity: 0, y: -10 }}, {{ opacity: 1, y: 0, duration: 0.2, ease: "back.out(3)" }}, t);
    }};
    tl.set("#sl-s2", {{ x: 960 }}, 0);
    tl.set("#sl-fill", {{ scaleX: 0, transformOrigin: "0% 50%" }}, 0);

    // Heading (25.46 "each sheet…")
    tl.fromTo("#sl-h1a", {{ opacity: 0, y: 40, filter: "blur(8px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.4, ease: "expo.out" }}, 0.0);
    tl.fromTo("#sl-h2", {{ opacity: 0, x: -40 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "expo.out" }}, 0.52);
    // The real app rises in
    tl.fromTo("#sl-ui", {{ opacity: 0, y: 160, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.45, ease: "power3.out" }}, 0.0);
    tl.fromTo(".sl-tile", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power3.out", stagger: 0.012 }}, 0.05);

    // Taps
    {tap_js}.forEach(([t, i]) => {{
      tl.fromTo("#sl-tap" + i, {{ opacity: 0.9, scale: 0.5 }}, {{ opacity: 0, scale: 1.5, duration: 0.4, ease: "power2.out", immediateRender: false }}, t);
    }});

    // Stage 1: each tapped photo is assigned to the active spread and flies into its page
    const FL = {json.dumps(fl)};
    const count = {{ 1: 0, 2: 0 }};
    let total = 0;
    FL.forEach(([t, tile, sp, slot, k, dx, dy, s]) => {{
      tl.fromTo("#sl-t" + tile, {{ scale: 1 }}, {{ scale: 0.92, duration: 0.08, yoyo: true, repeat: 1, ease: "power2.out" }}, t);
      tl.fromTo("#sl-ts" + tile, {{ opacity: 0 }}, {{ opacity: 1, duration: 0.1 }}, t);
      tl.fromTo("#sl-tb" + tile, {{ opacity: 0, scale: 0.3 }}, {{ opacity: 1, scale: 1, duration: 0.25, ease: "back.out(3)" }}, t + 0.02);
      tl.fromTo("#sl-f" + k, {{ opacity: 0 }}, {{ opacity: 1, duration: 0.01 }}, t + 0.04);
      tl.fromTo("#sl-f" + k, {{ x: 0, y: 0, scale: 1 }}, {{ x: dx, y: dy, scale: s, duration: {FLY}, ease: "power3.inOut" }}, t + 0.04);
      const land = t + {FLY + 0.04};
      const n = ++count[sp];
      if (n === 1) {{
        tl.fromTo("#sl-p" + k, {{ opacity: 0 }}, {{ opacity: 1, duration: 0.1 }}, land);
        tl.to("#sl-e" + sp + "l", {{ opacity: 0, duration: 0.15 }}, land);
      }} else if (n === 2) {{
        tl.fromTo("#sl-p" + k, {{ opacity: 0 }}, {{ opacity: 1, duration: 0.1 }}, land);
        tl.to("#sl-e" + sp + "r", {{ opacity: 0, duration: 0.15 }}, land);
      }} else {{
        tl.fromTo("#sl-p" + (k - 1), {{ clipPath: "inset(0px 0px 0px 0px)" }}, {{ clipPath: "inset(0px 0px 162px 0px)", duration: 0.25, ease: "power3.inOut" }}, land - 0.15);
        tl.fromTo("#sl-p" + k, {{ opacity: 0, clipPath: "inset(162px 0px 0px 0px)" }}, {{ opacity: 1, clipPath: "inset(162px 0px 0px 0px)", duration: 0.1 }}, land);
      }}
      tl.to("#sl-f" + k, {{ opacity: 0, duration: 0.08 }}, land + 0.02);
      const navBase = {json.dumps(NAVBASE)}[sp];
      tl.fromTo("#sl-to" + k, {{ opacity: 0, y: 16, scale: 0.7 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.18, ease: "back.out(3)" }}, land - 0.04);
      tl.to("#sl-to" + k, {{ opacity: 0, y: -12, duration: 0.16, ease: "power2.in" }}, land + 0.24);
      sw("#sl-n" + (navBase + n - 1), "#sl-n" + (navBase + n), land);
      sw("#sl-c" + sp + "-" + (n - 1), "#sl-c" + sp + "-" + n, land);
      total++;
      sw("#sl-hc" + (total - 1), "#sl-hc" + total, land);
      tl.to("#sl-fill", {{ scaleX: total / {CAP}, duration: 0.25, ease: "power2.out" }}, land);
    }});
    // Next spread
    tl.set("#sl-s3", {{ x: 960 }}, 0);
    {json.dumps(NAVS)}.forEach((t, j) => {{
      tl.fromTo("#sl-next", {{ scale: 1 }}, {{ scale: 0.88, duration: 0.08, yoyo: true, repeat: 1, immediateRender: false }}, t);
      tl.to("#sl-s" + (j + 1), {{ x: -960, duration: 0.36, ease: "power3.inOut" }}, t + 0.04);
      tl.fromTo("#sl-s" + (j + 2), {{ x: 960 }}, {{ x: 0, duration: 0.36, ease: "power3.inOut", immediateRender: false }}, t + 0.04);
      sw("#sl-nt" + j, "#sl-nt" + (j + 1), t + 0.12);
      sw("#sl-n" + (j === 0 ? 3 : 6), "#sl-n" + (j === 0 ? 4 : 7), t + 0.12);
      tl.to("#sl-ring", {{ x: 144 * (j + 1), duration: 0.32, ease: "power3.inOut" }}, t + 0.04);
    }});

    // Stage 2 (27.86 "which sheet comes first…")
    tl.to("#sl-h1a", {{ opacity: 0, y: -40, filter: "blur(8px)", duration: 0.2, ease: "power2.in" }}, {S2_T - 0.1});
    tl.to("#sl-h2", {{ opacity: 0, duration: 0.2 }}, {S2_T - 0.1});
    tl.fromTo("#sl-h1b", {{ opacity: 0, y: 40, filter: "blur(8px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.35, ease: "expo.out" }}, {S2_T});
    tl.fromTo("#sl-h3", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }}, {S2_T + 0.1});
    tl.fromTo("#sl-w0", {{ color: "rgba(255,255,255,0.35)" }}, {{ color: "#22d3ee", duration: 0.2 }}, {S2_T + 0.2});
    sw("#sl-stg0", "#sl-stg1", {S2_T});
    tl.to("#sl-st1", {{ opacity: 0, x: -120, duration: 0.3, ease: "power3.in" }}, {S2_T - 0.15});
    tl.fromTo("#sl-panel", {{ clipPath: "inset(0px 0px 0px 0px round 44px)" }}, {{ clipPath: "inset(0px 0px 560px 0px round 44px)", duration: 0.4, ease: "power3.inOut" }}, {S2_T - 0.05});
    tl.fromTo("#sl-st2", {{ opacity: 0, x: 120 }}, {{ opacity: 1, x: 0, duration: 0.35, ease: "power3.out" }}, {S2_T + 0.1});
    tl.fromTo(".sl-row", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power3.out", stagger: 0.06 }}, {S2_T + 0.15});
    tl.fromTo(".sl-ms", {{ opacity: 0, y: 120, rotationX: 40 }}, {{ opacity: 1, y: 0, rotationX: 18, duration: 0.5, ease: "power3.out", stagger: 0.07 }}, {S2_T + 0.2});
    // Tap ▲ on the Spread 3 row: it moves up, Spread 2 moves down — the album below follows
    tl.fromTo("#sl-up3", {{ scale: 1, backgroundColor: "#faf7f3" }}, {{ scale: 0.86, backgroundColor: "#ece5f6", duration: 0.08, yoyo: true, repeat: 1 }}, {UP_T});
    tl.fromTo("#sl-r3", {{ scale: 1 }}, {{ scale: 1.03, duration: 0.15, ease: "power2.out", immediateRender: false }}, {UP_T + 0.05});
    tl.to("#sl-r3", {{ y: -96, duration: 0.4, ease: "power3.inOut" }}, {UP_T + 0.1});
    tl.to("#sl-r2", {{ y: 96, duration: 0.4, ease: "power3.inOut" }}, {UP_T + 0.1});
    tl.to("#sl-r3", {{ scale: 1, duration: 0.15 }}, {UP_T + 0.5});
    sw("#sl-rn2-0", "#sl-rn2-1", {UP_T + 0.3});
    sw("#sl-rn3-0", "#sl-rn3-1", {UP_T + 0.3});
    tl.to("#sl-ms2", {{ x: 480, y: -210, duration: 0.5, ease: "power3.inOut" }}, {UP_T + 0.1});
    tl.to("#sl-ms1", {{ x: -480, y: 210, duration: 0.5, ease: "power3.inOut" }}, {UP_T + 0.1});
    tl.fromTo("#sl-ms2", {{ z: 0 }}, {{ z: 120, duration: 0.25, yoyo: true, repeat: 1, ease: "sine.inOut" }}, {UP_T + 0.1});

    // Stage 3 (30.68 "…if the customer selects it")
    tl.to("#sl-st2", {{ opacity: 0, x: -120, duration: 0.25, ease: "power3.in" }}, {S3_T - 0.15});
    tl.fromTo("#sl-st3", {{ opacity: 0, x: 120 }}, {{ opacity: 1, x: 0, duration: 0.35, ease: "power3.out" }}, {S3_T + 0.05});
    sw("#sl-stg1", "#sl-stg2", {S3_T});
    tl.to("#sl-h1b", {{ opacity: 0, y: -40, duration: 0.15, ease: "power2.in" }}, {S3_T + 0.02});
    tl.fromTo("#sl-h1c", {{ opacity: 0, y: 40, filter: "blur(8px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.3, ease: "expo.out" }}, {S3_T + 0.12});
    tl.to("#sl-w0", {{ color: "rgba(255,255,255,0.35)", duration: 0.2 }}, {S3_T + 0.12});
    tl.fromTo("#sl-w1", {{ color: "rgba(255,255,255,0.35)" }}, {{ color: "#22d3ee", duration: 0.2 }}, {S3_T + 0.12});
    tl.to("#sl-h1c", {{ opacity: 0, y: -40, duration: 0.15, ease: "power2.in" }}, {S3_T + 0.6});
    tl.fromTo("#sl-h1d", {{ opacity: 0, y: 40, filter: "blur(8px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.3, ease: "expo.out" }}, {S3_T + 0.72});
    tl.to("#sl-w1", {{ color: "rgba(255,255,255,0.35)", duration: 0.2 }}, {S3_T + 0.72});
    tl.fromTo("#sl-w2", {{ color: "rgba(255,255,255,0.35)" }}, {{ color: "#22d3ee", duration: 0.2 }}, {S3_T + 0.72});
    // The arranged spreads close into one album
    {json.dumps([[f"#sl-ms{m}", 330 - MS[m][0], 1500 - MS[m][1]] for m in [0, 2, 1, 3]])}.forEach(([sel, dx, dy], i) => {{
      tl.to(sel, {{ x: dx, y: dy - i * 14, rotationX: 50, scale: 0.9, duration: 0.5, ease: "power3.inOut" }}, {S3_T + 0.1 + 0.05 * i});
    }});
    {json.dumps(TICKS)}.forEach((t, i) => {{
      tl.fromTo("#sl-cb" + i, {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.2, ease: "back.out(3)" }}, t + 0.03);
    }});
    tl.fromTo("#sl-btnon", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2 }}, {TICKS[-1] + 0.1});
    tl.fromTo("#sl-btn", {{ scale: 1 }}, {{ scale: 0.95, duration: 0.08, yoyo: true, repeat: 1, immediateRender: false }}, {SUBMIT_T});
    tl.fromTo("#sl-scrim", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2 }}, {OK_T});
    tl.fromTo("#sl-done", {{ opacity: 0, scale: 0.8, y: 40 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.35, ease: "back.out(1.8)" }}, {OK_T});
    tl.fromTo("#sl-seal", {{ opacity: 0, scale: 0, rotation: -90 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.4, ease: "back.out(2.4)" }}, {OK_T + 0.1});
    // Out
    tl.to(["#sl-hd", "#sl-ui"], {{ opacity: 0, scale: 0.94, filter: "blur(10px)", duration: 0.22, ease: "power2.in" }}, {OUT_T});
    window.__timelines["select"] = tl;
  </script>
</template>
'''
open(OUT, "w").write(html)
G = 25.46
print("CAP", CAP)
print("taps (global):", [round(G + t, 2) for t, x, y in taps])
print("lands:", [round(G + t + FLY + 0.04, 2) for t in pick_t])
