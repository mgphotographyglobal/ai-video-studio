# Original underscore for the SevenOS Gallery feature reel, synthesised from scratch (no samples,
# no third-party loops, no AI model) so it is fully owned and commercially usable.
# Arc (100 BPM, one bar = 2.4 s), aligned to the voice-over:
#   0–21 s   tension: dark minor pad, low bass, soft clock tick, sparse low plucks
#   21–33 s  curiosity: rising arpeggios, pad filter opens, noise riser into the reveal
#   33–45 s  uplifting: major progression, kick + soft claps, bright arpeggio
#   45–48 s  confident resolve on C major, ring-out
import numpy as np, sys
from scipy.signal import lfilter, butter, fftconvolve

SR = 48000
DUR = 48.0
N = int(SR * DUR)
BAR = 2.4
BEAT = BAR / 4
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(7)

def mf(m): return 440.0 * 2 ** ((m - 69) / 12)
def idx(t): return int(round(t * SR))

def lowpass(x, fc, order=2):
    b, a = butter(order, min(fc, SR / 2 - 100) / (SR / 2), "low"); return lfilter(b, a, x)
def highpass(x, fc, order=2):
    b, a = butter(order, fc / (SR / 2), "high"); return lfilter(b, a, x)
def bandpass(x, lo, hi):
    b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], "band"); return lfilter(b, a, x)

def add(sig, t, gain=1.0, pan=0.0):
    i = idx(t); j = min(N, i + len(sig))
    if j <= i: return
    s = sig[: j - i] * gain
    L[i:j] += s * np.cos((pan + 1) * np.pi / 4); R[i:j] += s * np.sin((pan + 1) * np.pi / 4)

def env(n, a, d_total, rel):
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
    for k, m in enumerate(notes):
        for d, p in ((-0.004, -0.6), (0.0, 0.0), (0.005, 0.6)):
            x = saw(mf(m), n, det=d)
            x = lowpass(x, cutoff) * env(n, 0.9, dur, 1.2)
            add(x, t0, gain / len(notes), p)

def bass(m, t0, dur, gain):
    n = int((dur + 0.3) * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * mf(m) * t) + 0.25 * np.sin(2 * np.pi * mf(m) * 2 * t)
    add(x * env(n, 0.05, dur, 0.4), t0, gain)

def pluck(m, t0, gain, decay=0.9, pan=0.0, bright=1.0):
    n = int(2.2 * SR); t = np.arange(n) / SR; f = mf(m); x = np.zeros(n)
    for h, a in ((1, 1.0), (2, 0.5 * bright), (3, 0.28 * bright), (4, 0.16 * bright), (5, 0.08 * bright)):
        x += a * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (1.0 / decay) * (1 + 0.6 * h))
    x *= np.minimum(1, t / 0.004)
    add(x, t0, gain, pan)

def kick(t0, gain):
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 48 + 110 * np.exp(-t * 28); ph = 2 * np.pi * np.cumsum(f) / SR
    add(np.sin(ph) * np.exp(-t * 7.5), t0, gain)

def noise_hit(t0, gain, lo, hi, dec, pan=0.0):
    n = int(0.35 * SR); t = np.arange(n) / SR
    x = bandpass(rng.standard_normal(n), lo, hi) * np.exp(-t * dec)
    add(x, t0, gain, pan)

def riser(t0, dur, gain):
    n = int(dur * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n); out = np.zeros(n); seg = int(0.05 * SR)
    for s in range(0, n, seg):  # sweep a band upward
        frac = s / n; lo = 300 + 4000 * frac ** 2; hi = lo * 2.2
        out[s:s + seg] = bandpass(x[max(0, s - 2000):s + seg], lo, hi)[-len(out[s:s + seg]):]
    add(out * (t / dur) ** 2.2, t0, gain)

# ---------------- arrangement ----------------
A0 = 1.8  # first bar of section A
# Intro drone (0–1.8): low A + E, slow swell
pad([45, 52], 0.0, 2.2, 500, 0.32)
bass(33, 0.0, 2.0, 0.22)

