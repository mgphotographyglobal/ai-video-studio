# Generates index.html: scene hosts + VO (master clock) + sound design. Music is mixed after render (see README).
import os
scenes = [("backdrop", 0, 48), ("hook", 0, 5.3), ("design", 5.3, 3.7), ("corrections", 9.0, 5.6), ("redesign", 14.6, 6.46),
          ("better", 21.06, 4.4), ("select", 25.46, 7.58), ("reveal", 33.04, 6.12), ("benefits", 39.16, 4.2), ("endcard", 43.36, 4.64)]
sfx = [  # id, file, global start, volume
    ("sfx-n1", "notification", 1.2, 0.22), ("sfx-n2", "notification", 2.4, 0.22), ("sfx-o1", "whoosh", 4.95, 0.25),
    ("sfx-dz", "whoosh-short", 5.3, 0.2), ("sfx-d1", "click-soft", 5.6, 0.45), ("sfx-d2", "click-soft", 5.9, 0.45),
    ("sfx-d3", "click-soft", 6.2, 0.45), ("sfx-d4", "click-soft", 6.5, 0.45), ("sfx-done", "chime", 7.25, 0.2),
    ("sfx-c0", "notification", 9.05, 0.2), ("sfx-c1", "notification", 11.2, 0.2), ("sfx-c2", "notification", 13.12, 0.2),
    ("sfx-c3", "notification", 13.92, 0.2), ("sfx-o2", "whoosh", 14.55, 0.22),
    ("sfx-r1", "impact-bass-1", 15.34, 0.3), ("sfx-r2", "impact-bass-1", 16.8, 0.3), ("sfx-r3", "impact-bass-1", 17.6, 0.34),
    ("sfx-rq", "whoosh-short", 18.5, 0.18),
    ("sfx-bw", "whoosh-cinematic", 21.0, 0.3), ("sfx-bs", "sparkle", 23.6, 0.16), ("sfx-bp", "pop", 24.4, 0.22),
    ("sfx-s0", "whoosh", 25.4, 0.22), ("sfx-s1", "click-soft", 25.66, 0.6), ("sfx-s2", "click-soft", 25.94, 0.6),
    ("sfx-s3", "click-soft", 26.22, 0.6), ("sfx-snav", "click", 26.54, 0.4), ("sfx-s4", "click-soft", 26.76, 0.6),
    ("sfx-s5", "click-soft", 27.04, 0.6), ("sfx-snav2", "click", 27.32, 0.4), ("sfx-s6", "click-soft", 27.54, 0.6),
    ("sfx-st2", "whoosh-short", 28.1, 0.2), ("sfx-sup", "click", 29.06, 0.45),
    ("sfx-swap", "pop", 29.2, 0.25), ("sfx-st3", "whoosh-short", 30.5, 0.2), ("sfx-t1", "click", 30.96, 0.45),
    ("sfx-t2", "click", 31.21, 0.45), ("sfx-t3", "click", 31.46, 0.45), ("sfx-sub", "click", 31.96, 0.5),
    ("sfx-ok", "chime", 32.11, 0.2),
    ("sfx-lg", "impact-bass-2", 35.85, 0.34), ("sfx-lsp", "sparkle", 36.0, 0.16), ("sfx-lw", "whoosh-short", 36.5, 0.22),
    ("sfx-lf", "whoosh", 37.15, 0.2),
    ("sfx-b1", "pop", 39.2, 0.3), ("sfx-b2", "pop", 40.25, 0.3), ("sfx-b3", "pop", 41.75, 0.3), ("sfx-o3", "whoosh", 43.3, 0.22),
    ("sfx-end", "sparkle", 44.0, 0.16),
]
dur = {"chime": 2.54, "click-soft": 0.36, "click": 0.36, "impact-bass-1": 2.11, "impact-bass-2": 2.59, "notification": 2.45,
       "pop": 0.72, "sparkle": 1.8, "whoosh-cinematic": 5.54, "whoosh-short": 0.57, "whoosh": 0.57}
hosts = "\n".join(
    f'      <div id="{n}" data-composition-id="{n}" data-composition-src="compositions/{n}.html"\n'
    f'        data-start="{s}" data-duration="{d}" data-track-index="{0 if n == "backdrop" else 1}" data-track-kind="graphics"\n'
    f'        data-width="1080" data-height="1920" style="z-index: {i + 1}"></div>' for i, (n, s, d) in enumerate(scenes))
aud = "\n".join(
    f'      <audio id="{i}" class="clip" src="assets/audio/{f}.mp3" data-start="{s}" data-duration="{min(dur[f], round(48 - s, 2))}" data-track-index="{11 + k % 4}" data-volume="{v}"></audio>'
    for k, (i, f, s, v) in enumerate(sfx))
html = f'''<!doctype html>
<html
  lang="en"
  data-resolution="portrait"
  data-composition-variables='[
    {{"id":"navy","type":"color","label":"Navy ground","default":"#080F20"}},
    {{"id":"cyan","type":"color","label":"Cyan accent","default":"#06B6D4"}},
    {{"id":"blue","type":"color","label":"Brand blue","default":"#2563EB"}}
  ]'
>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Noto Sans Tamil"; src: url("assets/fonts/NotoSansTamil-Bold.ttf") format("truetype"); font-weight: 700; font-style: normal; }}
      @font-face {{ font-family: "Noto Sans Tamil"; src: url("assets/fonts/NotoSansTamil-Regular.ttf") format("truetype"); font-weight: 400; font-style: normal; }}
      :root {{ --navy: #080f20; --cyan: #06b6d4; --blue: #2563eb; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #0c1017; }}
      #root {{ width: 100%; height: 100%; font-family: "Inter", sans-serif; }}
      #grain {{ position: absolute; left: -96px; top: -96px; width: 1272px; height: 2112px; background-image: url("assets/images/grain.png"); background-size: 512px 512px; mix-blend-mode: overlay; opacity: 0.22; pointer-events: none; z-index: 100; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="48" data-width="1080" data-height="1920">
{hosts}

      <!-- Paper/film grain over everything (reference look): stronger in the muted pain section -->
      <div id="grain" data-layout-ignore></div>

      <!-- Master clock: the client's original Tamil voice-over, untouched (only decoded to WAV) -->
      <audio id="vo" class="clip" src="assets/audio/vo.wav" data-start="0" data-duration="46.08" data-track-index="10" data-volume="1"></audio>

      <!-- Sound design: effects bundled with HyperFrames, one per on-screen action -->
{aud}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      // Grain jitter: 8 deterministic positions per second (seeded LCG, no Math.random)
      let seed = 12345;
      const rnd = () => ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648);
      for (let i = 0; i < 48 * 8; i++) tl.set("#grain", {{ x: Math.round(rnd() * 96 - 48), y: Math.round(rnd() * 96 - 48) }}, i / 8);
      tl.to("#grain", {{ opacity: 0.1, duration: 1.0, ease: "power2.inOut" }}, 21.0);
      tl.to("#grain", {{ opacity: 0, duration: 0.6, ease: "power2.inOut" }}, 43.2);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
open(os.path.join(os.path.dirname(__file__), "..", "index.html"), "w").write(html)
print("scenes", len(scenes), "sfx", len(sfx))
