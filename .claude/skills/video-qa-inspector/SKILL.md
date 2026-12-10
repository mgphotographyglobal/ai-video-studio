---
name: video-qa-inspector
description: Inspects every render before delivery: codec/size/fps/frame count, full decode, black and frozen frames, loudness and true peak, VMAF/SSIM vs master, subtitle sync and overflow, safe zones, Tamil rendering, brand compliance, and a viewed contact sheet. Use after any render or export.
---

# Video QA Inspector

```bash
python Scripts/qa.py out.mp4 --preset reels --sheet Output/<job>/sheet.jpg --json Output/<job>/qa.json [--max-mb 20]
python Scripts/qa.py export.mp4 --preset whatsapp --ref master.mp4 --vmaf-subsample 5      # compression fidelity
python Scripts/qa.py out.mp4 --subs ta.srt --sub-font Fonts/NotoSansTamil-Bold.ttf --sub-size 54 --sub-width 768
npx hyperframes check --json --safe-zone reels                                            # layout, contrast, overflow
```

## Pass criteria
spec H.264 High yuv420p at preset size/fps, fast start · 0 decode errors · first frame not black · no unintended
black (≥ 0.5 s) or freeze (≥ 2 s) · −14 ±1 LUFS, TP ≤ −1.0 dBTP · VMAF ≥ 90 vs master for exports (≥ 95 preferred) ·
subtitles ordered, ≤ 20 cps, fit width · size limit met.

## Eyes on it (mandatory)
Open the contact sheet and 4–6 full-size frames at key beats (hook, each text beat, end card); check text inside the safe
zone, Tamil shaping, logo intact, no placeholder/green screen leftovers, faces not covered. Report exactly what was checked
and the numbers; list anything not verified. Any FAIL blocks delivery.

Shared rules: `docs/STANDARDS.md` · pipeline: `docs/PIPELINE.md`.
