#!/usr/bin/env python3
"""Fast CPU transcription with word timestamps (faster-whisper, int8).

  python Scripts/transcribe.py in.(mp4|wav|mp3) --lang ta|en [--model small|medium|large-v3] [--translate]
         [--srt out.srt] [--json words.json] [--max-chars 32] [--start 14.2 --end 21.4]

- --srt: caption-ready cues (split on pauses / max chars / 2 lines), times relative to --start when given
- --json: word list [{word,start,end,prob}] for HyperFrames captions or ASS karaoke
For Tamil client deliverables use --model medium or large-v3 and have a Tamil speaker proofread.
"""
import argparse, json, os, subprocess, sys, tempfile


def fmt(t):
    t = max(0.0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")


def cues_from_words(words, max_chars=32, max_gap=0.6, max_dur=3.2):
    cues, cur = [], []
    for w in words:
        text = " ".join(x["word"] for x in cur + [w])
        if cur and (w["start"] - cur[-1]["end"] > max_gap or len(text) > max_chars * 2 or w["end"] - cur[0]["start"] > max_dur):
            cues.append(cur); cur = []
        cur.append(w)
    if cur:
        cues.append(cur)
    out = []
    for c in cues:
        text = " ".join(x["word"] for x in c)
        if len(text) > max_chars and len(text.split()) > 1:  # break into two balanced lines at a word boundary
            ws = text.split(); best = min(range(1, len(ws)), key=lambda k: abs(len(" ".join(ws[:k])) - len(" ".join(ws[k:]))))
            text = " ".join(ws[:best]) + "\n" + " ".join(ws[best:])
        out.append({"start": c[0]["start"], "end": max(c[-1]["end"], c[0]["start"] + 0.8), "text": text})
    for a, b in zip(out, out[1:]):  # no overlaps
        a["end"] = min(a["end"], b["start"] - 0.02)
    return out


def speech_spans(wav, noise_db=-35, min_sil=0.15):
    """Speech intervals from FFmpeg silencedetect (language-independent timing)."""
    import re
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", wav, "-af", f"silencedetect=noise={noise_db}dB:d={min_sil}",
                        "-f", "null", "-"], capture_output=True, text=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav],
                               capture_output=True, text=True).stdout)
    sil = list(zip([float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)],
                   [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)] + [dur]))
    spans, t = [], 0.0
    for a, b in sil:
        if a > t + 0.05: spans.append((t, a))
        t = b
    if t < dur - 0.05: spans.append((t, dur))
    return spans or [(0.0, dur)]


def _norm(x):
    import re
    return re.sub(r"[^\w]", "", x.lower())


def script_cues(words, script, spans):
    """Approved script lines -> cues. Lines whose words are recognised are anchored to those word times; the others are
    spread over the remaining speech (silencedetect spans) in proportion to their length."""
    lines = [l.strip() for l in script.splitlines() if l.strip()]
    if not lines:
        return []
    toks = [_norm(w["word"]) for w in words]
    anchors, k = {}, 0
    for i, l in enumerate(lines):
        lt = [_norm(t) for t in l.replace("|", " ").replace("-", " ").split() if _norm(t)]
        hits, j = [], k
        for t in lt:
            m = next((q for q in range(j, min(len(toks), j + 6)) if toks[q] and (toks[q] in t or t in toks[q])), None)
            if m is not None:
                hits.append(m); j = m + 1
        if lt and len(hits) >= max(1, round(0.6 * len(lt))):
            anchors[i] = (words[hits[0]]["start"], words[hits[-1]]["end"]); k = hits[-1] + 1
    def speech_between(a, b):
        return [(max(a, s), min(b, e)) for s, e in spans if min(b, e) > max(a, s)]
    def place(seg_lines, a, b):
        sp = speech_between(a, b) or [(a, b)]
        talk = sum(e - s for s, e in sp); total = sum(len(lines[i]) for i in seg_lines) or 1; acc = 0; res = {}
        def at(frac):
            need = frac * talk
            for s, e in sp:
                if need <= e - s + 1e-9: return s + need
                need -= e - s
            return sp[-1][1]
        for i in seg_lines:
            a0 = at(acc / total); acc += len(lines[i]); res[i] = (a0, at(acc / total))
        return res
    times, i = dict(anchors), 0
    end_all = spans[-1][1]
    while i < len(lines):
        if i in anchors: i += 1; continue
        j = i
        while j < len(lines) and j not in anchors: j += 1
        a = anchors[i - 1][1] if i - 1 in anchors else (spans[0][0] if i == 0 else times[i - 1][1])
        b = anchors[j][0] if j in anchors else end_all
        times.update(place(list(range(i, j)), a, b)); i = j
    out = [{"start": times[i][0], "end": max(times[i][1], times[i][0] + 0.8), "text": lines[i].replace(" | ", "\n"),
            "anchored": i in anchors} for i in range(len(lines))]
    for x, y in zip(out, out[1:]):
        x["end"] = min(x["end"], y["start"] - 0.02)
    return out


