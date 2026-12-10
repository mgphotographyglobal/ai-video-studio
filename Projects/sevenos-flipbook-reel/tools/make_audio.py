# Original score + SFX for the SevenOS Gallery Digital Flipbook reel, synthesised from scratch (no samples, loops or
# AI models) so both are fully owned. Every section and effect is placed on the Tamil VO timestamps (master timeline).
#   python tools/make_audio.py work/music.wav work/sfx.wav
# Helpers below are shared with Projects/sevenos-founding-100/tools/make_music.py.
import numpy as np, sys, wave
from scipy.signal import lfilter, butter, fftconvolve

SR = 48000; DUR = 46.5; N = int(SR * DUR)
BAR = 2.4; BEAT = BAR / 4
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

# ================================================================ MUSIC =========================================
# 0–6.74 the problem: dark A-minor pad, soft clock tick, low plucks
chords(0.0, 6.74, [[45, 48, 52], [45, 48, 52], [41, 45, 48]], [33, 33, 29], 620, 0.26, 0.2)
t = 0.3
while t < 6.6: noise_hit(t, 0.025, 5000, 11000, 60, pan=0.25); t += BEAT
for k, m in enumerate([57, 60, 64, 62, 57, 59]): pluck(m, 0.4 + k * 1.05, 0.06, decay=1.3, pan=-0.3, bright=0.5)
riser(5.6, 1.14, 0.08)
# 6.74 the change: warm F-major bloom
pad([41, 48, 53, 57, 60], 6.74, 2.4, 1500, 0.34); bass(29, 6.74, 2.4, 0.24)
for k, m in enumerate([72, 76, 79]): pluck(m, 6.8 + k * 0.18, 0.045, decay=1.6, bright=0.6)
# 9.12–12.55 reveal: rising chords, logo bell, cover opens on C
chords(9.12, 11.72, [[45, 48, 52, 57], [41, 45, 48, 53]], [33, 29], 1300, 0.28, 0.22)
bell(84, 10.34, 0.07); bell(91, 10.46, 0.045, 0.3)
riser(10.6, 1.12, 0.12)
pad([48, 55, 60, 64, 67], 11.72, 1.0, 2400, 0.34); bass(36, 11.72, 1.0, 0.26)
# 12.55–18.44 carousel + devices: optimistic arps, light half-time pulse
chords(12.55, 18.44, [[53, 57, 60, 64], [48, 52, 55, 60], [55, 59, 62, 67], [57, 60, 64, 69]], [29, 24, 31, 33], 1800, 0.28, 0.24, arp=12, arpgain=0.042, bright=0.9)
groove(12.55, 18.3, 0.45, half=True)
# 18.44–27.44 features: full but soft groove, bell on each feature
chords(18.44, 27.44, [[53, 57, 60, 64], [55, 59, 62, 67], [57, 60, 64, 69], [55, 59, 62, 67]], [29, 31, 33, 31], 2200, 0.27, 0.26, arp=12, arpgain=0.04, bright=1.0)
groove(18.44, 27.3, 0.62)
for tt, m in ((18.46, 84), (20.7, 88), (22.32, 86), (23.56, 84), (24.66, 91), (25.78, 88)): bell(m, tt, 0.045, pan=0.2)
# 27.44–34.64 no extra subscription: drop, low pulses, lift to bright C at 30.82
pad([45, 52, 57], 27.44, 3.38, 900, 0.3)
for tt in np.arange(27.44, 30.7, BEAT): bass(33, tt, BEAT * 0.8, 0.2)
boom(30.38, 0.3)
chords(30.82, 34.64, [[48, 55, 60, 64], [53, 57, 60, 65]], [36, 29], 2600, 0.3, 0.24, arp=12, arpgain=0.035, bright=0.8)
groove(30.82, 34.5, 0.45, half=True, hats=False)
# 34.64–40.3 emotion: warm pads + slow piano-like melody, no drums
chords(34.64, 40.3, [[41, 48, 53, 57], [45, 52, 57, 60], [43, 50, 55, 59], [41, 48, 53, 57]], [29, 33, 31, 29], 1100, 0.3, 0.18)
for tt, m in ((34.7, 72), (35.5, 74), (36.3, 76), (36.9, 79), (37.9, 77), (38.6, 76), (39.4, 74), (40.0, 72)):
    pluck(m, tt, 0.07, decay=1.8, pan=-0.15, bright=0.55); pluck(m - 12, tt, 0.03, decay=1.6, pan=0.2, bright=0.4)
riser(39.3, 1.14, 0.08)
# 40.44 brand: resolve on C major, bells, gentle pulse, ring out
pad([36, 48, 55, 60, 64, 67], 40.44, 6.2, 2800, 0.36); bass(36, 40.44, 6.0, 0.26)
for k, m in enumerate([72, 76, 79, 84]): pluck(m, 40.44 + k * 0.14, 0.06, decay=2.2, bright=0.7)
for tt in (41.9, 43.1, 44.3): bell(84, tt, 0.05)
groove(41.9, 45.4, 0.35, half=True, hats=False)
mL, mR = space(L, R)
write(sys.argv[1], mL, mR, 0.89, 1.4)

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
click(4.28, 0.18, 1400); whoosh(4.5, 0.45, 0.10, pan=0.3)
whoosh(6.35, 0.45, 0.16); impact(6.74, 0.55)
page_turn(7.72, 1.0, 0.5, 0.2)
whoosh(8.5, 0.8, 0.12, up=False)
whoosh(9.12, 1.1, 0.14)
shimmer(10.34, 0.07); noise_hit(10.34, 0.1, 200, 1200, 12)
whoosh(11.6, 0.35, 0.12); page_turn(11.78, 0.75, 0.45, 0.1); noise_hit(12.5, 0.12, 60, 500, 16)
for tt in (13.1, 13.88, 14.66): whoosh(tt, 0.8, 0.16, pan=0.35)
whoosh(15.35, 0.8, 0.2)
whoosh(16.35, 0.5, 0.1, pan=0.5); click(16.6, 0.1)
page_turn(16.95, 0.95, 0.45, 0.2)
whoosh(17.85, 0.8, 0.14)
page_turn(19.02, 0.85, 0.5, 0.15); page_turn(19.9, 0.85, 0.5, 0.25)
pop(20.72, 0.12)
whoosh(22.15, 0.4, 0.1, pan=0.4); click(22.32, 0.12); click(22.7, 0.06, 2600); click(23.1, 0.06, 2600)
click(23.58, 0.12); noise_hit(23.75, 0.05, 3000, 8000, 30)
bell(96, 24.68, 0.05); click(24.95, 0.12, 2200); pop(25.0, 0.1)
for i in range(5): pop(25.84 + i * 0.12, 0.07)
whoosh(27.45, 0.5, 0.1)
noise_hit(29.16, 0.12, 80, 900, 10); impact(30.38, 0.4)
whoosh(30.8, 0.45, 0.09)
whoosh(34.6, 0.7, 0.08, up=False)
page_turn(36.95, 1.25, 0.38, 0.2); page_turn(38.55, 1.2, 0.36, 0.25)
page_turn(40.08, 0.62, 0.4, -0.1); kick(40.66, 0.5); noise_hit(40.66, 0.2, 80, 700, 14)
shimmer(40.5, 0.08); impact(40.5, 0.22)
pop(41.9, 0.14); click(41.92, 0.1)
sL, sR = space(L, R, 0.18, 0.35)
write(sys.argv[2], sL, sR, 0.7, 0.4)
