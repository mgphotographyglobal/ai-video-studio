#!/usr/bin/env python3
"""Reference video analysis (use only media you own or are authorised to use).

Measures what makes a reference edit work so a new video can follow its rhythm
and look — it never copies the footage:
  - shot cuts, shot lengths and pacing (cuts per minute)
  - a contact sheet of one frame per shot
  - average colour palette per shot (for grading targets)
  - loudness (LUFS) and silence
  - optional transcript (Whisper) of any speech

  Scripts/analyze_reference.py Input/reference.mp4 [--threshold 0.3] [--transcribe --lang en]
Writes Output/analysis/<name>/report.md + contact-sheet.jpg + palette.png
"""
import argparse
import json
import os
import re
import statistics
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"failed: {' '.join(cmd[:6])}\n{r.stderr[-1500:]}")
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--threshold", type=float, default=0.3)
    ap.add_argument("--transcribe", action="store_true")
    ap.add_argument("--lang", default=None)
    a = ap.parse_args()
    name = os.path.splitext(os.path.basename(a.video))[0]
    out = os.path.join(ROOT, "Output", "analysis", name)
    os.makedirs(out, exist_ok=True)

    info = json.loads(run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", a.video]).stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    dur = float(info["format"]["duration"])
    fps = v.get("r_frame_rate", "0/1")

    log = run(["ffmpeg", "-hide_banner", "-i", a.video, "-vf", f"select='gt(scene,{a.threshold})',showinfo",
               "-an", "-f", "null", "-"]).stderr
    cuts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", log)]
    bounds = [0.0] + cuts + [dur]
    shots = [(bounds[i], bounds[i + 1]) for i in range(len(bounds) - 1) if bounds[i + 1] - bounds[i] > 0.05]
    lens = [e - s for s, e in shots]

    # one frame per shot (middle), tiled
    mids = [(s + e) / 2 for s, e in shots][:48]
    sel = "+".join(f"between(t,{m - 0.02:.3f},{m + 0.04:.3f})" for m in mids) or "eq(n,0)"
    cols = 6
    rows = max(1, (len(mids) + cols - 1) // cols)
    run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vf",
         f"select='{sel}',scale=320:-2,tile={cols}x{rows}:padding=4:color=0x080F20", "-frames:v", "1", "-vsync", "vfr",
         os.path.join(out, "contact-sheet.jpg")])
    # palette of the whole video
    run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vf", "fps=1,scale=160:-2,palettegen=max_colors=8:stats_mode=full",
         os.path.join(out, "palette.png")])

    lufs = "n/a"
    if any(s["codec_type"] == "audio" for s in info["streams"]):
        e = run(["ffmpeg", "-hide_banner", "-i", a.video, "-af", "ebur128", "-f", "null", "-"]).stderr
        m = re.findall(r"I:\s+(-?[\d.]+) LUFS", e)
        lufs = f"{m[-1]} LUFS" if m else "n/a"

    transcript = ""
    if a.transcribe:
        cmd = ["whisper", a.video, "--model", "small", "--output_dir", out, "--output_format", "srt", "--fp16", "False"]
        if a.lang:
            cmd += ["--language", a.lang]
        run(cmd)
        transcript = f"\nTranscript: `{name}.srt`\n"

    cpm = len(cuts) / dur * 60 if dur else 0
    md = [f"# Reference analysis: {name}", "",
          f"- Resolution: {v['width']}x{v['height']} @ {fps} fps, duration {dur:.2f}s",
          f"- Shots: {len(shots)}  |  cuts per minute: {cpm:.1f}",
          f"- Shot length: avg {statistics.mean(lens):.2f}s, median {statistics.median(lens):.2f}s, "
          f"min {min(lens):.2f}s, max {max(lens):.2f}s",
          f"- Integrated loudness: {lufs}", transcript,
          "## Shot list", "", "| # | start | end | length |", "|---|---|---|---|"]
    md += [f"| {i + 1} | {s:.2f} | {e:.2f} | {e - s:.2f} |" for i, (s, e) in enumerate(shots)]
    md += ["", "![contact sheet](contact-sheet.jpg)", "", "![palette](palette.png)", "",
           "Use this as a rhythm/look brief only: rebuild with your own footage, music and design."]
    open(os.path.join(out, "report.md"), "w").write("\n".join(md) + "\n")
    print(f"{len(shots)} shots, {cpm:.1f} cuts/min, avg shot {statistics.mean(lens):.2f}s, loudness {lufs}")
    print(f"report: {os.path.join(out, 'report.md')}")


if __name__ == "__main__":
    main()
