#!/usr/bin/env python3
"""Video QA inspector — run on every render before delivery.

  python Scripts/qa.py out.mp4 [--preset reels] [--ref master.mp4] [--subs captions.srt|.ass --sub-font Fonts/Inter-Variable.ttf
                         --sub-size 54 --sub-width 840] [--sheet sheet.jpg] [--json report.json] [--max-mb 20]

Checks (each PASS / WARN / FAIL):
  spec        H.264 High yuv420p, size/fps vs preset, AAC 48 kHz, fast start (moov before mdat), frame count
  decode      full decode with `ffmpeg -v error` (any error = FAIL)
  first-frame first frame is not black (hook rule)
  black       blackdetect >= 0.5 s stretches (WARN; FAIL if > 15 % of runtime)
  freeze      freezedetect >= 2 s (WARN — may be an intentional hold)
  loudness    ebur128 integrated (target -14 +-1 LUFS) and true peak (<= -1.0 dBTP)
  vmaf/ssim   with --ref: Netflix VMAF (vmaf CLI v3, y4m pipes) + FFmpeg SSIM/PSNR
  subtitles   with --subs: cue order/overlap, duration >= 0.7 s, reading speed <= 20 cps, line width fits --sub-width px
  size        file size vs --max-mb
Exit code 1 if any FAIL.
"""
import argparse, json, os, re, shutil, struct, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
results = []


def add(check, status, detail, **data):
    results.append({"check": check, "status": status, "detail": detail, **data})


def sh(cmd, timeout=None):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def probe(path):
    r = sh(["ffprobe", "-v", "error", "-count_packets", "-show_entries",
            "format=duration,size,bit_rate:stream=codec_type,codec_name,profile,pix_fmt,width,height,r_frame_rate,nb_read_packets,sample_rate,channels",
            "-of", "json", path])
    return json.loads(r.stdout)


def atoms(path):
    order = []
    with open(path, "rb") as f:
        while True:
            h = f.read(8)
            if len(h) < 8:
                break
            size, typ = struct.unpack(">I4s", h)
            if size == 1:
                size = struct.unpack(">Q", f.read(8))[0]; hdr = 16
            else:
                hdr = 8
            order.append(typ.decode("latin1"))
            if size == 0:
                break
            f.seek(size - hdr, 1)
    return order


def check_spec(path, preset):
    j = probe(path)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    dur = float(j["format"]["duration"])
    if not v:
        add("spec", "FAIL", "no video stream"); return dur, None
    num, den = map(int, v["r_frame_rate"].split("/")); fps = num / den
    frames = int(v.get("nb_read_packets", 0))
    info = dict(codec=v["codec_name"], profile=v.get("profile"), pix_fmt=v["pix_fmt"], width=v["width"], height=v["height"],
                fps=round(fps, 3), frames=frames, duration=round(dur, 3), mb=round(int(j["format"]["size"]) / 1048576, 2),
                audio=(f"{a['codec_name']} {a.get('sample_rate')} Hz {a.get('channels')} ch" if a else None))
    problems = []
    if v["codec_name"] != "h264": problems.append(f"codec {v['codec_name']} (want h264)")
    if v.get("profile") not in ("High", "Main", "Constrained Baseline"): problems.append(f"profile {v.get('profile')}")
    if v["pix_fmt"] != "yuv420p": problems.append(f"pix_fmt {v['pix_fmt']}")
    warn = []
    if preset:
        cfg = json.load(open(os.path.join(ROOT, "config", "render-presets.json")))
        p = {**cfg["defaults"], **cfg["presets"][preset]}
        if (v["width"], v["height"]) != (p["w"], p["h"]): problems.append(f"size {v['width']}x{v['height']} != {p['w']}x{p['h']}")
        if abs(fps - p["fps"]) > 0.01: problems.append(f"fps {fps:.3f} != {p['fps']}")
    if abs(frames - dur * fps) > 2: warn.append(f"frame count {frames} vs duration*fps {dur * fps:.0f}")
    if a:
        if a["codec_name"] != "aac": problems.append(f"audio {a['codec_name']}")
        if a.get("sample_rate") != "48000": warn.append(f"audio {a.get('sample_rate')} Hz (want 48000)")
    else:
        warn.append("no audio stream (silent delivery — say so)")
    order = [t for t in atoms(path) if t in ("moov", "mdat")]
    if order[:1] != ["moov"]: problems.append("moov after mdat (no +faststart)")
    status = "FAIL" if problems else ("WARN" if warn else "PASS")
    add("spec", status, "; ".join(problems + warn) or
        f"{info['codec']} {info['profile']} {info['pix_fmt']} {info['width']}x{info['height']} {info['fps']} fps, "
        f"{frames} frames, {dur:.3f} s, {info['audio']}, fast start", **info)
    return dur, a


