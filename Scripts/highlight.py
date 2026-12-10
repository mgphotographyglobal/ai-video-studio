#!/usr/bin/env python3
"""Wedding / event highlight builder (FFmpeg).

Takes a folder of clips and/or photos, picks the liveliest window of each clip,
grades, joins everything with rotating cinematic transitions, adds optional
opening/closing titles and background music, and normalises loudness.

  Scripts/highlight.py Input/aanya-rohan --out Output/aanya-rohan-highlight.mp4 \
      --duration 60 --aspect 16:9 --look warm-wedding \
      --music Music/licensed-track.mp3 --title "Aanya & Rohan" --subtitle "12.02.2026"

Options: --aspect 16:9|9:16|1:1|4:5  --res 1080|4k  --fps 30  --transition 0.6
         --look natural|cinematic|warm-wedding|bright-airy|moody|bw|none
Order: files are used in name order (prefix 01_, 02_ ... to control the story).
"""
import argparse
import glob
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
VIDEO_EXT = (".mp4", ".mov", ".m4v", ".mkv", ".avi", ".mts", ".webm")
IMAGE_EXT = (".jpg", ".jpeg", ".png", ".webp", ".heic")
LOOKS = {
    "natural": "eq=contrast=1.05:saturation=1.08",
    "cinematic": "curves=master='0/0.04 0.25/0.20 0.5/0.5 0.75/0.80 1/0.96',colorbalance=rs=-0.06:bs=0.08:rh=0.06:bh=-0.06,eq=saturation=0.9",
    "warm-wedding": "colortemperature=temperature=5200:mix=0.6,curves=master='0/0.05 0.5/0.53 1/0.97',eq=saturation=1.06:contrast=1.03",
    "bright-airy": "curves=master='0/0.08 0.5/0.58 1/1',eq=saturation=0.92:brightness=0.02",
    "moody": "curves=master='0/0 0.3/0.22 0.7/0.70 1/0.90',eq=saturation=0.78:contrast=1.1",
    "bw": "hue=s=0,eq=contrast=1.1",
    "none": "null",
}
TRANSITIONS = ["fade", "smoothleft", "circleopen", "dissolve", "slideup", "fadeblack", "radial", "smoothup", "zoomin", "wipeleft"]
SIZES = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080), "4:5": (1080, 1350)}


def sh(cmd, capture=False):
    r = subprocess.run(cmd, capture_output=capture, text=True)
    if r.returncode:
        sys.exit(f"command failed: {' '.join(cmd[:8])}\n{(r.stderr or '')[-2000:]}")
    return r


def probe_duration(p):
    return float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], True).stdout)


