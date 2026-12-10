# AI Video Studio

Personal AI video editing studio for MG Photography / SevenOS, run from Claude Code
(cloud sessions on phone, iPad or desktop). Describe a video in plain words; Claude edits,
renders and verifies it with open-source tools.

| Tool | Version | Role |
|---|---|---|
| [HyperFrames](https://github.com/heygen-com/hyperframes) | 0.10.10 (pinned) + 6 official Claude Code skills | HTML → video motion graphics, promos, logo animations |
| [FFmpeg](https://github.com/FFmpeg/FFmpeg) | 6.1.1 (Ubuntu) | trim, grade, reformat, transitions, mix, encode |
| [OpenAI Whisper](https://github.com/openai/whisper) | 20250625 (CPU torch 2.15) | Tamil + English subtitles, translation |
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | 2026.11.23 | download authorised media |

## Quick start (new session)

```bash
bash Scripts/setup.sh     # restore everything (idempotent, ~3–5 min on a fresh container)
bash Scripts/verify.sh    # PASS/FAIL per tool; --render also renders a HyperFrames test clip
```

Then just ask Claude, e.g.:

- "Make a 20-second Instagram reel for SevenOS Gallery announcing the Diwali offer."
- "Build a 60-second wedding highlight from `Input/aanya-rohan`, warm look, music `Music/track.mp3`, title 'Aanya & Rohan'."
- "Add Tamil subtitles with animated captions to `Input/interview.mp4`."
- "Make square and 4:5 versions of `Output/promo.mp4`."
- "Animate our logo for a 4-second intro in 4K."
- "Analyse `Input/reference.mp4` and match its pacing for our next reel."

`CLAUDE.md` maps every request type to its workflow.

## Layout

```
Input/      source media (git-ignored)        Output/    renders & reports (git-ignored)
Assets/     logos, LUTs, sfx                  Music/     licensed music (git-ignored)
Fonts/      Noto Sans + Noto Sans Tamil       Templates/ promo-reel, logo-reveal
Projects/   HyperFrames projects               Scripts/   setup, verify, workflows
.claude/skills/  official HyperFrames skills (auto-loaded by Claude Code)
```

## Scripts

| Script | Purpose |
|---|---|
| `setup.sh`, `verify.sh` | install / verify all tools |
| `new-project.sh`, `render.sh` | HyperFrames project from template; check + render to `Output/` |
| `subtitles.sh`, `animated_captions.py` | Whisper subtitles (ta/en, translate), plain or animated burn-in |
| `trim.py` | exact cuts, silence removal, shot splitting |
| `grade.sh` | 8 looks or any `.cube` LUT, before/after compare |
| `reformat.sh` | 9:16 / 16:9 / 1:1 / 4:5, Full HD or 4K, blur/crop/pad |
| `mix-audio.sh` | music + voice-over, auto-ducking, −14 LUFS |
| `highlight.py` | wedding/event highlight from clips + photos with transitions, titles, music |
| `analyze_reference.py` | shots, pacing, palette, loudness, transcript of a reference video |
| `fetch.sh` | yt-dlp for authorised links only |

## Verified results (2026-12-03, Claude cloud container, 4 vCPU, no GPU)

- **SevenOS Gallery reel** (`Projects/sevenos-gallery-reel`): 1080×1920, 9:16, 30 fps, H.264 High,
  yuv420p, 450 frames, 15.000 s, 7.3 MB; rendered by HyperFrames in ~1 m 55 s; full decode clean.
- **Logo reveal** (`Templates/logo-reveal`): rendered at 2160×2160 (4K) and 1080×1080.
- **Whisper**: English (LibriVox, public domain) transcribed accurately; Tamil (real lecture
  recording) transcribed in Tamil script with Tamil-specific thresholds; Tamil→English translation works.
  Tamil accuracy with `small` is moderate — use `--model medium/large-v3` and proofread for clients.
- **FFmpeg workflows**: highlight (6 sources, xfade, titles, music), silence trim (14.0 s → 11.3 s),
  9:16 blur / 1:1 crop / 4K pad reformats, 4 grades, mix at −14.0 LUFS, burned Tamil + English captions.
- **yt-dlp**: downloads from Internet Archive work. YouTube refuses cloud datacenter IPs
  ("confirm you're not a bot"); Wikimedia rate-limited this IP (HTTP 429).

## Limitations of the cloud environment

- CPU only: Whisper `small` ≈ 1–3× real time; `large-v3` is much slower. HyperFrames ~8 s of render per second of 1080p video.
- No persistent disk: everything not committed is lost when the container is reclaimed — renders are
  delivered as private claude.ai pages (video + save button); originals stay on your devices / storage.
- GitHub Releases can't be created from Claude cloud sessions (HTTP 403), so videos aren't attached there.
- No live browser preview from your phone (the HyperFrames Studio preview is `localhost` in the container).
- YouTube and some sites block datacenter IPs; upload those files yourself.
- No bundled music or AI voice/music APIs (paid services are off unless you approve them).
