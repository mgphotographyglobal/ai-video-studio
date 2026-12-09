"""Shot spec for the SevenOS Gallery getting-started tutorial.

Times: seconds on the FINAL voice-over clock (Output/onboarding/build/vo-final.wav, 162.66 s; owner decisions 13/14 +
shorter intro). Word cues come from Output/onboarding/build/words-final.json.
Plate coordinates: plate pixels. Landscape recordings use L()/LR() to convert SOURCE pixels (2732x2048, chrome
included) to plate pixels (chrome 268 px cropped, scaled to 2048 wide). Portrait plates: P()/PR() (chrome 100 px cropped).
Camera keyframes: (t, cx, cy, zoom, duration[, ease]); zoom 1 = plate width fits the 1400 px card.
Highlights: (t_in, t_out, x, y, w, h). Taps: (t, x, y) — t is the moment the finger lands.
"""
PURPLE, NAVY, CREAM = '#5B3FB0', '#0E1430', '#F7F3EC'
TOTAL = 166.6
K = 2048 / 2732


def L(x, y):
    return round(x * K, 1), round((y - 268) * K, 1)


def LR(x, y, w, h):
    return (*L(x, y), round(w * K, 1), round(h * K, 1))


def LT(t, x, y):
    return (t, *L(x, y))


def LC(t, x, y, z, d, *e):
    return (t, *L(x, y), z, d, *e)


def PR(x, y, w, h):
    return (x, y - 100, w, h)


def PC(t, x, y, z, d, *e):
    return (t, x, y - 100, z, d, *e)


LAND = dict(w=2048, h=1334)
PORT = dict(w=2048, h=2632)
A = 'assets/plates/'

LOGO = 'assets/images/logo-gallery.jpg'
HERO_CSS = f"""
#root .logo {{ position: absolute; background: #fff; border-radius: 30px; overflow: hidden;
  box-shadow: 0 30px 80px rgba(40,25,90,0.18), 0 0 0 1px rgba(60,40,120,0.08); }}
#root .logo img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; }}
#root .hd {{ position: absolute; left: 300px; width: 1400px; text-align: center; color: {NAVY}; white-space: nowrap; }}
#root .h1 {{ font-size: 76px; font-weight: 900; letter-spacing: -0.02em; line-height: 1; }}
#root .h2 {{ font-size: 30px; font-weight: 600; letter-spacing: 0.02em; color: #4A4F6A; }}
#root .h2 b {{ color: {PURPLE}; font-weight: 800; }}
#root .url {{ position: absolute; left: 700px; width: 600px; top: 52px; height: 58px; border-radius: 29px; background: rgba(14,20,48,0.86);
  color: #fff; font-size: 28px; font-weight: 600; display: flex; align-items: center; justify-content: center; letter-spacing: 0.01em; opacity: 0;
  box-shadow: 0 12px 30px rgba(14,20,48,0.28); }}
#root .url span {{ display: inline-block; overflow: hidden; white-space: nowrap; vertical-align: bottom; }}
"""

