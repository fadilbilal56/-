# «فلفول والعالم العجيب» — original music & SFX library, synthesized from scratch.
# No samples, no third-party melodies. Follows PRODUCTION_BIBLE.md §7.
# Output: assets/music_lib/*.wav  (44.1 kHz stereo)
#   theme_short.wav (20s, Ajam, maqsum, 122 BPM) · chase_loop.wav (malfuf) · oops_nahawand.wav
#   village_rast.wav (Rast with a true neutral third) · grandma_bayati.wav
#   motif_{filfoul,lulu,bunduq,zaqzouq}.wav · sting_{story,idea,oops,news,hunger,calc}.wav
#   sfx_{boing,flutter,dough_bubbles,pop}.wav
import os, sys, wave
import numpy as np

SR = 44100
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'music_lib')
os.makedirs(OUT, exist_ok=True)
rng = np.random.RandomState(7)

# ---------------- scales (ratios from tonic) ----------------
CENTS = lambda c: 2 ** (c / 1200)
AJAM = [0, 200, 400, 500, 700, 900, 1100]          # major
RAST = [0, 200, 350, 500, 700, 900, 1050]          # neutral 3rd & 7th (quarter tones)
NAHAWAND = [0, 200, 300, 500, 700, 800, 1100]      # harmonic-minor colour
BAYATI = [0, 150, 300, 500, 700, 800, 1000]        # neutral 2nd

def freq(tonic, scale, d, octv=0):
    return tonic * CENTS(scale[d % 7] + 1200 * (d // 7 + octv))

class Track:
    def __init__(self, dur): self.n = int(dur * SR); self.buf = np.zeros((self.n, 2))
    def add(self, sig, t0, amp=1.0, pan=0.0):
        i = int(t0 * SR); j = min(self.n, i + len(sig))
        if j <= i: return
        s = sig[:j - i] * amp
        self.buf[i:j, 0] += s * np.sqrt((1 - pan) / 2); self.buf[i:j, 1] += s * np.sqrt((1 + pan) / 2)
    def save(self, name, fade_out=0.3, peak=0.85):
        b = self.buf.copy(); m = np.max(np.abs(b)) or 1; b *= peak / m
        f = int(fade_out * SR)
        if f: b[-f:] *= np.linspace(1, 0, f)[:, None]
        with wave.open(os.path.join(OUT, name), 'wb') as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((b * 32767).astype('<i2').tobytes())
        print('wrote', name, f'{self.n / SR:.1f}s')

# ---------------- instruments ----------------
def tt(d): return np.arange(int(d * SR)) / SR
def qanun(f, d=0.8):
    t = tt(d); s = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.5 for k in range(1, 8))
    return s * np.exp(-t * 5) * np.minimum(1, t / 0.003)
def oud(f, d=1.0):
    t = tt(d); s = sum(np.sin(2 * np.pi * f * k * t + k) / k ** 1.2 for k in range(1, 6))
    return s * np.exp(-t * 3.2) * np.minimum(1, t / 0.006)
def pizz(f, d=0.35):
    t = tt(d); return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 14)
def celesta(f, d=2.0):
    t = tt(d); return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 4.01 * t) * np.exp(-t * 7)) * np.exp(-t * 2.3)
def glock(f, d=1.2):
    t = tt(d); return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * 3.5)
def marimba(f, d=0.5):
    t = tt(d); return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 3.9 * t) * np.exp(-t * 30)) * np.exp(-t * 9)
def nay(f, d, vib=5.0, glide=0.0):
    t = tt(d); fr = f * (1 + glide * t / d) * (1 + 0.006 * np.sin(2 * np.pi * vib * t))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    s = np.sin(ph) + 0.15 * np.sin(2 * ph) + 0.04 * rng.randn(len(t))
    return s * np.minimum(1, t / 0.06) * np.minimum(1, (d - t) / 0.08)
def bassoon(f, d):
    t = tt(d); ph = 2 * np.pi * f * t
    s = np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.4 * np.sin(3 * ph) + 0.2 * np.sin(5 * ph)
    return s * np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.06)
