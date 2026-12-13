# Episode 5 «سباق الطائرات الورقية» — shot table and timeline.
# Same engine as Episode 1 (see episode01/src/episode.py for the beat format):
#   ('L', i) line i, ('W', s) hold, ('S', name, vol) sound, ('M', name) mark.
# Until the voices are recorded, vo_index.json holds estimated line lengths
# (file None): the animatic plays with subtitles, music and effects only.
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = {int(k): v for k, v in json.load(open(f'{ROOT}/src/vo_index.json')).items()}
LINES = json.load(open(f'{ROOT}/src/cast_lines.json'))['lines']
CHORUS = {43: 'all'}
GAP = 0.38
SONG = []
NOTE = ('نسخة أولية للمراجعة — الحوار مكتوب على الشاشة، والأصوات تُسجَّل لاحقاً'
        if all(v['file'] is None for v in VO.values()) else 'نسخة أولية للمراجعة (أنيماتيك) — أصوات وتحريك مؤقتان')

NAMES = {'filfoul': 'فلفول', 'lulu': 'لولو', 'bunduq': 'بندق', 'zaq': 'زقزوق',
         'kaka': 'العم كعكة', 'nanaa': 'الجدة نعناعة', 'saeed': 'العم سعيد', 'rami': 'رامي'}
COLORS = {'filfoul': (220, 40, 40), 'lulu': (20, 150, 140), 'bunduq': (150, 90, 30),
          'zaq': (30, 110, 220), 'kaka': (110, 70, 40), 'nanaa': (120, 90, 170), 'all': (200, 120, 20)}

def A(n, x, h=None, y=690, **kw):
    H = {'filfoul': 330, 'lulu': 330, 'bunduq': 250, 'zaq': 150, 'kaka': 470,
         'nanaa': 360, 'saeed': 380, 'rami': 200}
    d = dict(n=n, x=x, y=y, h=h or H[n]); d.update(kw); return d

def P(n, x, y, h, **kw):
    d = dict(n=n, x=x, y=y, h=h); d.update(kw); return d

KITE = lambda c, x, y, h, **kw: P('kite', x, y, h, c=c, **kw)

