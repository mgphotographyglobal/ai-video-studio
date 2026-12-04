#!/usr/bin/env python3
"""AI Video Studio V2 — functional test suite. Every test produces a real output and measures it.

  .venv/bin/python tests/run_all.py                # all tests (~6-10 min on 4 CPU)
  .venv/bin/python tests/run_all.py -k tamil,vmaf  # only tests whose name contains a keyword
  .venv/bin/python tests/run_all.py --fresh-restore  # env_restore also builds a fresh venv + npm ci from the pins (+2 min)

Outputs: Output/tests/<test>/…, report Output/tests/report.json + report.md, contact sheet Output/tests/sheet.jpg.
Exit 1 if any test fails. Inputs are generated locally (testsrc, espeak-ng, synthesized tones) except the two
owner-supplied files used when present: Input/founding-100/vo.mp3 (Tamil VO) and a character still (rembg).
"""
import argparse, glob, hashlib, json, os, re, shutil, subprocess, sys, time, traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "Output", "tests")
PY = os.path.join(ROOT, ".venv", "bin", "python")
BIN = os.path.join(ROOT, "node_modules", ".bin")
ENV = {**os.environ, "PATH": f"{BIN}:{os.path.join(ROOT, '.venv', 'bin')}:{os.environ['PATH']}", "HYPERFRAMES_NO_UPDATE_CHECK": "1"}
TESTS, RESULTS = [], []


def test(fn):
    TESTS.append(fn); return fn


def sh(cmd, cwd=ROOT, timeout=900, check=True, **kw):
    r = subprocess.run(cmd, cwd=cwd, env=ENV, capture_output=True, text=True, timeout=timeout, shell=isinstance(cmd, str), **kw)
    if check and r.returncode:
        raise AssertionError(f"exit {r.returncode}: {(cmd if isinstance(cmd, str) else ' '.join(cmd))[:160]}\n{(r.stderr or r.stdout)[-1200:]}")
    return r


def probe(p):
    j = json.loads(sh(["ffprobe", "-v", "error", "-count_packets", "-show_entries",
                       "format=duration:stream=codec_type,codec_name,width,height,r_frame_rate,nb_read_packets", "-of", "json", p]).stdout)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), {})
    return {"w": v.get("width"), "h": v.get("height"), "frames": int(v.get("nb_read_packets", 0) or 0),
            "codec": v.get("codec_name"), "dur": float(j["format"]["duration"]),
            "audio": any(s["codec_type"] == "audio" for s in j["streams"])}


def qa(video, *args):
    js = video + ".qa.json"
    r = sh([PY, "Scripts/qa.py", video, "--json", js, *args], check=False)
    rep = json.load(open(js))
    return r.returncode == 0, {x["check"]: x for x in rep["results"]}


def frame_gray(video, t, w=108):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", video, "-frames:v", "1", "-vf", f"scale={w}:-2,format=gray",
                        "-f", "rawvideo", "-"], capture_output=True)
    return r.stdout


def tdir(name):
    d = os.path.join(OUT, name); shutil.rmtree(d, ignore_errors=True); os.makedirs(d); return d


def espeak(text, out, voice="en-us", speed=150):
    sh(["espeak-ng", "-v", voice, "-s", str(speed), "-w", out, text])


def lufs(path):
    e = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    t = e[e.rfind("Summary:"):]
    return float(re.search(r"I:\s+(-?[\d.]+) LUFS", t).group(1)), float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", t).group(1))


def wer(ref, hyp):
    r = re.sub(r"[^\w\s]", "", ref.lower()).split(); h = re.sub(r"[^\w\s]", "", hyp.lower()).split()
    d = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        prev, d[0] = d[0], i
        for j in range(1, len(h) + 1):
            cur = min(d[j] + 1, d[j - 1] + 1, prev + (r[i - 1] != h[j - 1])); prev, d[j] = d[j], cur
    return d[len(h)] / max(1, len(r))


def hf_project(src, dst, vendor=()):
    shutil.copytree(src, dst)
    os.makedirs(os.path.join(dst, "assets", "vendor"), exist_ok=True)
    for f in vendor:
        shutil.copy(os.path.join(ROOT, f), os.path.join(dst, "assets", "vendor"))


