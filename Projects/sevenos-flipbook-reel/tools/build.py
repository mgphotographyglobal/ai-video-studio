#!/usr/bin/env python3
"""Generate the HyperFrames compositions for the SevenOS Gallery Digital Flipbook reel.

All times are absolute seconds on the Tamil voice-over (the master timeline); each scene converts them to local time
with T(x) = x - S0. Re-run after editing:  python3 tools/build.py   (from the project folder or anywhere)

Album engine: a CSS-3D book whose turning leaves are chains of N nested strips; each frame a deterministic render(t)
(called from the scene timeline's onUpdate) bends the chain into a paper curl and shades every strip by its angle.
The 3D carousel is drawn the same way (pose = f(continuous centre index)). No clocks, no randomness.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
A = "assets/images/album/"
N = 10  # strips per leaf


def T(tpl, **kw):
    for k, v in kw.items():
        tpl = tpl.replace("{{" + k + "}}", str(v))
    assert "{{" not in tpl, tpl[tpl.index("{{"):][:60]
    return tpl


# ---------------------------------------------------------------- album engine -----------------------------------
BOOK_CSS = """
#root .bk { position: absolute; transform-style: preserve-3d; }
#root .bp { position: absolute; top: 0; background-size: cover; background-position: center; }
#root .bp.l { left: 0; box-shadow: -3px 3px 0 #e6dfd3, -6px 6px 0 #d6cfc2, -9px 9px 0 #c9c1b3, 0 40px 70px rgba(0,0,0,0.55); }
#root .bp.r { box-shadow: 3px 3px 0 #e6dfd3, 6px 6px 0 #d6cfc2, 9px 9px 0 #c9c1b3, 0 40px 70px rgba(0,0,0,0.55); }
#root .bp.l::after { content: ""; position: absolute; inset: 0; background: linear-gradient(270deg, rgba(40,25,10,0.32), rgba(40,25,10,0.08) 7%, rgba(0,0,0,0) 16%); }
#root .bp.r::after { content: ""; position: absolute; inset: 0; background: linear-gradient(90deg, rgba(40,25,10,0.32), rgba(40,25,10,0.08) 7%, rgba(0,0,0,0) 16%); }
#root .bsh { position: absolute; inset: 0; opacity: 0; pointer-events: none; }
#root .bsh.r { background: linear-gradient(90deg, rgba(0,0,0,0.55), rgba(0,0,0,0.12) 45%, rgba(0,0,0,0) 80%); }
#root .bsh.l { background: linear-gradient(270deg, rgba(0,0,0,0.55), rgba(0,0,0,0.12) 45%, rgba(0,0,0,0) 80%); }
#root .st { position: absolute; left: 0; top: 0; transform-style: preserve-3d; transform-origin: 0 50%; }
#root .fc { position: absolute; left: 0; top: 0; backface-visibility: hidden; -webkit-backface-visibility: hidden; background-repeat: no-repeat; }
#root .fc.b { transform: rotateY(180deg); }
#root .fc i { position: absolute; inset: 0; background: #000; opacity: 0; }
#root .fc.g0 { box-shadow: inset 14px 0 18px -10px rgba(40,25,10,0.35); }
#root .fc.b.g0 { box-shadow: inset -14px 0 18px -10px rgba(40,25,10,0.35); }
"""

BOOK_JS = """
function hfBook(bid, N, pw, leaves, B) {
  const sw = pw / N, L = leaves.length;
  const els = leaves.map((lf, i) => {
    const s = [], f = [], b = [];
    for (let k = 0; k < N; k++) {
      const e = document.getElementById(bid + "-l" + i + "-s" + k);
      s.push(e); f.push(e.children[0].firstElementChild); b.push(e.children[1].firstElementChild);
    }
    return { s, f, b };
  });
  const shR = document.getElementById(bid + "-shR"), shL = document.getElementById(bid + "-shL");
  const W = [0]; let tot = 0;
  for (let k = 1; k < N; k++) { W[k] = Math.pow(k, 1.7); tot += W[k]; }
  for (let k = 1; k < N; k++) W[k] /= tot;
  const pAt = (lf, t) => {
    let p = lf.p0;
    for (const [t0, d, a, b] of lf.flips) {
      if (t >= t0 + d) p = b; else if (t > t0) { p = a + (b - a) * (t - t0) / d; break; } else break;
    }
    return Math.min(1, Math.max(0, p));
  };
  const ease = (p) => (p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2);
  return function render(t) {
    let sr = 0, sl = 0;
    leaves.forEach((lf, i) => {
      const p = pAt(lf, t), e = ease(p), sn = Math.sin(Math.PI * p);
      const turning = p > 0.0005 && p < 0.9995;
      // free edge leads while lifting, trails while landing, plus a soft constant curl
      const bend = (-0.7 * Math.sin(2 * Math.PI * p) + 0.35 * sn) * B;
      const A0 = -180 * e;
      const z = turning ? (L + 2) * 0.9 + 26 * sn : p >= 0.9995 ? (i + 1) * 0.9 : (L - i) * 0.9;
      const E = els[i];
      let th = A0;
      for (let k = 0; k < N; k++) {
        const a = k === 0 ? A0 : bend * W[k];
        if (k > 0) th += a;
        E.s[k].style.transform = k === 0 ? "translateZ(" + z.toFixed(2) + "px) rotateY(" + a.toFixed(3) + "deg)"
                                         : "translateX(" + sw.toFixed(3) + "px) rotateY(" + a.toFixed(3) + "deg)";
        const c = Math.abs(Math.cos((th * Math.PI) / 180));
        const o = turning ? (0.5 * (1 - c) + 0.06 * sn).toFixed(3) : 0;
        E.f[k].style.opacity = o; E.b[k].style.opacity = o;
      }
      if (turning) { if (p < 0.5) sr = Math.max(sr, sn); else sl = Math.max(sl, sn); }
    });
    if (shR) shR.style.opacity = (0.5 * sr).toFixed(3);
    if (shL) shL.style.opacity = (0.5 * sl).toFixed(3);
  };
}
"""


def book(bid, pw, ph, left, right, leaves):
    """Static markup of a book: base pages + leaves (each leaf = N nested strips with front/back faces)."""
    sw = pw / N
    h = [f'<div class="bk" id="{bid}" style="left: 0; top: 0; width: {2 * pw}px; height: {ph}px">']
    if left:
        h.append(f'<div class="bp l" style="width: {pw}px; height: {ph}px; background-image: url({A}{left})">'
                 f'<div class="bsh l" id="{bid}-shL"></div></div>')
    h.append(f'<div class="bp r" style="left: {pw}px; width: {pw}px; height: {ph}px; background-image: url({A}{right})">'
             f'<div class="bsh r" id="{bid}-shR"></div></div>')
    for i, (front, back) in enumerate(leaves):
        h.append(f'<div style="position: absolute; left: {pw}px; top: 0; transform-style: preserve-3d">')
        close = ""
        for k in range(N):
            g = " g0" if k == 0 else ""
            fpos, bpos = -k * sw, -(N - 1 - k) * sw
            face = (f'width: {sw + 1.2:.2f}px; height: {ph}px; background-size: {pw}px {ph}px; ')
            h.append(f'<div class="st" id="{bid}-l{i}-s{k}" style="width: {sw:.3f}px; height: {ph}px">'
                     f'<div class="fc f{g}" style="{face}background-image: url({A}{front}); background-position: {fpos:.2f}px 0"><i></i></div>'
                     f'<div class="fc b{g}" style="{face}background-image: url({A}{back}); background-position: {bpos:.2f}px 0"><i></i></div>')
            close += "</div>"
        h.append(close + "</div>")
    h.append("</div>")
    return "\n".join(h)


def book_js(var, bid, pw, leaves_flips, bend=70):
    return f'const {var} = hfBook("{bid}", {N}, {pw}, {json.dumps(leaves_flips)}, {bend});'


# ---------------------------------------------------------------- scene shell ---------------------------------------
COMMON_CSS = """
#root { position: absolute; inset: 0; overflow: hidden; font-family: "Inter", sans-serif; color: #fff; }
#root .ln { position: absolute; left: 120px; width: 840px; text-align: center; white-space: nowrap; }
#root .h { font-weight: 900; text-transform: uppercase; letter-spacing: -0.02em; line-height: 1; text-shadow: 0 8px 30px rgba(0,0,0,0.5); }
#root .cy { color: #22D3EE; }
#root .cam { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }
#root .rig { position: absolute; transform-style: preserve-3d; }
#root .floor { position: absolute; border-radius: 50%; background: radial-gradient(ellipse, rgba(0,0,0,0.6), rgba(0,0,0,0) 70%); }
#root .tag { position: absolute; font-size: 17px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: rgba(255,255,255,0.55); }
"""


def scene(cid, s0, dur, css, body, js):
    return T("""<template>
  <style>{{css}}</style>
  <div id="root" data-composition-id="{{cid}}" data-width="1080" data-height="1920" data-layout-allow-overflow data-layout-allow-overlap>
{{body}}
  </div>
  <script>
    (function () {
    const S0 = {{s0}}, DUR = {{dur}};
    const T = (x) => +(x - S0).toFixed(3);
    {{bookjs}}
    const tl = gsap.timeline({ paused: true });
    tl.set({}, {}, DUR);
{{js}}
    window.__timelines["{{cid}}"] = tl;
    })();
  </script>
