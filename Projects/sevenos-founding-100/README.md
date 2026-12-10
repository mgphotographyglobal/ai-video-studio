# SevenOS Founding 100 Studios — Tamil commercial (1080×1920)

Character-driven 9:16 commercial, 68.4 s (Tamil VO 66.88 s + end-card hold).
Arc: Problem → Discovery → Solution → Opportunity → Recognition → Action.
Final: `Output/founding-100/sevenos-founding-100-studios-tamil-1080x1920.mp4`.

## Synchronized storyboard (VO word times from Whisper, `vo-transcript.json`)

| # | Time (s) | Composition | Character still | VO (meaning) | On screen |
|---|---|---|---|---|---|
| 1 | 0.00–3.02 | `s01` | c01-hero-camera | Photographers & studio owners, attention | PHOTOGRAPHERS / & STUDIO OWNERS / கவனத்திற்கு! (camera flash + shutter) |
| 2 | 3.02–6.62 | `s02` | c02-editing-desk | After a wedding shoot… from getting photo selection | ஒரு wedding shoot முடிந்த பிறகு… / **PHOTO SELECTION** (4.98); monitor shows a scrolling wedding photo grid |
| 3 | 6.62–8.40 | `s03` | c03-phone-messages | album designing, corrections | ALBUM DESIGNING (6.68) / CORRECTIONS (7.70) + neutral client messages |
| 4 | 8.40–11.60 | `s04` | c04-overwhelmed | how many difficulties again and again? | FINAL APPROVAL / v1 · v2 · v3 — FINAL? / எத்தனை சிரமங்கள்? (9.78) |
| 5 | 11.60–14.20 | `s05` | c05-laptop-discovery | to simplify all this, we created… | இவை அனைத்தையும் / எளிமையாக்கத்தான் / உருவாக்கியிருக்கோம்…; laptop shows the SevenOS logo |
| 6 | 14.20–15.38 | `s06` | c06-over-shoulder-screen | SevenOS Gallery | official Gallery logo on the laptop, camera pushes into the screen |
| 7 | 15.38–19.28 | `s07` | — (real footage) | Photo sharing · Sheet-by-Sheet Album Photo Selection · Digital Flipbook | PHOTO SHARING (V2 reel: secure link + PIN) → **SHEET-BY-SHEET** (feature reel: photos assigned to spreads, cyan frame) → DIGITAL FLIPBOOK (page-turn illustration) |
| 8 | 19.28–21.38 | `s08` | c07-relief | all in one platform | three feature chips → ALL IN ONE PLATFORM / அனைத்தும் ஒரே platform-ல்! |
| 9 | 21.38–25.70 | `s09` | c08-opportunity | now, joining us from the beginning of SevenOS's growth | இப்போது, / SevenOS வளர்ச்சியில் / ஆரம்பத்திலிருந்தே / எங்களுடன் இணையும்… (gold light sweeps in) |
| 10 | 25.70–28.84 | `s10` | c09-gold-reveal | a special opportunity for the first 100 studios | THE FIRST / PHOTOGRAPHY STUDIOS / gold **100** (26.06) / ஒரு பிரத்யேக வாய்ப்பு! |
| 11 | 28.84–32.30 | `s11` | — | SevenOS Founding 100 Studios Program | SEVENOS / FOUNDING / **100** (laurel, 29.88) / STUDIOS / Be part of our beginning. / EXCLUSIVE TO THE FIRST 100 ELIGIBLE PHOTOGRAPHY STUDIOS. |
| 12 | 32.30–47.70 | `s12` | c10-examining-offer → c11-yearly-wow (41.44) | first subscription: ₹599/month → ₹100; 3 months ₹500; 6 months ₹1000; ₹5400 year → ₹1500 | FIRST SUBSCRIPTION ONLY chip; one card per plan: Monthly ₹599→₹100 (35.9), Quarterly ₹1,500→₹500 (38.12), Half-Yearly ₹2,850→₹1,000 (40.5), Yearly ₹5,400→ just ₹1,500 (44.98) + SAVE ₹3,900; then all four cards with the yearly card emphasised (45.9). Disclosure on screen throughout. Phone screen shows a Founding 100 poster graphic (not an app screen). |
| 13 | 47.70–55.92 | `s13` | c12-founding-pride | permanent Founding Studio recognition; future renewal benefits; upcoming Business OS free starter pack | gold SEVENOS FOUNDING STUDIO emblem; LIFETIME FOUNDING STUDIO RECOGNITION (47.76); EXCLUSIVE FUTURE RENEWAL BENEFITS (49.74); UPCOMING SEVENOS BUSINESS OS — FREE STARTER PACK (51.98) + COMING SOON; Tamil line under each |
| 14 | 55.92–57.94 | `s14` | c13-working-confident | this isn't just a price offer | NOT JUST A SUBSCRIPTION. / இது வெறும் விலைச் சலுகை மட்டும் அல்ல… |
| 15 | 57.94–60.36 | `s15` | c14-shooting | an opportunity to grow together with us | Be part of our beginning. / BUILT FOR PHOTOGRAPHERS. / GROWING WITH PHOTOGRAPHERS. / எங்களுடன் இணைந்து வளர்வதற்கான ஒரு வாய்ப்பு. (flash + shutter) |
| 16 | 60.36–64.22 | `s16` | c15-invite | be one of the first 100 studios — join today | BE ONE OF THE FIRST 100. / முதல் 100 Studios-ல் நீங்களும் ஒருவராகுங்கள். / JOIN NOW (63.04) / இன்றே இணையுங்கள்! / www.sevenos.app |
| 17 | 64.22–68.40 | `s17` | c16-final-portrait | www.sevenos.app | original SevenOS logo / FOUNDING 100 STUDIOS / BE ONE OF THE FIRST 100. / **www.sevenos.app** (large pill, 4.2 s) / JOIN NOW |