SCENES = [
    # ------------------------------------------------------------------ 00 intro (0 – 12.0)
    dict(id='s00', t0=0.0, t1=12.0, css=HERO_CSS,
         shots=[dict(id='dash', t0=0.0, t1=12.0, src=A + 'dash.png', **LAND,
                     cam=[(0, 1024, 667, 1.0, 0), (3.0, 1024, 667, 1.06, 9.0, 'none')])],
         card_at=3.0,
         callouts=[(3.7, 11.7, 'YOUR STUDIO SETUP, STEP BY STEP')],
         extra_html=f"""<div id="s00-hero" style="position:absolute;inset:0;background:{CREAM}">
<div class="logo" id="s00-logo" style="left:660px;top:170px;width:600px;height:300px"><img src="{LOGO}" alt="SevenOS Gallery" /></div>
<div class="hd h1" id="s00-h1" style="top:540px">GETTING STARTED</div>
<div class="hd h2" id="s00-h2" style="top:650px">Sign in <b>·</b> Connect Google Drive <b>·</b> Create a project <b>·</b> Upload <b>·</b> Album <b>·</b> Publish</div></div>""",
         extra_js=['tl.fromTo("#s00-logo", {scale:0.985}, {scale:1, duration:2.2, ease:"power1.out"}, 0);',
                   'tl.fromTo("#s00-h1", {y:8}, {y:0, duration:1.2, ease:"power2.out"}, 0);',
                   'tl.to("#s00-hero", {opacity:0, y:-30, duration:0.5, ease:"power2.in"}, 2.75);']),
    # ------------------------------------------------------------------ 01 sign in (12.0 – 19.5)
    dict(id='s01', t0=12.0, t1=19.5, css=HERO_CSS, chip=(1, 'SIGN IN', 12.1, 15.4),
         shots=[dict(id='login', t0=12.0, t1=15.6, src=A + 'login.png', w=2048, h=1152,
                     cam=[(0, 1000, 575, 2.3, 0), (13.0, 1000, 580, 2.5, 2.6, 'power1.inOut')]),
                dict(id='signin', t0=15.6, t1=19.5, src=A + 'signin.mp4', **LAND,
                     cam=[LC(0, 1365, 1200, 1.3, 0), LC(15.7, 1365, 1220, 1.75, 0.9)],
                     hl=[(16.1, 17.05, *LR(1024, 1024, 682, 86)), (17.05, 18.1, *LR(1024, 1188, 682, 86))],
                     tap=[LT(18.6, 1365, 1355)])],
         extra_html='<div class="url" id="s01-url"><span id="s01-urlt" style="width:0px">gallery.sevenos.app</span></div>',
         extra_js=['tl.fromTo("#s01-url", {opacity:0, y:-10}, {opacity:1, y:0, duration:0.35}, 0.2);',
                   'tl.fromTo("#s01-urlt", {width:0}, {width:282, duration:1.6, ease:"steps(19)"}, 0.5);',
                   'tl.to("#s01-url", {opacity:0, duration:0.3}, 3.3);']),
    # ------------------------------------------------------------------ 02 dashboard + Google Drive (19.5 – 60.96)
    dict(id='s02', t0=19.5, t1=60.96, chip=(2, 'CONNECT GOOGLE DRIVE', 21.4, 25.0),
         shots=[dict(id='dash', t0=19.5, t1=22.5, src=A + 'dash.png', **LAND,
                     cam=[(0, 1024, 667, 1.0, 0), LC(21.5, 2161, 1120, 1.7, 0.9)],
                     hl=[(21.8, 22.5, *LR(1624, 916, 1074, 408))]),
                dict(id='drive', t0=22.5, t1=60.96, src=A + 'drive.mp4', **LAND,
                     cam=[LC(0, 1366, 1158, 1.0, 0), LC(23.3, 700, 900, 1.6, 0.9),
                          LC(25.3, 900, 1150, 1.55, 0.8),
                          (26.75, 1024, 667, 1.0, 0.35, 'power2.out'),
                          LC(33.8, 1800, 1060, 1.65, 1.0), LC(46.6, 1900, 1450, 1.55, 0.9),
                          (49.4, 1024, 667, 1.0, 0.3, 'power2.out'), LC(50.4, 1150, 1000, 1.45, 1.0)],
                     hl=[(23.9, 24.95, *LR(24, 610, 430, 88)), (25.55, 26.5, *LR(554, 1156, 356, 86)),
                         (35.2, 46.6, *LR(1486, 994, 776, 92)), (47.3, 48.8, *LR(1900, 1546, 310, 84)),
                         (53.5, 55.45, *LR(530, 972, 400, 62)), (55.5, 60.9, *LR(505, 826, 1215, 90))],
                     tap=[LT(24.76, 239, 654), LT(26.36, 732, 1199), LT(31.4, 1650, 1035), LT(48.58, 2054, 1590)])],
         callouts=[(35.4, 46.6, 'DRIVE.FILE · ONLY FILES GALLERY CREATES'), (55.6, 60.9, 'STORED IN YOUR OWN GOOGLE DRIVE')]),
    # ------------------------------------------------------------------ 03 create a project (60.96 – 73.86)
    dict(id='s03', t0=60.96, t1=73.86, chip=(3, 'CREATE A PROJECT', 61.0, 64.2),
         shots=[dict(id='proj', t0=60.96, t1=73.86, src=A + 'project.mp4', **LAND,
                     cam=[LC(0, 1600, 1000, 1.2, 0), LC(62.6, 2200, 800, 1.6, 0.9),
                          LC(64.5, 1366, 1000, 1.0, 0.5), LC(65.0, 1186, 640, 1.9, 0.6),
                          LC(69.95, 1186, 1150, 1.5, 0.6), LC(70.9, 1186, 1500, 1.25, 0.7), LC(71.7, 900, 1720, 1.75, 0.6)],
                     hl=[(63.4, 64.4, *LR(2474, 572, 224, 86)), (65.3, 67.95, *LR(514, 540, 1344, 85)),
                         (68.1, 69.0, *LR(514, 715, 652, 85)), (69.0, 69.9, *LR(1200, 715, 654, 85)),
                         (70.15, 70.85, *LR(514, 1100, 686, 88)), (71.9, 72.75, *LR(514, 1882, 250, 84))],
                     tap=[LT(64.24, 2586, 615), LT(65.24, 1000, 582), LT(72.52, 639, 1924)])]),
    # ------------------------------------------------------------------ 04 workspace (73.86 – 87.0)
    dict(id='s04', t0=73.86, t1=87.0, chip=(4, 'UPLOAD PHOTOS', 83.5, 86.9),
         shots=[dict(id='ws', t0=73.86, t1=87.0, src=A + 'workspace.png', **LAND,
                     cam=[(0, 1024, 667, 1.0, 0), (77.3, 1000, 330, 1.45, 1.1), (84.9, 800, 360, 1.6, 0.8)],
                     hl=[(74.6, 76.3, 380, 130, 700, 140), (78.5, 79.35, 430, 285, 180, 50), (79.35, 80.0, 700, 285, 186, 50),
                         (80.0, 80.95, 1520, 285, 190, 50), (85.6, 86.95, 430, 285, 180, 50)],
                     tap=[(86.1, 520, 310)])],
         callouts=[(75.0, 81.2, 'YOUR PROJECT WORKSPACE')]),
    # ------------------------------------------------------------------ 05 upload (87.0 – 101.7)
    dict(id='s05', t0=87.0, t1=101.7, card_in=False,
         shots=[dict(id='up', t0=87.0, t1=93.4, src=A + 'upload.png', **LAND,
                     cam=[LC(0, 1600, 900, 1.45, 0), LC(91.5, 1606, 1050, 1.45, 0.8)],
                     hl=[(87.8, 89.45, *LR(1262, 616, 688, 154)), (90.0, 91.2, *LR(1416, 1064, 378, 94)),
                         (92.0, 93.35, *LR(556, 902, 2100, 388))],
                     tap=[LT(90.48, 1605, 1111)]),
                dict(id='upl', t0=93.4, t1=101.7, src=A + 'uploading.mp4', **LAND,
                     cam=[LC(0, 1606, 1560, 1.3, 0)],
                     hl=[(100.3, 101.7, *LR(556, 1744, 2100, 180))])],
         callouts=[(93.7, 98.4, 'KEEP THIS TAB OPEN'), (100.3, 101.7, 'EVERY FILE: READY')]),
    # ------------------------------------------------------------------ 06 album (101.7 – 139.7)
    dict(id='s06', t0=101.7, t1=139.7, chip=(5, 'CREATE AN ALBUM', 101.8, 105.0),
         shots=[dict(id='alb', t0=101.7, t1=104.95, src=A + 'albums.png', **LAND,
                     cam=[(0, 1024, 667, 1.0, 0), (102.2, 900, 420, 2.0, 0.8), (103.75, 1600, 460, 2.0, 0.7)],
                     hl=[(102.9, 103.75, 700, 350, 190, 60), (104.0, 104.95, 1787, 478, 204, 64)],
                     tap=[(103.1, 793, 380), (104.5, 1889, 510)]),
                dict(id='f1', t0=104.95, t1=126.3, src=A + 'form.png', **PORT,
                     cam=[PC(0, 1264, 760, 1.45, 0), PC(110.9, 1264, 880, 1.45, 0.6), PC(113.2, 1264, 1080, 1.25, 0.8),
                          PC(118.4, 920, 1172, 1.75, 0.7), PC(122.1, 1264, 2010, 1.25, 0.8)],
                     hl=[(105.8, 107.45, *PR(588, 668, 660, 88)), (107.5, 110.85, *PR(1280, 668, 660, 88)),
                         (111.2, 113.2, *PR(588, 836, 1352, 88)), (114.6, 116.2, *PR(592, 956, 656, 284)),
                         (116.2, 117.1, *PR(1280, 956, 660, 284)), (117.1, 118.45, *PR(592, 1274, 656, 284)),
                         (118.85, 119.6, *PR(614, 1128, 296, 88)), (119.6, 122.0, *PR(926, 1128, 296, 88)),
                         (122.4, 126.25, *PR(624, 2064, 1276, 64))]),
                dict(id='f2', t0=126.3, t1=131.8, src=A + 'form2.png', **PORT,
                     cam=[PC(0, 1264, 2360, 1.3, 0)],
                     hl=[(127.0, 128.9, *PR(1026, 2252, 272, 40)), (128.9, 131.8, *PR(588, 2510, 1192, 70))]),
                dict(id='f3', t0=131.8, t1=139.7, src=A + 'form.png', **PORT,
                     cam=[PC(0, 1264, 1960, 1.15, 0), PC(136.6, 950, 2420, 1.55, 0.8)],
                     hl=[(131.95, 133.4, *PR(590, 1594, 1350, 856)), (133.4, 134.3, *PR(624, 1740, 354, 294)),
                         (134.3, 135.2, *PR(1060, 1740, 408, 294)), (135.2, 136.6, *PR(1550, 1740, 354, 294)),
                         (137.6, 139.0, *PR(588, 2550, 172, 86))],
                     tap=[(138.5, 674, 2493)])],
         callouts=[(118.6, 122.1, 'CHECK MIN AND MAX'), (126.4, 131.8, 'LOCKED ONCE THE CLIENT STARTS')]),
    # ------------------------------------------------------------------ 07 publish (139.7 – 149.2)
    dict(id='s07', t0=139.7, t1=149.2, chip=(6, 'PUBLISH', 139.75, 143.0),
         shots=[dict(id='pub', t0=139.7, t1=149.2, src=A + 'publish.mp4', **LAND,
                     cam=[LC(0, 1500, 900, 1.2, 0), LC(140.9, 2300, 640, 2.0, 0.9)],
                     hl=[(141.4, 142.5, *LR(2450, 582, 160, 88)), (144.8, 149.0, *LR(2440, 592, 158, 52))],
                     tap=[LT(142.44, 2530, 626)])],
         callouts=[(145.0, 149.2, 'PUBLISH BEFORE SHARING')]),
    # ------------------------------------------------------------------ 08 you're ready (149.2 – 156.8)
    dict(id='s08', t0=149.2, t1=156.8, card=False, shots=[], css=HERO_CSS,
         extra_html=f"""<div class="logo" id="s08-logo" style="left:700px;top:200px;width:520px;height:260px"><img src="{LOGO}" alt="SevenOS Gallery" /></div>
<div class="hd h1" id="s08-h1" style="top:520px">YOU'RE READY</div>
<div class="hd h2" id="s08-h2" style="top:625px">Manage studio projects <b>·</b> collect client photo selections</div>""",
         extra_js=['tl.fromTo("#s08-logo", {opacity:0, scale:0.9, y:20}, {opacity:1, scale:1, y:0, duration:0.6, ease:"power3.out"}, 0.1);',
                   'tl.to("#s08-logo", {scale:1.04, duration:6.8, ease:"none"}, 0.7);',
                   'tl.fromTo("#s08-h1", {opacity:0, y:20}, {opacity:1, y:0, duration:0.5, ease:"power3.out"}, 0.9);',
                   'tl.fromTo("#s08-h2", {opacity:0, y:14}, {opacity:1, y:0, duration:0.5, ease:"power3.out"}, 3.6);']),
    # ------------------------------------------------------------------ 09 help & support (156.8 – 160.3)
    dict(id='s09', t0=156.8, t1=160.3,
         shots=[dict(id='help', t0=156.8, t1=160.3, src=A + 'published.png', **LAND,
                     cam=[(0, 1024, 667, 1.0, 0), (157.2, 500, 420, 1.9, 0.8)],
                     hl=[(157.9, 160.3, 14, 350, 330, 56)],
                     tap=[(158.5, 50, 378)])],
         callouts=[(157.3, 160.3, 'HELP & SUPPORT')]),
    # ------------------------------------------------------------------ 10 end card (160.3 – 166.6)
    dict(id='s10', t0=160.3, t1=166.6, card=False, shots=[], css=HERO_CSS,
         extra_html=f"""<div class="logo" id="s10-logo" style="left:660px;top:190px;width:600px;height:300px"><img src="{LOGO}" alt="SevenOS Gallery" /></div>
<div class="hd h2" id="s10-h2" style="top:560px;font-size:40px;font-weight:800;color:{PURPLE}">gallery.sevenos.app</div>
<div class="hd h2" id="s10-h3" style="top:625px">Thank you for choosing SevenOS Gallery</div>""",
         extra_js=['tl.fromTo("#s10-logo", {opacity:0, scale:0.92}, {opacity:1, scale:1, duration:0.7, ease:"power3.out"}, 0.05);',
                   'tl.fromTo("#s10-h2", {opacity:0, y:16}, {opacity:1, y:0, duration:0.5, ease:"power3.out"}, 0.5);',
                   'tl.fromTo("#s10-h3", {opacity:0, y:12}, {opacity:1, y:0, duration:0.5, ease:"power3.out"}, 0.8);']),
]

