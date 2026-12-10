# Original score + SFX for the SevenOS Gallery Studio Branding reel, synthesised from scratch (no samples, loops or
# AI models) so both are fully owned. Helpers copied from Projects/sevenos-flipbook-reel/tools/make_audio.py.
# Every section and effect is placed on the trimmed Tamil VO timeline (video time).
#   python tools/make_audio.py work/music.wav work/sfx.wav
import numpy as np, sys, wave
from scipy.signal import lfilter, butter, fftconvolve
SR = 48000; DUR = 45.6; N = int(SR * DUR)
BAR = 2.5; BEAT = BAR / 4
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(23)
def mf(m): return 440.0 * 2 ** ((m - 69) / 12)
def idx(t): return int(round(t * SR))
def lowpass(x, fc, o=2): b, a = butter(o, min(fc, SR / 2 - 100) / (SR / 2), "low"); return lfilter(b, a, x)
def highpass(x, fc, o=2): b, a = butter(o, fc / (SR / 2), "high"); return lfilter(b, a, x)
def bandpass(x, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], "band"); return lfilter(b, a, x)

def add(sig, t, gain=1.0, pan=0.0):
    i = idx(t); j = min(N, i + len(sig))
    if j <= i: return
    s = sig[: j - i] * gain
    L[i:j] += s * np.cos((pan + 1) * np.pi / 4); R[i:j] += s * np.sin((pan + 1) * np.pi / 4)

def env(n, a, rel):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, int(rel * SR))
    e[:na] = np.linspace(0, 1, na)
    if nr < n: e[-nr:] *= np.linspace(1, 0, nr)
    return e

def saw(f, n, harm=14, det=0.0):
    t = np.arange(n) / SR; x = np.zeros(n)
    for h in range(1, harm + 1):
        if f * h > 9000: break
        x += np.sin(2 * np.pi * f * (1 + det) * h * t + h) / h
    return x

def pad(notes, t0, dur, cutoff, gain):
    n = int((dur + 1.2) * SR)
    for m in notes:
        for d, p in ((-0.004, -0.6), (0.0, 0.0), (0.005, 0.6)):
            add(lowpass(saw(mf(m), n, det=d), cutoff) * env(n, 0.8, 1.2), t0, gain / len(notes), p)

def bass(m, t0, dur, gain):
    n = int((dur + 0.3) * SR); t = np.arange(n) / SR
    add((np.sin(2 * np.pi * mf(m) * t) + 0.25 * np.sin(4 * np.pi * mf(m) * t)) * env(n, 0.02, 0.25), t0, gain)

def pluck(m, t0, gain, decay=0.9, pan=0.0, bright=1.0):
    n = int(2.2 * SR); t = np.arange(n) / SR; f = mf(m); x = np.zeros(n)
    for h, a in ((1, 1.0), (2, 0.5 * bright), (3, 0.28 * bright), (4, 0.16 * bright), (5, 0.08 * bright)):
        x += a * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (1.0 / decay) * (1 + 0.6 * h))
    add(x * np.minimum(1, t / 0.004), t0, gain, pan)

def bell(m, t0, gain, pan=0.0):
    n = int(3.0 * SR); t = np.arange(n) / SR; f = mf(m)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 1.4) + 0.5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 3) \
        + 0.25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 6)
    add(x * np.minimum(1, t / 0.002), t0, gain, pan)

def kick(t0, gain):
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 48 + 110 * np.exp(-t * 28); add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5), t0, gain)

def noise_hit(t0, gain, lo, hi, dec, pan=0.0):
    n = int(0.35 * SR); t = np.arange(n) / SR
    add(bandpass(rng.standard_normal(n), lo, hi) * np.exp(-t * dec), t0, gain, pan)

def riser(t0, dur, gain):
    n = int(dur * SR); t = np.arange(n) / SR; x = rng.standard_normal(n); out = np.zeros(n); seg = int(0.05 * SR)
    for s in range(0, n, seg):
        lo = 300 + 5000 * (s / n) ** 2
        out[s:s + seg] = bandpass(x[max(0, s - 2000):s + seg], lo, lo * 2.2)[-len(out[s:s + seg]):]
    add(out * (t / dur) ** 2.2, t0, gain)

def boom(t0, gain):
    n = int(2.5 * SR); t = np.arange(n) / SR
    f = 40 + 60 * np.exp(-t * 6); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6)
    x += 0.4 * lowpass(rng.standard_normal(n), 1800) * np.exp(-t * 4)
    add(x, t0, gain)

def groove(t0, t1, gain=1.0, half=False, hats=True):
    t = t0; k = 0
    while t < t1 - 0.01:
        if half:
            if k % 4 == 0: kick(t, 0.4 * gain)
            if k % 4 == 2: noise_hit(t, 0.08 * gain, 900, 5000, 18)
        else:
            if k % 2 == 0: kick(t, 0.42 * gain)
            if k % 4 in (1, 3): noise_hit(t, 0.09 * gain, 900, 5000, 22)
        if hats: noise_hit(t + BEAT / 2, 0.03 * gain, 6000, 12000, 50, pan=-0.2)
        t += BEAT; k += 1

