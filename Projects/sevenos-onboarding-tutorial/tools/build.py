#!/usr/bin/env python3
"""Generate the HyperFrames project for the SevenOS Gallery getting-started tutorial (1920x1080, 30 fps).

All timing lives in tools/spec.py (times are on the FINAL edited voice-over clock, seconds).
This script compiles the spec into index.html + compositions/*.html. Edit the spec, not the HTML.

Layout: cream ground, a 1400x912 rounded "screen card" at (300, 28) that holds the real app plates,
a step rail in the left margin, and a caption band (y 950-1070) kept clear for the burned-in subtitles.
Plates are real application screens (recordings/screenshots), cropped and privacy-blurred by tools/prep_plates.py.
"""
import json, os, sys, html
sys.path.insert(0, os.path.dirname(__file__))
import spec as S

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1920, 1080, 30
CX, CY, CW, CH = 300, 28, 1400, 912          # screen card
PURPLE, NAVY, CREAM = S.PURPLE, S.NAVY, S.CREAM


def r(v):
    return round(v, 3)


def cam_xy(sh, cx, cy, z):
    """Framing (plate-px centre cx,cy and zoom z where z=1 fits plate width to the card) -> x, y, scale."""
    s = CW / sh['w'] * z
    pw, ph = sh['w'] * s, sh['h'] * s
    x = CW / 2 - cx * s
    x = min(0, max(CW - pw, x)) if pw >= CW else (CW - pw) / 2
    y = CH / 2 - cy * s
    y = min(0, max(CH - ph, y)) if ph >= CH else (CH - ph) / 2
    return r(x), r(y), round(s, 5)


