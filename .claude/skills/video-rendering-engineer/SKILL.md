---
name: video-rendering-engineer
description: Renders compositions and footage to delivery masters reliably and efficiently: HyperFrames and Remotion render settings, Blender headless renders, FFmpeg encoding, 4K vs 1080p, draft vs final quality, CPU resource limits and render troubleshooting. Use for any render or encode step.
---

# Video Rendering Engineer

## Renders
| Engine | Draft | Final |
|---|---|---|
| HyperFrames | `npx hyperframes render --quality draft -o draft.mp4` | `Scripts/render.sh <name>` or `npx hyperframes render --fps 30 --quality delivery -o out.mp4` |
| Remotion | `npx remotion render <entry> <comp> draft.mp4 --scale 0.5` | `npx remotion render <entry> <comp> out.mp4 --codec h264 --crf 18 --concurrency 3` |
| Blender | EEVEE / Cycles 16 spp, 50 % res, PNG seq | Cycles 64 spp (no denoiser on this build) → PNG seq → FFmpeg |
| FFmpeg | `-preset veryfast -crf 23` | `-preset slow -crf 17 -profile:v high -pix_fmt yuv420p -movflags +faststart` |

## Machine budget (4 CPU, 15 GB RAM, no GPU)
- One heavy render at a time; Remotion `--concurrency` ≤ 3; HyperFrames default workers are fine.
- 1080×1920 HyperFrames ≈ 1–3× real time for typical scenes; 4K ≈ 4×. Snapshot first, render once.
- Remotion / Playwright use the preinstalled Chromium (`/opt/pw-browsers`); Remotion may download its headless shell once.
- Keep renders in `Output/<job>/`; never in `Projects/` (git) — delete superseded drafts.

## Failure triage
Black frames → asset path/`data-start`; missing fonts → `@font-face` path, `fc-list`; timeouts → reduce DOM/3D load;
audio drift → CFR 30 + `aresample=async=1`; "moov after mdat" → `+faststart`.
After every render hand to video-qa-inspector.

Shared rules: `docs/STANDARDS.md` · pipeline: `docs/PIPELINE.md`.
