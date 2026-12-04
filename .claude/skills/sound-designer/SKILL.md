---
name: sound-designer
description: Plans and builds the soundtrack: music selection or original synthesis, SFX (whooshes, hits, shutter, UI clicks) placed on visual events, ambience, and the cue sheet that ties audio to the storyboard. Use for any video that needs music or sound effects.
---

# Sound Designer

## Sources (rights first)
- Licensed music in `Music/` (keep the licence note) — or an original score synthesised in-repo like
  `Projects/sevenos-founding-100/tools/make_music.py` (numpy/scipy, fully owned). No unlicensed tracks, no ripped audio.
- SFX: HyperFrames bundled effects (`/media-use` → sound effects), synthesised hits/whooshes/shutters, or `Assets/sfx/` (owned).

## Design
- Tempo sets the edit grid: 100 BPM → 0.6 s beat, 2.4 s bar. Put scene changes on downbeats, reveals on bar 1.
- SFX only where something visible happens (logo hit, chip pop, swipe, camera flash); ≤ 1 SFX per 1.5 s; whooshes lead
  the visual by 2–4 frames; impacts land on the frame.
- Layer: music (bed) → SFX (−6 to −12 dB under the VO peak) → VO on top. Leave 200–400 Hz room for Tamil VO warmth.
- Write the cue sheet in STORYBOARD.md (time, sound, gain).

## Build
Place `<audio>` clips in HyperFrames with `data-start`, or mix with
`Scripts/mix-audio.sh video out --music Music/x.mp3 --voice vo.wav` (sidechain ducking). Hand to audio-mastering-engineer.

Shared rules: `docs/STANDARDS.md` · pipeline: `docs/PIPELINE.md`.
