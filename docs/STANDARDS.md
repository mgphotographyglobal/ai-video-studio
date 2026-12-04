# Studio standards (shared by every skill — read once, don't repeat in skills)

## Delivery
- MP4 H.264 High, yuv420p, CFR 30 fps, `+faststart`; AAC-LC 48 kHz 192 kb/s stereo.
- Loudness −14 LUFS integrated (±1), true peak ≤ −1.5 dBTP target (QA fails above −1.0). Export uses TP −2.3 so AAC overs stay under.
- Sizes: Reels/Shorts/TikTok 1080×1920 · feed 1080×1350 / 1080×1080 · YouTube 1920×1080 · 4K 3840×2160 / 2160×3840.
- Presets: `config/render-presets.json`; exporter `Scripts/export.py`; inspector `Scripts/qa.py`.

## Layout
- Vertical safe zone (1080×1920): text inside x 120–888, y 288–1248. Scale proportionally for other sizes.
- Type ≥ 28 px at 1080 short side; captions 48–60 px Inter 800 / Noto Sans Tamil 700, max 2 lines, ≤ 32 chars/line (EN).
- First frame is the hook: never black, never logo-only. Hold any readable line ≥ 1.2 s (≈ 3 words/s + 0.5 s).

## Brand (SevenOS)
- Tokens: `Assets/brands/sevenos/brand.json` (`Scripts/brand.py css`). Navy #080F20, cyan #06B6D4, blue #2563EB, white; gold only for premium.
- Logos as supplied, on a white card on dark scenes; never redraw, recolour or distort. Offers only from `offers.json` with status approved.

## Truthfulness
- Never call stills, 2.5D parallax or motion graphics "AI-generated footage". Label any real AI generation in the notes.
- Report only what was verified (ffprobe, full decode, QA JSON, viewed frames). State what was not checked.

## Rights & safety
- Media must be owned, licensed or authorised; music without a licence → deliver silent or use the owned synth score.
- No paid API, credit or cloud render without owner approval. No brand assets to external AI services without authorisation.
- Never commit media, model weights, secrets or temp files (`.gitignore`).

## Efficiency
- Smallest model that meets quality (Whisper small for drafts; medium for Tamil deliverables). Snapshot before full renders.
- Render drafts at `--quality draft`, finals at `delivery`. Reuse `Output/` intermediates; clean scratch renders after delivery.
