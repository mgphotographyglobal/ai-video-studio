---
name: script-writer
description: Writes and times video scripts and voice-over lines in Tamil and English (Tanglish where natural) for reels, ads, demos and explainers, fitted to an exact duration. Use when a video needs VO, on-screen copy or both.
---

# Script Writer

Output: `Projects/<name>/SCRIPT.md` — a table of beats: time, VO line (ta/en), on-screen text, visual note.

## Rules
- Timing: Tamil VO ≈ 2.0–2.4 words/s, English ≈ 2.5 words/s; leave 0.3 s air between beats. Sum must hit the target length.
- On-screen text ≠ VO transcript: 2–6 words, the key noun or number. Product names stay in English (SevenOS Gallery,
  Sheet-by-Sheet, Digital Flipbook); the emotional line in Tamil.
- Tamil: natural spoken register (not literary), Unicode Tamil only, no transliteration in Latin script on screen.
  Mark every Tamil line "needs Tamil proofreading" until the owner confirms.
- Claims: only features in `brand.json`; prices/offers only via `Scripts/brand.py offer <id>`; no superlatives you cannot prove.
- CTA: one verb + URL (`www.sevenos.app` / `gallery.sevenos.app`).
- Provide an English gloss for every Tamil line so non-Tamil reviewers can check meaning.

If a VO already exists, transcribe it first (`Scripts/transcribe.py vo.mp3 --lang ta --json`) and write on-screen
copy to its word timings instead of rewriting it.

Shared rules: `docs/STANDARDS.md` · pipeline: `docs/PIPELINE.md`.
