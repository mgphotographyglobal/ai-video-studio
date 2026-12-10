scenes = [
 ("backdrop",0,55.5),("hook",0,7.35),("intro",7.35,1.8),("album3d",9.15,2.6),("hero",11.6,8.32),("limits",15.48,4.44),
 ("arrange",19.92,1.18),("secure",21.1,2.98),("review",24.08,1.8),("drive",25.88,7.16),("offer",33.04,9.36),("cta",42.22,7.18),("endcard",49.4,6.1)]
sfx = [ # id, file, start, volume
 ("sfx-pop1","pop",1.3,0.28),("sfx-pop2","pop",2.5,0.28),("sfx-stamp","impact-bass-1",4.4,0.22),("sfx-sweep","whoosh-short",6.3,0.3),("sfx-out1","whoosh",7.05,0.28),
 ("sfx-logo","impact-bass-1",8.07,0.32),("sfx-out2","whoosh-short",9.0,0.25),
 ("sfx-flip1","whoosh-short",9.87,0.14),("sfx-flip2","whoosh-short",10.35,0.14),("sfx-flip3","whoosh-short",10.73,0.14),("sfx-dive","whoosh",11.35,0.24),
 ("sfx-sel1","click-soft",11.95,0.7),("sfx-sel2","click-soft",12.4,0.7),("sfx-sel3","click-soft",12.85,0.7),("sfx-nav","click",13.3,0.45),
 ("sfx-sel4","click-soft",13.75,0.7),("sfx-sel5","click-soft",14.2,0.7),("sfx-sel6","click-soft",14.65,0.7),
 ("sfx-panel","whoosh-short",15.5,0.25),("sfx-max1","click",18.3,0.5),("sfx-max2","click",18.6,0.5),("sfx-cap","pop",18.7,0.25),
 ("sfx-arr","whoosh-short",19.9,0.22),("sfx-swap","pop",20.45,0.25),
 ("sfx-sec","whoosh",21.06,0.2),("sfx-pin1","click-soft",21.32,0.5),("sfx-pin2","click-soft",21.45,0.5),("sfx-pin3","click-soft",21.58,0.5),("sfx-pin4","click-soft",21.71,0.5),
 ("sfx-q","whoosh-short",22.08,0.2),("sfx-q1","click",22.32,0.4),("sfx-q2","click",22.7,0.4),("sfx-q3","click",23.05,0.4),
 ("sfx-dl","whoosh",23.36,0.2),("sfx-tog1","click",23.69,0.5),("sfx-tog2","click",23.95,0.5),
 ("sfx-rv","whoosh-short",24.06,0.2),("sfx-submit","click",24.83,0.5),("sfx-done","sparkle",24.95,0.18),
 ("sfx-drive","whoosh",25.85,0.24),("sfx-ban","pop",29.2,0.3),("sfx-safe","sparkle",30.5,0.16),("sfx-out3","whoosh",32.95,0.28),
 ("sfx-599","pop",33.66,0.4),("sfx-strike","whoosh-short",36.5,0.3),("sfx-badge","whoosh-short",36.94,0.3),("sfx-100","impact-bass-1",39.17,0.42),("sfx-dots","sparkle",39.2,0.15),
 ("sfx-c1","pop",39.85,0.28),("sfx-c2","pop",40.45,0.28),("sfx-c3","pop",41.05,0.28),
 ("sfx-out4","whoosh",42.15,0.25),("sfx-dm","impact-bass-1",44.45,0.3),("sfx-send","whoosh-short",45.55,0.3),("sfx-code","pop",46.15,0.35),("sfx-promo","pop",48.08,0.35),
 ("sfx-out5","whoosh",49.32,0.25),("sfx-end","impact-bass-1",49.5,0.32),("sfx-endsp","sparkle",50.05,0.15),
]
dur = {"pop":0.72,"impact-bass-1":2.12,"whoosh-short":0.57,"whoosh":0.57,"click-soft":0.37,"click":0.37,"sparkle":1.8}
hosts = "\n".join(
 f'      <div id="{n}" data-composition-id="{n}" data-composition-src="compositions/{n}.html"\n'
 f'        data-start="{s}" data-duration="{d}" data-track-index="{0 if n=="backdrop" else 1}" data-track-kind="graphics"\n'
 f'        data-width="1080" data-height="1920" style="z-index: {i+1}"></div>' for i,(n,s,d) in enumerate(scenes))
aud = "\n".join(
 f'      <audio id="{i}" class="clip" src="assets/audio/{f}.mp3" data-start="{s}" data-duration="{dur[f]}" data-track-index="{11 + k%4}" data-volume="{v}"></audio>'
 for k,(i,f,s,v) in enumerate(sfx))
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
      :root {{ --navy: #080f20; --cyan: #06b6d4; --blue: #2563eb; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: var(--navy); }}
      #root {{ width: 100%; height: 100%; font-family: "Inter", sans-serif; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="55.5" data-width="1080" data-height="1920">
{hosts}

      <!-- Master clock: the client's Tamil voice-over (loudness-matched copy of the original MP3) -->
      <audio id="vo" class="clip" src="assets/audio/vo.wav" data-start="0" data-duration="52.32" data-track-index="10" data-volume="1"></audio>

      <!-- Sound design: Pixabay-licensed effects bundled with HyperFrames, one per on-screen action -->
{aud}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
open(__import__("os").path.join(__import__("os").path.dirname(__file__), "..", "index.html"),"w").write(html)
