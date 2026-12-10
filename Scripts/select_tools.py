#!/usr/bin/env python3
"""Pick the cheapest tool chain that does the job well, from a plain-language brief.

  python Scripts/select_tools.py "30 second Tamil reel for SevenOS Gallery with app screen recording and subtitles"
  python Scripts/select_tools.py --json "logo animation 4k landscape"

Principles: local + free first; one renderer per video (HyperFrames default, Remotion when the brief is data/React
driven or Remotion is named, Blender only for real 3D geometry); FFmpeg for anything that is plain editing;
paid generative AI only as a dry-run plan for owner approval.
"""
import json, re, sys

RULES = [
    # (pattern, step, tool, command hint)
    (r"\b(logo|intro|outro|reveal)\b", "logo animation", "HyperFrames logo-reveal template",
     "Scripts/new-project.sh <name> --template logo-reveal --format <fmt>"),
    (r"\b(3d|three|blender|rotate|product shot|orbit)\b", "3D", "Three.js in HyperFrames (Blender only for true modelled scenes)",
     "skill: 3d-animation-designer"),
    (r"\b(remotion|react|data[- ]driven|batch|personali[sz]ed|template.*many)\b", "renderer", "Remotion",
     "skill: remotion-best-practices; npx remotion render"),
    (r"\b(screen ?record\w*|app demo|saas|website|walkthrough|product demo|ui)\b", "screen capture", "Playwright (Scripts/record_web.mjs)",
     "node Scripts/record_web.mjs <url> out.mp4 --device 'iPhone 15 Pro'"),
    (r"\b(wedding|highlight|event)\b", "footage edit", "Scripts/highlight.py (FFmpeg, scene detect, xfade, grade)",
     "Scripts/highlight.py Input/<event> --look warm-wedding"),
    (r"\b(trim|cut|silence|pauses|jump ?cut)\b", "cutting", "auto-editor / Scripts/trim.py", "Scripts/trim.py in out --silence"),
    (r"\b(scene|shots?|split)\b", "shot detection", "PySceneDetect", "scenedetect -i in.mp4 detect-adaptive list-scenes"),
    (r"\b(grade|colou?r|lut|cinematic look)\b", "grade", "FFmpeg grade.sh", "Scripts/grade.sh in out --look cinematic --compare"),
    (r"\b(tamil|தமிழ்)\b", "Tamil", "Noto Sans Tamil + HarfBuzz (browser/libass); Whisper --model medium for ta",
     "skill: tamil-typography-specialist"),
    (r"\b(subtitles?|captions?|srt)\b", "captions", "faster-whisper (word timestamps) -> SRT/ASS or HyperFrames captions",
     "Scripts/transcribe.py in --lang ta|en --srt out.srt; Scripts/subtitles.sh --burn animated"),
    (r"\b(translate|english version)\b", "translation", "Whisper translate (ta->en); human proofread", "Scripts/subtitles.sh --translate"),
    (r"\b(music|sound|sfx|voice|vo|voice-?over|audio)\b", "audio", "Scripts/mix-audio.sh (ducking, -14 LUFS); denoise.sh",
     "Scripts/mix-audio.sh video out --music Music/x.mp3 --voice vo.wav"),
    (r"\b(background removal|cut ?out|remove background|green ?screen)\b", "cutout", "rembg (isnet) / MediaPipe selfie seg",
     "rembg i in.jpg out.png -m isnet-general-use"),
    (r"\b(reference|like this video|analy[sz]e)\b", "reference", "Scripts/analyze_reference.py", "Scripts/analyze_reference.py Input/ref.mp4"),
    (r"\b(ai video|generate (a )?video|veo|kling|runway|sora|higgsfield|heygen|avatar|realistic footage)\b", "generative AI",
     "DRY-RUN plan only (paid / GPU) — owner approval required", "Scripts/integrations/genai_adapter.py plan --provider <p>"),
]
FORMATS = [
    (r"\b(reel|reels|shorts?|tiktok|story|stories|vertical|9:16|portrait|whatsapp)\b", "reels", "1080x1920"),
    (r"\b(4:5|feed)\b", "feed45", "1080x1350"),
    (r"\b(square|1:1)\b", "square", "1080x1080"),
    (r"\b(youtube|landscape|16:9|website|presentation|film)\b", "landscape", "1920x1080"),
]


def select(brief):
    b = brief.lower()
    steps = [{"step": s, "tool": t, "how": h} for p, s, t, h in RULES if re.search(p, b)]
    fmt = next(((k, sz) for p, k, sz in FORMATS if re.search(p, b)), ("reels", "1080x1920"))
    four_k = bool(re.search(r"\b(4k|uhd|2160)\b", b))
    renderer = "Remotion" if any(s["tool"] == "Remotion" for s in steps) else (
        "FFmpeg only" if steps and all(s["step"] in ("cutting", "grade", "footage edit", "audio", "shot detection") for s in steps)
        else "HyperFrames")
    preset = {"reels": "4k-vertical", "landscape": "4k"}.get(fmt[0], fmt[0]) if four_k else fmt[0]
    secs = re.search(r"(\d+)\s*(s|sec|second)", b)
    return {
        "brief": brief, "renderer": renderer, "format": fmt[1] if not four_k else "4K", "export_preset": preset,
        "duration_s": int(secs.group(1)) if secs else None,
        "steps": steps,
        "always": ["skill: production-workflow-orchestrator (19-step pipeline)", "Assets/brands/<brand>/brand.json",
                   f"Scripts/export.py --preset {preset}", f"Scripts/qa.py --preset {preset} --sheet",
                   "private artifact delivery for owner review (never auto-publish)"],
        "cost": "paid step present — dry-run only" if any(s["step"] == "generative AI" for s in steps) else "free/local",
    }


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--json"]
    if not args:
        sys.exit(__doc__)
    r = select(" ".join(args))
    if "--json" in sys.argv:
        print(json.dumps(r, indent=1, ensure_ascii=False))
    else:
        print(f"renderer: {r['renderer']} | format {r['format']} | export preset {r['export_preset']} | cost: {r['cost']}")
        for s in r["steps"]:
            print(f"  - {s['step']:15} {s['tool']}\n                    {s['how']}")
        print("  always: " + "; ".join(r["always"]))
