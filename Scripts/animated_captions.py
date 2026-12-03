#!/usr/bin/env python3
"""Whisper word-timestamp JSON -> animated ASS captions (word-by-word highlight).

Each caption group shows 2-4 words; the word being spoken turns cyan and pops
(scale 112% -> 100%), the group fades in. Works for Tamil and English (pass the
right --font). Burn with:  ffmpeg -i in.mp4 -vf "ass=captions.ass" out.mp4
"""
import argparse
import json


def ass_time(t: float) -> str:
    t = max(t, 0.0)
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def hex_to_ass(hex_color: str) -> str:
    h = hex_color.lstrip("#")
    r, g, b = h[0:2], h[2:4], h[4:6]
    return f"&H00{b}{g}{r}".upper()


def groups(words, max_words, max_gap):
    cur = []
    for w in words:
        if cur and (len(cur) >= max_words or w["start"] - cur[-1]["end"] > max_gap
                    or cur[-1]["word"].strip()[-1:] in ".?!,।"):
            yield cur
            cur = []
        cur.append(w)
    if cur:
        yield cur


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("json_in")
    ap.add_argument("ass_out")
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--height", type=int, default=1920)
    ap.add_argument("--font", default="Noto Sans")
    ap.add_argument("--accent", default="#06B6D4")
    ap.add_argument("--ink", default="#FFFFFF")
    ap.add_argument("--outline", default="#080F20")
    ap.add_argument("--max-words", type=int, default=3)
    ap.add_argument("--position", choices=["bottom", "middle"], default="bottom")
    a = ap.parse_args()

    data = json.load(open(a.json_in, encoding="utf-8"))
    words = [w for seg in data.get("segments", []) for w in seg.get("words", []) if w.get("word", "").strip()]
    if not words:  # no word timestamps: fall back to segments
        words = [{"word": s["text"], "start": s["start"], "end": s["end"]} for s in data.get("segments", [])]

    W, H = a.width, a.height
    size = round(min(W, H) * 0.075)
    margin_v = round(H * (0.33 if a.position == "middle" else 0.2))
    ink, acc, ol = hex_to_ass(a.ink), hex_to_ass(a.accent), hex_to_ass(a.outline)
    out = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}",
        "WrapStyle: 0", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Cap,{a.font},{size},{ink},{acc},{ol},&H80000000,-1,0,0,0,100,100,0,0,1,"
        f"{max(2, size // 12)},{max(1, size // 30)},2,{round(W * 0.1)},{round(W * 0.1)},{margin_v},1",
        "", "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    for g in groups(words, a.max_words, 0.6):
        g_start, g_end = g[0]["start"], g[-1]["end"] + 0.15
        for i, w in enumerate(g):
            # one event per active word: the whole group visible, active word highlighted
            s = w["start"] if i else g_start
            e = g[i + 1]["start"] if i + 1 < len(g) else g_end
            parts = []
            for j, x in enumerate(g):
                t = x["word"].strip().replace("{", "(").replace("}", ")")
                if j == i:
                    parts.append(f"{{\\c{acc}\\fscx112\\fscy112\\t(0,120,\\fscx100\\fscy100)}}{t}{{\\c{ink}\\fscx100\\fscy100}}")
                else:
                    parts.append(t)
            fade = "{\\fad(120,0)}" if i == 0 else ""
            out.append(f"Dialogue: 0,{ass_time(s)},{ass_time(e)},Cap,,0,0,0,,{fade}{' '.join(parts)}")
    open(a.ass_out, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(f"wrote {a.ass_out} ({len(words)} words)")


if __name__ == "__main__":
    main()
