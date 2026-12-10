#!/usr/bin/env python3
"""Social / delivery export from config/render-presets.json.

  python Scripts/export.py in.mp4 out.mp4 --preset reels|shorts|tiktok|feed45|square|landscape|4k|4k-vertical|whatsapp|review
         [--fit blur|crop|pad] [--fps 30] [--target-mb 19] [--no-loudnorm] [--silent-track]

- Reframes to the preset size (blur = whole picture over a blurred fill; crop = centre crop; pad = brand navy bars).
- Audio: two-pass EBU R128 loudnorm to the preset target (-14 LUFS, -1.5 dBTP), 48 kHz AAC.
  The true-peak target is set 0.8 dB lower than the spec because AAC encoding adds inter-sample overs.
- --target-mb (or a preset with target_mb): 2-pass x264 at the bitrate that fits the size; otherwise CRF + maxrate.
- Always H.264 High, yuv420p, +faststart. Run Scripts/qa.py on the result.
"""
import argparse, json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAVY = "0x080F20"


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit(f"command failed: {' '.join(cmd[:6])}…\n{r.stderr[-1500:]}")
    return r


def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type", "-of", "json", path])
    j = json.loads(r.stdout)
    return float(j["format"]["duration"]), any(s["codec_type"] == "audio" for s in j["streams"])


def vfilter(w, h, fit, fps):
    if fit == "crop":
        v = f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}"
    elif fit == "pad":
        v = f"scale={w}:{h}:force_original_aspect_ratio=decrease:flags=lanczos,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color={NAVY}"
    else:
        v = (f"split[a][b];[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=40:2,eq=brightness=-0.08[bg];"
             f"[b]scale={w}:{h}:force_original_aspect_ratio=decrease:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2")
    return f"[0:v]{v},setsar=1,format=yuv420p[v]"


def loudnorm_filter(src, lufs, tp, lra):
    """Pass 1 measures; returns the linear pass-2 filter string."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", src, "-vn", "-af",
                        f"loudnorm=I={lufs}:TP={tp}:LRA={lra}:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    if not m:
        return f"loudnorm=I={lufs}:TP={tp}:LRA={lra}"
    s = json.loads(m.group(0))
    if s["input_i"] in ("-inf", "inf"):
        return "anull"  # silent audio: nothing to normalise
    return (f"loudnorm=I={lufs}:TP={tp}:LRA={lra}:measured_I={s['input_i']}:measured_TP={s['input_tp']}:"
            f"measured_LRA={s['input_lra']}:measured_thresh={s['input_thresh']}:offset={s['target_offset']}:linear=true")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--preset", default="reels")
    ap.add_argument("--fit", choices=["blur", "crop", "pad"], default="blur")
    ap.add_argument("--fps", type=float)
    ap.add_argument("--target-mb", type=float)
    ap.add_argument("--no-loudnorm", action="store_true")
    ap.add_argument("--silent-track", action="store_true", help="add a silent AAC track when the input has none")
    a = ap.parse_args()

    cfg = json.load(open(os.path.join(ROOT, "config", "render-presets.json")))
    if a.preset not in cfg["presets"]:
        sys.exit(f"unknown preset {a.preset}; choose from {', '.join(cfg['presets'])}")
    p = {**cfg["defaults"], **cfg["presets"][a.preset]}
    fps = a.fps or p["fps"]
    target_mb = a.target_mb or p.get("target_mb")
    dur, has_audio = probe(a.inp)

    fc = vfilter(p["w"], p["h"], a.fit, fps)
    inputs = ["-i", a.inp]
    amap = []
    if has_audio:
        af = "anull" if a.no_loudnorm else loudnorm_filter(a.inp, p["lufs"], p["true_peak"] - 0.8, p["lra"])
        fc += f";[0:a]{af},aresample={p['ar']}[a]"
        amap = ["-map", "[a]", "-c:a", p["acodec"], "-b:a", p["abitrate"], "-ar", str(p["ar"])]
    elif a.silent_track:
        inputs += ["-f", "lavfi", "-t", f"{dur:.3f}", "-i", f"anullsrc=r={p['ar']}:cl=stereo"]
        amap = ["-map", "1:a", "-c:a", p["acodec"], "-b:a", "96k", "-shortest"]

    venc = ["-c:v", p["vcodec"], "-profile:v", p["profile"], "-preset", p["preset"], "-pix_fmt", p["pix_fmt"]]
    common = ["-filter_complex", fc, "-map", "[v]"]
    tail = ["-movflags", "+faststart", "-fps_mode", "cfr", "-r", str(fps), "-t", f"{dur:.3f}"]
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    if target_mb:
        abps = int(p["abitrate"].rstrip("k")) * 1000 if (has_audio or a.silent_track) else 0
        vbps = int(target_mb * 8 * 1024 * 1024 * 0.96 / dur - abps)
        if vbps < 300_000:
            sys.exit(f"target {target_mb} MB too small for {dur:.1f} s")
        with tempfile.TemporaryDirectory() as td:
            log = os.path.join(td, "x264")
            run(["ffmpeg", "-y", "-v", "error", "-i", a.inp, "-filter_complex", vfilter(p["w"], p["h"], a.fit, fps), "-map", "[v]",
                 *venc, "-fps_mode", "cfr", "-r", str(fps), "-b:v", str(vbps), "-pass", "1",
                 "-passlogfile", log, "-an", "-f", "mp4", os.devnull])
            run(["ffmpeg", "-y", "-v", "error", *inputs, *common, *amap, *venc, "-b:v", str(vbps),
                 "-maxrate", str(int(vbps * 1.5)), "-bufsize", str(vbps * 2), "-pass", "2", "-passlogfile", log, *tail, a.out])
    else:
        run(["ffmpeg", "-y", "-v", "error", *inputs, *common, *amap, *venc, "-crf", str(p["crf"]),
             "-maxrate", p["maxrate"], "-bufsize", p["bufsize"], *tail, a.out])
    size = os.path.getsize(a.out) / 1048576
    print(json.dumps({"out": a.out, "preset": a.preset, "size": f"{p['w']}x{p['h']}", "fps": fps,
                      "duration_s": round(dur, 3), "mb": round(size, 2), "audio": bool(amap)}))


if __name__ == "__main__":
    main()
