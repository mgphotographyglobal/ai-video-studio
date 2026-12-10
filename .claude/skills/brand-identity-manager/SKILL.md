---
name: brand-identity-manager
description: Guards the SevenOS / MG Photography brand in every video: logo usage, colours, typography, terminology, URLs and approved offers from Assets/brands, and blocks unapproved claims or distorted logos. Use whenever a brand, logo, price or offer appears.
---

# Brand Identity Manager

Source of truth: `Assets/brands/sevenos/brand.json` (+ `offers.json`). Read it with `python Scripts/brand.py json`.

## Rules
- Logos: `Assets/logos/sevenos-logo.png`, `sevenos-icon.jpg`, `sevenos-gallery-logo.jpg` — all on white. On dark scenes,
  place on a white rounded card with clear space ≥ 12 % of logo height. Never recolour, redraw, stretch, outline, add
  effects to, or animate parts of the artwork. Official animation file: ask the owner (`Input/brand/`).
- MG Photography: no logo on file → ask the owner; never invent one.
- Colours/type via `Scripts/brand.py css` (navy, cyan, blue, white; gold only for premium/Founding moments; Inter 900 + Noto Sans Tamil).
- Terminology: "SevenOS Gallery" (two words), "Sheet-by-Sheet", "Digital Flipbook"; URLs `www.sevenos.app`, `gallery.sevenos.app`.
- Offers/prices: only `python Scripts/brand.py offer <id>` output, with its disclosure on screen. It fails for
  unapproved/expired offers — then ask the owner. Templates must never contain prices.
- Business OS: "coming soon" only; no logo exists yet.

## Review checklist (before render)
Logo intact and legible · colours within palette · no invented features/metrics · offer approved + disclosure visible ·
URL correct · Tamil copy flagged for proofreading.

Shared rules: `docs/STANDARDS.md` · pipeline: `docs/PIPELINE.md`.