SHOTS = [
# ---------------- Scene 1 — the announcement ----------------
dict(sc=1, bg='courtyard', zoom=(1.0, 1.05), music=('village_rast', 0.4),
     actors=[A('nanaa', 1050, fx=[('enter_right', 0, 1.0, 1400, 1050)]), A('filfoul', 450, fx=[('hop', 'win', 0.6)]), A('lulu', 260)],
     props=[],
     beats=[('W', 1.0), ('L', 0), ('M', 'win'), ('L', 1), ('S', 'sfx_boing', 0.6), ('W', 0.3)]),
dict(sc=1, bg='courtyard', zoom=(1.12, 1.18), pan=(60, 30),
     actors=[A('lulu', 330), A('filfoul', 560), A('bunduq', 820, 250),
             A('zaq', 1400, y=320, fx=[('fly_in', 'zq', 0.8, 1400, 1000)], hover=True)],
     props=[],
     beats=[('L', 2), ('L', 3), ('M', 'zq'), ('S', 'sfx_flutter', 0.7), ('W', 0.6), ('L', 4), ('S', 'sting_news', 0.6),
            ('L', 5), ('S', 'sfx_crunch', 0.6), ('W', 0.5)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — pocket treasures ----------------
dict(sc=2, bg='courtyard', zoom=(1.08, 1.12), music=('motif_filfoul', 0.4),
     actors=[A('filfoul', 420, fx=[('hop', 'h1', 0.5)]), A('lulu', 200), A('bunduq', 960, 250)],
     props=[KITE('kite_heavy', 650, 690, 250, rot=8),
            P('walnut', 0, 0, 40, fx=[('fly', 'nut', 1.0, 940, 520, 670, 560)], vanish=True, appear=True)],
     beats=[('W', 0.4), ('L', 6), ('M', 'h1'), ('S', 'sfx_pop', 0.6), ('L', 7), ('L', 8), ('S', 'sfx_click', 0.6),
            ('L', 9), ('M', 'nut'), ('S', 'sfx_flutter', 0.5), ('W', 0.6), ('L', 10), ('S', 'sfx_pop', 0.6), ('W', 0.3)]),
dict(sc=2, bg='courtyard', zoom=(1.2, 1.26), pan=(40, 40),
     actors=[A('zaq', 900, y=380, hover=True), A('lulu', 330), A('filfoul', 520, fx=[('hop', 'h2', 0.5)])],
     props=[KITE('kite_heavy', 700, 690, 250, rot=8)],
     beats=[('L', 11), ('S', 'sfx_squeak', 0.6), ('W', 0.4), ('L', 12), ('S', 'sfx_squish', 0.5), ('L', 13), ('M', 'h2'), ('S', 'sfx_boing', 0.6), ('W', 0.6)]),

# ---------------- Scene 3 — the race begins ----------------
dict(sc=3, bg='hills', zoom=(1.0, 1.04), music=('chase_loop', 0.35),
     actors=[A('nanaa', 1100), A('lulu', 260), A('bunduq', 820, 230), A('filfoul', 470)],
     props=[P('sky_kites', 0, 0, 0, q=5, fx=[('rise', 'go', 3.0)]), KITE('kite_heavy', 610, 690, 200, rot=60)],
     beats=[('W', 0.5), ('L', 14), ('M', 'go'), ('S', 'sfx_bell', 0.6), ('S', 'sfx_applause', 0.4), ('W', 1.6)]),
dict(sc=3, bg='hills', zoom=(1.05, 1.1),
     actors=[A('zaq', 1000, y=250, hover=True), A('filfoul', 300, fx=[('run', 'run', 3.5, 300, 950)]), A('bunduq', 160, 230)],
     props=[P('sky_kites', 0, 0, 0, q=5), KITE('kite_heavy', 160, 690, 200, fx=[('drag', 'run', 3.5, 160, 800)])],
     beats=[('L', 15), ('S', 'sting_news', 0.6), ('L', 16), ('M', 'run'), ('S', 'sfx_skid', 0.5), ('W', 2.2), ('L', 17), ('S', 'sfx_laugh_all', 0.3),
            ('L', 18), ('L', 19), ('W', 0.6)]),

# ---------------- Scene 4 — space hops ----------------
dict(sc=4, bg='hills', zoom=(1.08, 1.12), music=('chase_loop', 0.45),
     actors=[A('filfoul', 250, fx=[('run', 'run', 4.0, 250, 820)]), A('zaq', 1300, y=300, hover=True, fx=[('flyto', 'zq', 1.2, 1300, 300, 620, 520)])],
     props=[P('sky_kites', 0, 0, 0, q=4),
            KITE('kite_heavy', 120, 690, 200, fx=[('drag', 'run', 2.6, 120, 560), ('lift', 'up', 1.0, 560, 690, 760, 360), ('follow', 'filfoul', -130, -30, 'fol'), ('anchor', 'filfoul')])],
     beats=[('L', 20), ('M', 'run'), ('S', 'sfx_skid', 0.5), ('M', 'zq'), ('S', 'sfx_flutter', 0.6), ('L', 21), ('M', 'up'), ('S', 'sfx_boing', 0.8),
            ('W', 1.0), ('M', 'fol'), ('L', 22), ('W', 0.4)]),
dict(sc=4, bg='hills', zoom=(1.0, 1.03),
     actors=[A('filfoul', 150, fx=[('spacehop', 'hop', 9.0, 150, 880, 5), ('sink', 'land', 0.5)]), A('bunduq', 1240, 230), A('lulu', 1130, fx=[('hop', 'lw', 0.5)])],
     props=[P('sky_kites', 0, 0, 0, q=4), P('hay', 880, 700, 150, fx=[('poof', 'land')]),
            KITE('kite_heavy', 0, 0, 170, fx=[('follow', 'filfoul', -130, -30, 0, 'land'), ('anchor', 'filfoul')])],
     beats=[('M', 'hop'), ('S', 'sfx_boing', 0.6), ('W', 0.5), ('L', 23), ('S', 'sfx_boing', 0.5), ('L', 24), ('S', 'sfx_boing', 0.5),
            ('M', 'lw'), ('L', 25), ('W', 0.6), ('M', 'land'), ('S', 'sfx_poof', 0.9), ('W', 0.8), ('L', 26), ('W', 0.4)]),
dict(sc=4, bg='hills', zoom=(1.25, 1.3), pan=(-40, 60), music=('oops_nahawand', 0.4),
     actors=[A('filfoul', 560, fx=[('sink', 0, 0.01)]), A('zaq', 820, y=440, hover=True, fx=[('droop', 'sad', 1.0)])],
     props=[P('hay', 560, 700, 150), KITE('kite_heavy', 760, 680, 180, rot=65)],
     beats=[('W', 0.4), ('L', 27), ('S', 'sfx_squish', 0.4), ('W', 0.3), ('M', 'sad'), ('L', 28), ('S', 'sting_oops', 0.6), ('W', 1.0)]),

# ---------------- Scene 5 — «أوبّا!» ----------------
dict(sc=5, bg='hills', zoom=(1.15, 1.2), pan=(-60, 40),
     actors=[A('lulu', 300), A('filfoul', 560), A('zaq', 820, y=440, hover=True, fx=[('droop', 0, 0.01)])],
     props=[KITE('kite_heavy', 760, 680, 180, rot=65)],
     beats=[('W', 0.4), ('L', 29), ('W', 0.6), ('L', 30), ('S', 'sfx_piano', 0.5), ('W', 0.6)]),
dict(sc=5, bg='hills', zoom=(1.25, 1.3), pan=(40, 20),
     actors=[A('filfoul', 520), A('zaq', 760, y=420, hover=True, fx=[('hop', 'yay', 0.6)]), A('lulu', 300)],
     props=[],
     beats=[('L', 31), ('M', 'yay'), ('S', 'sfx_flutter', 0.6), ('W', 0.3), ('L', 32), ('S', 'sting_idea', 0.6), ('W', 0.6)]),

# ---------------- Scene 6 — building it together ----------------
dict(sc=6, bg='hills', zoom=(1.08, 1.12), music=('motif_lulu', 0.4),
     actors=[A('lulu', 380, fx=[('goggles', 0.2)]), A('filfoul', 200), A('bunduq', 900, 240), A('zaq', 1060, y=330, hover=True)],
     props=[KITE('kite_heavy', 640, 690, 230, rot=10, until='swap'), KITE('kite_pretty', 640, 690, 260, rot=5, **{'from': 'swap'})],
     beats=[('W', 0.3), ('L', 33), ('S', 'sfx_click', 0.6), ('L', 34), ('S', 'sfx_squeak', 0.5), ('M', 'swap'), ('S', 'sfx_poof', 0.7), ('S', 'sfx_shimmer', 0.7),
            ('W', 1.0), ('L', 35), ('S', 'sfx_flutter', 0.6), ('W', 0.4)]),
dict(sc=6, bg='hills', zoom=(1.0, 1.04), music=('village_rast', 0.45),
     actors=[A('filfoul', 520, fx=[('hop', 'go', 0.6)]), A('lulu', 330), A('bunduq', 740, 240, fx=[('hop', 'yay', 0.6)]), A('zaq', 900, y=300, hover=True), A('nanaa', 1120)],
     props=[P('sky_kites', 0, 0, 0, q=5),
            KITE('kite_pretty', 620, 690, 170, fx=[('lift', 'go', 3.0, 620, 690, 760, 230), ('anchor', 'filfoul')])],
     beats=[('W', 0.3), ('L', 36), ('M', 'go'), ('S', 'sfx_flutter', 0.7), ('S', 'sfx_shimmer', 0.6), ('W', 2.0), ('M', 'yay'),
            ('L', 37), ('S', 'sfx_applause', 0.7), ('W', 1.4)]),

# ---------------- Scene 7 — the story tree ----------------
dict(sc=7, bg='tree', zoom=(1.0, 1.06), tint='sunset', music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 300), A('lulu', 470), A('filfoul', 620), A('bunduq', 760, 240), A('zaq', 1000, y=330, hover=True)],
     props=[], beats=[('W', 0.5), ('L', 38), ('W', 0.3), ('L', 39), ('S', 'sfx_laugh_all', 0.4), ('W', 0.3), ('L', 40), ('W', 0.4)]),
dict(sc=7, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_kite_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
     beats=[('S', 'sfx_shimmer', 0.8), ('W', 2.2), ('L', 41), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.05, 1.1), tint='sunset',
     actors=[A('lulu', 470), A('filfoul', 620), A('bunduq', 760, 240), A('zaq', 900, y=320, hover=True), A('nanaa', 300)],
     props=[], beats=[('W', 0.3), ('L', 42), ('S', 'sfx_crunch', 0.5), ('W', 0.4), ('L', 43), ('S', 'sfx_laugh_all', 0.5), ('W', 1.0)]),

dict(sc=9, bg='end', music=('theme_short', 0.6), actors=[], props=[], beats=[('W', 6.0)])
]