</template>
""", css=COMMON_CSS + BOOK_CSS + css, cid=cid, body=body, s0=s0, dur=dur, js=js, bookjs=BOOK_JS)


def write(name, html):
    with open(os.path.join(PROJ, "compositions", name + ".html"), "w", encoding="utf-8") as f:
        f.write(html)


# ---------------------------------------------------------------- S1 hook (0 – 9.3) ---------------------------------
# PDF viewer page geometry == book geometry so the flat page can turn into the 3D album in place.
S1 = 0.0
b1 = book("b1", 450, 608, "p-blank.jpg", "p-grandma.jpg", [("p-newborn.jpg", "p-family.jpg")])
write("s1", scene("s1", S1, 9.3, """
#s1-bg { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 55%, #121a2b, #070b14 60%, #04060b); }
#s1-warm { position: absolute; left: 40px; top: 560px; width: 1000px; height: 900px; background: radial-gradient(ellipse, rgba(255,186,120,0.28), rgba(255,186,120,0) 65%); opacity: 0; }
#s1-win { position: absolute; left: 70px; top: 640px; width: 940px; height: 780px; border-radius: 18px; background: #2a2e35; box-shadow: 0 50px 100px rgba(0,0,0,0.6); overflow: hidden; }
#s1-bar { position: absolute; left: 0; top: 0; width: 940px; height: 64px; background: #3a3f48; display: flex; align-items: center; padding: 0 22px; gap: 14px; font-size: 22px; color: #c9cdd4; }
#s1-bar b { width: 13px; height: 13px; border-radius: 50%; background: #5b606a; display: inline-block; }
#s1-bar .nm { margin-left: 16px; font-weight: 600; color: #e4e7ec; }
#s1-bar .pg { margin-left: auto; color: #9aa0aa; }
#s1-pdficon { display: inline-block; padding: 3px 8px; border-radius: 4px; background: #c8423b; color: #fff; font-size: 16px; font-weight: 800; }
#s1-flat { position: absolute; left: 20px; top: 108px; width: 900px; height: 608px; box-shadow: 0 6px 18px rgba(0,0,0,0.45); }
#s1-scroll { position: absolute; left: 924px; top: 120px; width: 8px; height: 140px; border-radius: 4px; background: #5b606a; }
#s1-l1 { top: 300px; font-size: 84px; }
#s1-l2 { top: 396px; font-size: 118px; }
#s1-pdf { display: inline-block; color: #22D3EE; }
#s1-send { position: absolute; left: 230px; top: 1450px; width: 620px; height: 74px; border-radius: 37px; background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.16); display: flex; align-items: center; justify-content: center; gap: 14px; font-size: 28px; color: rgba(255,255,255,0.85); }
#s1-cam { perspective: 1700px; perspective-origin: 540px 1000px; opacity: 0; }
#s1-floor { left: 90px; top: 1340px; width: 900px; height: 130px; opacity: 0; }
""", f"""
    <div id="s1-bg"></div><div id="s1-warm"></div>
    <div id="s1-win" data-layout-ignore>
      <div id="s1-bar" data-layout-ignore><b></b><b></b><b></b><span id="s1-pdficon">PDF</span><span class="nm">Family_Album_Final.pdf</span><span class="pg">Page 1 / 24 &nbsp; 100%</span></div>
      <img id="s1-flat" src="{A}pdf-spread.jpg" alt="" /><div id="s1-scroll"></div>
    </div>
    <div class="floor" id="s1-floor"></div>
    <div class="cam" id="s1-cam" data-layout-ignore><div class="rig" id="s1-rig" style="left: 90px; top: 748px; width: 900px; height: 608px">{b1}</div></div>
    <div class="ln h" id="s1-l1">STILL SENDING</div>
    <div class="ln h" id="s1-l2"><span id="s1-pdf">PDF</span> ALBUMS?</div>
    <div id="s1-send"><span style="color:#22D3EE">&#10148;</span> Sending Family_Album_Final.pdf …</div>
""", book_js("B1", "b1", 450, [{"p0": 0, "flips": [[7.72, 1.0, 0, 1]]}]) + """
    tl.eventCallback("onUpdate", () => B1(tl.time() + S0)); B1(S0);
    // hook is readable on frame 0, then settles
    tl.fromTo("#s1-l1", { y: -14, opacity: 0.85 }, { y: 0, opacity: 1, duration: 0.5, ease: "power3.out" }, 0);
    tl.fromTo("#s1-l2", { y: 18, opacity: 0.85, scale: 1.04 }, { y: 0, opacity: 1, scale: 1, duration: 0.6, ease: "power3.out" }, 0);
    tl.fromTo("#s1-win", { y: 60, scale: 0.94, rotation: -1.2 }, { y: -10, scale: 1.02, rotation: 0.6, duration: 6.7, ease: "none" }, 0);
    tl.fromTo("#s1-scroll", { y: 0 }, { y: 360, duration: 5.6, ease: "none" }, 0.6);
    tl.fromTo("#s1-flat", { y: 0 }, { y: -34, duration: 0.45, ease: "power2.inOut", yoyo: true, repeat: 1 }, T(2.6));
    // "PDF" spoken at 4.28
    tl.fromTo("#s1-pdf", { scale: 1, textShadow: "0 0 0 rgba(34,211,238,0)" }, { scale: 1.12, textShadow: "0 0 40px rgba(34,211,238,0.9)", duration: 0.22, ease: "power2.out", yoyo: true, repeat: 1 }, T(4.24));
    // "sending to your client" (5.18–6.74)
    tl.fromTo("#s1-send", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, T(4.5));
    tl.to("#s1-send", { opacity: 0, y: 20, duration: 0.25, ease: "power2.in" }, T(6.5));
    // 6.74 "now change that experience": PDF -> 3D album (impact)
    tl.to(["#s1-l1", "#s1-l2"], { opacity: 0, y: -50, filter: "blur(12px)", duration: 0.35, ease: "power2.in" }, T(6.5));
    tl.to("#s1-bar", { y: -70, opacity: 0, duration: 0.2, ease: "power3.in" }, T(6.7));
    tl.to("#s1-win", { backgroundColor: "rgba(42,46,53,0)", boxShadow: "0 0 0 rgba(0,0,0,0)", duration: 0.22, ease: "power2.out" }, T(6.74));
    tl.to("#s1-scroll", { opacity: 0, duration: 0.2 }, T(6.74));
    tl.fromTo("#s1-cam", { opacity: 0 }, { opacity: 1, duration: 0.12, ease: "none" }, T(6.8));
    tl.to("#s1-flat", { opacity: 0, duration: 0.1, ease: "none" }, T(6.92));
    tl.fromTo("#s1-rig", { rotationX: 0, rotationZ: 0, scale: 1, y: 0 }, { rotationX: 26, rotationZ: -3, scale: 1.06, y: -40, duration: 0.9, ease: "expo.out", transformOrigin: "50% 60%" }, T(6.82));
    tl.fromTo("#s1-warm", { opacity: 0 }, { opacity: 1, duration: 0.8, ease: "power2.out" }, T(6.82));
    tl.fromTo("#s1-floor", { opacity: 0 }, { opacity: 1, duration: 0.6 }, T(6.9));
    tl.to("#s1-rig", { rotationZ: 0, rotationY: -6, duration: 0.8, ease: "sine.inOut" }, T(7.7));
    // exit: the album sinks back into the dark (S2 brings it forward)
    tl.to("#s1-rig", { z: -700, y: -120, rotationY: 30, duration: 0.75, ease: "power3.in" }, T(8.5));
    tl.to(["#s1-cam", "#s1-warm", "#s1-floor"], { opacity: 0, duration: 0.45, ease: "power2.in" }, T(8.8));