def scene_html(sc):
    sid = sc['id']; t0, t1 = sc['t0'], sc['t1']; dur = r(t1 - t0)
    L = lambda t: r(t - t0)
    css = [f"""
#root {{ position: absolute; inset: 0; overflow: hidden; font-family: "Inter", sans-serif; color: {NAVY}; }}
#root .card {{ position: absolute; left: {CX}px; top: {CY}px; width: {CW}px; height: {CH}px; border-radius: 26px; overflow: hidden;
  background: #fff; box-shadow: 0 30px 70px rgba(30,20,60,0.16), 0 6px 18px rgba(30,20,60,0.08), 0 0 0 1px rgba(60,40,120,0.10); }}
#root .cam {{ position: absolute; left: 0; top: 0; transform-origin: 0 0; }}
#root .plate {{ position: absolute; left: 0; top: 0; display: block; }}
#root .hl {{ position: absolute; border-radius: 18px; border: 7px solid {PURPLE}; opacity: 0;
  box-shadow: 0 0 0 5000px rgba(28,16,64,0.20), 0 0 30px rgba(108,74,200,0.55); }}
#root .tap {{ position: absolute; width: 0; height: 0; opacity: 0; }}
#root .tap i {{ position: absolute; left: -46px; top: -46px; width: 92px; height: 92px; border-radius: 50%;
  border: 6px solid #fff; background: rgba(108,74,200,0.45); box-shadow: 0 0 0 4px {PURPLE}, 0 8px 24px rgba(30,20,60,0.35); }}
#root .tap b {{ position: absolute; left: -46px; top: -46px; width: 92px; height: 92px; border-radius: 50%; border: 6px solid {PURPLE}; opacity: 0; }}
#root .chip {{ position: absolute; left: {CX + 26}px; top: {CY + 22}px; height: 60px; padding: 0 28px 0 12px; border-radius: 30px; background: {NAVY};
  color: #fff; display: flex; align-items: center; gap: 14px; font-size: 28px; font-weight: 800; letter-spacing: 0.05em; opacity: 0;
  box-shadow: 0 10px 26px rgba(8,15,32,0.30); white-space: nowrap; }}
#root .chip span.n {{ width: 40px; height: 40px; border-radius: 20px; background: {PURPLE}; display: flex; align-items: center; justify-content: center; font-size: 28px; }}
#root .call {{ position: absolute; right: {W - CX - CW + 26}px; top: {CY + CH - 84}px; height: 60px; padding: 0 26px; border-radius: 30px; background: {PURPLE};
  color: #fff; display: flex; align-items: center; font-size: 28px; font-weight: 800; letter-spacing: 0.05em; opacity: 0; white-space: nowrap;
  box-shadow: 0 10px 26px rgba(70,40,160,0.35); }}
"""]
    css.append(sc.get('css', ''))
    body, js = [], []
    if sc.get('card', True):
        body.append(f'<div class="card" id="{sid}-card">')
        for sh in sc['shots']:
            hid = f"{sid}-{sh['id']}"
            kind = 'video' if sh['src'].endswith('.mp4') else 'img'
            tag = (f'<video class="clip plate" id="{hid}-p" src="{sh["src"]}" muted playsinline data-start="{L(sh["t0"])}" '
                   f'data-duration="{r(sh["t1"] - sh["t0"])}" data-track-index="1" width="{sh["w"]}" height="{sh["h"]}"></video>'
                   if kind == 'video' else
                   f'<img class="clip plate" id="{hid}-p" src="{sh["src"]}" alt="" data-start="{L(sh["t0"])}" '
                   f'data-duration="{r(sh["t1"] - sh["t0"])}" data-track-index="1" width="{sh["w"]}" height="{sh["h"]}" />')
            body.append(f'<div class="cam" id="{hid}" style="width:{sh["w"]}px;height:{sh["h"]}px">{tag}')
            for k, (a, b, x, y, w, h) in enumerate(sh.get('hl', [])):
                body.append(f'<div class="hl" id="{hid}-h{k}" style="left:{x - 14}px;top:{y - 12}px;width:{w + 28}px;height:{h + 24}px"></div>')
                js.append(f'tl.fromTo("#{hid}-h{k}", {{opacity:0, scale:1.06}}, {{opacity:1, scale:1, duration:0.35, ease:"power2.out"}}, {L(a)});')
                js.append(f'tl.to("#{hid}-h{k}", {{opacity:0, duration:0.3, ease:"power1.in"}}, {L(b - 0.3)});')
            for k, (t, x, y) in enumerate(sh.get('tap', [])):
                body.append(f'<div class="tap" id="{hid}-t{k}" style="left:{x}px;top:{y}px"><b id="{hid}-t{k}b"></b><i id="{hid}-t{k}i"></i></div>')
                js.append(f'tl.fromTo("#{hid}-t{k}", {{opacity:0, scale:0.5}}, {{opacity:1, scale:1, duration:0.3, ease:"back.out(2)"}}, {L(t - 0.55)});')
                js.append(f'tl.fromTo("#{hid}-t{k}i", {{scale:1}}, {{scale:0.72, duration:0.12, ease:"power2.in", yoyo:true, repeat:1}}, {L(t - 0.06)});')
                js.append(f'tl.fromTo("#{hid}-t{k}b", {{opacity:0.9, scale:1}}, {{opacity:0, scale:2.1, duration:0.6, ease:"power2.out"}}, {L(t)});')
                js.append(f'tl.to("#{hid}-t{k}", {{opacity:0, duration:0.3}}, {L(t + 0.55)});')
            body.append('</div>')
            # camera
            cam = sh['cam']
            x, y, s = cam_xy(sh, *cam[0][1:4])
            js.append(f'tl.set("#{hid}", {{x:{x}, y:{y}, scale:{s}}}, 0);')
            for (t, cx_, cy_, z, d, *ease) in cam[1:]:
                x, y, s = cam_xy(sh, cx_, cy_, z)
                e = ease[0] if ease else "power2.inOut"
                js.append(f'tl.to("#{hid}", {{x:{x}, y:{y}, scale:{s}, duration:{d}, ease:"{e}"}}, {L(t)});')
            fade = sh.get('fade', 0)
            if fade:
                js.append(f'tl.fromTo("#{hid}", {{opacity:0}}, {{opacity:1, duration:{fade}, ease:"none"}}, {L(sh["t0"])});')
        body.append('</div>')
        if sc.get('card_in', True):
            at = L(sc['card_at']) if 'card_at' in sc else 0
            js.append(f'tl.fromTo("#{sid}-card", {{opacity:0, scale:0.965, y:18}}, {{opacity:1, scale:1, y:0, duration:0.45, ease:"power3.out"}}, {at});')
    if sc.get('chip'):
        n, txt, a, b = sc['chip']
        body.append(f'<div class="chip" id="{sid}-chip"><span class="n">{n}</span>{html.escape(txt)}</div>')
        js.append(f'tl.fromTo("#{sid}-chip", {{opacity:0, x:-24}}, {{opacity:1, x:0, duration:0.4, ease:"power3.out"}}, {L(a)});')
        js.append(f'tl.to("#{sid}-chip", {{opacity:0, x:-12, duration:0.35, ease:"power1.in"}}, {L(b)});')
    for k, (a, b, txt) in enumerate(sc.get('callouts', [])):
        body.append(f'<div class="call" id="{sid}-c{k}">{html.escape(txt)}</div>')
        js.append(f'tl.fromTo("#{sid}-c{k}", {{opacity:0, y:14}}, {{opacity:1, y:0, duration:0.4, ease:"power3.out"}}, {L(a)});')
        js.append(f'tl.to("#{sid}-c{k}", {{opacity:0, duration:0.3}}, {L(b - 0.3)});')
    body.append(sc.get('extra_html', ''))
    js.extend(sc.get('extra_js', []))
    return f"""<template>
  <style>{''.join(css)}</style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}" data-layout-allow-overflow data-layout-allow-overlap>
{chr(10).join(body)}
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join('    ' + j for j in js)}
    tl.set({{}}, {{}}, {dur});
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""


def main():
    os.makedirs(os.path.join(ROOT, 'compositions'), exist_ok=True)
    hosts = []
    for z, sc in enumerate(S.SCENES, start=2):
        with open(os.path.join(ROOT, 'compositions', f"{sc['id']}.html"), 'w') as fh:
            fh.write(scene_html(sc))
        hosts.append(f'      <div id="h-{sc["id"]}" data-composition-id="{sc["id"]}" data-composition-src="compositions/{sc["id"]}.html" '
                     f'data-start="{r(sc["t0"])}" data-duration="{r(sc["t1"] - sc["t0"])}" data-track-index="{1 + (z % 2)}" '
                     f'data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index: {z}"></div>')
    rail = S.RAIL
    with open(os.path.join(ROOT, 'compositions', f"{rail['id']}.html"), 'w') as fh:
        fh.write(scene_html(rail))
    hosts.append(f'      <div id="h-{rail["id"]}" data-composition-id="{rail["id"]}" data-composition-src="compositions/{rail["id"]}.html" '
                 f'data-start="{r(rail["t0"])}" data-duration="{r(rail["t1"] - rail["t0"])}" data-track-index="0" '
                 f'data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index: 90"></div>')
    idx = f"""<!doctype html>
<!-- SevenOS Gallery — Getting Started tutorial (1920x1080, {S.TOTAL} s). Generated by tools/build.py from tools/spec.py — edit there.
     Master timeline = the owner's ElevenLabs voice-over, edited per owner decisions 13/14 (segments removed only).
     Every screen is a real SevenOS Gallery screen (owner recordings/screenshots), privacy-blurred by tools/prep_plates.py.
     VO, click SFX and burned-in subtitles are added after render by tools/finish.sh. -->
<html lang="en" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Inter"; src: url("assets/fonts/Inter-Variable.ttf") format("truetype"); font-weight: 100 900; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: {CREAM}; }}
      #root {{ width: 100%; height: 100%; font-family: "Inter", sans-serif; background: radial-gradient(ellipse at 55% 40%, #FDFBF7, {CREAM} 60%, #EFE9F7 120%); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{S.TOTAL}" data-width="{W}" data-height="{H}">
{chr(10).join(hosts)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
    with open(os.path.join(ROOT, 'index.html'), 'w') as fh:
        fh.write(idx)
    print('wrote', len(S.SCENES) + 1, 'scenes; total', S.TOTAL, 's')


if __name__ == '__main__':
    main()
