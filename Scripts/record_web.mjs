#!/usr/bin/env node
// Browser screen recording for SaaS / website demos (Playwright, preinstalled Chromium). Public or owner-authorised pages only.
//
//   node Scripts/record_web.mjs <url> <out.mp4> [--device "iPhone 15 Pro" | --viewport 1280x800] [--scale 2]
//        [--duration 8] [--actions actions.json] [--screenshot shot.png] [--mode screencast|video] [--fps 30]
//
// --mode frames (default): deterministic — each output frame sets the scroll position on an eased timeline and takes a
//                full device-pixel screenshot (e.g. 1179x1977 for iPhone 15 Pro). Exact duration, crisp text. CSS animations
//                on the page run in real time, so they look faster; use screencast for animation-heavy pages.
// --mode screencast: Chrome DevTools screencast (real time, CSS-pixel resolution), re-timed to constant fps.
// --mode video: Playwright recordVideo (VP8 webm, softer) transcoded to MP4.
// actions.json: [{"wait":800},{"scroll":900,"ms":1600},{"click":"text=Login"},{"hover":"#cta"},{"type":["#q","wedding"]},{"goto":"https://…"}]
// Default actions: wait 1.2 s, smooth-scroll the page over the remaining duration.
// Never pass passwords on the command line; use an owner-provided storage state file (--storage state.json) instead.
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { createRequire } from 'node:module';
// Playwright is preinstalled globally in Claude cloud images (not a repo dependency, so its Chromium build matches)
const require = createRequire(import.meta.url);
const { chromium, devices } = require(require.resolve('playwright', { paths: [process.cwd(), ...(process.env.NODE_PATH || '').split(':'), '/opt/node-tools/node_modules'] }));

const argv = process.argv.slice(2);
const pos = argv.filter((a, i) => !a.startsWith('--') && !(i > 0 && argv[i - 1].startsWith('--')));
const opt = (k, d) => { const i = argv.indexOf('--' + k); return i >= 0 ? argv[i + 1] : d; };
const [url, out] = pos;
if (!url || !out) { console.error('usage: node Scripts/record_web.mjs <url> <out.mp4> [options]'); process.exit(2); }
const duration = parseFloat(opt('duration', '8')) * 1000;
const fps = parseInt(opt('fps', '30'), 10);
const mode = opt('mode', 'frames');
const deviceName = opt('device');
let ctxOpts = {};
if (deviceName) {
  if (!devices[deviceName]) { console.error(`unknown device "${deviceName}"`); process.exit(2); }
  ctxOpts = { ...devices[deviceName] };
} else {
  const [w, h] = opt('viewport', '1280x800').split('x').map(Number);
  ctxOpts = { viewport: { width: w, height: h }, deviceScaleFactor: parseFloat(opt('scale', '2')) };
}
if (opt('storage')) ctxOpts.storageState = opt('storage');
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'recweb-'));
if (mode === 'video') ctxOpts.recordVideo = { dir: tmp, size: { width: ctxOpts.viewport.width * (ctxOpts.deviceScaleFactor || 1), height: ctxOpts.viewport.height * (ctxOpts.deviceScaleFactor || 1) } };

const browser = await chromium.launch();
const ctx = await browser.newContext(ctxOpts);
const page = await ctx.newPage();

const frames = [];
let cdp;
if (mode === 'screencast') {
  cdp = await ctx.newCDPSession(page);
  cdp.on('Page.screencastFrame', async (f) => {
    frames.push({ t: f.metadata.timestamp, data: f.data });
    try { await cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }); } catch {}
  });
}