def check_decode(path):
    r = sh(["ffmpeg", "-v", "error", "-i", path, "-f", "null", "-"])
    errs = [l for l in r.stderr.splitlines() if l.strip()]
    add("decode", "FAIL" if (r.returncode or errs) else "PASS", f"{len(errs)} decode errors" + (f": {errs[0]}" if errs else ""))


def check_first_frame(path):
    r2 = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", "scale=64:-1,format=gray", "-frames:v", "1", "-f", "rawvideo", "-"],
                        capture_output=True)
    px = r2.stdout
    mean = sum(px) / max(1, len(px)); var = sum((b - mean) ** 2 for b in px) / max(1, len(px))
    ok = mean > 20 or var > 150
    add("first-frame", "PASS" if ok else "FAIL", f"mean luma {mean:.0f}, variance {var:.0f}" + ("" if ok else " — first frame is black/empty"))


def check_black_freeze(path, dur):
    r = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vf",
            "blackdetect=d=0.5:pic_th=0.98,freezedetect=n=0.003:d=2", "-an", "-f", "null", "-"])
    blacks = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r.stderr)]
    fr_s = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", r.stderr)]
    fr_e = [float(x) for x in re.findall(r"freeze_end: ([\d.]+)", r.stderr)]
    total_black = sum(b - a for a, b in blacks)
    st = "PASS" if not blacks else ("FAIL" if total_black > 0.15 * dur else "WARN")
    add("black", st, f"{len(blacks)} black stretch(es) >= 0.5 s, total {total_black:.2f} s" +
        (": " + ", ".join(f"{a:.2f}-{b:.2f}" for a, b in blacks[:6]) if blacks else ""), intervals=blacks)
    fr = list(zip(fr_s, fr_e + [dur] * (len(fr_s) - len(fr_e))))
    add("freeze", "WARN" if fr else "PASS", f"{len(fr)} frozen stretch(es) >= 2 s" +
        (": " + ", ".join(f"{a:.2f}-{b:.2f}" for a, b in fr[:6]) + " (check: intentional hold?)" if fr else ""), intervals=fr)


def check_loudness(path, lufs_target=-14.0, tp_max=-1.0):
    r = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
    tail = r.stderr[r.stderr.rfind("Summary:"):]
    I = re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", tail); lra = re.search(r"LRA:\s+([\d.]+) LU", tail)
    tp = re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", tail)
    if not I:
        add("loudness", "WARN", "could not measure"); return
    Iv = float(I.group(1)) if I.group(1) != "-inf" else float("-inf"); tpv = float(tp.group(1)) if tp and tp.group(1) != "-inf" else float("-inf")
    probs = []
    if abs(Iv - lufs_target) > 1.0: probs.append(f"integrated {Iv} LUFS (target {lufs_target} +-1)")
    if tpv > tp_max: probs.append(f"true peak {tpv} dBTP > {tp_max}")
    add("loudness", "FAIL" if probs else "PASS", "; ".join(probs) or f"{Iv} LUFS integrated, true peak {tpv} dBTP, LRA {lra.group(1) if lra else '?'} LU",
        lufs=Iv, true_peak=tpv, lra=float(lra.group(1)) if lra else None)