# ---------------------------------------------------------------------- step rail (left margin, whole film)
STEPS = ['Sign in', 'Connect Google Drive', 'Create a project', 'Upload photos', 'Create an album', 'Publish']
INTRO_LIGHT = [5.2, 6.7, 7.9, 9.08, 10.0, 11.0]          # lit as the intro names them
ACTIVE = [12.0, 21.36, 60.96, 83.48, 101.76, 139.68]       # chapter starts
ALL_DONE = 149.2


def _rail():
    css = f"""
#root .rail {{ position: absolute; left: 26px; top: 210px; width: 262px; }}
#root .st {{ position: relative; height: 100px; display: flex; align-items: center; gap: 14px; }}
#root .st .dot {{ position: relative; flex: 0 0 44px; height: 44px; border-radius: 22px; background: #E4DDF0; color: #4F4A6B;
  font-size: 28px; font-weight: 800; display: flex; align-items: center; justify-content: center; }}
#root .st .dot i {{ position: absolute; inset: 0; border-radius: 22px; background: {PURPLE}; opacity: 0; }}
#root .st .dot em {{ position: absolute; inset: 0; border-radius: 22px; background: #2E9E6B; opacity: 0; color: #fff; font-style: normal;
  display: flex; align-items: center; justify-content: center; font-size: 24px; }}
#root .st .dot span {{ position: relative; }}
#root .st .lb {{ font-size: 28px; font-weight: 700; color: #5C5878; line-height: 1.1; }}
#root .st .lb2 {{ position: absolute; left: 58px; right: 0; font-size: 28px; font-weight: 800; color: {NAVY}; line-height: 1.15; opacity: 0; }}
#root .line {{ position: absolute; left: 21px; top: 22px; width: 2px; height: 500px; background: #E4DDF0; }}
"""
    h = ['<div class="rail" id="rail"><div class="line"></div>']
    js = ['tl.fromTo("#rail", {opacity:0, x:-20}, {opacity:1, x:0, duration:0.6, ease:"power3.out"}, 3.0);']
    for i, s in enumerate(STEPS):
        h.append(f'<div class="st" id="st{i}"><div class="dot"><i id="st{i}i"></i><em id="st{i}d">&#10003;</em><span id="st{i}n">{i + 1}</span></div>'
                 f'<div class="lb">{s}</div><div class="lb2" id="st{i}b">{s}</div></div>')
        # intro: light up as named, then dim back before chapter 1
        js.append(f'tl.fromTo("#st{i}i", {{opacity:0}}, {{opacity:1, duration:0.3}}, {INTRO_LIGHT[i]});')
        js.append(f'tl.fromTo("#st{i}b", {{opacity:0}}, {{opacity:1, duration:0.3}}, {INTRO_LIGHT[i]});')
        js.append(f'tl.fromTo("#st{i}n", {{color:"#4F4A6B"}}, {{color:"#ffffff", duration:0.3}}, {INTRO_LIGHT[i]});')
        if i:
            js.append(f'tl.to(["#st{i}i", "#st{i}b"], {{opacity:0, duration:0.3}}, 11.7);')
            js.append(f'tl.to("#st{i}n", {{color:"#4F4A6B", duration:0.3}}, 11.7);')
            js.append(f'tl.to(["#st{i}i", "#st{i}b"], {{opacity:1, duration:0.35}}, {ACTIVE[i]});')
            js.append(f'tl.to("#st{i}n", {{color:"#ffffff", duration:0.35}}, {ACTIVE[i]});')
        js.append(f'tl.fromTo("#st{i}", {{scale:1}}, {{scale:1.06, duration:0.25, yoyo:true, repeat:1, transformOrigin:"0% 50%"}}, {ACTIVE[i]});')
        done = ACTIVE[i + 1] if i + 1 < len(STEPS) else ALL_DONE
        js.append(f'tl.fromTo("#st{i}d", {{opacity:0, scale:0.6}}, {{opacity:1, scale:1, duration:0.35, ease:"back.out(2)"}}, {done});')
    h.append('</div>')
    return dict(id='rail', t0=0.0, t1=TOTAL, card=False, shots=[], css=css, extra_html=''.join(h), extra_js=js)


RAIL = _rail()