def best_window(path, length):
    """Pick the window with the most visual activity (scene-change energy)."""
    dur = probe_duration(path)
    if dur <= length + 0.2:
        return 0.0, dur
    r = sh(["ffmpeg", "-hide_banner", "-i", path, "-vf", "fps=4,scale=160:-2,select='gte(scene,0)',metadata=print",
            "-an", "-f", "null", "-"], True)
    times = [float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]
    scores = [float(x) for x in re.findall(r"lavfi.scene_score=([\d.]+)", r.stderr)]
    best, best_s = 0.0, -1.0
    step = 0.5
    t = min(0.5, dur - length)  # skip the shaky first frames
    while t + length <= dur - 0.2:
        s = sum(sc for tt, sc in zip(times, scores) if t <= tt < t + length)
        # prefer moderate motion over chaotic cuts: penalise spikes
        s -= 2 * sum(1 for tt, sc in zip(times, scores) if t <= tt < t + length and sc > 0.4)
        if s > best_s:
            best, best_s = t, s
        t += step
    return best, length


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--out", required=True)
    ap.add_argument("--duration", type=float, default=60)
    ap.add_argument("--aspect", default="16:9", choices=SIZES)
    ap.add_argument("--res", default="1080")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--transition", type=float, default=0.6)
    ap.add_argument("--look", default="warm-wedding", choices=LOOKS)
    ap.add_argument("--music")
    ap.add_argument("--music-vol", type=float, default=0.8)
    ap.add_argument("--title")
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--font", default=os.path.join(ROOT, "Fonts", "NotoSans-Bold.ttf"))
    a = ap.parse_args()

    W, H = SIZES[a.aspect]
    if a.res.lower() in ("4k", "uhd", "2160"):
        W, H = W * 2, H * 2
    files = sorted(f for f in glob.glob(os.path.join(a.folder, "*")) if f.lower().endswith(VIDEO_EXT + IMAGE_EXT))
    if not files:
        sys.exit(f"no clips or photos in {a.folder}")
    T = a.transition
    n = len(files)
    seg = max(1.6, min(5.0, (a.duration + T * (n - 1)) / n))
    print(f"{n} sources, ~{seg:.2f}s each, {W}x{H}@{a.fps}, look={a.look}")

    work = os.path.join(os.path.dirname(os.path.abspath(a.out)), ".highlight-work")
    os.makedirs(work, exist_ok=True)
    norm = (f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1,"
            f"fps={a.fps},{LOOKS[a.look]},format=yuv420p")
    parts, lengths = [], []
    for i, f in enumerate(files):
        out = os.path.join(work, f"part{i:03d}.mp4")
        if f.lower().endswith(IMAGE_EXT):
            frames = int(seg * a.fps)
            zin = i % 2 == 0  # alternate push-in / pull-out Ken Burns
            z = f"'min(1+0.12*on/{frames},1.12)'" if zin else f"'max(1.12-0.12*on/{frames},1)'"
            vf = (f"scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2},"
                  f"zoompan=z={z}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={a.fps},"
                  f"{LOOKS[a.look]},format=yuv420p")
            sh(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", f, "-vf", vf, "-frames:v", str(frames),
                "-c:v", "libx264", "-crf", "16", "-preset", "fast", out])
            lengths.append(frames / a.fps)
        else:
            st, ln = best_window(f, seg)
            sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{st:.3f}", "-t", f"{ln:.3f}", "-i", f, "-vf", norm, "-an",
                "-c:v", "libx264", "-crf", "16", "-preset", "fast", out])
            lengths.append(probe_duration(out))
        parts.append(out)
        print(f"  [{i + 1}/{n}] {os.path.basename(f)} -> {lengths[-1]:.2f}s")

    # Chain xfade transitions
    inputs, fc = [], []
    for p in parts:
        inputs += ["-i", p]
    if len(parts) == 1:
        fc.append("[0:v]null[vx]")
    else:
        offset, prev = 0.0, "[0:v]"
        for i in range(1, len(parts)):
            offset += lengths[i - 1] - T
            tr = TRANSITIONS[(i - 1) % len(TRANSITIONS)]
            lbl = f"[x{i}]"
            fc.append(f"{prev}[{i}:v]xfade=transition={tr}:duration={T}:offset={offset:.3f}{lbl}")
            prev = lbl
        fc.append(f"{prev}null[vx]")
    total = sum(lengths) - T * (len(parts) - 1)

    # Titles (drawtext with fade) at the start and end
    font = a.font.replace(":", "\\:")
    fs = int(min(W, H) * 0.085)
    if a.title:
        def txt(s):
            return s.replace("\\", "\\\\").replace("'", "’").replace(":", "\\:").replace("%", "\\%")
        alpha_in = "if(lt(t,0.4),0,if(lt(t,1.2),(t-0.4)/0.8,if(lt(t,3.2),1,if(lt(t,3.8),(3.8-t)/0.6,0))))"
        end0 = total - 3.2
        alpha_out = f"if(lt(t,{end0:.2f}),0,if(lt(t,{end0 + 0.8:.2f}),(t-{end0:.2f})/0.8,1))"
        draws = []
        for alpha in (alpha_in, alpha_out):
            draws.append(f"drawtext=fontfile='{font}':text='{txt(a.title)}':fontsize={fs}:fontcolor=white:"
                         f"shadowcolor=black@0.5:shadowx=2:shadowy=2:x=(w-tw)/2:y=(h-th)/2-{fs // 3}:alpha='{alpha}'")
            if a.subtitle:
                draws.append(f"drawtext=fontfile='{font}':text='{txt(a.subtitle)}':fontsize={fs // 2}:fontcolor=white@0.9:"
                             f"x=(w-tw)/2:y=(h/2)+{fs // 2}:alpha='{alpha}'")
        fc.append("[vx]" + ",".join(draws) + f",fade=t=in:d=0.6,fade=t=out:st={total - 1:.2f}:d=1[v]")
    else:
        fc.append(f"[vx]fade=t=in:d=0.6,fade=t=out:st={total - 1:.2f}:d=1[v]")

    cmd = ["ffmpeg", "-v", "error", "-y"] + inputs
    maps = ["-map", "[v]"]
    if a.music:
        cmd += ["-stream_loop", "-1", "-i", a.music]
        mi = len(parts)
        fc.append(f"[{mi}:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,volume={a.music_vol},afade=t=in:d=1,"
                  f"afade=t=out:st={max(0, total - 2.5):.3f}:d=2.5,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
        maps += ["-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
    script = os.path.join(work, "graph.txt")
    open(script, "w").write(";\n".join(fc))
    cmd += ["-filter_complex_script", script] + maps + [
        "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-r", str(a.fps), "-movflags", "+faststart", "-t", f"{total:.3f}", a.out]
    sh(cmd)
    for p in parts:
        os.remove(p)
    print(f"done: {a.out} ({total:.1f}s, {W}x{H})")


if __name__ == "__main__":
    main()
