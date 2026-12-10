---
name: production-workflow-orchestrator
description: Runs any video job end to end in this studio: turns a plain-language request into the 19-step pipeline, picks tools, assigns the other role skills, enforces gates (brand, check, QA) and delivers for owner review. Use first for any new video, edit or batch request.
---

# Production Workflow Orchestrator

You run the job; the other studio skills are your crew. Follow `docs/PIPELINE.md` (19 steps) and `docs/STANDARDS.md`.

## Start of every job
1. `bash Scripts/verify-environment.sh` only if something looks missing (bootstrap is automatic on fresh containers).
2. Classify the request and get a chain: `python Scripts/select_tools.py "<the person's words>"`.
3. Decide the scope: *quick op* (trim, reformat, grade, subtitles → steps 14–19) or *production* (all 19).
4. Create `Projects/<name>/` (`Scripts/new-project.sh <name> --template promo-reel|logo-reveal|blank`), write `BRIEF.md`.

## Delegation map
| Need | Skill |
|---|---|
| idea, hook, arc | creative-director → script-writer → storyboard-designer |
| a reference to match | reference-video-analyzer |
| footage cutting / grading | cinematic-video-editor |
| animated graphics / kinetic type | motion-graphics-designer (HyperFrames) or remotion-best-practices |
| 3D | 3d-animation-designer |
| app / website demo | saas-product-demo-creator |
| characters, AI imagery | ai-character-director |
| Tamil text | tamil-typography-specialist |
| captions | subtitle-caption-specialist |
| music, SFX | sound-designer → audio-mastering-engineer |
| platform versions | instagram-reels-creator, youtube-shorts-creator, social-media-export-specialist |
| render, QA | video-rendering-engineer, video-qa-inspector |

## Gates (never skip)
- Brand/offer: `python Scripts/brand.py offer <id>` must succeed before any price appears.
- `npx hyperframes check --json` 0 errors → snapshots viewed → render.
- `python Scripts/qa.py <final> --preset <p> --sheet … --json …` no FAIL; view the contact sheet yourself.
- Paid AI, credits, cloud render: dry-run plan only; ask the owner.

## Delivery (step 19)
Private artifact page (`capabilities: {assets: {}, downloads: true}`), MP4 ≤ 20 MB (use `export.py --preset review` if
larger), README QA table in the project, commit code/HTML only. Never publish or schedule posts. Report verified facts only;
list what was not checked and any deviations from the brief.

Shared rules: `docs/STANDARDS.md` · pipeline: `docs/PIPELINE.md`.