def build():
    """Return shots with absolute start/end and all timed events."""
    t = 0.0; out = []; lines = []; sfx = []; music = []
    for k, s in enumerate(SHOTS):
        lt = 0.0; marks = {}; spk = []
        for b in s['beats']:
            if b[0] == 'L':
                i = b[1]; v = VO[i]; who = v['char']
                spk.append((lt, lt + v['dur'], who, i))
                lines.append(dict(t=t + lt, i=i, file=v['file'], dur=v['dur'], who=who, chorus=i in CHORUS))
                lt += v['dur'] + GAP
            elif b[0] == 'W': lt += b[1]
            elif b[0] == 'S': sfx.append(dict(t=t + lt, name=b[1], vol=b[2]))
            elif b[0] == 'M': marks[b[1]] = lt
        if 'music' in s: music.append(dict(t=t, name=s['music'][0], vol=s['music'][1]))
        out.append(dict(s, k=k, t0=t, dur=lt, marks=marks, spk=spk))
        t += lt
    return dict(shots=out, lines=lines, sfx=sfx, music=music, total=t)


if __name__ == '__main__':
    tl = build()
    used = sorted(i for s in tl['shots'] for b in s['beats'] if b[0] == 'L' for i in [b[1]])
    assert used == list(range(len(LINES))), set(range(len(LINES))) ^ set(used)
    for s in tl['shots']:
        print(f"{s['k']:2d} sc{s['sc']:<2d} {s['bg']:9s} {s['t0']:7.2f} +{s['dur']:5.2f}")
    print('total %.1f s = %d:%02d' % (tl['total'], tl['total'] // 60, tl['total'] % 60))
