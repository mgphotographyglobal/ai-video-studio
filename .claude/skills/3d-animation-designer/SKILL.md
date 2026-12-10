---
name: 3d-animation-designer
description: Creates 3D motion: rotating logos and devices, product turntables, depth scenes and camera moves with Three.js (inside HyperFrames/Remotion, CPU-renderable) or Blender (headless Cycles/EEVEE) for modelled scenes. Use when a brief asks for 3D, depth, orbit or a device mock-up.
---

# 3D Animation Designer

## Choose
- **Three.js in HyperFrames** (default): extruded type, floating device with a screen texture, particle fields, glass cards.
  Renders through headless Chrome (SwiftShader on CPU) — keep scenes light: ≤ 50k triangles, ≤ 2 lights + env, no shadows
  unless essential, textures ≤ 2048 px. Drive everything from the GSAP timeline time (seekable), never `requestAnimationFrame` clocks.
- **Blender 4.0** (`blender -b`): true modelled scenes, physically lit product shots. CPU only: Cycles 32–64 samples at
  1080p is minutes per frame — prefer EEVEE, or render stills/short loops and composite. This build lacks OpenImageDenoise:
  set `scene.cycles.use_denoising = False`. Render PNG sequences to `Output/<job>/3d/` then encode with FFmpeg.
- 2.5D parallax of stills (layers from rembg) is often enough and is much cheaper.

## Three.js references (vendored, MIT, CloudAI-X/threejs-skills @0e18186)
Load only what you need from `references/`: `threejs-fundamentals.md`, `threejs-geometry.md`, `threejs-materials.md`,
`threejs-lighting.md`, `threejs-textures.md`, `threejs-animation.md`, `threejs-shaders.md`, `threejs-postprocessing.md`,
`threejs-loaders.md`, `threejs-performance.md`, `threejs-asset-pipeline.md` (+ interaction, react-three-fiber).

## Seekable Three.js in HyperFrames
Render in a GSAP `onUpdate`: `tl.eventCallback('onUpdate', () => { obj.rotation.y = tl.time()*0.8; renderer.render(scene, cam); })`
and call it once at build so frame 0 is drawn. Copy `node_modules/three/build/three.module.js` **and** `three.core.js` (0.187 has no .min builds) to `assets/vendor/`.

## Brand
Logos stay flat on a card or as a textured plane — never extrude or re-letter the SevenOS logo without explicit approval.

Shared rules: `docs/STANDARDS.md` · pipeline: `docs/PIPELINE.md`.
