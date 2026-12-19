"""Audio mix for the episode animatic: voices + looping music beds (ducked) + SFX.
Usage: python3 src/mix.py out.wav
"""
import json, os, subprocess, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import episode as E

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, '..', 'teaser', 'assets', 'music_lib')
rng = np.random.default_rng(7)


def load(path, start=None, end=None):
    cmd = ['ffmpeg', '-v', 'error']
    if start is not None: cmd += ['-ss', str(start)]
    if end is not None: cmd += ['-to', str(end)]
    cmd += ['-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).copy()


def env(n, a=0.005, r=0.05):
    e = np.ones(n, np.float32); na, nr = min(n // 2, int(a * SR)), min(n // 2, int(r * SR))
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e


def tone(f0, f1, dur, kind='sine', decay=6.0):
    t = np.arange(int(dur * SR)) / SR
    f = np.geomspace(f0, f1, len(t)); ph = 2 * np.pi * np.cumsum(f) / SR
    w = np.sin(ph) if kind == 'sine' else np.sign(np.sin(ph)) * 0.5
    return (w * np.exp(-decay * t) * env(len(t))).astype(np.float32)


def noise(dur, lp=0.2, decay=8.0):
    n = rng.standard_normal(int(dur * SR)).astype(np.float32)
    k = max(1, int(1 / lp)); n = smooth(n, k) * np.sqrt(k) * 0.5
    t = np.arange(len(n)) / SR
    return (n * np.exp(-decay * t) * env(len(n))).astype(np.float32)


def bell(f, dur=1.6):
    return sum(tone(f * m, f * m, dur, decay=d) * g for m, d, g in ((1, 3, .6), (2.76, 5, .25), (5.4, 8, .12)))


def place(buf, clip, t, vol=1.0):
    i = int(t * SR)
    if i >= len(buf) or i + len(clip) <= 0: return
    c = clip[max(0, -i):len(buf) - i] * vol; i = max(0, i)
    buf[i:i + len(c)] += c


def build_sfx():
    S = {}
    for f in os.listdir(LIB):
        if f.startswith(('sfx_', 'sting_')): S[f[:-4]] = load(os.path.join(LIB, f))
    snore = np.concatenate([noise(1.1, 0.02, 1.5) * np.sin(np.linspace(0, np.pi, int(1.1 * SR))) * 0.6, np.zeros(int(0.5 * SR), np.float32)])
    S['sfx_snore'] = np.tile(snore, 3)
    S['sfx_bell'] = bell(880); S['sfx_bell3'] = np.concatenate([bell(988, .35)[:int(.3 * SR)], bell(988, .35)[:int(.3 * SR)], bell(988)])
    S['sfx_click'] = noise(0.04, 1.0, 80) * 0.8
    S['sfx_poof'] = noise(0.6, 0.05, 6) * 0.9
    S['sfx_shimmer'] = sum(bell(f, 1.2) * 0.3 for f in (1320, 1568, 1760, 2093))
    tick = noise(0.03, 1.0, 120); S['sfx_clock'] = np.concatenate([np.concatenate([tick, np.zeros(int(.47 * SR), np.float32)]) for _ in range(6)])
    S['sfx_squeak'] = tone(1400, 2600, 0.25, decay=4) * 0.5
    S['sfx_skid'] = noise(0.7, 0.4, 3) * tone(300, 200, 0.7, decay=1) * 2
    S['sfx_squish'] = tone(220, 90, 0.35, decay=5) * 0.8 + noise(0.35, 0.03, 9) * 0.5
    S['sfx_drip'] = tone(900, 1800, 0.12, decay=25) * 0.7
    app = noise(3.0, 0.5, 0.0) * 0.0
    for k in range(260):
        place(app, noise(0.02, 1.0, 150) * rng.uniform(.2, .6), rng.uniform(0, 2.9))
    S['sfx_applause'] = app * env(len(app), 0.3, 0.8)
    cl = np.zeros(int(3.0 * SR), np.float32)
    for k in range(140):
        place(cl, noise(0.03, 0.9, 90) * (0.4 + 0.6 * rng.random()), rng.random() * 2.95, 0.7)
    S['sfx_clatter'] = cl * env(len(cl), 0.05, 0.8)
    S['sfx_crunch'] = np.concatenate([noise(0.06, 0.6, 40) * 0.8, np.zeros(int(0.12 * SR), np.float32)] * 3)
    S['sfx_beep'] = np.concatenate([tone(880, 880, 0.12, decay=8) * 0.5, np.zeros(int(.06 * SR), np.float32), tone(660, 660, 0.18, decay=6) * 0.5])
    S['sfx_whirr'] = tone(180, 260, 1.2, kind='sine', decay=1) * 0.35 + noise(1.2, 0.08, 2) * 0.2
    S['sfx_piano'] = np.concatenate([tone(f, f, 0.28, decay=7) * 0.5 for f in (523, 659, 784, 1047)])
    S['sfx_hum'] = sum(tone(f, f, 2.5, decay=0.3) * 0.15 for f in (220, 277, 330)) * np.sin(np.linspace(0, np.pi, int(2.5 * SR)))
    E1 = os.path.join(ROOT, '..', 'episode01')
    vo = json.load(open(os.path.join(E1, 'src', 'vo_index.json')))
    S['sfx_laugh_nanaa'] = load(os.path.join(E1, 'assets', 'vo', vo['44']['file']), 0, 1.1)
    S['sfx_laugh'] = load(os.path.join(E1, 'assets', 'vo_raw', 'kaka.mp3'), 4.319, 5.178)
    la = np.zeros(int(1.6 * SR), np.float32)
    place(la, S['sfx_laugh'], 0.0, .8); place(la, S['sfx_laugh_nanaa'], 0.25, .8)
    place(la, resample(S['sfx_laugh'], 1.25), 0.4, .6)
    S['sfx_laugh_all'] = la
    # EP13: original spring tune (pentatonic, written for this episode), long sung note, splash
    mel = [(523, .3), (587, .3), (659, .6), (784, .3), (659, .3), (587, .6), (659, .3), (784, .3), (880, .6), (784, .3), (659, .3), (523, .9)]
    tune = np.concatenate([(tone(f, f, d, decay=2.5) * 0.4 + tone(2 * f, 2 * f, d, decay=4) * 0.12) * env(int(d * SR), 0.01, 0.08) for f, d in mel])
    S['sfx_tune'] = np.concatenate([tune, tune * 0.9])
    ln = int(6.6 * SR); tt = np.arange(ln) / SR; f0 = 520 + 140 * np.clip(tt / 6.0, 0, 1)
    ph = 2 * np.pi * np.cumsum(f0 * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * tt))) / SR
    S['sfx_longnote'] = (np.sin(ph) * 0.25 + np.sin(2 * ph) * 0.08).astype(np.float32) * env(ln, 0.2, 0.3)
    S['sfx_splash'] = noise(1.4, 0.35, 2.5) * 0.7
    # EP14: cloud sneeze (rising breath + burst) and light rain bed
    br = noise(1.2, 0.03, 0.0) * np.linspace(0, 1, int(1.2 * SR)) ** 2 * 0.5
    S['sfx_sneeze'] = np.concatenate([br, noise(0.5, 0.6, 7) * 1.1, np.zeros(int(0.2 * SR), np.float32)])
    rn = noise(7.0, 0.5, 0.0) * 0.22
    for k in range(120): place(rn, tone(1800, 900, 0.05, decay=60) * 0.25, rng.uniform(0, 6.9))
    S['sfx_rain'] = rn * env(len(rn), 0.8, 1.2)
    # EP18: soft meow (rising-falling formant glide) and purr (low pulsed rumble)
    ln = int(0.75 * SR); tt = np.arange(ln) / SR; f0 = 520 + 260 * np.sin(np.pi * np.clip(tt / 0.75, 0, 1)) - 120 * (tt / 0.75)
    ph = 2 * np.pi * np.cumsum(f0) / SR
    S['sfx_meow'] = ((np.sin(ph) * 0.3 + np.sin(2 * ph) * 0.15 + np.sin(3 * ph) * 0.06) * env(ln, 0.06, 0.25)).astype(np.float32)
    ln = int(3.0 * SR); tt = np.arange(ln) / SR
    S['sfx_purr'] = (noise(3.0, 0.02, 0.0) * (0.5 + 0.5 * np.sin(2 * np.pi * 24 * tt)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.6 * tt)) * 0.9 * env(ln, 0.3, 0.6)).astype(np.float32)
    cr = np.concatenate([tone(150, 95, 0.18, decay=7) * 0.9 + noise(0.18, 0.05, 9) * 0.3, np.zeros(int(0.06 * SR), np.float32)])
    S['sfx_croak'] = np.concatenate([cr, tone(130, 85, 0.3, decay=5) * 0.9])
    return S


