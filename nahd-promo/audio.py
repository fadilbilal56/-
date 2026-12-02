# -*- coding: utf-8 -*-
"""Synthesised sound design + score for the 60s promo (no samples, all procedural).
Writes out/soundtrack.wav (48 kHz stereo)."""
import numpy as np, wave, os

SR = 48000
DUR = 60.0
N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(1)
HERE = os.path.dirname(os.path.abspath(__file__))

def add(sig, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= N: return
    sig = sig[:N - i]
    gl, gr = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    L[i:i + len(sig)] += sig * gain * gl * 1.414
    R[i:i + len(sig)] += sig * gain * gr * 1.414

def tt(d): return np.arange(int(d * SR)) / SR
def env_adsr(d, a, r):
    t = tt(d); e = np.ones_like(t)
    e *= np.clip(t / max(a, 1e-4), 0, 1)
    e *= np.clip((d - t) / max(r, 1e-4), 0, 1)
    return e
def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); acc = 0.0
    # vectorised one-pole via lfilter-like cumulative approach (chunked loop is fine for short sounds)
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return y
def lp_fast(x, fc):  # FFT brick-ish lowpass for long signals
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / fc) ** 4)
    return np.fft.irfft(X, len(x))
def hp_fast(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (fc / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))
def bp_fast(x, lo, hi): return hp_fast(lp_fast(x, hi), lo)
def reverb(x, amt=0.3, decay=1.6):
    ir_t = tt(decay)
    ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 5 / decay)
    ir = lp_fast(ir, 5000); ir /= np.sqrt((ir ** 2).sum())
    wet = np.fft.irfft(np.fft.rfft(x, len(x) + len(ir)) * np.fft.rfft(ir, len(x) + len(ir)))[:len(x) + len(ir)]
    out = np.zeros(len(wet)); out[:len(x)] = x
    return out * (1 - amt) + wet * amt
def note(m): return 440 * 2 ** ((m - 69) / 12)

# ------------------------------------------------ 0-10  drone + reversed clock
d = tt(28.6)
drone = (np.sin(2 * np.pi * 38 * d) * 0.6 + np.sin(2 * np.pi * 57 * d + 1) * 0.35 + np.sin(2 * np.pi * 76.3 * d) * 0.12)
drone *= (0.75 + 0.25 * np.sin(2 * np.pi * 0.13 * d))
drone *= np.clip(d / 3, 0, 1) * np.clip((28.6 - d) / 0.05, 0, 1)
drone *= 1 + 0.6 * np.clip((d - 22) / 6.5, 0, 1)          # tension grows towards the flip
add(drone, 0, 0.32)