def tuba(f, d, glide=0.0):
    t = tt(d); fr = f * (1 + glide * t / d); ph = 2 * np.pi * np.cumsum(fr) / SR
    return (np.sin(ph) + 0.5 * np.sin(2 * ph)) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.08)
def bass(f, d=0.6):
    t = tt(d); return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 3.5)
def pad(f, d):
    t = tt(d); s = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.004 * t) + 0.3 * np.sin(2 * np.pi * f * 1.498 * t)
    return s * np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.7)
def piano(f, d=2.5):
    t = tt(d); s = sum(np.sin(2 * np.pi * f * k * t * (1 + 0.0004 * k * k)) * np.exp(-t * (1.5 + k * 0.8)) / k for k in range(1, 7))
    return s * np.minimum(1, t / 0.004)
def whistle(f, d):
    t = tt(d); fr = f * (1 + 0.012 * np.sin(2 * np.pi * 6 * t)); ph = 2 * np.pi * np.cumsum(fr) / SR
    return (np.sin(ph) + 0.03 * rng.randn(len(t))) * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.05)
# percussion
def doum(d=0.4):
    t = tt(d); return np.sin(2 * np.pi * (65 + 70 * np.exp(-t * 28)) * t) * np.exp(-t * 8)
def tek(d=0.15):
    t = tt(d); return (rng.randn(len(t)) * 0.6 + np.sin(2 * np.pi * 1100 * t)) * np.exp(-t * 40)
def riq(d=0.3):
    t = tt(d); return (rng.randn(len(t)) * np.exp(-t * 12) * 0.7 + np.sin(2 * np.pi * 3200 * t) * np.exp(-t * 20) * 0.3)
def bell(f=2400, d=0.6):
    t = tt(d); return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.4 * t)) * np.exp(-t * 7)
def tick(d=0.04):
    t = tt(d); return np.sin(2 * np.pi * 3000 * t) * np.exp(-t * 200)

MAQSUM = [('D', 0), ('T', .5), ('T', 1.5), ('D', 2), ('T', 3)]
MALFUF = [('D', 0), ('T', .75), ('T', 1.5)]
MASMUDI = [('D', 0), ('D', 1), ('T', 2), ('D', 2.5), ('T', 3)]
def drums(tr, pattern, t0, t1, beat, amp=0.35, bar_beats=4):
    t = t0
    while t < t1:
        for k, o in pattern:
            tt_ = t + o * beat
            if tt_ < t1: tr.add(doum() if k == 'D' else tek(), tt_, amp if k == 'D' else amp * 0.45)
        t += bar_beats * beat if pattern is not MALFUF else 2 * beat