await page.goto(url, { waitUntil: 'networkidle', timeout: 45000 }).catch(() => page.goto(url, { waitUntil: 'load', timeout: 45000 }));
if (mode === 'screencast') {
  const vp = page.viewportSize(); const dsf = ctxOpts.deviceScaleFactor || 1;
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 95, maxWidth: Math.round(vp.width * dsf), maxHeight: Math.round(vp.height * dsf), everyNthFrame: 1 });
}
if (mode === 'frames') {
  const acts = (opt('actions') ? JSON.parse(fs.readFileSync(opt('actions'), 'utf8')) : null) || (() => {
    return null; })();
  await page.waitForTimeout(800);
  const maxY = await page.evaluate(() => document.documentElement.scrollHeight - innerHeight);
  const plan = acts || [{ wait: 1200 }, { scroll: Math.min(maxY, 2400), ms: Math.max(1000, duration - 2000) }, { wait: 800 }];
  let n = 0, y = 0;
  const shot = async () => { await page.screenshot({ path: path.join(tmp, `f${String(n++).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 92 }); };
  for (const a of plan) {
    if (a.wait) { const k = Math.round(a.wait / 1000 * fps); for (let i = 0; i < k; i++) await shot(); }
    else if (a.scroll) {
      const k = Math.max(1, Math.round((a.ms || 1200) / 1000 * fps)), y0 = y;
      for (let i = 1; i <= k; i++) {
        y = y0 + a.scroll * (0.5 - 0.5 * Math.cos(Math.PI * i / k));
        await page.evaluate((v) => window.scrollTo({ top: v, behavior: 'instant' }), y); await shot();
      }
    }
    else if (a.click) await page.click(a.click);
    else if (a.hover) await page.hover(a.hover);
    else if (a.type) await page.type(a.type[0], a.type[1], { delay: 40 });
    else if (a.goto) { await page.goto(a.goto, { waitUntil: 'networkidle' }); y = 0; }
  }
  if (opt('screenshot')) await page.screenshot({ path: opt('screenshot') });
  await ctx.close(); await browser.close();
  fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
  const r = spawnSync('ffmpeg', ['-y', '-v', 'error', '-framerate', String(fps), '-i', path.join(tmp, 'f%05d.jpg'),
    '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high',
    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: 'inherit' });
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log(JSON.stringify({ out, mode, frames: n, url }));
  process.exit(r.status === 0 ? 0 : 1);
}
const t0 = Date.now();
const actions = opt('actions') ? JSON.parse(fs.readFileSync(opt('actions'), 'utf8')) : null;
async function smoothScroll(dy, ms) {
  const steps = Math.max(1, Math.round(ms / 16));
  for (let k = 1; k <= steps; k++) {
    const e = 0.5 - 0.5 * Math.cos(Math.PI * k / steps), ePrev = 0.5 - 0.5 * Math.cos(Math.PI * (k - 1) / steps);
    await page.mouse.wheel(0, dy * (e - ePrev)); await page.waitForTimeout(16);
  }
}
if (actions) {
  for (const a of actions) {
    if (a.wait) await page.waitForTimeout(a.wait);
    else if (a.scroll) await smoothScroll(a.scroll, a.ms || 1200);
    else if (a.click) await page.click(a.click);
    else if (a.hover) await page.hover(a.hover);
    else if (a.type) await page.type(a.type[0], a.type[1], { delay: 60 });
    else if (a.goto) await page.goto(a.goto, { waitUntil: 'networkidle' });
  }
} else {
  await page.waitForTimeout(1200);
  const h = await page.evaluate(() => document.documentElement.scrollHeight - innerHeight);
  await smoothScroll(Math.min(h, 2400), Math.max(1000, duration - 1800));
}
const rest = duration - (Date.now() - t0); if (rest > 0) await page.waitForTimeout(rest);
if (opt('screenshot')) await page.screenshot({ path: opt('screenshot') });
if (mode === 'screencast') await cdp.send('Page.stopScreencast');
const vid = mode === 'video' ? page.video() : null;
await ctx.close(); await browser.close();

fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
const enc = ['-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-movflags', '+faststart'];
let r;
if (mode === 'screencast') {
  if (frames.length < 2) { console.error('no screencast frames captured'); process.exit(1); }
  // write frames + concat list with real durations, then resample to constant fps
  const list = [];
  frames.forEach((f, i) => {
    const p = path.join(tmp, `f${String(i).padStart(5, '0')}.jpg`); fs.writeFileSync(p, Buffer.from(f.data, 'base64'));
    const d = i + 1 < frames.length ? frames[i + 1].t - f.t : 1 / fps;
    list.push(`file '${p}'`, `duration ${Math.max(0.001, d).toFixed(4)}`);
  });
  list.push(`file '${path.join(tmp, `f${String(frames.length - 1).padStart(5, '0')}.jpg`)}'`);
  fs.writeFileSync(path.join(tmp, 'list.txt'), list.join('\n'));
  r = spawnSync('ffmpeg', ['-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', path.join(tmp, 'list.txt'),
    '-vf', `fps=${fps},scale=trunc(iw/2)*2:trunc(ih/2)*2`, ...enc, out], { stdio: 'inherit' });
} else {
  const webm = await vid.path();
  r = spawnSync('ffmpeg', ['-y', '-v', 'error', '-i', webm, '-vf', `fps=${fps},scale=trunc(iw/2)*2:trunc(ih/2)*2`, ...enc, out], { stdio: 'inherit' });
}
fs.rmSync(tmp, { recursive: true, force: true });
if (r.status !== 0) process.exit(1);
console.log(JSON.stringify({ out, mode, frames: frames.length || undefined, url }));