def tick(pitch):
    t = tt(0.09)
    s = (rng.standard_normal(len(t)) * 0.5 + np.sin(2 * np.pi * pitch * t)) * np.exp(-t * 70)
    s = bp_fast(np.concatenate([s, np.zeros(SR // 3)]), 800, 6000)
    s = reverb(s, 0.35, 0.7)
    return s[::-1]                      # reversed: swells in, cuts off
for k in range(1, 20):
    tk = 0.5 * k
    if tk > 10.2: break
    add(tick(2600 if k % 2 else 1900), tk - 0.42, 0.55, pan=0.3 if k % 2 else -0.3)

# reverse swell into the street scene
sw = rng.standard_normal(int(SR * 2.0)); sw = lp_fast(sw, 1500) * np.linspace(0, 1, len(sw)) ** 3
add(sw, 8.0, 0.25)

# ------------------------------------------------ 10-22 reversed footsteps + notification chaos
def footstep():
    t = tt(0.25)
    s = np.sin(2 * np.pi * (90 + 40 * np.exp(-t * 30)) * t) * np.exp(-t * 25) + rng.standard_normal(len(t)) * 0.4 * np.exp(-t * 40)
    s = lp_fast(np.concatenate([s, np.zeros(SR // 4)]), 1800)
    return reverb(s, 0.25, 0.5)[::-1]
tk = 10.2; side = 1
while tk < 22:
    add(footstep(), tk, 0.6, pan=0.35 * side); side *= -1; tk += 0.42 + rng.uniform(-0.03, 0.03)
for k in range(70):
    t0 = rng.uniform(11, 22) ** 1.0
    dens = (t0 - 11) / 11
    if rng.random() > 0.35 + 0.65 * dens: continue
    f1 = rng.choice([880, 1046, 1318, 1568, 1760, 2093]); f2 = f1 * rng.choice([1.25, 1.5, 0.75, 1.335])
    t = tt(0.16)
    s = np.where(t < 0.07, np.sin(2 * np.pi * f1 * t), np.sin(2 * np.pi * f2 * t)) * np.exp(-t * 18)
    if rng.random() < 0.4: s = np.sign(s) * 0.6 * np.exp(-t * 18)   # glitchy square
    add(s, t0, 0.12 + 0.08 * dens, pan=rng.uniform(-0.9, 0.9))
# muffled digital crowd noise
cn = lp_fast(rng.standard_normal(int(SR * 12)), 700) * 0.5
cn *= np.clip(np.arange(len(cn)) / SR / 2, 0, 1) * np.clip((12 - np.arange(len(cn)) / SR) / 1, 0, 1)
add(cn, 10, 0.15)

# ------------------------------------------------ 22-28.6 riser, whoosh, impact
rt = tt(6.4)
riser = np.sin(2 * np.pi * np.cumsum(60 + 140 * (rt / 6.4) ** 2) / SR) * (rt / 6.4) ** 2
riser += bp_fast(rng.standard_normal(len(rt)), 300, 4000) * 0.25 * (rt / 6.4) ** 3
add(riser, 22.2, 0.35)
# whoosh: noise through a sweeping band, panned L->R
wt = tt(1.1)
wn = rng.standard_normal(len(wt))
lo = lp_fast(wn, 600); mid = bp_fast(wn, 600, 3000); hi = bp_fast(wn, 3000, 9000)
shape = np.sin(np.pi * np.clip(wt / 1.1, 0, 1)) ** 2
sweep = wt / 1.1
whoosh = (lo * (1 - sweep) + mid * np.sin(np.pi * sweep) + hi * sweep) * shape
for i, p in enumerate(np.linspace(-0.9, 0.9, 11)):
    seg = whoosh[i * len(wt) // 11:(i + 1) * len(wt) // 11]
    add(seg, 27.55 + i * 1.1 / 11, 1.1, pan=p)
# deep metallic impact
it = tt(3.5)
boom = np.sin(2 * np.pi * np.cumsum(55 * np.exp(-it * 0.8) + 30) / SR) * np.exp(-it * 1.2)
thump = lp_fast(rng.standard_normal(len(it)), 300) * np.exp(-it * 12) * 2
metal = sum(np.sin(2 * np.pi * f * it + ph) * np.exp(-it * dcy) * a for f, dcy, a, ph in
            [(311, 1.0, .5, 0), (742, 1.3, .35, 1), (1187, 1.8, .25, 2), (1903, 2.4, .18, 3), (2841, 3.2, .1, 4)])
imp = reverb(boom * 1.0 + thump + metal * 0.5, 0.4, 2.5)
add(imp, 28.6, 0.9)
# one second of near-silence after the flip, then warm pad

# ------------------------------------------------ music: 120 BPM, chords C - G - Am - F
BEAT = 0.5; BAR = 2.0
CHORDS = [[48, 55, 60, 64], [43, 55, 59, 62], [45, 57, 60, 64], [41, 57, 60, 65]]
def pad_chord(ch, dur, gain):
    t = tt(dur); s = np.zeros_like(t)
    for m in ch[1:]:
        for det in (-0.08, 0.08):
            f = note(m + 12) * (1 + det / 100)
            s += np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)
    return s * env_adsr(dur, 0.6, 0.6) * gain / 8
tb = 29.6
while tb < 57.0:
    bar = int(round((tb - 29.6) / BAR))
    ch = CHORDS[bar % 4]
    g = 0.18 + 0.12 * min(1, (tb - 29.6) / 6) + (0.06 if tb > 48 else 0)
    add(pad_chord(ch, min(BAR + 0.6, 57.0 - tb + 0.05), g), tb, 1.0, pan=0)
    tb += BAR

def kick():
    t = tt(0.45)
    return np.sin(2 * np.pi * np.cumsum(45 + 110 * np.exp(-t * 30)) / SR) * np.exp(-t * 7) + \
        lp_fast(rng.standard_normal(len(t)), 2000) * np.exp(-t * 80) * 0.3
def snare():
    t = tt(0.3)
    return (bp_fast(rng.standard_normal(len(t)), 1200, 8000) * np.exp(-t * 18) + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25) * 0.6)
def clap():
    t = tt(0.25); s = np.zeros_like(t)
    for o in (0, 0.011, 0.022):
        i = int(o * SR); s[i:] += bp_fast(rng.standard_normal(len(t) - i), 900, 5000) * np.exp(-tt((len(t) - i) / SR) * 30)
    return s * 0.7
def hat(open_=False):
    t = tt(0.25 if open_ else 0.06)
    return hp_fast(rng.standard_normal(len(t)), 7000) * np.exp(-t * (12 if open_ else 70))
def tom(m):
    t = tt(0.5)
    f = note(m)
    return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.6 * np.exp(-t * 20))) / SR) * np.exp(-t * 6)
def taiko():
    t = tt(1.2)
    return reverb(np.sin(2 * np.pi * np.cumsum(70 * (1 + 0.5 * np.exp(-t * 15))) / SR) * np.exp(-t * 3.5) +
                  lp_fast(rng.standard_normal(len(t)), 600) * np.exp(-t * 20), 0.35, 1.5)

K, S_, C_, H_, HO = kick(), snare(), clap(), hat(), hat(True)
TOMS = [tom(m) for m in (45, 50, 55)]
TK = taiko()
START, END = 34.0, 57.0
nb = int((END - START) / BEAT)
for b in range(nb):
    t0 = START + b * BEAT
    sec = t0 - START
    intensity = 0.6 + 0.4 * min(1, sec / 14) + (0.25 if t0 >= 48 else 0)
    add(K, t0, 0.85 * intensity)
    if b % 2 == 1:
        add(S_, t0, 0.35 * intensity); add(C_, t0, 0.3 * intensity, pan=0.1)
    if t0 >= 36:
        add(H_, t0 + BEAT / 2, 0.16, pan=0.4)
        if t0 >= 41: add(H_, t0, 0.1, pan=-0.4)
    if b % 8 == 7: add(HO, t0 + BEAT / 2, 0.12, pan=0.3)
    # tom fill at the end of every second bar
    if b % 8 in (6, 7) and t0 >= 37.9:
        for s in range(4):
            add(TOMS[2 - (s % 3)], t0 + s * BEAT / 4, 0.32 * intensity, pan=[-.5, 0, .5, 0][s])
    if t0 >= 48 and b % 4 == 0: add(TK, t0, 0.55)
    # bass
    ch = CHORDS[int(sec // BAR) % 4]
    bt = tt(BEAT * 0.9)
    bf = note(ch[0] - 12 + 12)
    bass = (np.sin(2 * np.pi * bf * bt) + 0.35 * np.sin(4 * np.pi * bf * bt)) * env_adsr(BEAT * 0.9, 0.01, 0.15)
    add(bass, t0, 0.28 * intensity)
# shot-cut accents on the scene-4 edits
for c in (36.0, 38.6, 40.6, 42.6, 44.0, 45.6):
    add(TK[:SR // 2], c, 0.3)
# build-up: snare roll + riser 54.5 -> 57
for k in range(40):
    t0 = 54.5 + k * (2.5 / 40)
    add(S_, t0, 0.08 + 0.3 * k / 40, pan=rng.uniform(-.3, .3))
r2 = tt(2.5); add(bp_fast(rng.standard_normal(len(r2)), 500, 8000) * (r2 / 2.5) ** 3, 54.5, 0.35)
# the drone-swell "lift" when the logo rises
add(taiko(), 48.0, 0.9)

# ------------------------------------------------ the peak hit at 57.0, hard stop, echoes, warm final note
peak_t = tt(0.5)
peak = np.pad(kick(), (0, len(peak_t)))[:len(peak_t)] * 1.0 + np.pad(snare(), (0, len(peak_t)))[:len(peak_t)] * 0.5 + hp_fast(rng.standard_normal(len(peak_t)), 3000) * np.exp(-peak_t * 6) * 0.4
peak += pad_chord(CHORDS[0], 0.5, 0.6)
# hard cut: silence everything else after 57.0
cut = int(57.0 * SR)
fade = int(0.012 * SR)
L[cut:cut + fade] *= np.linspace(1, 0, fade); R[cut:cut + fade] *= np.linspace(1, 0, fade)
L[cut + fade:] = 0; R[cut + fade:] = 0
echo = np.zeros(int(SR * 3.0))
for k in range(7):  # ping-pong echo
    i = int(k * 0.375 * SR)
    seg = lp_fast(np.concatenate([peak, np.zeros(SR // 10)]), 6000 / (1 + k)) * (0.55 ** k)
    add(seg, 57.0 + k * 0.375, 0.8, pan=(0.6 if k % 2 else -0.6) if k else 0)
# warm closing note (C major, soft sine + bell)
ft = tt(2.9)
warm = sum(np.sin(2 * np.pi * note(m) * ft) * a for m, a in ((48, .5), (60, .4), (64, .3), (67, .3), (72, .15)))
warm *= np.clip(ft / 0.4, 0, 1) * np.exp(-ft * 0.7)
bell = sum(np.sin(2 * np.pi * note(84) * r * ft) * a * np.exp(-ft * dd) for r, a, dd in ((1, .4, 1.2), (2.76, .15, 2.5), (5.4, .07, 4)))
add(reverb(warm + bell, 0.4, 2.0)[:len(ft)], 57.1, 0.55)

# ------------------------------------------------ master
mix = np.stack([L, R], 1)
mix = hp_fast(mix[:, 0], 25), hp_fast(mix[:, 1], 25)
mix = np.stack(mix, 1)
mix /= np.max(np.abs(mix)) + 1e-9
mix = np.tanh(mix * 1.6) / np.tanh(1.6) * 0.92
mix[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR))[:, None]
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
with wave.open(os.path.join(HERE, 'out', 'soundtrack.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('ok')