# =============== THEME (short, 20 s) — Ajam, maqsum, 122 BPM ===============
def theme_short():
    BPM = 122; b = 60 / BPM; T = 'C'; tonic = 261.63
    tr = Track(20.5)
    # intro: whistle + qanun run (2 bars)
    for k, d in enumerate([0, 1, 2, 3, 4, 5, 6, 7]): tr.add(qanun(freq(tonic, AJAM, d, 0)), k * b / 2, 0.25, 0.3)
    tr.add(whistle(freq(tonic, AJAM, 4, 1), b * 1.5), 4 * b, 0.12)
    tr.add(whistle(freq(tonic, AJAM, 7, 1), b * 2), 5.5 * b, 0.12)
    # melody — singable, within one octave (C4..C5). (degree, beats)
    mel = [(0, 1), (2, 1), (4, 1), (4, 1), (5, .5), (4, .5), (2, 1), (4, 2),       # «في قريةٍ اسمُها عجيبان»
           (3, 1), (4, 1), (5, 1), (5, 1), (4, .5), (3, .5), (2, 1), (1, 2),       # «الشمسُ تضحكُ كلَّ زمان»
           (4, 1), (5, 1), (7, 1.5), (5, .5), (4, 1), (2, 1), (3, 1), (4, 1),       # «فلفول والعالمُ العجيب»
           (2, 1), (1, 1), (0, 1), (1, 1), (2, 1), (1, 1), (0, 2)]                 # «كلُّ يومٍ شيءٌ غريب»
    t = 8 * b
    for d, l in mel:
        tr.add(qanun(freq(tonic, AJAM, d, 0), 0.9), t, 0.22, 0.2)
        tr.add(pizz(freq(tonic, AJAM, d, 1)), t, 0.07, -0.2)
        t += l * b
    end = t
    drums(tr, MAQSUM, 4 * b, end, b, 0.38)
    chords = [0, 0, 3, 4, 3, 4, 0, 4, 0]
    for k in range(int((end - 8 * b) / (4 * b)) + 1):
        r = chords[k % len(chords)]; t0 = 8 * b + k * 4 * b
        if t0 >= end: break
        tr.add(bass(freq(tonic, AJAM, r, -2)), t0, 0.35); tr.add(bass(freq(tonic, AJAM, r, -2)), t0 + 2 * b, 0.28)
        for dd in (r, r + 2, r + 4): tr.add(pad(freq(tonic, AJAM, dd, -1), 4 * b), t0, 0.04, -0.3)
    # ending: «حكاية!» hit + story chime
    tr.add(riq(), end, 0.5); tr.add(doum(), end, 0.5)
    for k, d in enumerate([4, 2, 0, 7]): tr.add(celesta(freq(tonic, AJAM, d, 1)), end + 0.3 + k * 0.26, 0.2)
    tr.save('theme_short.wav', fade_out=0.6)

# =============== CHASE LOOP — malfuf, fast (seamless 8 bars) ===============
def chase_loop():
    BPM = 150; b = 60 / BPM; tonic = 293.66  # D
    bars = 8; dur = bars * 2 * b; tr = Track(dur)
    drums(tr, MALFUF, 0, dur, b, 0.42)
    run = [0, 2, 4, 5, 4, 2, 4, 7, 6, 4, 5, 3, 4, 2, 1, 0]
    for k in range(bars * 4):
        d = run[k % len(run)]; tr.add(pizz(freq(tonic, AJAM, d, 0)), k * b / 2, 0.22, 0.25)
        if k % 2 == 0: tr.add(marimba(freq(tonic, AJAM, d + 2, 1)), k * b / 2, 0.08, -0.25)
    for k in range(bars):
        r = [0, 0, 3, 4][k % 4]; tr.add(bass(freq(tonic, AJAM, r, -2), 0.4), k * 2 * b, 0.4); tr.add(bass(freq(tonic, AJAM, r, -2), 0.3), k * 2 * b + b, 0.3)
    tr.save('chase_loop.wav', fade_out=0)

# =============== OOPS — Nahawand, soft piano (~9 s) ===============
def oops_nahawand():
    tonic = 220.0; tr = Track(9.5)
    tr.add(nay(freq(tonic, NAHAWAND, 4, 1), 1.0, glide=-0.18), 0.0, 0.12)   # sliding nay (oops)
    tr.add(riq(0.2), 1.0, 0.15)
    notes = [(0, 1.6), (2, 2.2), (4, 2.8), (3, 3.6), (2, 4.4), (1, 5.2), (0, 6.2)]
    for d, t in notes: tr.add(piano(freq(tonic, NAHAWAND, d, 1)), t, 0.22)
    for d in (0, 2, 4): tr.add(pad(freq(tonic, NAHAWAND, d, -1), 7.5), 1.6, 0.04)
    tr.add(piano(freq(tonic, NAHAWAND, 0, 0), 3), 6.2, 0.18)
    tr.save('oops_nahawand.wav', fade_out=1.0)

