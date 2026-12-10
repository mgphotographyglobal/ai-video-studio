---
name: storyboard-designer
description: Turns a script into a synchronized storyboard: per-beat timing, composition, on-screen text, transitions, footage/asset per shot and audio cues, then a frame mock-up. Use before building any multi-scene video.
---

# Storyboard Designer

Output: `Projects/<name>/STORYBOARD.md` (table below) and, for productions, a snapshot strip after the first build.

| # | In–Out (s) | Composition id | Visual / asset | On-screen text (exact) | Motion + transition out | Audio cue |
|---|---|---|---|---|---|---|

## Rules
- Times come from VO word timings when a VO exists (`transcribe.py --json`), otherwise from the music grid (BPM → bar length).
- Shot length 1.2–3.5 s for reels; hold text ≥ 1.2 s; change something every ≤ 2 s (cut, move, reveal).
- Every scene names its asset path; missing assets are flagged, not invented.
- Safe zone: text blocks inside x 120–888 / y 288–1248 (9:16). Note anything near edges.
- Transitions have a cause (motion continues, light sweep on a beat, match cut). Avoid more than 3 transition types.
- Last 2.5–4 s: end card (logo card + URL + CTA) held still enough to read.

After the first build: `npx hyperframes snapshot --at <beat mid-points>` and tile them (`ffmpeg … tile=6x1`) to review.

Shared rules: `docs/STANDARDS.md` · pipeline: `docs/PIPELINE.md`.
