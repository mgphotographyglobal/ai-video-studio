---
name: saas-product-demo-creator
description: Produces SaaS / app product demos and feature videos for SevenOS Gallery and sevenos.app: scripted browser screen recordings on phone or desktop viewports, device frames, zoom-ins, cursor highlights and feature callouts. Use for walkthroughs, feature launches and app demo reels.
---

# SaaS Product Demo Creator

## Capture
```bash
node Scripts/record_web.mjs https://gallery.sevenos.app out.mp4 --device "iPhone 15 Pro" --duration 8      # phone
node Scripts/record_web.mjs https://sevenos.app out.mp4 --viewport 1440x900 --scale 2 --actions steps.json   # desktop
```
- Default `--mode frames` is deterministic and crisp (device pixels, exact duration). Use `--mode screencast` for
  pages with heavy CSS animation. `steps.json`: wait / scroll / click / hover / type / goto.
- Only public pages or demo accounts the owner provides (`--storage state.json`). Never type real credentials; blur
  client names, emails and photos that are not demo data before publishing.
- Existing owner footage of the app (e.g. `Projects/sevenos-founding-100/assets/video/*.mp4`) beats re-recording.

## Edit
- Put the recording in a device frame or a rounded card with soft shadow; push-in (scale 1→1.15) to the feature, then hold.
- One feature per beat: label chip + 2–5 word benefit; cursor/tap ripple at the interaction point.
- Speed ramps (2–4×) through loading; never fake UI that the product does not have — illustrate clearly as illustration.
- Feature names exactly as in `brand.json` (Photo sharing, Sheet-by-Sheet Album Photo Selection, Digital Flipbook).

Shared rules: `docs/STANDARDS.md` · pipeline: `docs/PIPELINE.md`.
