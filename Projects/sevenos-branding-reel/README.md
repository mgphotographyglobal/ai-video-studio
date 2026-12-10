# SevenOS Gallery — Studio Branding reel (1080×1920, 30 fps, 45.6 s)

Instagram Reel for the Gallery branding feature: *Your Studio. Your Brand. Your Identity. Studio branding — absolutely free.*
**Draft for owner review — not published anywhere.**

## Sources

| Asset | File (git-ignored `Input/branding-reel/`) | Use |
|---|---|---|
| Tamil voice-over (ElevenLabs, 63.9 s) | `vo-tamil.mp3` | master timeline — see the note below |
| Settings screenshot | `IMG_2548.png` | cropped to the **Gallery branding** card only |
| Client gallery, top | `IMG_2549.png` | hero + rows 1–2 |
| Client gallery, bottom | `IMG_2550.png` | rows 3–4 + footer (stitched to the top at an exact pixel match) |
| Reference videos | `ref-1.mp4`, `ref-2.mp4` | rhythm and grammar only (word-timed serif-italic + heavy keyword type, textured dark ground, connector lines, spotlight discs) — nothing copied |
| Logo | `assets/images/logo-gallery.jpg` = `Assets/logos/sevenos-gallery-logo.jpg` | official logo, never redrawn |

**Voice-over note:** the first 20.6 s of the supplied MP3 is the voice reading the *delivery directions* aloud
("Deliver in natural, clear standard Tamil … Do not read directions, headings or labels"). That part is removed —
the cut is inside 0.8 s of digital silence (20.08–20.90 s) — and the narration itself is untouched, placed at 0.40 s.
Video time = source time − 20.20 s.

**Privacy:** the Settings crop contains only the Gallery branding card (studio name, logo, public contact email/phone,
website). The signed-in email in the sidebar, the private Mobile number section and the Account section are outside
the crop. The client gallery is a real family's newborn shoot, so every client photo (hero background and all 14 grid
tiles) is Gaussian-blurred (σ 30 px) by `tools/prep_plates.py`; the studio logo, name, gallery title, buttons and footer
stay sharp. `PRIVACY=0` rebuilds the plates unblurred — only with the family's consent for public marketing use.

## Timeline (every beat on the VO)

| Time (s) | VO (meaning) | Picture | On-screen text | Sound |
|---|---|---|---|---|
| 0–4.8 | "உங்கள் Studio, உங்கள் Brand, உங்கள் Identity" | dark spotlight, dust, light line; word-timed stack | your STUDIO. · your BRAND. · your IDENTITY. | low pulse, word hits, riser |
| 5.0–7.4 | "SevenOS Gallery-யில்" | official logo reveal + shine | STUDIO BRANDING | impact + shimmer, F-major bloom |
| 7.3–12.4 | "set your studio's unique branding yourself" | real Settings card enters in 3D, header highlighted | set up your own **STUDIO BRANDING** | whoosh, light arps |
| 12.6–15.7 | "upload your studio logo" | push to Studio logo, tap on *Change logo* (14.75) | upload your **STUDIO LOGO** | clicks |
| 15.96 · 17.25 · 18.83 · 19.95 | Studio Name · Contact Details · Website · mobile number | camera to each real field, highlight + connector line | STUDIO NAME · EMAIL · WEBSITE · CONTACT PHONE | whoosh + click each |
| 21.0–22.2 | "add செய்யுங்கள்" | pull out, tap *Save branding*, *Branding saved* highlighted | add once & **SAVE BRANDING** | click + chime |
| 22.0–29.8 | "every client who views your gallery sees your studio's brand and identity" | real client gallery in a tablet frame: hero → logo + "MG Photography" → glide down the grid → footer contacts + "Powered by SevenOS Gallery" | YOUR GALLERY · BRAND · IDENTITY | whooshes, clicks |
| 29.8–32.6 | "no additional cost for this" | kinetic type, impact on "கிடையாது" (31.82) | YOUR BRANDING. no additional COST. | drop, impact |
| 33.9–38.1 | "yes, your studio branding is absolutely free" | 0→100 % counter, FREE. slam (36.96), burst | your studio branding **100%** absolutely **FREE.** | counter ticks, riser, impact |
| 38.3–45.6 | "SevenOS Gallery — the smart gallery solution for your photography business" | logo reveal + shine, tagline, CTA | Your Photography Business. Your Brand. Your Gallery. · Explore SevenOS Gallery · gallery.sevenos.app | resolve, bells |

## Build

```bash
.venv/bin/python Projects/sevenos-branding-reel/tools/prep_plates.py      # plates (PRIVACY=0 to skip the photo blur)
.venv/bin/python Projects/sevenos-branding-reel/tools/build.py            # index.html + compositions/s1..s5
cd Projects/sevenos-branding-reel && npx --no-install hyperframes check --json
npx --no-install hyperframes render -o ../../Output/branding-reel/final/render-raw.mp4 --fps 30 -q delivery --video-frame-format png
bash tools/finish.sh                                                       # VO trim + score + SFX, export reels, QA
```

Music and SFX: original, synthesised from scratch by `tools/make_audio.py` (fully owned; no samples or AI models).
Music is side-chain ducked under the VO; master −14 LUFS, true peak ≤ −1.5 dBTP.
Fonts: Inter (OFL) and Noto Serif Display Italic (OFL), shipped in `assets/fonts/`.
No subtitles are burned in; the on-screen English keywords carry the message. Tamil captions can be added on request
(needs a Tamil speaker to proofread — the machine transcript is not reliable enough to publish).