"""))

# ---------------------------------------------------------------- S2 reveal (9.0 – 12.75) ---------------------------
S2 = 9.0
b2 = book("b2", 350, 473, None, "p-newborn.jpg", [("cover.jpg", "p-blank.jpg")])
write("s2", scene("s2", S2, 3.75, """
#s2-bg { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 30%, #0f2747, #08182D 50%, #080F20 85%); }
#s2-glow { position: absolute; left: 90px; top: 760px; width: 900px; height: 700px; background: radial-gradient(ellipse, rgba(255,196,140,0.22), rgba(255,196,140,0) 65%); }
#s2-intro { top: 292px; font-size: 34px; font-weight: 700; letter-spacing: 0.42em; color: rgba(255,255,255,0.82); }
#s2-logo { position: absolute; left: 340px; top: 350px; width: 400px; height: 200px; border-radius: 26px; background: #fff; overflow: hidden; box-shadow: 0 24px 60px rgba(0,0,0,0.45), 0 0 0 1px rgba(255,255,255,0.4); }
#s2-logo img { position: absolute; left: 0; top: 0; width: 400px; height: 200px; object-fit: contain; }
#s2-shine { position: absolute; left: -160px; top: -40px; width: 120px; height: 300px; background: linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.85), rgba(255,255,255,0)); }
#s2-dg { top: 574px; font-size: 50px; font-weight: 800; letter-spacing: 0.34em; color: #22D3EE; }
#s2-fb { top: 632px; font-size: 118px; }
#s2-cam { perspective: 1600px; perspective-origin: 540px 1010px; }
#s2-floor { left: 190px; top: 1235px; width: 700px; height: 110px; }
""", f"""
    <div id="s2-bg"></div><div id="s2-glow"></div>
    <div class="floor" id="s2-floor"></div>
    <div class="cam" id="s2-cam" data-layout-ignore><div class="rig" id="s2-rig" style="left: 190px; top: 774px; width: 700px; height: 473px">{b2}</div></div>
    <div class="ln" id="s2-intro">INTRODUCING</div>
    <div id="s2-logo"><img src="assets/images/logo-gallery.jpg" alt="SevenOS Gallery" /><div id="s2-shine"></div></div>
    <div class="ln" id="s2-dg">DIGITAL</div>
    <div class="ln h" id="s2-fb">FLIPBOOK</div>
