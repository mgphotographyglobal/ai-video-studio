# SevenOS Gallery — launch-offer reel, V2 (premium enhancement)

1080×1920, 30 fps, 55.5 s. V1 is preserved unchanged in `Projects/sevenos-launch-offer/`.
The client's approved Tamil voice-over is unchanged and is the master clock: every scene starts on
its anchor word (Whisper `large-v3-turbo` word timestamps in `Output/launch-offer/vo.json`).

| Time (s) | Scene | VO beat | What is on screen |
|---|---|---|---|
| 0–7.35 | `hook` | Photographers… clients still haven't selected? delayed? no more confusion | kinetic type, stalled chat, waiting-days calendar, confusion chips swept away |
| 7.35–9.15 | `intro` | Introducing SevenOS Gallery | official logo card flips in, zoom-through |
| 9.15–11.75 | `album3d` | even a 50-sheet album | 3D album, pages flipping across the spine |
| 11.6–19.92 | `hero` | clients select photos for each sheet | Stage 1 split screen: open spread (centre fold) above, photo grid below; photos fly into the active spread, layout re-flows (1 → 2 → 3 frames), spread badges on tiles, Spread 1 → Spread 2 navigation |
| 15.48–19.92 | `limits` (overlay) | which sheet, how many photos; studio owners configure | Album settings panel: min 2 / max 6 → 7 → 8, opening half 1–1, closing half 1–1, live capacity formula; the app behind updates every counter |
| 19.92–21.1 | `arrange` | sheet rearrangement | Stage 2 list (real note text), Spread 3 moved above Spread 2, opening/closing halves Fixed |
| 21.1–24.08 | `secure` | PIN protection, photo optimization, download control | real secure-link form, client PIN screen and locked gallery; Original Quality / Balanced / Maximum Savings; "Allow client photo downloads" toggled |
| 24.08–25.88 | `review` | and many more features | Stage 3 review stats, the three real confirmations, Confirm & Submit, success card |
| 25.88–33.04 | `drive` | your photos stay in your Google Drive, even after the subscription ends | Drive folder, "subscription ended" banner, files untouched |
| 33.04–42.4 | `offer` | ₹599/month → launch offer, first month ₹100, first 100 photographers | ₹599 struck, ₹100 reveal, conditions card |
| 42.22–49.4 | `cta` | want it? DM us now; signup link + exclusive promo code | offer recap pinned, DM US NOW, promo ticket, DM thread |
| 49.4–55.5 | `endcard` | SevenOS Gallery, built for photographers | official logo, DM US NOW, promo code, www.sevenos.app, offer fine print |

## Product accuracy (V2 corrections over V1)
- Album structure follows the app: a 50-sheet album = **50 spreads (100 pages)** = opening page (half)
  + Spreads 1–49 + closing page (half). Counters read "x of N selected", "n of max photos (at least min)",
  chips "Spread 2 3/8".
- Limits are **studio-configurable**, never hardcoded. Capacity is computed in `tools/gen_hero.py`:
  `capacity = (sheets − 1) × max + opening-half max + closing-half max`
  → 49 × 6 + 1 + 1 = 296, 49 × 7 + 1 + 1 = 345, 49 × 8 + 1 + 1 = 394.
- Upload quality shows only the three option names (Original Quality, Balanced, Maximum Savings);
  no file-size or percentage claims.
- Download control shows the real "Allow client photo downloads" checkbox on the secure-link form.
- Drive: files already in the photographer's Google Drive stay there after the subscription ends;
  the footnote states "Files stay at the upload quality you chose" (optimized uploads are not
  presented as full-resolution originals).
- Client data anonymized: Premium Album, Wedding Collection, masked PIN and promo code, generic
  file names, sample photos.

## Media (not in Git)
- `assets/audio/vo.wav` — the client's VO, loudness-matched:
  `ffmpeg -i Input/launch-offer/vo.mp3 -af "loudnorm=I=-15:TP=-1.5:LRA=11" -ar 48000 -ac 1 assets/audio/vo.wav`
- `assets/audio/*.mp3` — sound effects bundled with HyperFrames (Pixabay Content License):
  copy from `node_modules/hyperframes/dist/skills/media-use/audio/assets/sfx/`.
- No music bed (no licensed track was provided in `Music/`).

## Rebuild
```bash
python3 tools/gen_hero.py && python3 tools/gen_index.py
npx hyperframes check --json --safe-zone reels
npx hyperframes render --fps 30 --quality delivery -o ../../Output/launch-offer/V2-render-raw.mp4
# then two-pass loudnorm to −14 LUFS / −1.5 dBTP with the video stream copied (see Scripts/mix-audio.sh)
```
