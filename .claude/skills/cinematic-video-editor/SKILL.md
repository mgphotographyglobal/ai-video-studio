---
name: cinematic-video-editor
description: Edits real footage: selects and orders shots, trims, removes silences, scene-splits, colour grades, stabilises pacing to music, builds wedding highlights and cinematic transitions with FFmpeg tooling. Use for any job built from camera footage.
---

# Cinematic Video Editor

## Tools
| Task | Command |
|---|---|
| Shot list | `scenedetect -i in.mp4 detect-adaptive list-scenes` or `python Scripts/trim.py in outdir --scenes` |
| Trim / silence cut | `python Scripts/trim.py in out --start --end` · `--silence` · `auto-editor in.mp4 --margin 0.2s` |
| Grade | `Scripts/grade.sh in out --look natural|cinematic|teal-orange|warm-wedding|bright-airy|moody|bw|navy-brand --compare` |
| LUT | `Scripts/grade.sh in out --lut Assets/luts/x.cube --strength 0.6` |
| Highlight | `python Scripts/highlight.py Input/<event> --duration 60 --aspect 16:9 --look warm-wedding --music Music/<licensed>.mp3` |
| Beats | `python -c "import librosa;y,sr=librosa.load('m.mp3');print(librosa.beat.beat_track(y=y,sr=sr,units='time')[1])"` |
| Reframe | `python Scripts/export.py in out --preset reels --fit blur|crop` |
| Voice clean-up | `Scripts/denoise.sh in out --strength medium --voice` |

## Craft rules
- Story order first (name files `01_…`), then rhythm: cut on action or on the beat, vary shot sizes (wide → mid → detail).
- Grade for skin first; keep whites neutral; `--compare` and view the split frame before committing a look.
- Transitions: hard cuts by default; xfade/dissolve only for time passing; whip/light sweep only with motion cause.
- Keep originals untouched in `Input/`; intermediates in `Output/<job>/work/`.

Shared rules: `docs/STANDARDS.md` · pipeline: `docs/PIPELINE.md`.
