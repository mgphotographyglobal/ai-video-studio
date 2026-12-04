---
name: youtube-shorts-creator
description: Packages vertical videos for YouTube Shorts: 1080×1920, ≤ 60 s, strong title hook, loopable ending, captions, and the shorts export preset; also cuts Shorts from longer landscape videos with reframing. Use when the destination is YouTube Shorts.
---

# YouTube Shorts Creator

- 1080×1920, 30 fps, ≤ 60 s (≤ 3 min allowed, but ≤ 60 s performs and stays in the Shorts shelf).
- From a landscape master: find the moments (`scenedetect`, transcript keywords via `Scripts/transcribe.py --json`), then
  reframe with `python Scripts/export.py src.mp4 out.mp4 --preset shorts --fit crop` (talking head) or `--fit blur` (wide shots).
  For moving subjects, track with MediaPipe face/pose and crop per shot instead of a fixed centre crop.
- Title card in the first 1 s (≤ 5 words); captions throughout; end on a frame that loops back into the hook.
- Bottom 400 px and right 120 px are covered by the Shorts UI — same safe zone as Reels.
- Export + QA: `--preset shorts` → `Scripts/qa.py out.mp4 --preset shorts`.
- Suggest title (≤ 60 chars, Tamil + English keywords) and description in the delivery notes; never upload.

Shared rules: `docs/STANDARDS.md` · pipeline: `docs/PIPELINE.md`.
