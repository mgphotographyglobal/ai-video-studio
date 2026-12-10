#!/usr/bin/env python3
"""Automatic video trimming with FFmpeg.

  Scripts/trim.py IN OUT --start 00:00:05 --end 00:00:20   # exact cut (re-encoded, frame-accurate)
  Scripts/trim.py IN OUT --silence [--noise -35] [--min-silence 0.6] [--pad 0.15]
        # removes silent gaps (talking-head / speech / vows / speeches)
  Scripts/trim.py IN OUTDIR --scenes [--threshold 0.3]
        # splits footage into one file per detected shot (for picking b-roll)
"""
import argparse
import os
import re
import subprocess
import sys

X264 = ["-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
AAC = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000"]


def run(cmd, capture=False):
    r = subprocess.run(cmd, stderr=subprocess.PIPE if capture else None, text=True)
    if r.returncode:
        sys.exit(f"ffmpeg failed: {' '.join(cmd[:6])}...\n{(r.stderr or '')[-1500:]}")
    return r.stderr or ""


def duration(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                   "-of", "csv=p=0", path], text=True)
    return float(out.strip())


def has_audio(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "a",
                                   "-show_entries", "stream=index", "-of", "csv=p=0", path], text=True)
    return bool(out.strip())


def cut(a):
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", a.input]
    if a.start:
        cmd += ["-ss", a.start]
    if a.end:
        cmd += ["-to", a.end]
    run(cmd + X264 + AAC + [a.output])


def silence(a):
    log = run(["ffmpeg", "-hide_banner", "-i", a.input, "-af",
               f"silencedetect=noise={a.noise}dB:d={a.min_silence}", "-f", "null", "-"], capture=True)
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    total = duration(a.input)
    keep, cursor = [], 0.0
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else total
        if s - cursor > 0.05:
            keep.append((max(0, cursor - a.pad), min(total, s + a.pad)))
        cursor = e
    if total - cursor > 0.05:
        keep.append((max(0, cursor - a.pad), total))
    if not keep:
        sys.exit("everything is silent at this threshold; try --noise -45")
    removed = total - sum(e - s for s, e in keep)
    print(f"{len(starts)} silences found, keeping {len(keep)} segments, removing {removed:.1f}s of {total:.1f}s")
    audio = has_audio(a.input)
    parts, labels = [], []
    for i, (s, e) in enumerate(keep):
        parts.append(f"[0:v]trim={s:.3f}:{e:.3f},setpts=PTS-STARTPTS[v{i}]")
        labels.append(f"[v{i}]")
        if audio:
            parts.append(f"[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,"
                         f"afade=t=out:st={max(0, e - s - 0.02):.3f}:d=0.02[a{i}]")
            labels.append(f"[a{i}]")
    n = len(keep)
    parts.append("".join(labels) + f"concat=n={n}:v=1:a={1 if audio else 0}" + ("[v][a]" if audio else "[v]"))
    script = os.path.splitext(a.output)[0] + ".filter.txt"
    open(script, "w").write(";\n".join(parts))
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", a.input, "-filter_complex_script", script, "-map", "[v]"]
    if audio:
        cmd += ["-map", "[a]"] + AAC
    run(cmd + X264 + [a.output])
    os.remove(script)


def scenes(a):
    os.makedirs(a.output, exist_ok=True)
    log = run(["ffmpeg", "-hide_banner", "-i", a.input, "-vf",
               f"select='gt(scene,{a.threshold})',showinfo", "-f", "null", "-"], capture=True)
    cuts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", log)]
    total = duration(a.input)
    bounds = [0.0] + [c for c in cuts if c > 0.3] + [total]
    base = os.path.splitext(os.path.basename(a.input))[0]
    for i in range(len(bounds) - 1):
        s, e = bounds[i], bounds[i + 1]
        if e - s < 0.3:
            continue
        out = os.path.join(a.output, f"{base}_shot{i + 1:03d}.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s:.3f}", "-to", f"{e:.3f}", "-i", a.input] + X264 + AAC + [out])
        print(f"{out}  {s:7.2f}s -> {e:7.2f}s")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--start")
    ap.add_argument("--end")
    ap.add_argument("--silence", action="store_true")
    ap.add_argument("--noise", type=float, default=-35)
    ap.add_argument("--min-silence", type=float, default=0.6)
    ap.add_argument("--pad", type=float, default=0.15)
    ap.add_argument("--scenes", action="store_true")
    ap.add_argument("--threshold", type=float, default=0.3)
    a = ap.parse_args()
    if a.scenes:
        scenes(a)
    elif a.silence:
        silence(a)
    elif a.start or a.end:
        cut(a)
    else:
        ap.error("choose --start/--end, --silence or --scenes")
    print("done")


if __name__ == "__main__":
    main()
