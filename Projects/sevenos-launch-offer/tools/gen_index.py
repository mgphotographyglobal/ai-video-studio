scenes = [
 ("backdrop",0,53.9),("hook",0,7.35),("intro",7.35,1.8),("hero",9.15,6.33),("limits",15.48,4.44),
 ("features",19.92,5.96),("drive",25.88,7.16),("offer",33.04,9.18),("cta",42.22,7.18),("endcard",49.4,4.5)]
sfx = [ # id, file, start, volume
 ("sfx-pop1","pop",1.02,0.3),("sfx-pop2","pop",1.62,0.3),("sfx-pop3","pop",2.22,0.3),
 ("sfx-stamp","impact-bass-1",3.9,0.22),("sfx-sweep","whoosh-short",6.3,0.3),("sfx-out1","whoosh",7.05,0.28),
 ("sfx-logo","impact-bass-1",8.07,0.32),("sfx-out2","whoosh-short",9.05,0.25),("sfx-scroll","whoosh",9.35,0.22),("sfx-back","whoosh-short",10.75,0.2),
 ("sfx-sel1","click-soft",11.75,0.7),("sfx-sel2","click-soft",12.2,0.7),("sfx-sel3","click-soft",12.65,0.7),
 ("sfx-sel4","click-soft",13.1,0.7),("sfx-sel5","click-soft",13.55,0.7),("sfx-sel6","click-soft",14.0,0.7),
 ("sfx-min","click",18.06,0.5),("sfx-max1","click",18.56,0.5),("sfx-max2","click",18.81,0.5),
 ("sfx-f1","whoosh-short",19.9,0.22),("sfx-f2","whoosh",21.06,0.2),("sfx-pin1","click-soft",21.36,0.5),("sfx-pin2","click-soft",21.5,0.5),
 ("sfx-pin3","click-soft",21.64,0.5),("sfx-pin4","click-soft",21.78,0.5),("sfx-f3","whoosh-short",22.08,0.2),("sfx-f4","whoosh",23.38,0.2),
 ("sfx-toggle","click",23.69,0.5),("sfx-f5","whoosh-short",24.06,0.2),("sfx-submit","click",24.79,0.5),("sfx-done","sparkle",24.95,0.18),
 ("sfx-drive","whoosh",25.85,0.24),("sfx-safe","sparkle",30.5,0.16),("sfx-out3","whoosh",32.95,0.28),
 ("sfx-599","pop",33.66,0.4),("sfx-badge","whoosh-short",36.94,0.3),("sfx-100","impact-bass-1",39.17,0.42),("sfx-dots","sparkle",39.85,0.15),
 ("sfx-out4","whoosh",42.15,0.25),("sfx-send","click",45.64,0.5),("sfx-reply","pop",46.32,0.35),("sfx-code","pop",47.55,0.35),
 ("sfx-out5","whoosh",49.32,0.25),("sfx-end","impact-bass-1",49.56,0.32),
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
    <div id="root" data-composition-id="main" data-start="0" data-duration="53.9" data-width="1080" data-height="1920">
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
