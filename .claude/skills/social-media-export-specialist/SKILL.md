---
name: social-media-export-specialist
description: Exports finished masters into every platform version: Instagram Reels, Facebook, YouTube Shorts and landscape, TikTok, WhatsApp, feed 4:5 and 1:1, 4K, with reframing, size targets, loudness and QA per file. Use when a video needs platform versions or size-limited copies.
---

# Social Media Export Specialist

```bash
python Scripts/export.py master.mp4 Output/<job>/<name>-reels.mp4     --preset reels
python Scripts/export.py master.mp4 Output/<job>/<name>-feed45.mp4    --preset feed45 --fit blur
python Scripts/export.py master.mp4 Output/<job>/<name>-square.mp4    --preset square --fit blur
python Scripts/export.py master.mp4 Output/<job>/<name>-yt.mp4        --preset landscape --fit pad
python Scripts/export.py master.mp4 Output/<job>/<name>-whatsapp.mp4  --preset whatsapp      # <= 15 MB, 2-pass
python Scripts/export.py master.mp4 Output/<job>/<name>-review.mp4    --preset review        # <= 19 MB artifact upload
```
Presets live in `config/render-presets.json` (size, CRF/maxrate or target MB, loudness).

## Rules
- Reframing changes composition: re-check the safe zone and text after `--fit crop`; prefer native builds per aspect for
  text-heavy videos (HyperFrames `--format`), use `blur`/`pad` only for footage.
- Never upscale 1080 masters to "4K" for delivery claims — render 4K from the project (`--4k`).
- QA each file: `python Scripts/qa.py <file> --preset <p> --ref master.mp4 --vmaf-subsample 10`.
- Name files `<project>-<platform>-<WxH>.mp4`; list them with size, duration and QA status in the delivery note.

Shared rules: `docs/STANDARDS.md` · pipeline: `docs/PIPELINE.md`.
