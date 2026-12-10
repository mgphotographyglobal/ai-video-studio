---
name: ai-character-director
description: Directs character-driven visuals from supplied or generated stills: consistent character sheets, shot lists, cut-outs and 2.5D parallax animation locally, and dry-run prompts for paid image/video generators pending owner approval. Use when a video features people or characters.
---

# AI Character Director

## Truth rule
Stills animated with parallax, push-ins and screen replacement are **animation**, not "AI-generated footage". Say exactly
what was made. Real generative video (Veo, Kling, Runway, Sora, Higgsfield, HeyGen) is paid → only
`python Scripts/integrations/genai_adapter.py plan --provider <p> --prompt …` until the owner approves cost and content.

## Character bible (before any shot)
Name, age range, face/hair/wardrobe, palette, camera/lens, lighting, setting. Reuse the same reference image + wording
for every shot; list continuity breaks you see (face drift, props) instead of hiding them.

## Local animation path (free)
- Cut-outs: `rembg i in.jpg fg.png -m isnet-general-use`; for screens, key the green/white screen and composite real
  product footage behind it with a perspective quad (see `Projects/sevenos-founding-100/tools/prep_shots.py`).
- Motion: background push-in slower than the subject (2.5D), settle-in 0.4 s, slow push 3–6 %; flashes and light sweeps
  on beats. MediaPipe face landmarks help keep text off faces.
- Upscaled stills look soft: keep moves gentle; never zoom past the source resolution by > 1.5×.

## Ethics
No real people's likeness without consent; no fake testimonials; no client photos from galleries without permission.

Shared rules: `docs/STANDARDS.md` · pipeline: `docs/PIPELINE.md`.
