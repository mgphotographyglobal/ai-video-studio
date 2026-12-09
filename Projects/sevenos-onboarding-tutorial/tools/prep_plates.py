#!/usr/bin/env python3
"""Build privacy-safe screen plates from the owner's recordings / screenshots.

* Landscape recordings (2732x2048 iPad, VFR HEVC): browser chrome (top 268 px) cropped, scaled to 2048x1334,
  re-timed piecewise to the edited narration (holds on static pages, speed-ups only where the UI does not change),
  CFR 30 fps H.264.
* Portrait screenshots (2048x2732): chrome (top 100 px) cropped, kept at 2048 wide.
* Every real email address, client/project name that is not the owner's demo ("Vino"), and the private album cover
  is blurred BEFORE anything leaves this script. Rects are in SOURCE pixels; video rects carry a source-time window.
Outputs -> assets/plates/ (git-ignored).
"""
import os, subprocess, sys
from PIL import Image, ImageFilter

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(R))
REC = os.path.join(REPO, 'Input', 'onboarding', 'rec')
SCR = os.path.join(R, 'assets', 'screens')
OUT = os.path.join(R, 'assets', 'plates')
os.makedirs(OUT, exist_ok=True)
SIDEBAR_EMAIL = (16, 1885, 320, 60)          # "riaajosephvj@…" under the sidebar, every studio page

def rec(n):
    return [os.path.join(REC, f) for f in sorted(os.listdir(REC)) if f.startswith(n + '-')][0]

# ---------------------------------------------------------------- stills
def still(name, src, blur=(), crop_top=268, scale_w=2048, frame_t=None, rec_src=None):
    if rec_src:
        tmp = os.path.join(OUT, '_tmp.png')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(frame_t), '-i', rec_src, '-frames:v', '1', tmp], check=True)
        src = tmp
    im = Image.open(src).convert('RGB')
    for (x, y, w, h) in blur:
        box = (x, y, x + w, y + h)
        im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(22)).filter(ImageFilter.GaussianBlur(22)), box)
    im = im.crop((0, crop_top, im.width, im.height))
    k = scale_w / im.width
    im = im.resize((scale_w, round(im.height * k)), Image.LANCZOS)
    im.save(os.path.join(OUT, name + '.png'), optimize=True)
    print('still', name, im.size)

# ---------------------------------------------------------------- videos
def video(name, src, segs, blur=(), crop_top=268):
    """segs: list of (src_a, src_b, out_dur). src_a == src_b -> hold that frame."""
    f = [f'[0:v]fps=60,setpts=PTS-STARTPTS[v0]']
    cur = 'v0'
    for i, (x, y, w, h, *win) in enumerate(blur):
        en = f":enable='between(t,{win[0]},{win[1]})'" if win else ''
        f.append(f'[{cur}]split[a{i}][b{i}];[b{i}]crop={w}:{h}:{x}:{y},boxblur={max(4, min(26, min(w, h) // 4 - 1))}:5[c{i}];[a{i}][c{i}]overlay={x}:{y}{en}[o{i}]')
        cur = f'o{i}'
    f.append(f'[{cur}]crop=iw:ih-{crop_top}:0:{crop_top},scale=2048:-2:flags=lanczos,split={len(segs)}' + ''.join(f'[s{i}]' for i in range(len(segs))))
    parts = []
    for i, (a, b, d) in enumerate(segs):
        if b <= a:
            f.append(f'[s{i}]trim=start={a}:duration=0.05,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={d},trim=duration={d},fps=30[p{i}]')
        else:
            f.append(f'[s{i}]trim=start={a}:end={b},setpts=(PTS-STARTPTS)*{d / (b - a):.6f},fps=30,trim=duration={d}[p{i}]')
        parts.append(f'[p{i}]')
    f.append(''.join(parts) + f'concat=n={len(segs)}:v=1:a=0,format=yuv420p[out]')
    dst = os.path.join(OUT, name + '.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter_complex', ';'.join(f), '-map', '[out]', '-an',
                    '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-g', '15', '-bf', '0', '-r', '30',
                    '-movflags', '+faststart', dst], check=True)
    dur = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', dst],
                         capture_output=True, text=True).stdout.strip()
    print('video', name, round(sum(s[2] for s in segs), 3), '->', dur)