# ---------------------------------------------------------------- tests
@test
def env_restore(a):
    """Bootstrap is idempotent and the environment verifies; optional fresh venv + npm ci from pins."""
    d = tdir("env_restore")
    t0 = time.time(); sh(["bash", "Scripts/bootstrap.sh"], timeout=1800); t_boot = time.time() - t0
    r = sh(["bash", "Scripts/verify-environment.sh", "--json", os.path.join(d, "env.json")], check=False)
    env = json.load(open(os.path.join(d, "env.json")))
    assert env["fail"] == 0, f"verify-environment failures: {[c for c in env['checks'] if c['status'] == 'FAIL']}"
    info = {"bootstrap_s": round(t_boot, 1), "verify_pass": env["pass"]}
    if a.fresh_restore:
        v = os.path.join(d, "venv"); n = os.path.join(d, "node"); os.makedirs(n)
        shutil.copy("package.json", n); shutil.copy("package-lock.json", n)
        t0 = time.time()
        sh(f"python3 -m venv {v} && {v}/bin/pip install -q torch --index-url https://download.pytorch.org/whl/cpu && "
           f"{v}/bin/pip install -q -r requirements.txt && {v}/bin/pip install -q --no-deps -r requirements-nodeps.txt && "
           f"{v}/bin/python -c 'import whisper, faster_whisper, rembg, scenedetect, librosa, pydub, mediapipe, cv2'", timeout=3600)
        sh("npm ci --no-audit --no-fund --loglevel=error", cwd=n, timeout=1800)
        info["fresh_restore_s"] = round(time.time() - t0, 1); shutil.rmtree(d + "/venv"); shutil.rmtree(n)
    return info


@test
def hyperframes_render_vertical(a):
    """HyperFrames portrait 1080x1920 render of the GSAP + Three.js fixture; check passes; spec QA."""
    d = tdir("hyperframes"); p = os.path.join(d, "proj")
    hf_project("tests/fixtures/hf-motion", p, ["node_modules/gsap/dist/gsap.min.js", "node_modules/three/build/three.module.js",
                                               "node_modules/three/build/three.core.js"])
    chk = json.loads(sh(["hyperframes", "check", "--json"], cwd=p, check=False).stdout)
    assert chk["ok"], "hyperframes check failed"
    out = os.path.join(d, "hf-1080x1920.mp4")
    sh(["hyperframes", "render", "--quiet", "--fps", "30", "-o", out], cwd=p)
    pr = probe(out); assert (pr["w"], pr["h"], pr["frames"]) == (1080, 1920, 90), pr
    ok, res = qa(out, "--preset", "reels"); assert res["spec"]["status"] != "FAIL" and res["decode"]["status"] == "PASS", res
    a.store["hf_video"] = out
    return {"size": f"{pr['w']}x{pr['h']}", "frames": pr["frames"], "check_ok": chk["ok"]}


@test
def gsap_animation(a):
    """The GSAP-animated box moves the expected distance (x 0 -> 600 px over 2.8 s, linear)."""
    v = a.store.get("hf_video") or hyperframes_render_vertical(a) and a.store["hf_video"]
    xs = []
    for t in (0.0, 1.4):
        g = frame_gray(v, t, 1080); W = 1080
        row = g[460 * W:461 * W]  # y=460 crosses the box (top 360, height 200)
        bright = [i for i, px in enumerate(row) if px > 120]
        xs.append(min(bright))
    moved = xs[1] - xs[0]
    assert abs(moved - 300) <= 12, f"box moved {moved}px at 1.4 s (expected ~300)"
    return {"x_at_0": xs[0], "x_at_1.4": xs[1], "moved_px": moved}


@test
def threejs_animation(a):
    """Three.js WebGL cube renders (non-black canvas) and rotates between frames."""
    v = a.store.get("hf_video")
    f0, f1 = frame_gray(v, 0.0, 1080), frame_gray(v, 1.5, 1080)
    W = 1080
    def crop(g): return bytes(g[y * W + 140: y * W + 940][k] for y in range(760, 1560, 8) for k in range(0, 800, 8))
    c0, c1 = crop(f0), crop(f1)
    lit = sum(px > 40 for px in c0) / len(c0)
    diff = sum(abs(x - y) for x, y in zip(c0, c1)) / len(c0)
    assert lit > 0.15, f"canvas mostly black ({lit:.2f})"
    assert diff > 3, f"cube did not change between frames (mean diff {diff:.1f})"
    return {"lit_fraction": round(lit, 3), "mean_frame_diff": round(diff, 1)}