def smooth(x, k):
    c = np.cumsum(np.concatenate([np.zeros(1), x.astype(np.float64)]))
    y = (c[k:] - c[:-k]) / k; pad = len(x) - len(y)
    return np.concatenate([np.full(pad // 2, y[0]), y, np.full(pad - pad // 2, y[-1])]).astype(np.float32)


def resample(x, r):
    idx = np.arange(0, len(x) - 1, r)
    return np.interp(idx, np.arange(len(x)), x).astype(np.float32)


def main(out):
    b = E.build(); N = int((b['total'] + 1.5) * SR)
    voice = np.zeros(N, np.float32); fx = np.zeros(N, np.float32); mus = np.zeros(N, np.float32)
    for ln in b['lines']:
        if not ln['file']: continue
        c = load(os.path.join(ROOT, 'assets', 'vo', ln['file']))
        place(voice, c, ln['t'], 1.0)
        if ln['chorus']:
            for r, dt, g in ((1.08, 0.05, 0.45), (0.93, 0.09, 0.4), (1.15, 0.13, 0.3)):
                place(voice, resample(c, r), ln['t'] + dt, g)
    S = build_sfx()
    for s in b['sfx']:
        if s['name'] in S: place(fx, S[s['name']], s['t'], s['vol'] * 0.7)
        else: print('missing sfx', s['name'])
    M = {}
    ev = b['music'] + [{'t': b['total'], 'name': 'stop', 'vol': 0}]
    for a, nx in zip(ev, ev[1:]):
        if a['name'] == 'stop': continue
        if a['name'] not in M: M[a['name']] = load(os.path.join(LIB, a['name'] + '.mp3'))
        tr = M[a['name']]; L = int((nx['t'] - a['t']) * SR) + int(0.8 * SR)
        reps = int(np.ceil(L / len(tr))) + 1
        bed = np.tile(tr, reps)[:L] * env(L, 0.4, 0.8)
        place(mus, bed, a['t'], a['vol'])
    # duck music under voice
    v = np.abs(voice); k = int(0.25 * SR)
    lvl = smooth(v, k)
    duck = 1 - 0.6 * np.clip(lvl / 0.03, 0, 1)
    duck = smooth(duck, k)
    mix = voice * 1.0 + fx + mus * 0.55 * duck
    pk = np.max(np.abs(mix)); mix = np.tanh(mix / max(pk, 1e-6) * 1.2) * 0.89
    pcm = (np.clip(mix, -1, 1) * 32767).astype('<i2')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ac', '2', out], input=pcm.tobytes(), check=True)
    print(out, len(mix) / SR)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'build', 'mix.wav'))
