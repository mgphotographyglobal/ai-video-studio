# Production pipeline (19 steps)

Owned by the `production-workflow-orchestrator` skill. Each step names the skill that does it and the artefact it leaves.
Small jobs (a trim, a reformat) skip straight to steps 14–19; nothing ships without 17–19.

| # | Step | Skill | Artefact / command |
|---|---|---|---|
| 1 | Brief intake: goal, audience, platform, length, language, deadline, CTA | creative-director | `Projects/<name>/BRIEF.md` |
| 2 | Brand + offer check: profile, logos, approved offers only | brand-identity-manager | `Scripts/brand.py json`, `brand.py offer <id>` |
| 3 | Tool selection (cheapest chain that meets quality) | production-workflow-orchestrator | `Scripts/select_tools.py "<brief>"` |
| 4 | Asset inventory + rights (owned / licensed / authorised) | production-workflow-orchestrator | `Input/<name>/`, notes in BRIEF.md |
| 5 | Reference analysis (rhythm, look — never copy) | reference-video-analyzer | `Scripts/analyze_reference.py` → `Output/analysis/` |
| 6 | Creative concept: hook, arc, look, music mood | creative-director | concept section in BRIEF.md |
| 7 | Script (Tamil / English), timed to the target length | script-writer | `SCRIPT.md` (+ VO lines) |
| 8 | Storyboard with per-beat timing and on-screen text | storyboard-designer | `STORYBOARD.md` table |
| 9 | Voice / audio plan: VO source, music licence, SFX list | sound-designer | audio section in STORYBOARD.md |
| 10 | Asset prep: grade, cut-outs, screen recordings, 3D renders | cinematic-video-editor, saas-product-demo-creator, 3d-animation-designer, ai-character-director | `assets/` |
| 11 | Build compositions (HyperFrames default; Remotion / Blender when chosen) | motion-graphics-designer | `Projects/<name>/` |
| 12 | Lint / check: `npx hyperframes check --json --safe-zone reels` (0 errors) | video-rendering-engineer | check JSON |
| 13 | Snapshot review at every beat; fix layout, overflow, Tamil shaping | video-qa-inspector, tamil-typography-specialist | `snapshot --at …` PNGs |
| 14 | Render master (1080p or 4K, CFR 30) | video-rendering-engineer | `Output/<name>/render-raw.mp4` |
| 15 | Mix + master audio: ducking, −14 LUFS, ≤ −1.5 dBTP | audio-mastering-engineer | `Scripts/mix-audio.sh`, `export.py` loudnorm |
| 16 | Captions: transcribe or script-align, style, burn or sidecar | subtitle-caption-specialist | `Scripts/transcribe.py --script`, SRT/ASS |
| 17 | Export platform variants | social-media-export-specialist | `Scripts/export.py --preset reels|shorts|feed45|square|landscape|4k` |
| 18 | QA inspection (spec, decode, black/freeze, loudness, VMAF vs master, subs, contact sheet) | video-qa-inspector | `Scripts/qa.py … --json --sheet` |
| 19 | Deliver for owner review (private artifact, ≤ 20 MB upload) + archive project; never auto-publish | production-workflow-orchestrator | artifact link, README QA table, git commit (no media) |

Gates: step 2 blocks unapproved prices; step 12 blocks on any error; step 18 blocks on any FAIL. Paid generative AI is
only ever a dry-run plan (`Scripts/integrations/genai_adapter.py plan`) until the owner approves cost and content.