# =============== VILLAGE BED — Rast (true quarter-tone third), masmudi (~16 s loop) ===============
def village_rast():
    BPM = 96; b = 60 / BPM; tonic = 261.63; dur = 16 * b * 4 / 4 * 2; tr = Track(dur)
    drums(tr, MASMUDI, 0, dur, b, 0.22)
    phrase = [0, 1, 2, 3, 4, 3, 2, 1, 2, 3, 2, 1, 0, None, 0, None]
    for k in range(int(dur / (b / 2))):
        d = phrase[k % len(phrase)]
        if d is not None and k % 2 == 0: tr.add(oud(freq(tonic, RAST, d, 0)), k * b / 2, 0.2, 0.2)
    for k in range(int(dur / (4 * b))):
        r = [0, 3, 4, 0][k % 4]; tr.add(bass(freq(tonic, RAST, r, -2), 0.9), k * 4 * b, 0.25)
    tr.save('village_rast.wav', fade_out=0)

# =============== GRANDMA BED — Bayati, nay over pad (~12 s) ===============
def grandma_bayati():
    tonic = 293.66; tr = Track(12.5)
    for d in (0, 2, 4): tr.add(pad(freq(tonic, BAYATI, d, -1), 12), 0, 0.045)
    line = [(0, 0.3, 1.2), (1, 1.5, 0.8), (2, 2.3, 1.4), (3, 3.8, 0.9), (2, 4.7, 0.8), (1, 5.5, 1.6),
            (2, 7.3, 0.9), (1, 8.2, 0.9), (0, 9.1, 2.6)]
    for d, t, l in line: tr.add(nay(freq(tonic, BAYATI, d, 1), l), t, 0.12, 0.15)
    for k in range(6): tr.add(oud(freq(tonic, BAYATI, [0, 2, 1, 0, 3, 0][k], 0), 1.6), 0.3 + k * 2.0, 0.12, -0.2)
    tr.save('grandma_bayati.wav', fade_out=1.5)