URL on screen from 63.46 s to the end (≈ 4.9 s; large pill for the last 4.2 s).

## How the character stills are animated (free, local)
`tools/prep_shots.py` (rembg isnet-general-use + OpenCV) turns each supplied 2160×3840 still into:
- **screen shots** (c02, c05, c06, c10, c11): the still with only the green/white screen keyed out; fingers in front of
  the screen are kept. The screen content sits behind it, pinned with a perspective transform to the detected corners
  (`assets/shots/screens.json`). No green or white placeholder remains.
- **other shots**: a photographer cut-out plus the original with the person area softened. The cut-out pushes in
  faster than the background (2.5D parallax).

Each shot also has a short settle-in move and a slow push-in, timed to its VO beat.

## Audio
- **VO**: the supplied `vo.mp3`, only decoded to WAV. No regeneration, speed or pitch change. Master clock.
- **SFX**: effects bundled with HyperFrames, plus a camera-shutter sound synthesised here (`assets/audio/shutter.wav`).
- **Music**: an original score synthesised in this repo (`tools/make_music.py`, no samples or AI), so it is fully owned.
  It runs tension → optimistic → prestigious build → reveal hit → rhythmic offer groove → premium → uplifting resolve.
  `tools/finish.sh` mixes it at −17 dB, ducks it under the voice and normalises to −14 LUFS (true-peak target −2.3 dBTP, so the AAC file stays under −1.5).

## Rebuild
```bash
. ../../.venv/bin/activate
python tools/prep_shots.py ../../Input/founding-100/chars assets/shots   # stills → layers (git-ignored)
python tools/make_music.py assets/audio/music.wav
python3 tools/gen.py                                                     # writes index.html + compositions/
npx hyperframes check --json --safe-zone reels
npx hyperframes render --fps 30 --quality delivery -o ../../Output/founding-100/render-raw.mp4
tools/finish.sh "$PWD/../../Output/founding-100/render-raw.mp4" "$PWD/../../Output/founding-100/sevenos-founding-100-studios-tamil-1080x1920.mp4"
```
Footage clips in `assets/video/` are cut from the earlier reels in `Output/`. Media is git-ignored.

## QA (final MP4, sha256 592d507e…)
| Check | Result |
|---|---|
| ffprobe | H.264 High, yuv420p, 1080×1920, 30 fps, 2052 frames, 68.400 s; AAC LC 48 kHz stereo ~200 kb/s; 18.8 MB; moov before mdat (fast start) |
| Full decode | `ffmpeg -v error -f null`: no errors |
| Loudness (ebur128) | −14.1 LUFS integrated, LRA 2.9 LU, true peak −1.8 dBTP |
| Mix balance (stems) | voice 7–10 dB above the ducked music in every section; effects subtle |
| VO sync | cross-correlation vs. the original MP3: 0.00 ms at 3 / 15 / 25 / 35 / 45 / 52 / 60 / 63 s (corr 0.78–0.96) |
| HyperFrames check | 0 errors; remaining warnings: hold-time hints on lines that continue into the next scene, a false "dead stretch" on the pricing scene, benign audio/media notices |
| Visual | 20 frames from the final MP4 (`Output/founding-100/storyboard-frames.jpg`) + 5 at 390 px phone width inspected; first frame shows the hook headline |

## Limitations / deviations
- Tamil on-screen text comes from the supplied storyboard and the VO. Have a Tamil speaker proofread it before publishing.
- Character continuity: c05, c10 and c13 show a noticeably different face, and c11 is a different pose (blank phone, not looking up). They were used as supplied.
- No Digital Flipbook or client photo-sharing screen recordings were supplied. Photo sharing uses the real secure-link/PIN footage from the V2 reel, and the Flipbook is a page-turn illustration of wedding photos, not an app screen.
- Phone screens in the offer scenes show a Founding 100 poster graphic, not a SevenOS app screen.
- No Business OS logo exists yet, so that row uses the original SevenOS logo with COMING SOON.
- The stills were upscaled from about 941×1672, so detail is softer than a native 4K shoot.
- Music is an original synthesised score (owned). Replace it with any licensed track via `tools/finish.sh`.
