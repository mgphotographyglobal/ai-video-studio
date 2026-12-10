---
name: subtitle-caption-specialist
description: Creates Tamil and English subtitles and animated captions: transcription with word timestamps, script-aligned timing, translation, SRT/ASS styling, burn-in or sidecar files, and sync/overflow verification. Use for any captions, subtitles or karaoke-style word highlights.
---

# Subtitle & Caption Specialist

## Make the timing
```bash
python Scripts/transcribe.py vo.wav --lang en --srt en.srt --json en.json                 # English (small)
python Scripts/transcribe.py vo.wav --lang ta --srt ta.srt --json ta.json                 # Tamil (medium by default)
python Scripts/transcribe.py vo.wav --lang ta --script approved.txt --prompt "SevenOS Gallery, …" --srt ta.srt
Scripts/subtitles.sh video --lang ta --translate          # Tamil speech -> English subtitles (Whisper translate)
```
- Tamil ASR mixes English product names into Tamil script and can loop on small models: for client captions use
  `--script` (approved text, one cue per line, `|` = line break). Timing comes from recognised words + silence detection.
- Cue rules: ≤ 2 lines, ≤ 32 chars/line (EN), 0.8–6 s, ≤ 20 cps, no overlaps, 2-frame gap.

## Style + burn
- Plain: `Scripts/subtitles.sh video --burn plain`; animated word highlight: `--burn animated` (ASS, cyan highlight).
- HyperFrames captions for designed reels: `/hyperframes` → `references/captions.md` (word groups from the JSON).
- Position: lower third inside the safe zone (y ≈ 1100–1240 on 1080×1920); never over faces or UI text.

## Verify
`python Scripts/qa.py out.mp4 --subs ta.srt --sub-font Fonts/NotoSansTamil-Bold.ttf --sub-size 54 --sub-width 768`
(order, overlap, duration, cps, pixel width with HarfBuzz). Spot-check 3 cues against the audio waveform.
Tamil captions need a Tamil speaker's proofread before publishing.

Shared rules: `docs/STANDARDS.md` · pipeline: `docs/PIPELINE.md`.