# =============== CHARACTER MOTIFS (~3–4 s) ===============
def motifs():
    c = 261.63
    tr = Track(3.2)  # Filfoul: rising, jumping, ends on riq hit
    for k, d in enumerate([0, 2, 4, 7, 4, 7, 9]): tr.add(pizz(freq(c, AJAM, d, 1)), k * 0.16, 0.3, 0.2)
    tr.add(whistle(freq(c, AJAM, 9, 1), 0.35), 0.95, 0.1); tr.add(doum(), 0, 0.3); tr.add(doum(), 0.64, 0.25); tr.add(riq(), 1.3, 0.45)
    tr.save('motif_filfoul.wav', fade_out=0.8)
    tr = Track(3.6)  # Lulu: regular qanun arpeggios like gears + clock tick, builds at the end
    for k in range(16):
        d = [0, 2, 4, 2][k % 4] + (k // 8) * 1
        tr.add(qanun(freq(c, RAST, d, 1), 0.4), k * 0.15, 0.2, -0.2); tr.add(tick(), k * 0.15, 0.25)
    tr.add(marimba(freq(c, RAST, 7, 1), 1.0), 2.45, 0.3); tr.add(glock(freq(c, RAST, 7, 2)), 2.45, 0.15)
    tr.save('motif_lulu.wav', fade_out=0.6)
    tr = Track(4.0)  # Bunduq: slow heavy-gentle bassoon, stops abruptly (musical yawn)
    for d, t, l in [(0, 0.0, 0.5), (2, 0.6, 0.5), (1, 1.2, 0.5), (3, 1.8, 0.9)]:
        tr.add(bassoon(freq(130.81, BAYATI, d, 0), l), t, 0.22); tr.add(oud(freq(130.81, BAYATI, d, -1), 0.6), t, 0.12)
    tr.add(tuba(freq(130.81, BAYATI, 4, 0), 1.0, glide=-0.25), 2.9, 0.18)  # the yawn
    tr.save('motif_bunduq.wav', fade_out=0.4)
    tr = Track(2.4)  # Zaqzouq: quick fluttery chirps, ends with «تين!»
    for k in range(9):
        d = [7, 9, 7, 11, 9, 7, 9, 11, 14][k]
        tr.add(nay(freq(c, AJAM, d, 1), 0.09, vib=18), k * 0.1, 0.13, 0.3); tr.add(glock(freq(c, AJAM, d, 1), 0.3), k * 0.1, 0.06)
    tr.add(bell(3136, 0.6), 1.0, 0.25)
    tr.save('motif_zaqzouq.wav', fade_out=0.3)

# =============== STINGERS ===============
def stingers():
    c = 261.63
    tr = Track(3.0)  # story tone: 4 notes celesta + qanun, rising then gently falling (5-3-1-8)
    for k, d in enumerate([4, 2, 0, 7]):
        tr.add(celesta(freq(c, AJAM, d, 1)), 0.05 + k * 0.28, 0.25, -0.3 + 0.2 * k); tr.add(qanun(freq(c, AJAM, d, 0), 0.9), 0.05 + k * 0.28, 0.08)
    tr.save('sting_story.wav', fade_out=0.8)
    tr = Track(1.6)  # idea: glock sparkle + riq hit
    for k, d in enumerate([7, 9, 11, 14]): tr.add(glock(freq(c, AJAM, d, 1)), k * 0.05, 0.18)
    tr.add(riq(), 0.22, 0.5); tr.save('sting_idea.wav', fade_out=0.6)
    tr = Track(1.8)  # oops: falling nay slide + soft daf tap
    tr.add(nay(freq(c, NAHAWAND, 4, 1), 0.9, glide=-0.3), 0, 0.2); tr.add(doum(0.3), 0.9, 0.2); tr.add(riq(0.2), 0.9, 0.15)
    tr.save('sting_oops.wav', fade_out=0.4)
    tr = Track(1.6)  # breaking news: nay chirp + 3 small bell taps
    tr.add(nay(freq(c, AJAM, 9, 1), 0.25, vib=16), 0, 0.15)
    for k in range(3): tr.add(bell(2637, 0.4), 0.35 + k * 0.17, 0.22)
    tr.save('sting_news.wav', fade_out=0.3)
    tr = Track(1.6)  # hunger: low playful tuba (tummy rumble)
    tr.add(tuba(73.42, 0.5, glide=0.2), 0, 0.3); tr.add(tuba(82.41, 0.7, glide=-0.3), 0.5, 0.3)
    tr.save('sting_hunger.wav', fade_out=0.3)
    tr = Track(1.6)  # calc: fast ticking + «ding»
    for k in range(8): tr.add(tick(), k * 0.07, 0.35)
    tr.add(bell(1760, 1.0), 0.6, 0.3); tr.save('sting_calc.wav', fade_out=0.4)

# =============== SFX (gentle, no loud jumps — bible §7.5 rule 1) ===============
def sfx():
    tr = Track(0.7); t = tt(0.6)  # boing (Filfoul's curl)
    f = 300 + 180 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 6); ph = 2 * np.pi * np.cumsum(f) / SR
    tr.add(np.sin(ph) * np.exp(-t * 5), 0, 0.5); tr.save('sfx_boing.wav', fade_out=0.1, peak=0.6)
    tr = Track(0.8); t = tt(0.7)  # flutter (wings)
    tr.add(rng.randn(len(t)) * (0.5 + 0.5 * np.sin(2 * np.pi * 28 * t)) * np.exp(-t * 3), 0, 0.3); tr.save('sfx_flutter.wav', fade_out=0.2, peak=0.45)
    tr = Track(3.0)  # dough bubbles (soft blub-blub)
    for k in range(14):
        t0 = k * 0.2 + rng.rand() * 0.08; t = tt(0.18); f0 = 180 + rng.rand() * 220
        tr.add(np.sin(2 * np.pi * (f0 + 500 * t) * t) * np.exp(-t * 25), t0, 0.4)
    tr.save('sfx_dough_bubbles.wav', fade_out=0.3, peak=0.55)
    tr = Track(0.4); t = tt(0.25)  # pop (character entrance)
    tr.add(np.sin(2 * np.pi * (500 + 900 * np.exp(-t * 30)) * t) * np.exp(-t * 22), 0, 0.5); tr.save('sfx_pop.wav', fade_out=0.05, peak=0.5)

if __name__ == '__main__':
    theme_short(); chase_loop(); oops_nahawand(); village_rast(); grandma_bayati(); motifs(); stingers(); sfx()
