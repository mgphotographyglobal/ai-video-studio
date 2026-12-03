# SevenOS Gallery — launch-offer reel (Tamil VO)

1080×1920, 30 fps, ~53.9 s. The client's Tamil voice-over is the master clock; every scene
starts on its anchor word (Whisper `large-v3-turbo` word timestamps).

| Time (s) | Scene | VO beat |
|---|---|---|
| 0–7.35 | `hook` | Photographers… clients still haven't selected? delayed? no more confusion |
| 7.35–9.15 | `intro` | Introducing SevenOS Gallery (logo card morphs into the app) |
| 9.15–15.48 | `hero` | 50-sheet album; clients pick photos sheet by sheet (photos fly into spreads, counters update) |
| 15.48–19.92 | `limits` | studio sets min & max photos per sheet |
| 19.92–25.88 | `features` | rearrangement · PIN · optimization · download control · review & submit |
| 25.88–33.04 | `drive` | photos stay in your Google Drive; originals safe after subscription ends |
| 33.04–42.22 | `offer` | ₹599/month → launch offer, first month ₹100, first 100 photographers |
| 42.22–49.40 | `cta` | DM us now; signup link + exclusive promo code |
| 49.40–53.90 | `endcard` | SevenOS Gallery · Built for photographers · www.sevenos.app |

Product UI is rebuilt from the app's real screens but anonymized: generic names (Premium Album,
Wedding Collection), sample link/PIN/promo code, and sample photos from the public sevenos.app site.
No client photos, names or e-mails from the screenshots are used.

## Media (not in Git)
- `assets/audio/vo.wav` — the client's VO, loudness-matched: 
  `ffmpeg -i Input/launch-offer/vo.mp3 -af "loudnorm=I=-15:TP=-1.5:LRA=11" -ar 48000 -ac 1 assets/audio/vo.wav`
- `assets/audio/*.mp3` — sound effects bundled with HyperFrames (Pixabay Content License):
  copy from `node_modules/hyperframes/dist/skills/media-use/audio/assets/sfx/`.
- No music bed (no licensed track was provided).

`tools/gen_index.py` regenerates `index.html` (scene hosts + SFX placement); `tools/gen_hero.py`
regenerates the hero scene markup.