def chords(t0, t1, prog, roots, cutoff, pgain, bgain, arp=None, arpgain=0.05, bright=0.8):
    t = t0; b = 0
    while t < t1 - 0.05:
        d = min(BAR, t1 - t); ch = prog[b % len(prog)]
        pad(ch, t, d, cutoff, pgain); bass(roots[b % len(roots)], t, d, bgain)
        if arp:
            seq = ch + [ch[1] + 12, ch[2] + 12, ch[0] + 12]
            for k in range(int(d / (BEAT / 2))):
                pluck(seq[k % len(seq)] + arp, t + k * BEAT / 2, arpgain, decay=0.6, pan=(-0.4 if k % 2 else 0.4), bright=bright)
        t += BAR; b += 1


def write(path, l, r, peak, fade_s=1.6):
    fade = np.ones(N); nf = int(fade_s * SR); fade[-nf:] = np.linspace(1, 0, nf) ** 2
    st = np.stack([l * fade, r * fade], 1); st /= max(1e-9, np.max(np.abs(st))) / peak
    w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close(); print("wrote", path)

def space(l, r, amt=0.35, decay=0.55):
    irn = int(2.6 * SR); tt = np.arange(irn) / SR
    irL = lowpass(rng.standard_normal(irn) * np.exp(-tt / decay), 6000); irR = lowpass(rng.standard_normal(irn) * np.exp(-tt / decay), 6000)
    irL /= np.sqrt(np.sum(irL ** 2)); irR /= np.sqrt(np.sum(irR ** 2))
    return highpass(l + amt * fftconvolve(l, irL)[:N], 30), highpass(r + amt * fftconvolve(r, irR)[:N], 30)


# ================================================================ MUSIC (key of D minor -> F major lift) ========
# 0–5.0 opening: dark pad, low pulse, riser into the logo at 5.0
pad([38, 45, 50, 53], 0.0, 5.0, 700, 0.28); bass(26, 0.0, 5.0, 0.18)
for tt in np.arange(0.0, 4.9, BEAT): kick(tt, 0.16)
for k, (tt, m) in enumerate(((0.05, 62), (2.0, 65), (3.35, 69))): bell(m + 12, tt, 0.05, pan=(-0.3 + 0.3 * k))
riser(3.6, 1.4, 0.10)
# 5.0–7.4 logo bloom (F major)
pad([41, 48, 53, 57, 60], 5.0, 2.5, 2200, 0.34); bass(29, 5.0, 2.4, 0.22)
for k, m in enumerate([72, 76, 79, 84]): pluck(m, 5.02 + k * 0.12, 0.05, decay=1.8, bright=0.7)
# 7.3–22.0 settings walkthrough: light arps + soft groove
chords(7.3, 22.0, [[50, 53, 57, 60], [46, 50, 53, 58], [41, 45, 48, 53], [48, 52, 55, 60]], [38, 34, 29, 36], 1900, 0.26, 0.22, arp=12, arpgain=0.034, bright=0.85)
groove(9.8, 21.9, 0.5)
# 22.0–29.8 client gallery: warmer, fuller
chords(22.0, 29.8, [[46, 50, 53, 58], [48, 52, 55, 60], [45, 48, 53, 57], [50, 53, 57, 62]], [34, 36, 33, 38], 2400, 0.28, 0.24, arp=12, arpgain=0.034, bright=1.0)
groove(22.0, 29.6, 0.6)
# 29.8–36.9 the point: drop to a low pulse, impact on "கிடையாது" 31.82, build to FREE
pad([38, 45, 50], 29.8, 7.1, 900, 0.3)
for tt in np.arange(29.8, 36.8, BEAT / 2): bass(26, tt, BEAT * 0.4, 0.14)
boom(31.82, 0.3)
riser(35.2, 1.76, 0.14)
# 36.96 FREE: bright F-major hit, then 38.3 brand resolve
pad([41, 53, 57, 60, 65, 69], 36.96, 1.6, 3000, 0.38); bass(29, 36.96, 1.5, 0.26); kick(36.96, 0.5)
for k, m in enumerate([77, 81, 84, 89]): pluck(m, 37.0 + k * 0.09, 0.05, decay=1.5, bright=0.8)
chords(38.3, 43.3, [[41, 48, 53, 57], [46, 50, 53, 58]], [29, 34], 2200, 0.28, 0.2, arp=12, arpgain=0.028, bright=0.7)
groove(40.1, 43.2, 0.35, half=True, hats=False)
pad([41, 48, 53, 57, 60, 65], 43.3, 2.3, 2600, 0.34); bass(29, 43.3, 2.2, 0.22)
for tt in (43.3, 44.2): bell(84, tt, 0.045)
mL, mR = space(L, R)
write(sys.argv[1], mL, mR, 0.89, 1.2)

