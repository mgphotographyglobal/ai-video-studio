---
name: instagram-reels-creator
description: Packages videos for Instagram / Facebook Reels: 1080×1920 vertical, hook in the first second, safe-zone layout around the Reels UI, captions on, cover frame, length 15–60 s, and the reels export preset. Use whenever the destination is Instagram.
---

# Instagram Reels Creator

- Canvas 1080×1920, 30 fps; keep text in x 120–888 / y 288–1248 (bottom 670 px is covered by caption/UI; right edge by buttons).
- Hook ≤ 1 s with motion + text; first caption at ≤ 0.5 s; something changes every 1.5–2 s.
- Captions burned in (most viewers are muted): Inter 800 / Noto Sans Tamil 700, 48–60 px, white with navy pill or shadow.
- Length: 15–30 s for awareness, ≤ 60 s for demos; end on the URL card (≥ 2.5 s), loop-friendly last frame.
- Cover: export a 1080×1920 still of the strongest frame with the headline inside the centre 1080×1350 (grid crop).
- Feed variant: `python Scripts/export.py master.mp4 out-feed.mp4 --preset feed45 --fit blur`.
- Export + QA: `python Scripts/export.py master.mp4 out.mp4 --preset reels` → `python Scripts/qa.py out.mp4 --preset reels --sheet out.jpg`.
- Music: licensed or owned only (Instagram's library is in-app — note it for the owner instead of embedding).
- Post copy (caption + 3–5 hashtags) as a suggestion in the delivery notes; never publish.

Shared rules: `docs/STANDARDS.md` · pipeline: `docs/PIPELINE.md`.
