# SevenOS Gallery — V2 studio demo (14.5 s, 1080×1920)

A short professional reel built to exercise the V2 pipeline end to end on approved SevenOS Gallery material.
**Draft for owner review — not published anywhere.**

## Storyboard

| Time | Scene | Content | Source |
|---|---|---|---|
| 0–2.4 s | `s1` hook | “MORE THAN / PHOTO SHARING.” + Tamil “புகைப்படக் கலைஞர்களுக்காக உருவாக்கப்பட்டது”, photo mosaic, cyan sweep | Gallery sample photos |
| 2.4–3.78 s | `s2` logo | SevenOS Gallery logo on its white card, ring arcs, shine, flash (logo never redrawn) | `logo-gallery.jpg` |
| 3.78–4.78 s | `s3` | Share-by-PIN screen recording | Gallery screen recording |
| 4.78–6.58 s | `s4` | Sheet-by-Sheet album photo selection recording | Gallery screen recording |
| 6.58–7.5 s | `s5` | “FLIP THROUGH. / Digital Flipbook.” — **motion-graphic illustration**, not an app capture | drawn in CSS |
| 7.5–10.4 s | `s6` | “ALL IN ONE / PLATFORM.” + Tamil “அனைத்தும் ஒரே platform-ல்!”, phone playing the live sevenos.app recording | `Scripts/record_web.mjs` |
| 10.4–14.5 s | `s7` end card | official logo animation, gallery.sevenos.app pill, “EXPERIENCE THE LIVE DEMO”, Tamil “இன்றே முயற்சி செய்யுங்கள்!” | official `logo-ani.mp4` |

Captions (5 cues, Tamil + English) run 2.4–9.3 s, text from `tools/caption-script.txt`, timing from
faster-whisper word timestamps snapped to measured speech onsets.

## Audio

- Voice-over: the owner's Founding 100 VO, 14.20–21.38 s, placed at 2.4 s.
- Music: the studio's own synthesised Founding score (no third-party music).
- SFX: locally generated shutter, whooshes, impact, sparkle, clicks, pop, chime, placed on visual events.
- Mix: `Scripts/mix-audio.sh` (ducking), mastered by `Scripts/export.py --preset reels` to −14 LUFS.

## Rebuild

```bash
bash tools/prepare.sh                       # VO + music segments, transcription, captions composition
npx hyperframes check --json --safe-zone reels
npx hyperframes render -o ../../Output/sevenos-v2-demo/render-raw.mp4
bash tools/finish.sh                        # mix, export (reels preset), QA + contact sheet
```

Media (`assets/video/*.mp4`, `assets/audio/*`, `work/`) is git-ignored; the inputs live in `Input/founding-100/`
and the Founding project.

## Verified on the delivered file

H.264 High yuv420p 1080×1920 30 fps, 435 frames, 14.500 s, AAC 48 kHz, faststart, 8.33 MB · 0 decode errors ·
−14.0 LUFS, −2.4 dBTP · VMAF 97.96 (min 95.5) vs the raw render · VO sync 0 ms · contact sheet viewed.
Warnings: caption cues 3–4 read at 22–23 chars/s; 12.3–14.5 s is an intentional end-card hold.

## Needs the owner

- The Tamil hook and CTA lines are new copy: have a Tamil speaker proofread them.
- No prices or offers appear in this reel. Any later offer must come from `Assets/brands/sevenos/offers.json`.
