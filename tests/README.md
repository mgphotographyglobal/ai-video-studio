# Functional test suite

```bash
.venv/bin/python tests/run_all.py                    # all 19 tests (~10–20 min on 4 CPUs; Tamil medium model dominates)
.venv/bin/python tests/run_all.py -k tamil           # tests whose name contains "tamil"
.venv/bin/python tests/run_all.py --fresh-restore    # first re-run Scripts/bootstrap.sh, then the suite
```

Each test makes real media and measures it; none of them only checks that a tool is installed.
Reports go to `Output/tests/` (git-ignored): `report.md`, `report.json` and `sha256-manifest.json` for every artifact.

| # | Test | Passes when |
|---|---|---|
| 1 | env_restore | bootstrap finishes and all `verify-environment.sh` checks pass |
| 2 | hyperframes_render_vertical | 1080×1920 render with the expected frame count |
| 3 | gsap_animation | a GSAP-tweened box is measured at the expected pixel positions |
| 4 | threejs_animation | a lit Three.js cube is visible and changes between frames |
| 5 | remotion_render | Remotion renders the fixture to 60 frames at 1080×1920 |
| 6 | logo_animation | the logo-reveal template renders the logo on its white card |
| 7 | tamil_shaping | HarfBuzz/RAQM shaping differs from basic layout; libass draws Tamil; fontconfig resolves Noto Sans Tamil |
| 8 | transcription_english | WER ≤ 0.15 on a synthesised English line (faster-whisper small, product-name prompt) |
| 9 | transcription_tamil | language detected as `ta` and ≥ 4 of the key Tamil/product terms recognised (medium) |
| 10 | english_subtitles_and_sync | script-aligned cues start within 0.25 s of the measured speech onsets; QA subtitle check not FAIL |
| 11 | tamil_subtitles | 5 script cues incl. the Tamil line, Tamil cue placed on its speech (4.5–5.8 s), fits the safe width |
| 12 | audio_mixing | music under the voice is ≥ 3 dB quieter than in a no-duck mix |
| 13 | loudness_normalisation | a −30 LUFS clip exports at −14 ±1 LUFS with true peak ≤ −1.0 dBTP |
| 14 | background_removal | rembg foreground covers 3–90 % of the frame |
| 15 | scene_detection | exactly the 2 synthetic cuts, each within 1 frame of 2.0 s / 4.0 s |
| 16 | browser_screen_recording | Playwright frames-mode recording has the right size, frame count and duration |
| 17 | compression_and_vmaf | a 3 MB size-targeted export keeps VMAF mean ≥ 90 vs the master |
| 18 | blender_render | headless Cycles render produces a non-empty image |
| 19 | integrity_validation | `qa.py` passes a good file and rejects a truncated one |

Run `Scripts/registry_docs.py --check` after editing the registry; it keeps `docs/TOOLS.md` and `docs/SECURITY-LICENSES.md` in step with the registry.
