# Procedural cinematic score for the Nahd Al-Jazeera promo (26 s, 44.1 kHz stereo).
# Cues are aligned with the video timeline in make_video.py.
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
import wave, sys

SR = 44100
DUR = 26.0
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)

def note(f):  # midi -> Hz
    return 440.0 * 2 ** ((f - 69) / 12)

def env(n, a, r, sustain=1.0):
    e = np.ones(n) * sustain
    na, nr = int(a * SR), int(r * SR)
    na = min(na, n); nr = min(nr, n - na)
    e[:na] = np.linspace(0, sustain, na)
    if nr > 0:
        e[n - nr:] *= np.linspace(1, 0, nr)
    return e

def lp(x, fc):
    return sosfilt(butter(2, fc, 'low', fs=SR, output='sos'), x)

def add(sig, start, gain=1.0, pan=0.0):
    i = int(start * SR); j = min(N, i + len(sig))
    s = sig[: j - i] * gain
    L[i:j] += s * np.sqrt((1 - pan) / 2); R[i:j] += s * np.sqrt((1 + pan) / 2)

# --- warm string pad: D minor -> Bb -> F -> C -> Dm ... (Arabian-tinged with a raised 7th at the end)
chords = [
    (0.0, 6.0, [50, 57, 62, 65]),     # Dm
    (6.0, 10.0, [46, 53, 58, 62]),    # Bb
    (10.0, 14.0, [48, 55, 60, 64]),   # C
    (14.0, 18.0, [45, 52, 57, 61]),   # A (dominant, C#)
    (18.0, 22.0, [50, 57, 62, 65, 69]),  # Dm full
    (22.0, 26.0, [46, 53, 58, 62, 65]),  # Bb -> resolves
]
for s, e, notes in chords:
    n = int((e - s + 1.5) * SR)
    tt = np.arange(n) / SR
    sig = np.zeros(n)
    for m in notes:
        for det in (-0.12, 0.0, 0.11):
            f = note(m + det)
            ph = rng.uniform(0, 2 * np.pi)
            saw = 2 * ((f * tt + ph / (2 * np.pi)) % 1) - 1
            sig += saw
    sig = lp(sig, 900 + 500 * (s >= 18))
    sig *= env(n, 1.6, 1.8) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.2 * tt) ** 2)
    add(sig, s, 0.018 if s < 18 else 0.024, pan=rng.uniform(-0.3, 0.3))

# --- sub drone
drone = np.sin(2 * np.pi * note(38) * t) * 0.10 + np.sin(2 * np.pi * note(26) * t) * 0.06
drone *= np.clip(t / 3, 0, 1) * np.clip((DUR - t) / 3, 0, 1)
L += drone; R += drone

# --- mirror shimmer: glassy high arpeggio in the first 10 s
arp = [74, 77, 81, 86, 81, 77]
for k, tt0 in enumerate(np.arange(0.4, 10.0, 0.42)):
    m = arp[k % len(arp)] + (12 if k % 7 == 3 else 0)
    n = int(1.8 * SR); tt = np.arange(n) / SR
    f = note(m)
    s = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 2.01 * tt) + 0.15 * np.sin(2 * np.pi * f * 3.98 * tt))
    s *= np.exp(-tt * 2.6)
    add(s, tt0, 0.05 * min(1, tt0 / 3), pan=np.sin(k * 1.3) * 0.7)

# --- soft oud-like plucks (phrygian-ish motif) over masthead hold
motif = [(10.3, 62), (10.75, 63), (11.2, 66), (11.65, 67), (12.1, 69), (12.9, 67), (13.35, 66), (13.8, 62)]
for tt0, m in motif:
    n = int(1.6 * SR); tt = np.arange(n) / SR; f = note(m)
    s = sum(np.sin(2 * np.pi * f * h * tt) / h ** 1.2 for h in range(1, 7)) * np.exp(-tt * 4.5)
    add(lp(s, 3000), tt0, 0.09, pan=-0.2)

# --- impacts (cinematic boom) at reveals
def boom(gain):
    n = int(3.0 * SR); tt = np.arange(n) / SR
    f = 55 * np.exp(-tt * 1.2) + 32
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 1.6)
    s += lp(rng.standard_normal(n), 400) * np.exp(-tt * 6) * 0.6
    return s * gain
add(boom(0.55), 10.0)
add(boom(0.65), 18.0)
add(boom(0.35), 22.5)

# --- riser into the full-page reveal
n = int(4.0 * SR); tt = np.arange(n) / SR
noise = rng.standard_normal(n)
rise = np.zeros(n)
for a, b in [(0, 1)]:
    pass
# sweep a band-ish filter by mixing progressively brighter lowpassed noise
for k, fc in enumerate([300, 800, 2000, 5000, 9000]):
    seg = lp(noise, fc) * np.clip((tt / 4.0 - k * 0.18) * 3, 0, 1)
    rise += seg * 0.25
rise *= (tt / 4.0) ** 2
add(rise, 14.0, 0.22)

# --- sparkle chimes on each slogan flash (times shared with the video)
for tt0 in [18.4, 19.4, 20.4, 21.4, 22.4, 23.2, 23.9, 24.6]:
    for j, m in enumerate([86, 93, 98]):
        n = int(2.2 * SR); tt = np.arange(n) / SR; f = note(m)
        s = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.76 * tt)) * np.exp(-tt * 3.2)
        add(s, tt0 + j * 0.06, 0.035, pan=rng.uniform(-0.8, 0.8))

# --- light frame drum pulse in the finale
for tt0 in np.arange(18.0, 25.0, 0.5):
    n = int(0.4 * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * (90 * np.exp(-tt * 8) + 60) * tt) * np.exp(-tt * 12)
    add(s, tt0, 0.18 if (tt0 * 2) % 2 == 0 else 0.1)

# --- reverb
ir_n = int(2.8 * SR); irt = np.arange(ir_n) / SR
irL = rng.standard_normal(ir_n) * np.exp(-irt * 2.2)
irR = rng.standard_normal(ir_n) * np.exp(-irt * 2.2)
irL /= np.sqrt((irL ** 2).sum()); irR /= np.sqrt((irR ** 2).sum())
wetL = fftconvolve(L, irL)[:N]; wetR = fftconvolve(R, irR)[:N]
outL = L * 0.75 + wetL * 0.5; outR = R * 0.75 + wetR * 0.5

# master: fade in/out, normalize, soft clip
fade = np.clip(t / 1.0, 0, 1) * np.clip((DUR - t) / 2.0, 0, 1)
st = np.stack([outL, outR], 1) * fade[:, None]
st /= np.abs(st).max() / 0.95
st = np.tanh(st * 1.1) / np.tanh(1.1)
st = (st * 32767 * 0.9).astype(np.int16)
out = sys.argv[1] if len(sys.argv) > 1 else 'score.wav'
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
print('wrote', out)