def main(only=None):
    want = lambda n: not only or n in only
    S = SCR
    # ---- stills
    if want('login'):
        im = Image.open(os.path.join(S, '01-sign-in', 'live-login-1920x1080@2x.png'))
        still('login', os.path.join(S, '01-sign-in', 'live-login-1920x1080@2x.png'), crop_top=0)
    if want('dash'):
        still('dash', None, rec_src=rec('01'), frame_t=12.8, blur=[SIDEBAR_EMAIL])
    if want('upload'):
        still('upload', None, rec_src=rec('04'), frame_t=1.0, blur=[SIDEBAR_EMAIL])
    if want('workspace'):
        still('workspace', None, rec_src=rec('05'), frame_t=24.25, blur=[SIDEBAR_EMAIL])
    if want('albums'):
        still('albums', None, rec_src=rec('06'), frame_t=0.5, blur=[SIDEBAR_EMAIL])
    if want('published'):
        still('published', None, rec_src=rec('06'), frame_t=17.2, blur=[SIDEBAR_EMAIL])
    if want('form'):   # IMG_2525 — another project's header (name + client) and the account email blurred
        still('form', os.path.join(S, '08-album', 'IMG_2525-new-album-form.png'), crop_top=100,
              blur=[(590, 110, 520, 120), (506, 218, 420, 56), (16, 2570, 330, 60)])
    if want('form2'):  # IMG_2526 — private album cover photo + account email blurred
        still('form2', os.path.join(S, '08-album', 'IMG_2526-new-album-form-scrolled.png'), crop_top=100,
              blur=[(580, 2248, 180, 240), (16, 2570, 330, 60)])
    # ---- videos (segments: source a, source b, output seconds) — totals must equal the scene windows in spec.py
    if want('signin'):  # rec01: filled form (password-manager sheet before 3.9 s never used) -> Sign in tap 5.6 s
        video('signin', rec('01'), [(4.0, 4.0, 1.40), (4.0, 6.5, 2.50)],
              blur=[(1036, 1036, 660, 66), SIDEBAR_EMAIL])
    if want('drive'):   # rec02: dashboard -> Drive page -> Connect -> chooser -> consent -> Continue -> connected
        video('drive', rec('02'), [
            (1.14, 4.14, 3.00),      # 22.50-25.50 sidebar Google Drive tap 3.40 s -> 24.76
            (4.14, 8.30, 0.86),      # 25.50-26.36 static Drive page (compressed)
            (8.30, 8.90, 0.60),      # 26.36-26.96 Connect tap -> chooser
            (8.90, 12.60, 4.44),     # 26.96-31.40 account chooser (emails blurred)
            (12.60, 15.30, 0.90),    # 31.40-32.30 account tap + loading (compressed)
            (15.60, 15.60, 15.68),   # 32.30-47.98 consent screen held
            (16.00, 17.00, 1.00),    # 47.98-48.98 Continue tap 16.6 s -> 48.58
            (17.00, 25.30, 0.52),    # 48.98-49.50 loading (compressed)
            (25.30, 28.20, 2.90),    # 49.50-52.40 connected page
            (28.20, 28.20, 8.56)],   # 52.40-60.96 hold
            blur=[(1395, 700, 720, 820, 8.85, 15.35),          # chooser: every account name + email + avatar
                  (520, 1180, 560, 64, 15.25, 25.35),          # consent: signed-in email
                  (730, 1170, 560, 60, 25.25, 99),             # connected: account email
                  SIDEBAR_EMAIL])
    if want('project'):  # rec03: list (other projects blurred) -> New project -> typing -> dates -> Create project
        video('project', rec('03'), [
            (0.30, 0.30, 2.54),      # 61.00-63.54 hold on list
            (0.30, 1.90, 1.60),      # 63.54-65.14 New project tap 1.0 s -> 64.24
            (1.90, 4.80, 2.86),      # 65.14-68.00 project name "Vino"
            (4.80, 10.60, 1.90),     # 68.00-69.90 client name typed (3x)
            (10.60, 12.90, 0.95),    # 69.90-70.85 event date picker
            (12.90, 15.10, 1.67),    # 70.85-72.52 due date
            (15.10, 16.60, 1.38)],   # 72.52-73.90 Create project tap -> submitting
            blur=[(520, 930, 520, 960, 0, 1.25), (2280, 930, 420, 960, 0, 1.25), SIDEBAR_EMAIL])
    if want('uploading'):  # rec04 + rec05 joined (same upload, two recordings) -> 2 of 2 Ready
        a = os.path.join(OUT, '_u1.mp4'); b = os.path.join(OUT, '_u2.mp4')
        video('_u1', rec('04'), [(1.0, 27.4, 2.80)], blur=[SIDEBAR_EMAIL])
        video('_u2', rec('05'), [(0.0, 17.0, 1.80), (17.0, 22.0, 3.20)], blur=[SIDEBAR_EMAIL])
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a, '-i', b, '-filter_complex',
                        '[0:v][1:v]xfade=transition=fade:duration=0.3:offset=2.5,tpad=stop_mode=clone:stop_duration=0.8,format=yuv420p[v]', '-map', '[v]',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-g', '15', '-bf', '0', '-r', '30',
                        '-movflags', '+faststart', os.path.join(OUT, 'uploading.mp4')], check=True)
        print('video uploading 8.3')
    if want('publish'):  # rec06: Draft -> Publish tap 1.5 s -> spinner (compressed) -> Published 13.7 s
        video('publish', rec('06'), [
            (0.0, 0.0, 1.24),        # 139.70-140.94 hold
            (0.0, 1.5, 1.50),        # 140.94-142.44 Publish tap -> 142.44
            (1.5, 13.7, 2.32),       # 142.44-144.76 spinner (5.3x, nothing else changes)
            (13.7, 17.2, 3.50),      # 144.76-148.26 Published
            (17.2, 17.2, 0.94)],     # 148.26-149.20 hold
            blur=[SIDEBAR_EMAIL])
    for t in ('_tmp.png', '_u1.mp4', '_u2.mp4'):
        p = os.path.join(OUT, t)
        if os.path.exists(p): os.remove(p)


if __name__ == '__main__':
    main(set(sys.argv[1:]) or None)