# ================================================================ SFX ===========================================
L = np.zeros(N); R = np.zeros(N)
def page_turn(t0, dur, gain, pan=0.0):
    """Paper turn: filtered swish whose energy follows the leaf, sparse crinkle, soft flap on landing."""
    n = int((dur + 0.35) * SR); t = np.arange(n) / SR; u = np.clip(t / dur, 0, 1)
    envl = np.sin(np.pi * u) ** 1.6 * (t < dur)
    sw = bandpass(rng.standard_normal(n), 1200, 6500) * envl
    imp = (rng.random(n) < 70 / SR * envl) * rng.standard_normal(n)
    cr = bandpass(imp, 2500, 9000) * 6
    tf = t - dur * 0.9; flap = np.where(tf > 0, lowpass(rng.standard_normal(n), 700) * np.exp(-np.maximum(tf, 0) * 30), 0)
    add(sw * 0.8 + cr * 0.35 + flap * 1.4, t0, gain, pan)

def whoosh(t0, dur, gain, up=True, pan=0.0):
    n = int(dur * SR); t = np.arange(n) / SR; x = rng.standard_normal(n); out = np.zeros(n); seg = int(0.03 * SR)
    for s in range(0, n, seg):
        q = s / n; c = 400 + 3800 * (q if up else 1 - q) ** 1.5
        out[s:s + seg] = bandpass(x[max(0, s - 1500):s + seg], c, c * 2.4)[-len(out[s:s + seg]):]
    add(out * np.sin(np.pi * t / dur) ** 2, t0, gain, pan)

def impact(t0, gain):
    boom(t0, gain); noise_hit(t0, gain * 0.5, 80, 900, 9)

def click(t0, gain, f=1800):
    n = int(0.05 * SR); t = np.arange(n) / SR
    add(np.sin(2 * np.pi * f * t) * np.exp(-t * 120), t0, gain); noise_hit(t0, gain * 0.4, 2500, 7000, 140)

def pop(t0, gain):
    n = int(0.09 * SR); t = np.arange(n) / SR; f = 320 + 900 * (t / 0.09)
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40), t0, gain)

def shimmer(t0, gain):
    for k, m in enumerate([84, 88, 91, 96]): bell(m, t0 + k * 0.05, gain * (1 - 0.15 * k), pan=(-0.4 + 0.27 * k))

impact(0.03, 0.22)

def chime(t0, gain):  # soft confirmation: two bell partials a fifth apart
    bell(88, t0, gain, -0.2); bell(95, t0 + 0.09, gain * 0.8, 0.2)

# opening + logo
noise_hit(0.0, 0.10, 100, 900, 10); whoosh(0.0, 0.5, 0.06)
for tt in (0.12, 2.32, 3.67): whoosh(max(0.0, tt - 0.15), 0.35, 0.07, pan=0.2); noise_hit(tt + 0.05, 0.06, 150, 1200, 18)
whoosh(4.6, 0.5, 0.10, up=False)
impact(5.0, 0.35); shimmer(5.05, 0.07); shimmer(5.5, 0.05)
# settings
whoosh(7.0, 0.7, 0.16)
noise_hit(8.6, 0.05, 2000, 7000, 80)
whoosh(12.5, 0.6, 0.10, pan=-0.3)
click(13.45, 0.12, 2200); click(14.75, 0.20); noise_hit(14.75, 0.06, 300, 2000, 40)
whoosh(15.65, 0.4, 0.08); click(15.96, 0.12, 2200)
whoosh(16.9, 0.45, 0.08, pan=-0.3); click(17.3, 0.12, 2200)
whoosh(18.4, 0.4, 0.08); click(18.86, 0.12, 2200)
whoosh(19.4, 0.45, 0.08, pan=0.3); click(19.95, 0.12, 2200)
click(21.3, 0.20); chime(21.5, 0.05)
# client gallery
whoosh(21.85, 0.7, 0.16, up=False); whoosh(22.0, 0.7, 0.12)
whoosh(25.0, 0.6, 0.10); click(25.35, 0.12, 2400); shimmer(25.4, 0.035)
whoosh(26.85, 1.0, 0.09, up=False); whoosh(27.95, 0.9, 0.07, up=False)
click(28.45, 0.12, 2400)
# the point
whoosh(29.55, 0.6, 0.14, up=False)
for tt in (29.95, 30.15, 31.3): noise_hit(tt, 0.08, 120, 1500, 22)
impact(31.82, 0.45)
whoosh(32.55, 0.5, 0.12)
noise_hit(34.25, 0.10, 120, 1500, 18)
noise_hit(32.97, 0.14, 100, 1400, 14); kick(32.97, 0.25)
for k in range(10): click(34.3 + k * 0.15 * (1 + k * 0.08), 0.05, 2600 + 120 * k)
impact(36.96, 0.6); shimmer(37.0, 0.08)
# ending
whoosh(37.95, 0.6, 0.12, up=False)
impact(38.3, 0.22); shimmer(38.35, 0.07); shimmer(38.9, 0.05)
for tt in (40.3, 41.2, 42.0): noise_hit(tt, 0.05, 1500, 6000, 50)
pop(42.85, 0.10); chime(43.2, 0.04)
shimmer(44.1, 0.04)
write(sys.argv[2], L, R, 0.89, 0.8)