secA = [[57, 60, 64], [57, 60, 64], [53, 57, 60], [52, 56, 59], [57, 60, 64], [57, 60, 64], [50, 53, 57], [52, 56, 59]]
rootA = [33, 33, 29, 28, 33, 33, 26, 28]
for b, (ch, r) in enumerate(zip(secA, rootA)):
    t = A0 + b * BAR
    pad([m - 12 for m in ch], t, BAR, 650, 0.30)
    bass(r, t, BAR, 0.26)
    pluck(ch[0], t, 0.10, decay=1.4, pan=-0.3, bright=0.5)
    if b % 2 == 1: pluck(ch[2], t + 2 * BEAT, 0.07, decay=1.2, pan=0.3, bright=0.5)
    for k in range(4):  # clock tick
        noise_hit(t + k * BEAT, 0.035 if k % 2 == 0 else 0.022, 5000, 11000, 60, pan=0.25)

B0 = 21.0
secB = [[53, 57, 60, 64], [55, 59, 62, 67], [57, 60, 64, 69], [53, 57, 60, 65], [55, 60, 62, 67]]
rootB = [29, 31, 33, 29, 31]
for b, (ch, r) in enumerate(zip(secB, rootB)):
    t = B0 + b * BAR
    pad([m - 12 for m in ch], t, BAR, 900 + b * 600, 0.30)
    bass(r, t, BAR, 0.26)
    arp = ch + [ch[1] + 12, ch[2] + 12, ch[3] + 12, ch[1] + 12]
    for k in range(8):
        pluck(arp[k % len(arp)], t + k * BEAT / 2, 0.055 + 0.01 * b, decay=0.7, pan=(-0.4 if k % 2 else 0.4), bright=0.8)
riser(31.0, 2.05, 0.22)

C0 = 33.0
secC = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60], [60, 64, 67]]
rootC = [36, 31, 33, 29, 36]
for b, (ch, r) in enumerate(zip(secC, rootC)):
    t = C0 + b * BAR
    pad([m for m in ch] + [ch[0] - 12], t, BAR, 2600, 0.34)
    bass(r, t, BAR, 0.30)
    arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12]
    for k in range(8):
        pluck(arp[k % 4], t + k * BEAT / 2, 0.06, decay=0.6, pan=(-0.35 if k % 2 else 0.35), bright=1.0)
    for k in range(4):
        if t + k * BEAT >= 35.8:  # groove enters on the logo hit
            kick(t + k * BEAT, 0.42 if k in (0, 2) else 0.0)
            if k in (1, 3): noise_hit(t + k * BEAT, 0.09, 900, 5000, 22)
            noise_hit(t + k * BEAT + BEAT / 2, 0.03, 6000, 12000, 50, pan=-0.2)
# Resolve (45–48): C major, long ring
pad([48, 55, 60, 64, 67], 45.0, 2.6, 2200, 0.36)
bass(36, 45.0, 2.6, 0.28)
kick(45.0, 0.4)
pluck(72, 45.0, 0.08, decay=2.0, bright=0.7); pluck(76, 45.15, 0.06, decay=2.0, bright=0.7); pluck(79, 45.3, 0.06, decay=2.0, bright=0.7)

# ---------------- space + master ----------------
ir_n = int(2.6 * SR); tt = np.arange(ir_n) / SR
irL = rng.standard_normal(ir_n) * np.exp(-tt / 0.55); irR = rng.standard_normal(ir_n) * np.exp(-tt / 0.55)
irL = lowpass(irL, 6000); irR = lowpass(irR, 6000)
irL /= np.sqrt(np.sum(irL ** 2)); irR /= np.sqrt(np.sum(irR ** 2))
wetL = fftconvolve(L, irL)[:N]; wetR = fftconvolve(R, irR)[:N]
mixL = L + 0.35 * wetL; mixR = R + 0.35 * wetR
mixL = highpass(mixL, 30); mixR = highpass(mixR, 30)
fade = np.ones(N); nf = int(1.6 * SR); fade[-nf:] = np.linspace(1, 0, nf) ** 2
st = np.stack([mixL * fade, mixR * fade], 1)
st /= np.max(np.abs(st)) / 0.89
pcm = (st * 32767).astype(np.int16)
import wave
w = wave.open(sys.argv[1], "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
print("wrote", sys.argv[1], DUR, "s")