def snap_to_speech(cues, spans, max_shift=1.5):
    """Whisper word starts often begin inside the preceding silence; move each cue start to the speech onset."""
    for c in cues:
        nxt = next((sp for sp in spans if sp[1] > c["start"]), None)
        if nxt and c["start"] < nxt[0] and nxt[0] - c["start"] <= max_shift and nxt[0] < c["end"] - 0.3:
            c["start"] = nxt[0]
    return cues


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inp"); ap.add_argument("--lang"); ap.add_argument("--model", help="default: medium for ta, small otherwise")
    ap.add_argument("--translate", action="store_true"); ap.add_argument("--srt"); ap.add_argument("--json")
    ap.add_argument("--max-chars", type=int, default=32)
    ap.add_argument("--start", type=float, default=0.0); ap.add_argument("--end", type=float)
    ap.add_argument("--prompt", help="initial prompt with product names / spellings")
    ap.add_argument("--script", help="approved script (one caption line per text line): text comes from the script, "
                    "timing from the recognised speech — use for client captions, esp. Tamil with English product names")
    a = ap.parse_args()
    from faster_whisper import WhisperModel
    with tempfile.TemporaryDirectory() as td:
        wav = os.path.join(td, "a.wav")
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(a.start)] + (["-to", str(a.end)] if a.end else []) + \
              ["-i", a.inp, "-vn", "-ac", "1", "-ar", "16000", wav]
        if subprocess.run(cmd).returncode:
            sys.exit("ffmpeg could not read the input")
        import numpy as np, soundfile as sf
        audio = sf.read(wav, dtype="float32")[0]  # decode via FFmpeg, not PyAV (faster-whisper 1.2.1 vs av 19 API drift)
        model = WhisperModel(a.model or ("medium" if a.lang == "ta" else "small"), device="cpu", compute_type="int8")
        segs, info = model.transcribe(audio, language=a.lang, task="translate" if a.translate else "transcribe",
                                      word_timestamps=True, vad_filter=False, beam_size=5,
                                      # Tamil compresses "badly" -> relax the gate a little (None lets loops through)
                                      compression_ratio_threshold=3.0 if a.lang == "ta" else 2.4,
                                      condition_on_previous_text=False, no_repeat_ngram_size=3, repetition_penalty=1.1,
                                      initial_prompt=a.prompt)
        spans = speech_spans(wav)
        words, text = [], []
        for s in segs:
            text.append(s.text.strip())
            for w in s.words or []:
                words.append({"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3), "prob": round(w.probability, 3)})
    print(f"language {info.language} ({info.language_probability:.2f}), {len(words)} words", file=sys.stderr)
    print(" ".join(text))
    if a.json:
        json.dump({"language": info.language, "text": " ".join(text), "words": words}, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if a.srt:
        cues = script_cues(words, open(a.script, encoding="utf-8").read(), spans) if a.script else cues_from_words(words, a.max_chars)
        cues = snap_to_speech(cues, spans)
        with open(a.srt, "w", encoding="utf-8") as f:
            for k, c in enumerate(cues, 1):
                f.write(f"{k}\n{fmt(c['start'])} --> {fmt(c['end'])}\n{c['text']}\n\n")
        print(f"wrote {a.srt} ({len(cues)} cues)", file=sys.stderr)


if __name__ == "__main__":
    main()
