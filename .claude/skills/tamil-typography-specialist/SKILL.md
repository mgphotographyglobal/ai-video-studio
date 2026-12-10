---
name: tamil-typography-specialist
description: Ensures Tamil text is correct and beautiful on screen: proper font (Noto Sans Tamil), HarfBuzz shaping of conjuncts and vowel signs, line breaking, sizing next to English, and checks for broken glyphs or clipped matras in renders and subtitles. Use whenever Tamil appears in a video.
---

# Tamil Typography Specialist

## Fonts
`Fonts/NotoSansTamil-Regular.ttf` / `-Bold.ttf` (OFL, registered with fontconfig by bootstrap). In HyperFrames copy them
into `assets/fonts/` and declare `@font-face`; in ASS subtitles use `Fontname: Noto Sans Tamil` + `fontsdir=Fonts`.

## Shaping
- Render Tamil only through HarfBuzz paths: Chrome (HyperFrames/Remotion), libass (FFmpeg `subtitles`/`ass`), Pillow with
  `layout_engine=ImageFont.Layout.RAQM`. Never draw per-character (breaks கொ, க்ஷ, ஸ்ரீ, vowel signs ி ீ ு ூ ெ ே ை ொ ோ ௌ).
- No `letter-spacing`, no fake bold, no per-letter animation (split by **word**, never by character, for Tamil).
- Avoid `text-transform` and all-caps styling on Tamil; it is a no-op but tempts misaligned mixed lines.

## Layout
- Size Tamil 1.05–1.15× the English beside it; line-height ≥ 1.35 (ascenders/descenders and ் need room); padding 0.15 em
  top/bottom inside pills so matras are never clipped by `overflow:hidden`.
- Break lines between words; keep a word and its suffix together (`platform-ல்` stays whole: use `&nbsp;`/`white-space:nowrap`).
- Mixed lines: English product names in Inter, Tamil in Noto Sans Tamil, same baseline (`font-family: 'Inter','Noto Sans Tamil'`).

## Check
Snapshot every Tamil frame at 100 % and zoom crops; compare with a Pillow/RAQM reference render of the same string.
Mark Tamil copy "needs Tamil proofreading" until a Tamil speaker confirms it.

Shared rules: `docs/STANDARDS.md` · pipeline: `docs/PIPELINE.md`.