""", book_js("B2", "b2", 350, [{"p0": 0, "flips": [[11.78, 0.75, 0, 1]]}], 55) + """
    tl.eventCallback("onUpdate", () => B2(tl.time() + S0)); B2(S0);
    tl.fromTo("#s2-bg", { opacity: 0 }, { opacity: 1, duration: 0.3 }, 0);
    // the closed album comes forward out of the dark (centred: only the right half exists while closed)
    tl.fromTo("#s2-rig", { x: -175, z: -1500, rotationY: 38, rotationX: 24, y: -80 }, { x: -175, z: 0, rotationY: -8, rotationX: 18, y: 0, duration: 2.3, ease: "expo.out" }, T(9.12));
    tl.fromTo("#s2-floor", { opacity: 0, scaleX: 0.3 }, { opacity: 1, scaleX: 0.55, duration: 1.6, ease: "power2.out" }, T(9.4));
    tl.fromTo("#s2-glow", { opacity: 0 }, { opacity: 1, duration: 1.2 }, T(9.4));
    tl.fromTo("#s2-intro", { opacity: 0, scale: 1.18, y: 10 }, { opacity: 1, scale: 1, y: 0, duration: 0.7, ease: "power3.out" }, T(9.12));
    // logo on its white card (10.34 "SevenOS Gallery")
    tl.fromTo("#s2-logo", { opacity: 0, scale: 0.86, y: 20, filter: "blur(10px)" }, { opacity: 1, scale: 1, y: 0, filter: "blur(0px)", duration: 0.55, ease: "expo.out" }, T(10.3));
    tl.fromTo("#s2-shine", { x: 0 }, { x: 700, duration: 0.8, ease: "power2.inOut" }, T(10.6));
    // 11.72 "Digital Flipbook"
    tl.fromTo("#s2-dg", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, T(11.68));
    tl.fromTo("#s2-fb", { opacity: 0, scale: 1.25, filter: "blur(14px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.45, ease: "expo.out" }, T(11.74));
    // cover opens (11.78–12.53) while the book slides to centre the spread
    tl.to("#s2-rig", { x: 0, rotationY: 0, duration: 0.75, ease: "power3.inOut" }, T(11.78));
    tl.to("#s2-floor", { scaleX: 1, duration: 0.75, ease: "power3.inOut" }, T(11.78));
    // hand-off to the carousel: straighten to the carousel's centre pose
    tl.to("#s2-rig", { rotationX: 0, duration: 0.35, ease: "power2.inOut" }, T(12.4));
    tl.to(["#s2-intro", "#s2-logo", "#s2-dg", "#s2-fb"], { opacity: 0, y: -40, filter: "blur(10px)", duration: 0.3, ease: "power2.in", stagger: 0.03 }, T(12.42));
"""))

# ---------------------------------------------------------------- S3 carousel (12.55 – 16.3) -----------------------
S3 = 12.55
items = ["thumb-spread2.jpg", "spread-e.jpg", "spread-b.jpg", "spread-c.jpg", "spread-d.jpg", "spread-a.jpg", "thumb-spread3.jpg"]
car = "\n".join(f'<div class="ci" id="s3-i{i}"><img src="{A}{f}" alt="" /><div class="gut"></div></div>' for i, f in enumerate(items))
write("s3", scene("s3", S3, 3.75, """
#s3-bg { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 52%, #10284a, #08182D 45%, #060b16 85%); }
#s3-fl { position: absolute; left: 0; top: 1250px; width: 1080px; height: 670px; background: linear-gradient(180deg, rgba(6,182,212,0.07), rgba(0,0,0,0) 60%); }
#s3-halo { position: absolute; left: 140px; top: 700px; width: 800px; height: 620px; background: radial-gradient(ellipse, rgba(34,211,238,0.22), rgba(34,211,238,0) 65%); }
#s3-a { top: 290px; font-size: 46px; font-weight: 800; letter-spacing: 0.3em; color: rgba(255,255,255,0.85); }
#s3-b { top: 352px; font-size: 104px; }
#s3-c { top: 458px; font-size: 104px; }
#s3-stage { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; perspective: 1400px; perspective-origin: 540px 1010px; }
#s3-ring { position: absolute; left: 190px; top: 774px; width: 700px; height: 473px; transform-style: preserve-3d; }
#root .ci { position: absolute; left: 0; top: 0; width: 700px; height: 473px; box-shadow: 0 40px 80px rgba(0,0,0,0.55);
  -webkit-box-reflect: below 14px linear-gradient(rgba(0,0,0,0) 66%, rgba(255,255,255,0.2)); }
#root .ci img { position: absolute; left: 0; top: 0; width: 700px; height: 473px; object-fit: cover; display: block; }
#root .ci .gut { position: absolute; inset: 0; background: linear-gradient(90deg, rgba(0,0,0,0) 44%, rgba(40,25,10,0.28) 50%, rgba(0,0,0,0) 56%); }
""", f"""
    <div id="s3-bg"></div><div id="s3-fl"></div><div id="s3-halo"></div>
    <div id="s3-stage" data-layout-ignore><div id="s3-ring">{car}</div></div>
    <div class="ln" id="s3-a">A NEW WAY TO</div>
    <div class="ln h" id="s3-b">EXPERIENCE</div>
    <div class="ln h cy" id="s3-c">ALBUMS</div>
""", """
    const NI = 7, STEPS = [[13.15, 0.72, 1, 2], [13.93, 0.72, 2, 3], [14.71, 0.72, 3, 4]], FLY = [15.42, 0.7], ACT = 4;
    const ease = (p) => (p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2);
    const cl = (x) => Math.min(1, Math.max(0, x));
    const centre = (t) => { let c = 1; for (const [t0, d, a, b] of STEPS) { if (t >= t0 + d) c = b; else if (t > t0) { c = a + (b - a) * ease((t - t0) / d); break; } else break; } return c; };
    const els = Array.from({ length: NI }, (_, i) => document.getElementById("s3-i" + i));
    function pose(t) {
      const c = centre(t), v = Math.abs(centre(t + 1 / 60) - centre(t - 1 / 60)) * 30;  // index units per second
      const k = ease(cl((t - FLY[0]) / FLY[1]));
      els.forEach((el, i) => {
        const s = i - c, a = Math.abs(s), sg = Math.sign(s), m = Math.min(a, 1);
        let x = a < 1 ? 440 * s : sg * (440 + (a - 1) * 150);
        let z = -m * 380 - Math.max(a - 1, 0) * 170 + (a < 0.5 ? 40 * (1 - 2 * a) : 0);
        let ry = -sg * m * 60, y = 0, sc = 1, op = a > 2.6 ? Math.max(0, 1 - (a - 2.6) * 2) : 1;
        let blur = Math.min(a * 2.6, 7) + v * 1.6 * (a < 1.2 ? 1 : 0.6);
        if (i === ACT) { z += k * 490; y = -50 * k; } else { op *= 1 - k; }
        if (i === ACT) blur = blur * (1 - k);
        el.style.transform = "translate3d(" + x.toFixed(2) + "px," + y.toFixed(2) + "px," + z.toFixed(2) + "px) rotateY(" + ry.toFixed(3) + "deg)";
        el.style.filter = "blur(" + blur.toFixed(2) + "px) brightness(" + (1 - Math.min(a, 2) * 0.2).toFixed(3) + ")";
        el.style.opacity = op.toFixed(3);
        el.style.zIndex = String(100 - Math.round(a * 10));
      });
    }
    tl.eventCallback("onUpdate", () => pose(tl.time() + S0)); pose(S0);
    tl.fromTo("#s3-a", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }, T(12.72));
    tl.fromTo("#s3-b", { opacity: 0, y: 40, filter: "blur(10px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.5, ease: "expo.out" }, T(12.82));
    tl.fromTo("#s3-c", { opacity: 0, y: 40, filter: "blur(10px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.5, ease: "expo.out" }, T(12.94));
    tl.fromTo("#s3-halo", { opacity: 0.4 }, { opacity: 1, duration: 1.2, ease: "sine.inOut", yoyo: true, repeat: 1 }, T(12.6));
    tl.to(["#s3-a", "#s3-b", "#s3-c"], { opacity: 0, y: -40, filter: "blur(10px)", duration: 0.3, ease: "power2.in" }, T(15.42));
    tl.to(["#s3-fl", "#s3-halo"], { opacity: 0, duration: 0.5 }, T(15.5));
"""))

# ---------------------------------------------------------------- S4 devices (16.05 – 18.65) -----------------------
S4 = 16.05
b4 = book("b4", 450, 608, "p-father2.jpg", "p-boy-right.jpg", [("p-father.jpg", "p-boy-left.jpg")])
write("s4", scene("s4", S4, 2.6, """
#s4-bg { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 45%, #10284a, #08182D 45%, #060b16 85%); }
#s4-grp { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }
#s4-tab { position: absolute; left: 66px; top: 552px; width: 948px; height: 656px; border-radius: 46px; background: linear-gradient(145deg, #2b313b, #0b0e13 40%, #07090d); box-shadow: 0 60px 120px rgba(0,0,0,0.6), inset 0 0 0 2px rgba(255,255,255,0.12); }
#s4-scr { position: absolute; left: 90px; top: 576px; width: 900px; height: 608px; border-radius: 22px; overflow: hidden; background: #f6f1e9; }
#s4-cam { position: absolute; left: 0; top: 0; width: 900px; height: 608px; perspective: 2200px; perspective-origin: 450px 304px; }
#s4-phone { position: absolute; left: 706px; top: 990px; width: 300px; height: 612px; border-radius: 48px; background: linear-gradient(145deg, #2d333d, #0b0e13 45%); box-shadow: 0 50px 100px rgba(0,0,0,0.65), inset 0 0 0 2px rgba(255,255,255,0.14); }
#s4-pscr { position: absolute; left: 12px; top: 12px; width: 276px; height: 588px; border-radius: 38px; overflow: hidden; background: #0d1017; }
#s4-pscr img { position: absolute; left: 0; top: 108px; width: 276px; height: 373px; object-fit: cover; box-shadow: 0 10px 30px rgba(0,0,0,0.5); }
#s4-l1 { top: 300px; font-size: 76px; }
#s4-l2 { top: 392px; font-size: 62px; }
""", f"""
    <div id="s4-bg"></div>
    <div id="s4-grp" data-layout-ignore>
      <div id="s4-tab"></div>
      <div id="s4-scr"><div id="s4-cam"><div class="rig" id="s4-rig" style="left: 0; top: 0; width: 900px; height: 608px">{b4}</div></div></div>
      <div id="s4-phone"><div id="s4-pscr"><img src="{A}p-newborn.jpg" alt="" /></div></div>
    </div>
    <div class="ln h" id="s4-l1">REAL ALBUM FEEL.</div>
    <div class="ln h cy" id="s4-l2">DIGITAL EXPERIENCE.</div>
""", book_js("B4", "b4", 450, [{"p0": 0, "flips": [[16.95, 0.95, 0, 1]]}], 60) + """
    tl.eventCallback("onUpdate", () => B4(tl.time() + S0)); B4(S0);
    // full-screen spread (from the carousel) settles into the tablet screen
    tl.fromTo("#s4-grp", { scale: 1.2, y: 80 }, { scale: 1, y: 0, duration: 0.7, ease: "power3.inOut", transformOrigin: "540px 880px" }, T(16.12));
    tl.fromTo("#s4-tab", { opacity: 0 }, { opacity: 1, duration: 0.45, ease: "power2.out" }, T(16.2));
    tl.fromTo("#s4-l1", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }, T(16.18));
    tl.fromTo("#s4-l2", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }, T(16.32));
    // 16.38 "...in your clients' mobile too"
    tl.fromTo("#s4-phone", { x: 380, y: 120, rotation: 8, opacity: 0 }, { x: 0, y: 0, rotation: -4, opacity: 1, duration: 0.6, ease: "expo.out" }, T(16.4));
    // cinematic push into the photographs
    tl.to("#s4-grp", { scale: 1.32, y: -30, duration: 0.75, ease: "power2.in", transformOrigin: "330px 880px" }, T(17.9));
    tl.to("#s4-phone", { x: 420, opacity: 0, duration: 0.5, ease: "power2.in" }, T(17.92));
    tl.to(["#s4-l1", "#s4-l2"], { opacity: 0, y: -40, filter: "blur(10px)", duration: 0.3, ease: "power2.in" }, T(18.15));
    tl.to("#s4-grp", { opacity: 0, filter: "blur(8px)", duration: 0.25, ease: "power2.in" }, T(18.4));
"""))

# ---------------------------------------------------------------- S5 features (18.4 – 27.6) ------------------------
S5 = 18.4
b5 = book("b5", 400, 541, "p-family.jpg", "p-father.jpg", [("p-grandma.jpg", "p-newborn.jpg"), ("p-boy-left.jpg", "p-father2.jpg")])
# deterministic, non-scannable QR-style pattern (an illustration — the product's own QR is not available)
seed = 0x5EED7
cells = []
for y in range(21):
    for x in range(21):
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        finder = (x < 7 and y < 7) or (x > 13 and y < 7) or (x < 7 and y > 13)
        if finder:
            fx, fy = x % 14 if x > 13 else x, y % 14 if y > 13 else y
            on = fx in (0, 6) or fy in (0, 6) or (2 <= fx <= 4 and 2 <= fy <= 4)
        else:
            on = (seed >> 16) & 1
        if on:
            cells.append(f'<rect x="{x}" y="{y}" width="1.02" height="1.02"/>')
qr = '<svg viewBox="0 0 21 21" width="210" height="210" fill="#0b1220">' + "".join(cells) + "</svg>"
bars = "".join(f'<i id="s5-w{i}"></i>' for i in range(26))
titles = [("REALISTIC", "PAGE TURNING"), ("BACKGROUND", "MUSIC"), ("QR CODE", "SHARING"), ("ALBUM", "CORRECTIONS"),
          ("CLIENT", "APPROVAL"), ("ALL IN", "ONE PLACE")]
tit = "\n".join(f'<div class="ln h ft1" id="s5-t{i}a">{a}</div><div class="ln h cy ft2" id="s5-t{i}b">{b}</div>'
                for i, (a, b) in enumerate(titles))
chips = ["Page turning", "Background music", "QR sharing", "Album corrections", "Client approval"]
chip = "\n".join(f'<div class="chip" id="s5-c{i}"><b></b>{c}</div>' for i, c in enumerate(chips))
write("s5", scene("s5", S5, 9.2, """
#s5-bg { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 50%, #12223d, #08182D 45%, #060b16 85%); }
#s5-warm { position: absolute; left: 90px; top: 520px; width: 900px; height: 760px; background: radial-gradient(ellipse, rgba(255,190,130,0.2), rgba(255,190,130,0) 65%); }
#s5-cam { perspective: 1700px; perspective-origin: 540px 860px; }
#s5-floor { left: 140px; top: 1110px; width: 800px; height: 110px; }
#root .ft1 { top: 296px; font-size: 64px; opacity: 0; }
#root .ft2 { top: 372px; font-size: 92px; opacity: 0; }
#s5-wave { position: absolute; left: 230px; top: 1168px; width: 620px; height: 96px; border-radius: 48px; background: rgba(8,24,45,0.85); border: 1px solid rgba(34,211,238,0.45); display: flex; align-items: center; gap: 8px; padding: 0 34px 0 104px; opacity: 0; }
#s5-wave i { display: block; width: 10px; height: 40px; border-radius: 5px; background: #22D3EE; }
#s5-note { position: absolute; left: 22px; top: 14px; width: 66px; height: 66px; border-radius: 50%; background: #22D3EE; color: #08182D; font-size: 38px; font-weight: 900; display: flex; align-items: center; justify-content: center; }
#s5-qr { position: absolute; left: 620px; top: 800px; width: 320px; height: 350px; border-radius: 26px; background: #fff; box-shadow: 0 40px 80px rgba(0,0,0,0.55); opacity: 0; color: #0b1220; }
#s5-qr svg { position: absolute; left: 55px; top: 36px; }
#s5-qr .cap { position: absolute; left: 0; width: 320px; top: 254px; text-align: center; font-size: 28px; font-weight: 800; }
#s5-qr .ill { position: absolute; left: 0; width: 320px; top: 296px; text-align: center; font-size: 28px; font-weight: 700; letter-spacing: 0.02em; color: #5f6776; text-transform: uppercase; }
#s5-scan { position: absolute; left: 49px; top: 40px; width: 222px; height: 4px; background: #06B6D4; box-shadow: 0 0 18px #22D3EE; }
#s5-fix { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0; }
#s5-bub { position: absolute; left: 150px; top: 1160px; width: 470px; height: 92px; border-radius: 22px; background: #fff; color: #0b1220; display: flex; align-items: center; gap: 16px; padding: 0 26px; font-size: 28px; font-weight: 700; box-shadow: 0 30px 60px rgba(0,0,0,0.5); }
#s5-bub b { width: 46px; height: 46px; border-radius: 50%; background: #06B6D4; color: #fff; display: flex; align-items: center; justify-content: center; font-size: 26px; }
#s5-ok { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0; }
#s5-okpill { position: absolute; left: 330px; top: 1170px; width: 420px; height: 84px; border-radius: 42px; background: #06B6D4; color: #04101f; display: flex; align-items: center; justify-content: center; font-size: 32px; font-weight: 900; letter-spacing: 0.02em; }
#s5-chips { position: absolute; left: 120px; top: 1030px; width: 840px; display: flex; flex-wrap: wrap; justify-content: center; gap: 12px; }
#root .chip { position: relative; height: 60px; border-radius: 32px; background: rgba(8,24,45,0.9); border: 1px solid rgba(34,211,238,0.5); display: flex; align-items: center; gap: 12px; padding: 0 24px; font-size: 28px; font-weight: 700; opacity: 0; white-space: nowrap; }
#root .chip b { width: 12px; height: 12px; border-radius: 50%; background: #22D3EE; box-shadow: 0 0 12px #22D3EE; }
#s5-ill { position: absolute; left: 120px; width: 840px; top: 530px; text-align: center; font-size: 28px; font-weight: 700; letter-spacing: 0.06em; color: rgba(255,255,255,0.62); text-transform: uppercase; opacity: 0; }
""", f"""
    <div id="s5-bg"></div><div id="s5-warm"></div>
    <div class="floor" id="s5-floor"></div>
    <div class="cam" id="s5-cam" data-layout-ignore><div class="rig" id="s5-rig" style="left: 140px; top: 590px; width: 800px; height: 541px">{b5}</div></div>
    {tit}
    <div id="s5-wave"><div id="s5-note">&#9835;</div>{bars}</div>
    <div id="s5-qr"><div style="position:absolute;inset:0">{qr}</div><div id="s5-scan"></div><div class="cap">Scan to view album</div><div class="ill">Illustration</div></div>
    <div id="s5-fix" data-layout-ignore>
      <svg width="1080" height="1920" style="position:absolute;left:0;top:0"><circle id="s5-ring" cx="340" cy="850" r="150" fill="none" stroke="#22D3EE" stroke-width="7" stroke-dasharray="18 14" stroke-linecap="round" /><path id="s5-lead" d="M 300 1000 L 300 1160" stroke="#22D3EE" stroke-width="5" fill="none" /></svg>
      <div id="s5-bub"><b>&#9998;</b>Please swap this photo</div>
    </div>
    <div id="s5-ok" data-layout-ignore>
      <svg width="1080" height="1920" style="position:absolute;left:0;top:0"><circle cx="540" cy="860" r="118" fill="rgba(255,255,255,0.96)" /><circle id="s5-okring" cx="540" cy="860" r="118" fill="none" stroke="#06B6D4" stroke-width="12" stroke-dasharray="741.4" stroke-dashoffset="741.4" transform="rotate(-90 540 860)" /><path id="s5-okchk" d="M 482 864 L 524 906 L 604 820" fill="none" stroke="#06B6D4" stroke-width="20" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="190" stroke-dashoffset="190" /></svg>
      <div id="s5-okpill">&#10003;&nbsp; Album approved</div>
    </div>
    <div id="s5-chips">{chip}</div>
    <div id="s5-ill">Illustration</div>
""", book_js("B5", "b5", 400, [{"p0": 0, "flips": [[19.02, 0.85, 0, 1]]}, {"p0": 0, "flips": [[19.9, 0.85, 0, 1]]}], 70) + """
    const bars = Array.from({ length: 26 }, (_, i) => document.getElementById("s5-w" + i));
    function wave(t) {  // equaliser as a pure function of time
      const on = Math.min(1, Math.max(0, (t - 20.7) / 0.3)) * Math.min(1, Math.max(0, (22.45 - t) / 0.3));
      bars.forEach((b, i) => {
        const h = 14 + on * (34 + 26 * Math.sin(t * 9.1 + i * 0.7) * Math.sin(t * 3.3 + i * 0.31) + 12 * Math.sin(t * 15.7 + i * 1.9));
        b.style.height = Math.max(10, h).toFixed(1) + "px";
      });
    }
    tl.eventCallback("onUpdate", () => { const t = tl.time() + S0; B5(t); wave(t); }); B5(S0); wave(S0);
    tl.fromTo("#s5-bg", { opacity: 0 }, { opacity: 1, duration: 0.25 }, 0);
    tl.fromTo("#s5-rig", { z: -500, rotationX: 30, rotationY: -14, opacity: 1 }, { z: 0, rotationX: 18, rotationY: 0, duration: 0.9, ease: "expo.out" }, 0);
    tl.fromTo("#s5-floor", { opacity: 0 }, { opacity: 1, duration: 0.6 }, 0.1);
    const TT = [[18.46, 20.6], [20.7, 22.25], [22.32, 23.5], [23.56, 24.6], [24.66, 25.72], [25.78, 27.6]];
    TT.forEach(([a, b], i) => {
      tl.fromTo("#s5-t" + i + "a", { opacity: 0, y: 34, filter: "blur(8px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.32, ease: "expo.out" }, T(a));
      tl.fromTo("#s5-t" + i + "b", { opacity: 0, y: 34, filter: "blur(8px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.32, ease: "expo.out" }, T(a + 0.06));
      if (i < 5) tl.to(["#s5-t" + i + "a", "#s5-t" + i + "b"], { opacity: 0, y: -30, filter: "blur(8px)", duration: 0.18, ease: "power2.in" }, T(b - 0.18));
    });
    // music: waveform + the book breathes
    tl.fromTo("#s5-wave", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, T(20.72));
    tl.to("#s5-wave", { opacity: 0, y: 20, duration: 0.2 }, T(22.12));
    tl.to("#s5-rig", { rotationY: 8, duration: 1.6, ease: "sine.inOut" }, T(20.7));
    // QR sharing (illustration card)
    tl.fromTo("#s5-qr", { opacity: 0, x: 120, rotation: 10 }, { opacity: 1, x: 0, rotation: -5, duration: 0.45, ease: "expo.out" }, T(22.2));
    tl.fromTo("#s5-scan", { y: 0 }, { y: 206, duration: 0.7, ease: "sine.inOut", yoyo: true, repeat: 1 }, T(22.5));
    tl.to("#s5-qr", { opacity: 0, x: 80, duration: 0.15, ease: "power2.in" }, T(23.45));
    tl.to("#s5-rig", { rotationY: -6, x: 20, duration: 1.2, ease: "sine.inOut" }, T(22.3));
    // corrections (illustration)
    tl.fromTo("#s5-fix", { opacity: 0 }, { opacity: 1, duration: 0.15 }, T(23.58));
    tl.fromTo("#s5-ring", { scale: 0.6, transformOrigin: "340px 850px", rotation: -40 }, { scale: 1, rotation: 0, duration: 0.45, ease: "back.out(1.6)" }, T(23.58));
    tl.fromTo("#s5-bub", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.3, ease: "power3.out" }, T(23.72));
    tl.to("#s5-fix", { opacity: 0, duration: 0.18 }, T(24.45));
    // client approval
    tl.fromTo("#s5-ok", { opacity: 0 }, { opacity: 1, duration: 0.12 }, T(24.66));
    tl.to("#s5-okring", { strokeDashoffset: 0, duration: 0.45, ease: "power2.out" }, T(24.68));
    tl.to("#s5-okchk", { strokeDashoffset: 0, duration: 0.32, ease: "power2.out" }, T(24.95));
    tl.fromTo("#s5-okpill", { opacity: 0, y: 24, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.35, ease: "back.out(1.8)" }, T(25.0));
    tl.to("#s5-ok", { opacity: 0, duration: 0.2 }, T(25.62));
    tl.fromTo("#s5-ill", { opacity: 0 }, { opacity: 1, duration: 0.2 }, T(23.58));
    tl.to("#s5-ill", { opacity: 0, duration: 0.2 }, T(25.6));
    // all in one place: the five features gather under the album
    for (let i = 0; i < 5; i++) tl.fromTo("#s5-c" + i, { opacity: 0, y: 30, scale: 0.85 }, { opacity: 1, y: 0, scale: 1, duration: 0.32, ease: "back.out(1.7)" }, T(25.84 + i * 0.12));
    tl.to("#s5-rig", { rotationY: 0, x: 0, rotationX: 14, scale: 0.72, y: -150, duration: 0.8, ease: "power3.inOut" }, T(25.78));
    tl.to("#s5-floor", { y: -230, scaleX: 0.72, duration: 0.8, ease: "power3.inOut" }, T(25.78));
    tl.to(["#s5-cam", "#s5-floor", "#s5-warm", "#root .chip", "#s5-t5a", "#s5-t5b"], { opacity: 0, filter: "blur(6px)", duration: 0.3, ease: "power2.in" }, T(27.3));
"""))

# ---------------------------------------------------------------- S6 subscription (27.4 – 34.8) --------------------
S6 = 27.4
write("s6", scene("s6", S6, 7.4, """
#s6-bg { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 45%, #0c1d38, #070d1a 55%, #04070d); }
#root .s6p { position: absolute; width: 520px; height: 352px; background-size: cover; filter: blur(16px) brightness(0.42); border-radius: 8px; }
#s6-p0 { left: -120px; top: 300px; } #s6-p1 { left: 700px; top: 1180px; } #s6-p2 { left: 640px; top: 160px; width: 360px; height: 244px; } #s6-p3 { left: -60px; top: 1330px; width: 380px; height: 257px; }
#s6-a { top: 640px; font-size: 88px; }
#s6-b { top: 742px; font-size: 104px; background: linear-gradient(180deg, #ffffff 0%, #22D3EE 90%); -webkit-background-clip: text; background-clip: text; color: transparent; }
#s6-ring { position: absolute; left: 140px; top: 560px; width: 800px; height: 420px; border-radius: 50%; border: 3px solid rgba(34,211,238,0.8); opacity: 0; }
#s6-c { top: 590px; font-size: 62px; }
#s6-d { top: 668px; font-size: 62px; }
#s6-rule { position: absolute; left: 440px; top: 760px; width: 200px; height: 4px; border-radius: 2px; background: #22D3EE; }
#s6-e { top: 800px; font-size: 86px; }
#s6-f { top: 900px; font-size: 86px; }
""", f"""
    <div id="s6-bg"></div>
    <div class="s6p" id="s6-p0" style="background-image: url({A}spread-a.jpg)"></div><div class="s6p" id="s6-p1" style="background-image: url({A}spread-c.jpg)"></div>
    <div class="s6p" id="s6-p2" style="background-image: url({A}spread-d.jpg)"></div><div class="s6p" id="s6-p3" style="background-image: url({A}spread-b.jpg)"></div>
    <div id="s6-ring"></div>
    <div class="ln h" id="s6-a">NO ADDITIONAL</div>
    <div class="ln h" id="s6-b">SUBSCRIPTION</div>
    <div class="ln h" id="s6-c">INCLUDED IN YOUR</div>
    <div class="ln h" id="s6-d">EXISTING</div>
    <div id="s6-rule"></div>
    <div class="ln h" id="s6-e">SEVENOS GALLERY</div>
    <div class="ln h cy" id="s6-f">SUBSCRIPTION</div>
""", """
    tl.fromTo("#s6-bg", { opacity: 0 }, { opacity: 1, duration: 0.3 }, 0);
    [["#s6-p0", 60, -40], ["#s6-p1", -70, -60], ["#s6-p2", -40, 50], ["#s6-p3", 50, -50]].forEach(([s, x, y]) =>
      tl.fromTo(s, { x: 0, y: 0, opacity: 0 }, { x: x, y: y, opacity: 1, duration: 7.4, ease: "none" }, 0));
    // 27.44 "for this you don't need..." — 29.18 "subscription" — 30.38 "no"
    tl.fromTo("#s6-a", { opacity: 0, y: 40, filter: "blur(10px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.45, ease: "expo.out" }, T(27.5));
    tl.fromTo("#s6-b", { opacity: 0, scale: 1.5, filter: "blur(16px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.4, ease: "expo.out" }, T(29.16));
    tl.fromTo(["#s6-a", "#s6-b"], { scale: 1 }, { scale: 1.06, duration: 0.12, ease: "power2.out", yoyo: true, repeat: 1 }, T(30.38));
    tl.fromTo("#s6-ring", { opacity: 0.9, scale: 0.7 }, { opacity: 0, scale: 1.35, duration: 0.7, ease: "power2.out", immediateRender: false }, T(30.38));
    tl.to(["#s6-a", "#s6-b"], { opacity: 0, y: -60, filter: "blur(12px)", duration: 0.3, ease: "power2.in" }, T(30.6));
    // 30.82 "your SevenOS Gallery subscription already includes it"
    tl.fromTo("#s6-c", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }, T(30.86));
    tl.fromTo("#s6-d", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }, T(31.0));
    tl.fromTo("#s6-rule", { scaleX: 0 }, { scaleX: 1, duration: 0.45, ease: "power3.out" }, T(31.25));
    tl.fromTo("#s6-e", { opacity: 0, y: 40, filter: "blur(10px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.45, ease: "expo.out" }, T(31.38));
    tl.fromTo("#s6-f", { opacity: 0, y: 40, filter: "blur(10px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.45, ease: "expo.out" }, T(32.2));
    tl.to(["#s6-c", "#s6-d", "#s6-rule", "#s6-e", "#s6-f"], { opacity: 0, y: -40, filter: "blur(10px)", duration: 0.3, ease: "power2.in" }, T(34.45));
"""))

# ---------------------------------------------------------------- S7 emotional (34.6 – 40.3) ------------------------
S7 = 34.6
b7 = book("b7", 430, 581, "p-grandma.jpg", "p-boy-right.jpg", [("p-newborn.jpg", "p-family.jpg"), ("p-father.jpg", "p-boy-left.jpg")])
write("s7", scene("s7", S7, 5.7, """
#s7-bg { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 55%, #2a1a10, #120d0c 55%, #07060a); }
#s7-key { position: absolute; left: -60px; top: 480px; width: 1200px; height: 1000px; background: radial-gradient(ellipse, rgba(255,196,140,0.38), rgba(255,170,110,0) 62%); }
#s7-vig { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 55%, rgba(0,0,0,0) 45%, rgba(0,0,0,0.6)); }
#s7-cam { perspective: 1800px; perspective-origin: 540px 900px; }
#s7-floor { left: 110px; top: 1160px; width: 860px; height: 120px; }
#s7-a { top: 300px; font-size: 62px; }
#s7-b { top: 376px; font-size: 86px; }
#s7-c { top: 300px; font-size: 62px; }
#s7-d { top: 376px; font-size: 104px; }
""", f"""
    <div id="s7-bg"></div><div id="s7-key"></div>
    <div class="floor" id="s7-floor"></div>
    <div class="cam" id="s7-cam" data-layout-ignore><div class="rig" id="s7-rig" style="left: 110px; top: 610px; width: 860px; height: 581px">{b7}</div></div>
    <div id="s7-vig"></div>
    <div class="ln h" id="s7-a">DON'T JUST</div>
    <div class="ln h" id="s7-b">DELIVER PHOTOS.</div>
    <div class="ln h" id="s7-c">DELIVER AN</div>
    <div class="ln h cy" id="s7-d">EXPERIENCE.</div>
""", book_js("B7", "b7", 430, [{"p0": 0, "flips": [[36.95, 1.25, 0, 1]]}, {"p0": 0, "flips": [[38.55, 1.2, 0, 1]]}], 75) + """
    tl.eventCallback("onUpdate", () => B7(tl.time() + S0)); B7(S0);
    tl.fromTo("#s7-bg", { opacity: 0 }, { opacity: 1, duration: 0.35 }, 0);
    // slow push on the newborn page, then the camera opens up as the pages turn
    tl.fromTo("#s7-rig", { scale: 1.42, x: -250, y: 70, rotationX: 10, rotationY: -4 }, { scale: 1.52, x: -270, y: 60, rotationX: 9, rotationY: -2, duration: 2.3, ease: "sine.inOut", transformOrigin: "50% 50%" }, 0);
    tl.to("#s7-rig", { scale: 1.08, x: 0, y: 10, rotationX: 16, rotationY: 0, duration: 1.4, ease: "power2.inOut" }, T(36.9));
    tl.to("#s7-rig", { scale: 1.16, y: 0, duration: 2.0, ease: "sine.inOut" }, T(38.3));
    tl.fromTo("#s7-key", { opacity: 0.6 }, { opacity: 1, duration: 2.6, ease: "sine.inOut", yoyo: true, repeat: 1 }, 0);
    tl.fromTo("#s7-floor", { opacity: 0 }, { opacity: 1, duration: 1.0 }, T(36.9));
    // 34.64 "don't just give photos" / 36.78 "give the experience of reliving those memories"
    tl.fromTo("#s7-a", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }, T(34.68));
    tl.fromTo("#s7-b", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }, T(34.86));
    tl.to(["#s7-a", "#s7-b"], { opacity: 0, y: -40, filter: "blur(10px)", duration: 0.3, ease: "power2.in" }, T(36.5));
    tl.fromTo("#s7-c", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }, T(36.8));
    tl.fromTo("#s7-d", { opacity: 0, scale: 1.2, filter: "blur(14px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }, T(37.0));
    tl.to(["#s7-c", "#s7-d"], { opacity: 0, y: -40, filter: "blur(10px)", duration: 0.3, ease: "power2.in" }, T(39.9));
"""))

# ---------------------------------------------------------------- S8 close + CTA (40.0 – 46.5) ----------------------
S8 = 40.0
b8 = book("b8", 330, 446, None, "p-boy-right.jpg", [("cover.jpg", "p-boy-left.jpg")])
write("s8", scene("s8", S8, 6.5, """
#s8-bg { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 40%, #0f2747, #08182D 50%, #060b16 88%); }
#s8-glow { position: absolute; left: 40px; top: 160px; width: 1000px; height: 900px; background: radial-gradient(ellipse, rgba(34,211,238,0.2), rgba(34,211,238,0) 62%); }
#s8-cam { perspective: 1600px; perspective-origin: 540px 1100px; }
#s8-floor { left: 330px; top: 1300px; width: 300px; height: 60px; }
#s8-flash { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 30%, rgba(255,255,255,0.9), rgba(255,255,255,0) 55%); opacity: 0; }
#s8-logo { position: absolute; left: 320px; top: 300px; width: 440px; height: 220px; border-radius: 28px; background: #fff; overflow: hidden; box-shadow: 0 30px 70px rgba(0,0,0,0.5); }
#s8-logo img { position: absolute; left: 0; top: 0; width: 440px; height: 220px; object-fit: contain; }
#s8-shine { position: absolute; left: -160px; top: -40px; width: 120px; height: 300px; background: linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.85), rgba(255,255,255,0)); }
#s8-name { top: 556px; font-size: 64px; font-weight: 800; letter-spacing: -0.01em; }
#s8-df { top: 646px; font-size: 76px; }
#s8-built { top: 744px; font-size: 36px; font-weight: 800; letter-spacing: 0.2em; color: rgba(255,255,255,0.85); }
#s8-url { position: absolute; left: 140px; top: 830px; width: 800px; height: 132px; border-radius: 66px; background: #06B6D4; color: #04101f; display: flex; align-items: center; justify-content: center; font-size: 78px; font-weight: 900; letter-spacing: -0.02em; box-shadow: 0 24px 60px rgba(6,182,212,0.45); overflow: hidden; }
#s8-ushine { position: absolute; left: -200px; top: -20px; width: 140px; height: 180px; background: linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.7), rgba(255,255,255,0)); }
""", f"""
    <div id="s8-bg"></div><div id="s8-glow"></div>
    <div class="floor" id="s8-floor"></div>
    <div class="cam" id="s8-cam" data-layout-ignore><div class="rig" id="s8-rig" style="left: 210px; top: 760px; width: 660px; height: 446px">{b8}</div></div>
    <div id="s8-flash"></div>
    <div id="s8-logo"><img src="assets/images/logo-gallery.jpg" alt="SevenOS Gallery" /><div id="s8-shine"></div></div>
    <div class="ln" id="s8-name">SevenOS Gallery</div>
    <div class="ln h cy" id="s8-df">DIGITAL FLIPBOOK</div>
    <div class="ln" id="s8-built">BUILT FOR PHOTOGRAPHERS</div>
    <div id="s8-url"><span>www.sevenos.app</span><div id="s8-ushine"></div></div>
""", book_js("B8", "b8", 330, [{"p0": 1, "flips": [[40.08, 0.62, 1, 0]]}], 55) + """
    tl.eventCallback("onUpdate", () => B8(tl.time() + S0)); B8(S0);
    tl.fromTo("#s8-bg", { opacity: 0 }, { opacity: 1, duration: 0.25 }, 0);
    // the album closes (matches the S7 spread), then floats down to rest under the CTA
    tl.fromTo("#s8-rig", { scale: 1.3, x: 0, y: 0, rotationX: 16, rotationY: 0 }, { scale: 1.0, x: -165, y: 0, rotationX: 14, rotationY: -10, duration: 0.7, ease: "power3.inOut" }, T(40.05));
    tl.to("#s8-rig", { scale: 0.66, y: 250, x: -120, rotationY: 12, rotationX: 8, duration: 0.9, ease: "expo.inOut" }, T(40.72));
    tl.to("#s8-rig", { rotationY: -14, duration: 4.6, ease: "sine.inOut" }, T(41.62));
    tl.fromTo("#s8-floor", { opacity: 0 }, { opacity: 1, duration: 0.6 }, T(41.1));
    tl.fromTo("#s8-flash", { opacity: 0 }, { opacity: 1, duration: 0.12, ease: "power2.out", yoyo: true, repeat: 1 }, T(40.5));
    // 40.44 "SevenOS Gallery" (spoken) — logo, name, product, positioning
    tl.fromTo("#s8-logo", { opacity: 0, scale: 0.8, y: 30, filter: "blur(12px)" }, { opacity: 1, scale: 1, y: 0, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }, T(40.55));
    tl.fromTo("#s8-shine", { x: 0 }, { x: 760, duration: 0.9, ease: "power2.inOut" }, T(40.95));
    tl.fromTo("#s8-name", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }, T(40.85));
    tl.fromTo("#s8-df", { opacity: 0, y: 30, filter: "blur(10px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.45, ease: "expo.out" }, T(41.12));
    tl.fromTo("#s8-built", { opacity: 0, scale: 1.15 }, { opacity: 1, scale: 1, duration: 0.6, ease: "power3.out" }, T(41.4));
    // 41.91 "visit sevenos.app" — held to the end (>= 4.5 s)
    tl.fromTo("#s8-url", { opacity: 0, scale: 0.7, y: 30 }, { opacity: 1, scale: 1, y: 0, duration: 0.5, ease: "back.out(1.7)" }, T(41.9));
    tl.fromTo("#s8-ushine", { x: 0 }, { x: 1150, duration: 1.0, ease: "power2.inOut" }, T(42.45));
    tl.fromTo("#s8-ushine", { x: 0 }, { x: 1150, duration: 1.0, ease: "power2.inOut", immediateRender: false }, T(44.6));
    tl.fromTo("#s8-glow", { opacity: 0.6 }, { opacity: 1, duration: 2.2, ease: "sine.inOut", yoyo: true, repeat: 1 }, T(41.9));
"""))

# ---------------------------------------------------------------- root ----------------------------------------------
SC = [("s1", 0.0, 9.3), ("s2", 9.0, 3.75), ("s3", 12.55, 3.75), ("s4", 16.05, 2.6), ("s5", 18.4, 9.2),
      ("s6", 27.4, 7.4), ("s7", 34.6, 5.7), ("s8", 40.0, 6.5)]
DUR = 46.5
hosts = "\n".join(
    f'      <div id="h-{c}" data-composition-id="{c}" data-composition-src="compositions/{c}.html" data-start="{s}" '
    f'data-duration="{d}" data-track-index="{1 + i % 2}" data-track-kind="graphics" data-width="1080" data-height="1920" '
    f'style="z-index: {i + 1}"></div>' for i, (c, s, d) in enumerate(SC))
with open(os.path.join(PROJ, "index.html"), "w", encoding="utf-8") as f:
    f.write(T("""<!doctype html>
<!-- SevenOS Gallery — Digital Flipbook promotional reel (1080x1920, 46.5 s). Generated by tools/build.py — edit there.
     Master timeline = owner's Tamil voice-over (43.9 s); music, SFX and VO are mixed after render (tools/finish.sh).
     Album imagery: genuine pages from the owner's SevenOS Gallery screenshots (tools/prep_assets.py). -->
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face { font-family: "Inter"; src: url("assets/fonts/Inter-Variable.ttf") format("truetype"); font-weight: 100 900; }
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #080F20; }
      #root { width: 100%; height: 100%; font-family: "Inter", sans-serif; background: #080F20; }
      #grain { position: absolute; left: -96px; top: -96px; width: 1272px; height: 2112px; background-image: url("assets/images/grain.png"); background-size: 512px 512px; mix-blend-mode: overlay; opacity: 0.08; pointer-events: none; z-index: 100; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{{dur}}" data-width="1080" data-height="1920">
{{hosts}}
      <div id="grain" class="clip" data-start="0" data-duration="{{dur}}" data-track-index="4"></div>
    </div>
    <script>
      window.__timelines = window.__timelines || {};
      window.__timelines["main"] = gsap.timeline({ paused: true });
    </script>
  </body>
</html>
""", dur=DUR, hosts=hosts))
print("wrote index.html + compositions/s1..s8.html")
