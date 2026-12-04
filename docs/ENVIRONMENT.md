# Environment and persistence

The studio runs in ephemeral Claude cloud containers (measured here: 4 CPU, 15 GB RAM, **no GPU**, Ubuntu 24.04,
Node 22, Python 3.13). Nothing installed in a container survives it, so **the repository is the source of truth**
and every tool is restored from pinned files.

## How a new session gets its tools

1. The cloud environment **AI Video Studio** has a setup script that runs `bash ai-video-studio/Scripts/setup.sh`
   when a container is built.
2. `Scripts/setup.sh` calls `Scripts/bootstrap.sh --with-vmaf --with-blender` (set `STUDIO_LIGHT=1` to skip both).
3. `Scripts/bootstrap.sh` is idempotent: each step is skipped when it is already satisfied (a warm restore takes
   about 4 s; a cold one is dominated by the CPU-torch wheel, Blender and the VMAF build).
4. `Scripts/verify.sh` (alias of `verify-environment.sh`) runs 44 version and functional checks;
   `--render` adds a HyperFrames render, `--json F` writes a machine-readable report.

| Tier | Flag | What it adds | Cost |
|---|---|---|---|
| core | (none) | apt: ffmpeg, Noto fonts, espeak-ng, mediainfo, imagemagick · `npm ci` · `.venv` with CPU torch + `requirements.txt` + `requirements-nodeps.txt` · fonts registered with fontconfig · yt-dlp config · HyperFrames + Remotion headless browsers | ~1.1 GB node_modules, ~3.3 GB .venv |
| VMAF | `--with-vmaf` | Netflix VMAF v3.0.0 CLI built from the pinned tag + commit (needs `xxd` for the built-in models; model JSONs also copied to `/usr/local/share/vmaf`) | ~2 min build, 2 MB |
| Blender | `--with-blender` | Blender 4.0.2 from Ubuntu apt (headless Cycles/EEVEE) | ~450 MB |
| models | `--with-models` | Whisper small, faster-whisper small, rembg isnet (CPU-sized only) | ~0.7 GB |

Models are otherwise downloaded on first use into `~/.cache` (never into the repo). Whisper/faster-whisper
`medium` (used for Tamil) is fetched the first time Tamil is transcribed. **No GPU model weights are ever
downloaded**; GPU-only tools are listed as `OPTIONAL — GPU REQUIRED` in the registry.

## Pinned versions

| What | Where pinned |
|---|---|
| Node packages (HyperFrames 0.10.10, Remotion 4.0.545, Three.js 0.187.0, GSAP 3.15.1, anime.js, lottie-web, Motion, React) | `package.json` + `package-lock.json` (`npm ci`) |
| Python packages | `requirements.txt` (exact `==`), `requirements-nodeps.txt` (MediaPipe, installed `--no-deps` so it cannot downgrade numpy/protobuf) |
| VMAF | tag + commit in `Scripts/bootstrap.sh` |
| Third-party Claude skills | commit + licence in each skill's `PROVENANCE.md` / `LICENSE-*` |
| Everything, with status | `config/tool-registry.json` → `docs/TOOLS.md`, `docs/SECURITY-LICENSES.md` (`Scripts/registry_docs.py`) |

## Known quirks (handled in code)

- `npm ci` deletes `node_modules/.remotion`, so bootstrap re-runs `remotion browser ensure`.
- Playwright is preinstalled globally; ES modules ignore `NODE_PATH`, so `Scripts/record_web.mjs` loads it with `createRequire`.
- faster-whisper 1.2.1 vs PyAV 19: audio is decoded by FFmpeg and passed as a numpy array.
- Ubuntu's Blender is built without OpenImageDenoise: set `use_denoising = False` for Cycles.
- Three.js 0.187 ships `three.module.js` + `three.core.js` (no `.min` builds); copy both into a project's `assets/vendor/`.
- YouTube blocks cloud IPs: ask the person for the file instead of `fetch.sh`.

## Credentials

None are stored in the repo. Paid providers read keys from environment variables named in
`config/integrations.example.json`; add them as the environment's network secrets only after the owner approves
that spend. `config/integrations.json` (local approvals) is git-ignored.

## Disk

Media lives in git-ignored `Input/`, `Output/`, `Music/` and `Projects/*/assets/**/*.mp4|wav|mp3`. Large caches
(`~/.cache/huggingface` ~1.9 GB, `~/.cache/whisper` ~2 GB with medium) can be deleted at any time; they are
re-fetched on demand.