@test
def remotion_render(a):
    """Remotion 4 renders the JSX fixture to H.264 1080x1920 (60 frames) with visible animation."""
    d = tdir("remotion"); out = os.path.join(d, "remotion-1080x1920.mp4")
    sh(["remotion", "render", "tests/fixtures/remotion/index.jsx", "Hello", out, "--concurrency", "3", "--log", "error"], timeout=900)
    pr = probe(out); assert (pr["codec"], pr["w"], pr["h"], pr["frames"]) == ("h264", 1080, 1920, 60), pr
    g0, g1 = frame_gray(out, 0.05), frame_gray(out, 1.9)
    assert sum(abs(x - y) for x, y in zip(g0, g1)) / len(g0) > 1, "no animation"
    return {"frames": pr["frames"], "size": f"{pr['w']}x{pr['h']}"}


@test
def logo_animation(a):
    """Logo-reveal template with the official SevenOS Gallery logo renders (portrait); logo visible at the end."""
    d = tdir("logo"); p = os.path.join(d, "proj")
    shutil.copytree("Templates/logo-reveal", p)
    shutil.copy("Assets/logos/sevenos-gallery-logo.jpg", os.path.join(p, "assets/images/logo.jpg"))
    s = open(os.path.join(p, "index.html")).read()
    s = s.replace('width=1080, height=1080', 'width=1080, height=1920').replace('height: 1080px', 'height: 1920px').replace('data-height="1080"', 'data-height="1920"')
    open(os.path.join(p, "index.html"), "w").write(s)
    out = os.path.join(d, "logo-reveal-1080x1920.mp4")
    sh(["hyperframes", "render", "--quiet", "--fps", "30", "-o", out], cwd=p)
    pr = probe(out); assert (pr["w"], pr["h"]) == (1080, 1920) and abs(pr["dur"] - 4) < 0.1, pr
    end = frame_gray(out, 3.8, 1080); start = frame_gray(out, 0.0, 1080)
    white = sum(px > 235 for px in end) / len(end)
    assert white > 0.05, f"white logo card not visible at end ({white:.3f})"
    sh(["ffmpeg", "-v", "error", "-y", "-ss", "3.8", "-i", out, "-frames:v", "1", "-vf", "scale=360:-2", os.path.join(d, "end.jpg")])
    return {"duration": round(pr["dur"], 2), "white_card_fraction_end": round(white, 3),
            "white_fraction_start": round(sum(px > 235 for px in start) / len(start), 3)}


TAMIL = "முதல் 100 ஸ்டுடியோக்களில் நீங்களும் ஒருவராகுங்கள் — க்ஷ ஸ்ரீ கொ"


