---
name: reference-video-analyzer
description: Analyses a reference or competitor video for pacing, shot lengths, cut rhythm vs music, colour palette, typography, transitions and caption style, producing a report to inform (never copy) a new edit. Use when the person shares a video they like.
---

# Reference Video Analyzer

```bash
python Scripts/analyze_reference.py Input/ref.mp4 [--transcribe --lang ta]   # → Output/analysis/<name>/report.md
scenedetect -i Input/ref.mp4 detect-adaptive list-scenes -o Output/analysis/<name>   # shot list cross-check
```

## Report must cover
- Duration, aspect, fps; shot count, median/min/max shot length, cuts per 10 s; where cuts land vs beats (librosa beat track).
- Hook: what happens in the first 1.5 s; text density per second; caption style (font weight, case, colour, position).
- Palette (dominant colours per act), contrast, grain/texture, grade direction.
- Transition inventory and camera moves; sound design (music genre/BPM, SFX density, VO pace).
- **Takeaways**: 5 measurable targets for our edit (e.g. "median shot 1.6 s", "first caption at 0.3 s").

## Boundaries
Reference videos are for rhythm and look only. Never reuse their footage, music, logos, characters or exact layouts;
never download without authorisation (`Scripts/fetch.sh <url> --authorized`; YouTube is blocked — ask for the file).

Shared rules: `docs/STANDARDS.md` · pipeline: `docs/PIPELINE.md`.