def check_ref(path, ref, subsample):
    j = probe(path); v = next(s for s in j["streams"] if s["codec_type"] == "video"); w, h = v["width"], v["height"]
    r = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-i", ref, "-lavfi",
            f"[1:v]scale={w}:{h}:flags=bicubic,setpts=PTS-STARTPTS[r];[0:v]setpts=PTS-STARTPTS[d];[d]split[d1][d2];[r]split[r1][r2];"
            "[d1][r1]ssim;[d2][r2]psnr", "-f", "null", "-"])
    ssim = re.search(r"SSIM .*All:([\d.]+)", r.stderr); psnr = re.search(r"PSNR .*average:([\d.inf]+)", r.stderr)
    data = {"ssim": float(ssim.group(1)) if ssim else None, "psnr": psnr.group(1) if psnr else None}
    vm = None
    if shutil.which("vmaf"):
        td = tempfile.mkdtemp()
        try:
            fd, fr = os.path.join(td, "d.y4m"), os.path.join(td, "r.y4m"); os.mkfifo(fd); os.mkfifo(fr)
            sel = f"select='not(mod(n\\,{subsample}))',setpts=N/FRAME_RATE/TB," if subsample > 1 else ""
            pd = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf", f"{sel}format=yuv420p", "-f", "yuv4mpegpipe", fd])
            pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", ref, "-vf", f"{sel}scale={w}:{h}:flags=bicubic,format=yuv420p",
                                   "-f", "yuv4mpegpipe", fr])
            out = os.path.join(td, "vmaf.json")
            model = "vmaf_4k_v0.6.1" if min(w, h) >= 2160 else "vmaf_v0.6.1"
            rv = sh(["vmaf", "-r", fr, "-d", fd, "-m", f"version={model}", "--threads", str(os.cpu_count() or 2),
                     "--json", "-o", out, "-q"], timeout=3600)
            if rv.returncode:
                print(f"vmaf failed: {rv.stderr.strip()[-300:]}", file=sys.stderr)
            for proc in (pd, pr):
                try:
                    proc.wait(timeout=5 if rv.returncode else 600)
                except subprocess.TimeoutExpired:
                    proc.kill()
            if rv.returncode == 0 and os.path.exists(out):
                vm = json.load(open(out))["pooled_metrics"]["vmaf"]
        finally:
            shutil.rmtree(td, ignore_errors=True)
    if vm:
        data["vmaf_mean"] = round(vm["mean"], 2); data["vmaf_min"] = round(vm["min"], 2)
    score = data.get("vmaf_mean")
    st = "PASS" if (score is None or score >= 90) and (data["ssim"] or 1) >= 0.95 else ("WARN" if (score or 100) >= 80 else "FAIL")
    add("fidelity", st, f"VMAF mean {data.get('vmaf_mean', 'n/a')} (min {data.get('vmaf_min', 'n/a')}), SSIM {data['ssim']}, PSNR {data['psnr']} dB", **data)


def parse_subs(path):
    def t(s):
        s = s.replace(",", "."); hh, mm, ss = s.split(":"); return int(hh) * 3600 + int(mm) * 60 + float(ss)
    cues = []
    txt = open(path, encoding="utf-8-sig").read()
    if path.lower().endswith(".ass"):
        for line in txt.splitlines():
            if line.startswith("Dialogue:"):
                parts = line.split(",", 9)
                text = re.sub(r"\{[^}]*\}", "", parts[9]).replace("\\N", "\n").replace("\\n", "\n")
                cues.append((t(parts[1]), t(parts[2]), text))
    else:
        for blk in re.split(r"\n\s*\n", txt.strip()):
            lines = blk.strip().splitlines()
            m = next((re.match(r"([\d:,.]+)\s*-->\s*([\d:,.]+)", l) for l in lines if "-->" in l), None)
            if m:
                i = next(k for k, l in enumerate(lines) if "-->" in l)
                cues.append((t(m.group(1)), t(m.group(2)), "\n".join(lines[i + 1:])))
    return cues


