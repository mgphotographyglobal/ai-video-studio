# Original score for the Founding 100 Studios commercial, synthesised from scratch (no samples, loops or AI model),
# so it is fully owned. 100 BPM (bar 2.4 s). Sections follow the VO arc:
#   0–11.6   engaging → tension (A minor pad, ticking clock, low plucks)
#   11.6–21.4 discovery / optimistic (F–C–G–Am arpeggios, filter opening)
#   21.4–28.84 prestigious build (sustained pads, gold bells, noise riser into the reveal)
#   28.84 reveal hit → 30.9–46.5 rhythmic offer groove (kick, claps, hats, bass ostinato)
#   46.5–55.9 premium (wide major pads, bells, half-time groove)
#   55.9–68.4 uplifting finale (full groove, rising arps, resolve on C at 64.2, ring out)
import numpy as np, sys, wave
from scipy.signal import lfilter, butter, fftconvolve

SR = 48000; DUR = 68.4; N = int(SR * DUR)
BAR = 2.4; BEAT = BAR / 4
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(11)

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

# 0–11.6 tension
pad([45, 52], 0.0, 1.2, 600, 0.3)
chords(0.0, 11.6, [[45, 48, 52], [45, 48, 52], [41, 45, 48], [40, 44, 47]], [33, 33, 29, 28], 650, 0.3, 0.26)
t = 0.0
while t < 11.5:
    noise_hit(t, 0.035, 5000, 11000, 60, pan=0.25); t += BEAT
for k, m in enumerate([57, 60, 64, 62, 57, 60, 59, 56]): pluck(m, 0.6 + k * 1.2, 0.08, decay=1.3, pan=-0.3, bright=0.5)
riser(10.0, 1.6, 0.12)
# 11.6–21.38 discovery, optimistic
chords(11.6, 21.38, [[53, 57, 60], [48, 52, 55], [55, 59, 62], [57, 60, 64]], [29, 24, 31, 33], 1400, 0.3, 0.26, arp=12, arpgain=0.05)
bell(84, 14.2, 0.08); bell(88, 14.35, 0.06, 0.3)
groove(16.38, 21.2, 0.55, half=True)
# 21.38–28.84 prestige build
chords(21.38, 28.84, [[53, 57, 60, 64], [55, 59, 62, 67], [57, 60, 64, 69], [55, 59, 62, 67]], [29, 31, 33, 31], 1800, 0.32, 0.24)
for k in range(6): bell([76, 79, 81, 84, 83, 88][k], 21.6 + k * 1.2, 0.05, pan=(-0.3 if k % 2 else 0.3))
riser(26.2, 2.64, 0.24)
# 28.84 reveal
boom(28.84, 0.5); boom(29.88, 0.4)
pad([48, 55, 60, 64, 67], 28.84, 2.0, 3000, 0.36); bass(36, 28.84, 2.0, 0.3)
bell(84, 29.88, 0.1); bell(91, 30.0, 0.06, 0.4)
# 30.92–46.54 rhythmic offer groove
chords(30.92, 46.54, [[48, 52, 55], [55, 59, 62], [57, 60, 64], [53, 57, 60]], [36, 31, 33, 29], 2400, 0.28, 0.3, arp=12, arpgain=0.045, bright=1.0)
groove(30.92, 46.4, 0.9)
for tt in (35.9, 38.12, 40.5, 44.98): bell(84, tt, 0.07)
# 46.54–55.92 premium
chords(46.54, 55.92, [[48, 55, 60, 64], [53, 57, 60, 65], [45, 52, 57, 60], [55, 59, 62, 67]], [36, 29, 33, 31], 2600, 0.34, 0.26)
groove(46.54, 55.8, 0.6, half=True)
for k in range(8): bell([79, 84, 83, 79, 77, 81, 79, 83][k], 46.8 + k * 1.2, 0.045, pan=(-0.3 if k % 2 else 0.3))
riser(54.4, 1.5, 0.14)
# 55.92–64.22 uplifting finale
chords(55.92, 64.22, [[53, 57, 60, 64], [55, 59, 62, 67], [57, 60, 64, 69], [55, 59, 62, 67]], [29, 31, 33, 31], 3200, 0.32, 0.3, arp=12, arpgain=0.055, bright=1.0)
groove(55.92, 64.1, 1.0)
riser(62.6, 1.62, 0.16)
# 64.22 resolve on C major, ring out
boom(64.22, 0.35); kick(64.22, 0.4)
pad([48, 55, 60, 64, 67], 64.22, 3.2, 2600, 0.36); bass(36, 64.22, 3.2, 0.28)
for k, m in enumerate([72, 76, 79, 84]): pluck(m, 64.22 + k * 0.15, 0.07, decay=2.0, bright=0.7)
groove(64.22, 66.6, 0.55, half=True, hats=False)

# space + master
irn = int(2.6 * SR); tt = np.arange(irn) / SR
irL = lowpass(rng.standard_normal(irn) * np.exp(-tt / 0.55), 6000); irR = lowpass(rng.standard_normal(irn) * np.exp(-tt / 0.55), 6000)
irL /= np.sqrt(np.sum(irL ** 2)); irR /= np.sqrt(np.sum(irR ** 2))
mL = highpass(L + 0.35 * fftconvolve(L, irL)[:N], 30); mR = highpass(R + 0.35 * fftconvolve(R, irR)[:N], 30)
fade = np.ones(N); nf = int(1.8 * SR); fade[-nf:] = np.linspace(1, 0, nf) ** 2
st = np.stack([mL * fade, mR * fade], 1); st /= np.max(np.abs(st)) / 0.89
w = wave.open(sys.argv[1], "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()
print("wrote", sys.argv[1], DUR, "s")
