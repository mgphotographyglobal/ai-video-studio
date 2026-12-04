---
name: audio-mastering-engineer
description: Mixes and masters video audio to platform spec: VO clarity, music ducking, denoise, EQ, loudness normalisation to −14 LUFS with true peak below −1.5 dBTP, AAC encode safety, and measured verification. Use on every final render with sound.
---

# Audio Mastering Engineer

## Chain
1. Clean VO if needed: `Scripts/denoise.sh vo.wav vo-clean.wav --strength light|medium --voice` (afftdn; FFmpeg only).
2. Mix with ducking: `Scripts/mix-audio.sh video out --music m.mp3 --voice vo.wav [--voice-delay 0.5]`
   (or the project's own `finish.sh`). VO should sit 7–10 dB above the ducked bed.
3. Master: two-pass loudnorm to −14 LUFS, TP −2.3 (AAC adds ~0.5 dB overs) — `Scripts/export.py` does this automatically.
4. Encode AAC-LC 48 kHz 192 kb/s stereo.

## Measure (never assume)
```bash
ffmpeg -hide_banner -nostats -i out.mp4 -af ebur128=peak=true -f null - 2>&1 | tail -12   # I, LRA, true peak
python Scripts/qa.py out.mp4 --preset reels                                               # PASS = -14±1 LUFS, TP <= -1.0
```
- Check sync after any audio processing: cross-correlate the final against the source VO (0 ms offset expected).
- Listen-points to report: first word, loudest SFX, music swell, end card tail (no clicks, no truncated reverb).
- Silent deliveries: say so explicitly; add a silent track only if a platform requires one (`export.py --silent-track`).

Shared rules: `docs/STANDARDS.md` · pipeline: `docs/PIPELINE.md`.