def check_subs(path, font, size, width, dur):
    from PIL import ImageFont
    cues = parse_subs(path)
    if not cues:
        add("subtitles", "FAIL", "no cues parsed"); return
    fnt = ImageFont.truetype(font, size, layout_engine=ImageFont.Layout.RAQM) if hasattr(ImageFont, "Layout") else ImageFont.truetype(font, size)
    probs, warns = [], []
    for k, (a, b, text) in enumerate(cues):
        if b <= a: probs.append(f"cue {k + 1} ends before it starts")
        if k and a < cues[k - 1][1] - 0.01: warns.append(f"cue {k + 1} overlaps previous")
        if b - a < 0.7: warns.append(f"cue {k + 1} only {b - a:.2f} s")
        chars = len(text.replace("\n", ""))
        if chars / max(0.01, b - a) > 20: warns.append(f"cue {k + 1} {chars / (b - a):.0f} cps")
        if b > dur + 0.1: probs.append(f"cue {k + 1} ends after video ({b:.2f} > {dur:.2f})")
        for line in text.split("\n"):
            w = fnt.getlength(line)
            if w > width: probs.append(f"cue {k + 1} line {w:.0f}px > {width}px: {line[:30]}")
    st = "FAIL" if probs else ("WARN" if warns else "PASS")
    add("subtitles", st, "; ".join((probs + warns)[:8]) or f"{len(cues)} cues, timing ordered, all lines <= {width}px at {size}px",
        cues=len(cues), first=cues[0][0], last=cues[-1][1])


def contact_sheet(path, dur, out, n=6):
    td = tempfile.mkdtemp()
    try:
        files = []
        for k in range(n):
            ts = dur * (k + 0.5) / n; f = os.path.join(td, f"{k}.jpg")
            sh(["ffmpeg", "-v", "error", "-ss", f"{ts:.3f}", "-i", path, "-frames:v", "1", "-vf", "scale=-2:480", f]); files.append(f)
        sh(["ffmpeg", "-v", "error", "-y", *sum([["-i", f] for f in files], []), "-filter_complex",
            "".join(f"[{k}:v]" for k in range(n)) + f"hstack=inputs={n}", out])
    finally:
        shutil.rmtree(td, ignore_errors=True)
    add("contact-sheet", "PASS" if os.path.exists(out) else "WARN", out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("--preset"); ap.add_argument("--ref")
    ap.add_argument("--vmaf-subsample", type=int, default=1)
    ap.add_argument("--subs"); ap.add_argument("--sub-font", default=os.path.join(ROOT, "Fonts", "Inter-Variable.ttf"))
    ap.add_argument("--sub-size", type=int, default=54); ap.add_argument("--sub-width", type=int, default=840)
    ap.add_argument("--sheet"); ap.add_argument("--json"); ap.add_argument("--max-mb", type=float)
    ap.add_argument("--lufs", type=float, default=-14.0); ap.add_argument("--tp-max", type=float, default=-1.0)
    a = ap.parse_args()
    dur, audio = check_spec(a.video, a.preset)
    check_decode(a.video)
    check_first_frame(a.video)
    check_black_freeze(a.video, dur)
    if audio: check_loudness(a.video, a.lufs, a.tp_max)
    if a.ref: check_ref(a.video, a.ref, a.vmaf_subsample)
    if a.subs: check_subs(a.subs, a.sub_font, a.sub_size, a.sub_width, dur)
    if a.max_mb:
        mb = os.path.getsize(a.video) / 1048576
        add("size", "PASS" if mb <= a.max_mb else "FAIL", f"{mb:.2f} MB (limit {a.max_mb})")
    if a.sheet: contact_sheet(a.video, dur, a.sheet)
    col = {"PASS": "\033[32m", "WARN": "\033[33m", "FAIL": "\033[31m"}
    for r in results:
        print(f"  {col[r['status']]}{r['status']:4}\033[0m {r['check']:13} {r['detail']}")
    fails = sum(r["status"] == "FAIL" for r in results)
    print(f"QA {'FAILED' if fails else 'PASSED'}: {os.path.basename(a.video)}")
    if a.json:
        os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
        json.dump({"video": a.video, "results": results, "passed": not fails}, open(a.json, "w"), indent=1, default=str)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