@test
def tamil_shaping(a):
    """HarfBuzz shaping is active: Pillow RAQM vs basic layout differ; libass burn and Chrome render Tamil glyphs."""
    from PIL import Image, ImageDraw, ImageFont, features
    d = tdir("tamil")
    assert features.check("raqm"), "Pillow built without libraqm (no complex-script shaping)"
    font = "Fonts/NotoSansTamil-Bold.ttf"
    imgs = {}
    for name, eng in (("raqm", ImageFont.Layout.RAQM), ("basic", ImageFont.Layout.BASIC)):
        f = ImageFont.truetype(font, 64, layout_engine=eng)
        im = Image.new("L", (2000, 120), 0); ImageDraw.Draw(im).text((10, 10), TAMIL, font=f, fill=255)
        im.save(os.path.join(d, f"pillow-{name}.png")); imgs[name] = im
    diff = sum(abs(x - y) for x, y in zip(imgs["raqm"].get_flattened_data(), imgs["basic"].get_flattened_data())) / (2000 * 120)
    assert diff > 2, "RAQM and BASIC renders identical: shaping not applied"
    # libass burn (FFmpeg subtitles filter, fontsdir=Fonts)
    srt = os.path.join(d, "ta.srt"); open(srt, "w", encoding="utf-8").write(f"1\n00:00:00,000 --> 00:00:02,000\n{TAMIL[:30]}\n")
    out = os.path.join(d, "libass.mp4")
    sh(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x080F20:s=1080x1920:d=2:r=30", "-vf",
        f"subtitles={srt}:fontsdir=Fonts:force_style='FontName=Noto Sans Tamil,Bold=1,FontSize=16'", "-c:v", "libx264",
        "-pix_fmt", "yuv420p", out])
    g = frame_gray(out, 1.0, 1080); ink = sum(px > 128 for px in g)
    assert ink > 2000, "libass drew no Tamil text"
    sh(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", out, "-frames:v", "1", "-vf", "crop=1080:300:0:1550", os.path.join(d, "libass.png")])
    # fontconfig resolves the family
    fam = sh(["fc-match", "Noto Sans Tamil:bold", "family"]).stdout.strip()
    assert "Noto Sans Tamil" in fam, fam
    return {"raqm_vs_basic_mean_diff": round(diff, 2), "libass_ink_px": ink, "fc_match": fam}


@test
def transcription_english(a):
    """faster-whisper (small, int8) transcribes a synthetic English VO with WER <= 15 %."""
    d = tdir("transcribe_en")
    text = "SevenOS Gallery helps photographers share photos, select album sheets and deliver a digital flipbook."
    wav = os.path.join(d, "en.wav"); espeak(text, wav)
    t0 = time.time(); r = sh([PY, "Scripts/transcribe.py", wav, "--lang", "en", "--prompt", "SevenOS Gallery", "--srt", os.path.join(d, "en.srt"),
                              "--json", os.path.join(d, "en.json")], timeout=900)
    hyp = json.load(open(os.path.join(d, "en.json")))["text"]
    e = wer(text.replace("SevenOS", "Seven OS"), hyp.replace("SevenOS", "Seven OS"))
    assert e <= 0.15, f"WER {e:.2f}: {hyp}"
    return {"wer": round(e, 3), "seconds": round(time.time() - t0, 1), "hyp": hyp}


@test
def transcription_tamil(a):
    """Tamil VO (owner-supplied) transcribes with faster-whisper medium: language ta, product names recognised."""
    vo = "Input/founding-100/vo.mp3"
    if not os.path.exists(vo):
        return {"skipped": "Input/founding-100/vo.mp3 not present"}
    d = tdir("transcribe_ta"); js = os.path.join(d, "ta.json")
    t0 = time.time()
    sh([PY, "Scripts/transcribe.py", vo, "--lang", "ta", "--start", "14.2", "--end", "21.38", "--prompt",
        "SevenOS Gallery, Photo sharing, Sheet by Sheet Album Photo Selection, Digital Flipbook", "--json", js], timeout=1200)
    j = json.load(open(js)); txt = j["text"].lower()
    hits = [k for k in ("gallery", "photo", "sheet", "album", "selection", "flipbook") if k in txt]
    assert j["language"] == "ta" and len(hits) >= 4, f"lang {j['language']}, hits {hits}: {j['text']}"
    return {"language": j["language"], "terms_found": hits, "seconds": round(time.time() - t0, 1)}


@test
def english_subtitles_and_sync(a):
    """Synthetic VO with 3 sentences at known start times -> SRT cue starts within 0.25 s; burn + QA subtitle checks."""
    d = tdir("subs_en")
    lines = ["Share every wedding gallery.", "Select photos sheet by sheet.", "Deliver a digital flipbook."]
    starts = [0.5, 3.5, 6.5]
    parts = []
    for k, (txt, st) in enumerate(zip(lines, starts)):
        w = os.path.join(d, f"s{k}.wav"); espeak(txt, w, speed=140); parts.append((w, st))
    wav = os.path.join(d, "vo.wav")
    inputs = sum([["-i", w] for w, _ in parts], [])
    delays = ";".join(f"[{k}:a]adelay={int(st * 1000)}|{int(st * 1000)}[a{k}]" for k, (_, st) in enumerate(parts))
    sh(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex",
        delays + ";" + "".join(f"[a{k}]" for k in range(3)) + "amix=inputs=3:normalize=0,apad=whole_dur=9.5", "-ar", "48000", wav])
    srt = os.path.join(d, "en.srt"); sh([PY, "Scripts/transcribe.py", wav, "--lang", "en", "--srt", srt])
    cues = [c for c in open(srt).read().strip().split("\n\n")]
    got = []
    for c in cues:
        m = re.search(r"(\d+):(\d+):(\d+),(\d+) -->", c); got.append(int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) + int(m[4]) / 1000)
    assert len(got) >= 3, f"expected 3 cues, got {len(got)}"
    errs = [min(abs(g - s) for g in got) for s in starts]
    assert max(errs) <= 0.25, f"sync errors {errs}"
    vid = os.path.join(d, "en-burned.mp4")
    sh(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x080F20:s=1080x1920:d=9.5:r=30", "-i", wav, "-vf",
        f"subtitles={srt}:fontsdir=Fonts:force_style='FontName=Inter,Bold=1,FontSize=14,MarginV=120'", "-c:v", "libx264",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart", vid])
    ok, res = qa(vid, "--subs", srt, "--sub-font", "Fonts/Inter-Variable.ttf", "--sub-size", "54", "--sub-width", "840", "--lufs", "-99", "--tp-max", "0")
    assert res["subtitles"]["status"] != "FAIL", res["subtitles"]
    return {"cue_starts": [round(g, 2) for g in got], "expected": starts, "max_sync_error_s": round(max(errs), 3),
            "subtitle_qa": res["subtitles"]["status"]}


@test
def tamil_subtitles(a):
    """Script-aligned Tamil/English captions on the Tamil VO; ASS burn with Noto Sans Tamil; QA width check (RAQM)."""
    vo = "Input/founding-100/vo.mp3"
    if not os.path.exists(vo):
        return {"skipped": "Tamil VO not present"}
    d = tdir("subs_ta"); srt = os.path.join(d, "ta.srt")
    sh([PY, "Scripts/transcribe.py", vo, "--lang", "ta", "--start", "14.2", "--end", "21.38", "--prompt",
        "SevenOS Gallery, Photo sharing, Sheet by Sheet Album Photo Selection, Digital Flipbook",
        "--script", "tests/fixtures/gallery-script.txt", "--srt", srt], timeout=1200)
    body = open(srt, encoding="utf-8").read()
    assert "அனைத்தும்" in body and body.count("-->") == 5, body
    last = re.findall(r"(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)", body)[-1]
    tamil_start = int(last[2]) + int(last[3]) / 1000
    assert 4.5 <= tamil_start <= 5.8, f"Tamil line starts at {tamil_start}s (speech at ~5.1 s)"
    clip = os.path.join(d, "ta-burned.mp4")
    sh(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x080F20:s=1080x1920:d=7.18:r=30", "-ss", "14.2", "-t", "7.18",
        "-i", vo, "-vf", f"subtitles={srt}:fontsdir=Fonts:force_style='FontName=Noto Sans Tamil,Bold=1,FontSize=14,MarginV=120'",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-shortest", "-movflags", "+faststart", clip])
    ok, res = qa(clip, "--subs", srt, "--sub-font", "Fonts/NotoSansTamil-Bold.ttf", "--sub-size", "54", "--sub-width", "840",
                 "--lufs", "-99", "--tp-max", "0")
    assert res["subtitles"]["status"] != "FAIL", res["subtitles"]
    sh(["ffmpeg", "-v", "error", "-y", "-ss", "6", "-i", clip, "-frames:v", "1", "-vf", "crop=1080:420:0:1400", os.path.join(d, "tamil-cue.png")])
    return {"cues": 5, "tamil_cue_start_s": tamil_start, "subtitle_qa": res["subtitles"]["status"]}


@test
def audio_mixing(a):
    """mix-audio.sh ducks the music under the voice: 6 kHz music tone drops >= 3 dB while the VO speaks."""
    d = tdir("mix")
    vid = os.path.join(d, "v.mp4"); music = os.path.join(d, "music.wav"); vo = os.path.join(d, "vo.wav"); out = os.path.join(d, "mixed.mp4")
    sh(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x080F20:s=540x960:d=10:r=30", "-c:v", "libx264", "-pix_fmt", "yuv420p", vid])
    sh(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=6000:d=10:sample_rate=48000", "-af", "volume=0.3", "-ac", "2", music])
    espeak("This is the voice over. The music should duck underneath the voice while it speaks, and come back after.", vo)
    vlen = float(probe(vo)["dur"])
    sh(["bash", "Scripts/mix-audio.sh", vid, out, "--music", music, "--voice", vo, "--voice-delay", "1"], timeout=600)
    ref_out = os.path.join(d, "mixed-noduck.mp4")
    sh(["bash", "Scripts/mix-audio.sh", vid, ref_out, "--music", music, "--voice", vo, "--voice-delay", "1", "--no-duck"], timeout=600)
    def tone_db(f, t0, t1):
        e = sh(["ffmpeg", "-hide_banner", "-nostats", "-ss", str(t0), "-t", str(t1 - t0), "-i", f, "-af",
                "bandpass=f=6000:w=150,bandpass=f=6000:w=150,astats=metadata=0", "-f", "null", "-"]).stderr
        return float(re.findall(r"RMS level dB:\s*(-?[\d.]+)", e)[-1])
    win = (1.5, min(7.5, 1 + vlen - 0.3))
    during, ref = tone_db(out, *win), tone_db(ref_out, *win)
    duck = ref - during
    assert duck >= 3, f"music only ducked {duck:.1f} dB vs the no-duck mix (during {during}, ref {ref})"
    pr = probe(out); assert pr["audio"] and abs(pr["dur"] - 10) < 0.2, pr
    I, tp = lufs(out)
    return {"duck_db": round(duck, 1), "music_rms_db_during_vo": during, "music_rms_db_ref": ref, "lufs": I, "true_peak": tp}


@test
def loudness_normalisation(a):
    """export.py two-pass loudnorm brings a quiet (-30 LUFS) clip to -14 +-1 LUFS with true peak <= -1.0 dBTP."""
    d = tdir("loudnorm"); src = os.path.join(d, "quiet.mp4"); out = os.path.join(d, "norm.mp4")
    sh(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=1080x1920:d=6:r=30", "-f", "lavfi", "-i",
        "anoisesrc=c=pink:a=0.5:d=6,lowpass=f=4000,volume=0.05", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", src])
    I0, _ = lufs(src)
    sh([PY, "Scripts/export.py", src, out, "--preset", "reels"], timeout=600)
    I1, tp = lufs(out)
    assert abs(I1 + 14) <= 1 and tp <= -1.0, f"{I1} LUFS, TP {tp}"
    return {"input_lufs": I0, "output_lufs": I1, "true_peak_dbtp": tp}


@test
def background_removal(a):
    """rembg (isnet-general-use, CPU) cuts out the subject of a supplied photo: partial alpha coverage."""
    from PIL import Image
    cands = sorted(glob.glob("Input/founding-100/chars/c01-*.jpg")) + sorted(glob.glob("Projects/*/assets/shots/*-full.jpg"))
    d = tdir("rembg")
    if cands:
        src = cands[0]
    else:  # generate a synthetic subject
        src = os.path.join(d, "synthetic.png")
        sh(["convert", "-size", "600x800", "xc:#9ec5e8", "-fill", "#c0392b", "-draw", "circle 300,400 300,200", src])
    im = Image.open(src).convert("RGB"); im.thumbnail((900, 900)); im.save(os.path.join(d, "in.jpg"))
    t0 = time.time()
    sh([PY, "-c", "from rembg import remove,new_session;from PIL import Image;import sys;"
        "o=remove(Image.open(sys.argv[1]),session=new_session('isnet-general-use'));o.save(sys.argv[2])",
        os.path.join(d, "in.jpg"), os.path.join(d, "cutout.png")], timeout=900)
    al = Image.open(os.path.join(d, "cutout.png")).getchannel("A")
    fg = sum(1 for p in al.get_flattened_data() if p > 128) / (al.width * al.height)
    assert 0.03 < fg < 0.9, f"foreground fraction {fg:.2f}"
    return {"source": os.path.relpath(src, ROOT), "foreground_fraction": round(fg, 3), "seconds": round(time.time() - t0, 1)}


@test
def scene_detection(a):
    """PySceneDetect finds the 2 hard cuts (at 2.0 s and 4.0 s) in a generated 3-shot clip within 1 frame."""
    d = tdir("scenes"); clip = os.path.join(d, "three-shots.mp4")
    sh(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=640x360:d=2:r=30", "-f", "lavfi", "-i",
        "mandelbrot=s=640x360:r=30", "-f", "lavfi", "-i", "smptehdbars=s=640x360:d=2:r=30", "-filter_complex",
        "[1:v]trim=duration=2,setpts=PTS-STARTPTS[m];[0:v][m][2:v]concat=n=3:v=1[v]", "-map", "[v]", "-c:v", "libx264", "-pix_fmt", "yuv420p", clip])
    sh(["scenedetect", "-i", clip, "-o", d, "detect-adaptive", "list-scenes", "-q"], timeout=300)
    csvf = glob.glob(os.path.join(d, "*Scenes.csv"))[0]
    rows = [l.split(",") for l in open(csvf).read().strip().splitlines()[2:]]
    cuts = [float(r[3]) for r in rows[1:]]  # start seconds of scenes 2..n
    assert len(cuts) == 2 and abs(cuts[0] - 2.0) <= 0.034 and abs(cuts[1] - 4.0) <= 0.034, cuts
    return {"cuts_s": cuts}


@test
def browser_screen_recording(a):
    """Playwright deterministic recording of a local page (iPhone 15 Pro): exact duration, device pixels, scroll motion."""
    d = tdir("record"); page = os.path.join(d, "page.html")
    blocks = "".join(f'<section style="height:700px;background:hsl({k * 50},70%,45%);color:#fff;font:900 64px sans-serif;'
                     f'display:flex;align-items:center;justify-content:center">Section {k + 1}</section>' for k in range(6))
    open(page, "w").write(f"<!doctype html><meta name=viewport content='width=device-width'><body style='margin:0'>{blocks}</body>")
    out = os.path.join(d, "rec-iphone.mp4")
    sh(["node", "Scripts/record_web.mjs", "file://" + page, out, "--device", "iPhone 15 Pro", "--duration", "4"], timeout=600)
    pr = probe(out)
    assert pr["frames"] == 120 and pr["w"] >= 1170 and abs(pr["dur"] - 4) < 0.05, pr
    g0, g1 = frame_gray(out, 0.1), frame_gray(out, 3.8)
    assert sum(abs(x - y) for x, y in zip(g0, g1)) / len(g0) > 5, "no scroll motion"
    return {"size": f"{pr['w']}x{pr['h']}", "frames": pr["frames"], "duration": pr["dur"]}


@test
def compression_and_vmaf(a):
    """Size-targeted export (2-pass) of a 1080x1920 master lands under target and keeps VMAF >= 90 (Netflix VMAF v3)."""
    d = tdir("compress"); master = os.path.join(d, "master.mp4"); out = os.path.join(d, "small.mp4")
    sh(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=1080x1920:d=8:r=30", "-f", "lavfi", "-i", "sine=f=440:d=8",
        "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", master])
    sh([PY, "Scripts/export.py", master, out, "--preset", "reels", "--target-mb", "3"], timeout=900)
    mb = os.path.getsize(out) / 1048576; mb0 = os.path.getsize(master) / 1048576
    ok, res = qa(out, "--preset", "reels", "--ref", master, "--vmaf-subsample", "2", "--max-mb", "3")
    f = res["fidelity"]
    assert mb <= 3 and f.get("vmaf_mean", 0) >= 90, (mb, f)
    return {"master_mb": round(mb0, 2), "export_mb": round(mb, 2), "vmaf_mean": f["vmaf_mean"], "vmaf_min": f["vmaf_min"], "ssim": f["ssim"]}


@test
def blender_render(a):
    """Blender 4.0 headless Cycles CPU render of the default scene (denoiser off: no OIDN in this build)."""
    if not shutil.which("blender"):
        return {"skipped": "blender not installed (bootstrap --with-blender)"}
    d = tdir("blender"); png = os.path.join(d, "cube.png"); scr = os.path.join(d, "r.py")
    open(scr, "w").write("import bpy\ns=bpy.context.scene\ns.render.engine='CYCLES'\ns.cycles.device='CPU'\ns.cycles.samples=8\n"
                         "s.cycles.use_denoising=False\ns.render.resolution_x=480\ns.render.resolution_y=270\n"
                         f"s.render.resolution_percentage=100\ns.render.filepath={png!r}\nbpy.ops.render.render(write_still=True)\n")
    t0 = time.time(); sh(["blender", "-b", "--python", scr], timeout=600)
    from PIL import Image
    im = Image.open(png).convert("L"); assert max(im.get_flattened_data()) > 60, "black render"
    return {"seconds": round(time.time() - t0, 1), "size": im.size}


@test
def integrity_validation(a):
    """qa.py passes a good file and FAILS a truncated copy (decode errors / broken container); sha256 manifest written."""
    d = tdir("integrity"); good = os.path.join(d, "good.mp4"); bad = os.path.join(d, "truncated.mp4")
    sh(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=1080x1920:d=4:r=30", "-f", "lavfi", "-i", "sine=d=4",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-ar", "48000", "-shortest", "-movflags", "+faststart", good])
    data = open(good, "rb").read(); open(bad, "wb").write(data[: int(len(data) * 0.6)])
    ok_good, res_good = qa(good, "--preset", "reels", "--lufs", "-99", "--tp-max", "0")
    r = subprocess.run([PY, "Scripts/qa.py", bad, "--preset", "reels"], cwd=ROOT, env=ENV, capture_output=True, text=True)
    assert res_good["decode"]["status"] == "PASS" and res_good["spec"]["status"] == "PASS", res_good
    assert r.returncode != 0, "truncated file was not rejected"
    man = {}
    for f in sorted(glob.glob(os.path.join(OUT, "**", "*.mp4"), recursive=True)):
        man[os.path.relpath(f, ROOT)] = hashlib.sha256(open(f, "rb").read()).hexdigest()
    json.dump(man, open(os.path.join(OUT, "sha256-manifest.json"), "w"), indent=1)
    return {"good_file": "PASS", "truncated_rejected": True, "manifest_files": len(man)}


# ---------------------------------------------------------------- runner
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("-k", default=""); ap.add_argument("--fresh-restore", action="store_true")
    a = ap.parse_args(); a.store = {}
    os.makedirs(OUT, exist_ok=True)
    keys = [k for k in a.k.split(",") if k]
    sel = [t for t in TESTS if not keys or any(k in t.__name__ for k in keys)]
    if any(t.__name__ in ("gsap_animation", "threejs_animation") for t in sel) and hyperframes_render_vertical not in sel:
        sel.insert(0, hyperframes_render_vertical)
    for t in sel:
        t0 = time.time()
        try:
            info = t(a) or {}
            st = "SKIP" if "skipped" in info else "PASS"
        except Exception as e:
            info = {"error": str(e)[-800:]}; st = "FAIL"
            if not isinstance(e, AssertionError): info["trace"] = traceback.format_exc()[-800:]
        dt = round(time.time() - t0, 1)
        RESULTS.append({"test": t.__name__, "status": st, "seconds": dt, "doc": (t.__doc__ or "").strip(), **info})
        col = {"PASS": "\033[32m", "FAIL": "\033[31m", "SKIP": "\033[33m"}[st]
        print(f"{col}{st}\033[0m {t.__name__:28} {dt:7.1f}s  {json.dumps({k: v for k, v in info.items() if k != 'trace'}, ensure_ascii=False)[:220]}", flush=True)
    fails = [r for r in RESULTS if r["status"] == "FAIL"]
    json.dump({"generated": time.strftime("%Y-%m-%d %H:%M:%S"), "results": RESULTS, "passed": not fails},
              open(os.path.join(OUT, "report.json"), "w"), indent=1, ensure_ascii=False, default=str)
    with open(os.path.join(OUT, "report.md"), "w") as f:
        f.write("| Test | Result | Time | Measured |\n|---|---|---|---|\n")
        for r in RESULTS:
            m = {k: v for k, v in r.items() if k not in ("test", "status", "seconds", "doc", "trace")}
            f.write(f"| {r['test']} | {r['status']} | {r['seconds']} s | {json.dumps(m, ensure_ascii=False)[:300]} |\n")
    print(f"\n{len(RESULTS) - len(fails)}/{len(RESULTS)} passed — report: Output/tests/report.md")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
