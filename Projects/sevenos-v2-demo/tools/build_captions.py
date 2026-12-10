# SRT -> HyperFrames captions sub-composition (one clip per cue, navy pill, Inter / Noto Sans Tamil).
# Usage: python3 tools/build_captions.py captions.srt <offset_s> > compositions/captions.html
import html, re, sys
def t(s): h, m, x = s.replace(",", ".").split(":"); return int(h) * 3600 + int(m) * 60 + float(x)
srt, off = open(sys.argv[1], encoding="utf-8").read(), float(sys.argv[2])
cues = []
for b in re.split(r"\n\s*\n", srt.strip()):
    L = b.strip().splitlines(); a, z = [x.strip() for x in L[1].split("-->")]
    cues.append((t(a) + off, t(z) + off, L[2:]))
clips, tw = [], []
for i, (a, z, lines) in enumerate(cues):
    ta = any("஀" <= ch <= "௿" for ch in "".join(lines))
    body = "<br/>".join(html.escape(l) for l in lines)
    clips.append(f'    <div id="cp{i}" class="clip cap{" cap-ta" if ta else ""}" data-start="{a:.3f}" data-duration="{z - a:.3f}" '
                 f'data-track-index="0"><span id="cs{i}">{body}</span></div>')
    tw.append(f'    tl.fromTo("#cs{i}", {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.18, ease: "power2.out" }}, {a:.3f});')
print(f"""<template>
  <style>
    #root .cap {{ position: absolute; left: 120px; top: 1110px; width: 840px; height: 140px; display: flex; align-items: center; justify-content: center; text-align: center; }}
    #root .cap span {{ display: inline-block; padding: 10px 28px 12px; border-radius: 22px; background: rgba(8,24,45,0.88); border: 2px solid rgba(34,211,238,0.6);
      color: #fff; font: 800 48px/1.22 Inter, sans-serif; letter-spacing: -0.01em; }}
    #root .cap-ta span {{ font-family: "Noto Sans Tamil", Inter, sans-serif; font-weight: 700; font-size: 44px; line-height: 1.45; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
{chr(10).join(clips)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tw)}
    window.__timelines["captions"] = tl;
  </script>
</template>""")
