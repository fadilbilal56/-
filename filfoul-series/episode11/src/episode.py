# Episode 11 «الجار الجديد» — shot table and timeline.
# Same engine as Episode 1 (see episode01/src/episode.py for the beat format):
#   ('L', i) line i, ('W', s) hold, ('S', name, vol) sound, ('M', name) mark.
# Until the voices are recorded, vo_index.json holds estimated line lengths
# (file None): the animatic plays with subtitles, music and effects only.
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = {int(k): v for k, v in json.load(open(f'{ROOT}/src/vo_index.json')).items()}
LINES = json.load(open(f'{ROOT}/src/cast_lines.json'))['lines']
CHORUS = {36: 'all'}
GAP = 0.38
SONG = []
NOTE = ('نسخة أولية للمراجعة — الحوار مكتوب على الشاشة، والأصوات تُسجَّل لاحقاً'
        if all(v['file'] is None for v in VO.values()) else 'نسخة أولية للمراجعة (أنيماتيك) — أصوات وتحريك مؤقتان')

NAMES = {'filfoul': 'فلفول', 'lulu': 'لولو', 'bunduq': 'بندق', 'zaq': 'زقزوق',
         'kaka': 'العم كعكة', 'nanaa': 'الجدة نعناعة', 'saeed': 'العم سعيد', 'rami': 'رامي', 'fahman': 'الأستاذ فهمان', 'salim': 'سليم'}
COLORS = {'filfoul': (220, 40, 40), 'lulu': (20, 150, 140), 'bunduq': (150, 90, 30),
          'zaq': (30, 110, 220), 'kaka': (110, 70, 40), 'nanaa': (120, 90, 170), 'fahman': (60, 120, 90), 'salim': (70, 140, 60), 'all': (200, 120, 20)}

def A(n, x, h=None, y=690, **kw):
    H = {'filfoul': 330, 'lulu': 330, 'bunduq': 250, 'zaq': 150, 'kaka': 470,
         'nanaa': 360, 'saeed': 380, 'rami': 200, 'fahman': 400, 'salim': 320}
    d = dict(n=n, x=x, y=y, h=h or H[n]); d.update(kw); return d

HM, SK = 0.66, (245, 195, 160)  # hush: hands over the mouth

def P(n, x, y, h, **kw):
    d = dict(n=n, x=x, y=y, h=h); d.update(kw); return d


SEQ = [(0, 'walnut'), ('t1', 'comb'), ('t2', 'hat'), ('t3', 'basket'), ('t4', 'teapot'), ('t5', 'chair')]
PILE = [(0, 'chair'), ('p1', 'cushion'), ('p2', 'rug'), ('p3', 'umbrella'), ('p4', 'bucket')]

SHOTS = [
# ---------------- Scene 1 — the moving cart (alley, morning) ----------------
dict(sc=1, bg='alley', zoom=(1.0, 1.04), music=('village_rast', 0.35),
     actors=[A('zaq', 640, y=280, hover=True, fx=[('flyto', 0, 1.2, 1400, 160, 640, 280)]), A('filfoul', 200, fx=[('hop', 'who', 0.5)]), A('lulu', 360), A('bunduq', 500),
             A('salim', 1050, 300, y=640, fx=[('nod', 'dip', 1.2)])],
     props=[P('cart', 860, 690, 150, fx=[('move', 0, 3.0, 1500, 860)]), P('bread', 1110, 600, 0), P('dip_bowls', 990, 640, 0),
            P('pebbles', 1050, 690, 0, k=6, on='salim', toss=['t1', 't2'])],
     beats=[('W', 1.0), ('S', 'sting_news', 0.4), ('L', 0), ('W', 0.2), ('M', 'who'), ('L', 1), ('W', 0.3), ('L', 2), ('W', 0.2), ('M', 'dip'), ('L', 3), ('W', 0.3),
            ('M', 't1'), ('L', 4), ('M', 't2'), ('W', 0.4), ('S', 'sting_news', 0.4), ('L', 5), ('W', 0.6)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — the hesitation (alley) ----------------
dict(sc=2, bg='alley', zoom=(1.04, 1.08),
     actors=[A('filfoul', 380, fx=[('hop', 'spy', 0.6)]), A('lulu', 600), A('bunduq', 820, fx=[('tip', 'tail', 1.0)]), A('zaq', 980, y=300, hover=True)],
     props=[],
     beats=[('W', 0.5), ('L', 6), ('W', 0.3), ('L', 7), ('W', 0.3), ('M', 'spy'), ('S', 'sfx_bell', 0.3), ('L', 8), ('W', 0.3), ('M', 'tail'), ('L', 9), ('S', 'sfx_laugh', 0.25), ('W', 0.6)]),

# ---------------- Scene 3 — the spy mission (behind the pots) ----------------
dict(sc=3, bg='alley', zoom=(1.0, 1.05), music=('chase_loop', 0.35),
     actors=[A('salim', 1120, 300, y=640, fx=[('nod', 'smile', 1.0)]), A('bunduq', 260, fx=[('topple', 'slip', 2.6, 70)]), A('filfoul', 440, fx=[('topple', 'f2', 2.4, 70)]),
             A('lulu', 620, fx=[('topple', 'f3', 2.2, 70)]), A('zaq', 520, y=260, hover=True)],
     props=[P('pots', 0, 690, 105, xs=[260, 440, 620], fx=[('wobble', 'slip', 1.0, [0]), ('wobble', 'f2', 1.0, [1]), ('wobble', 'f3', 1.0, [2])])],
     beats=[('W', 0.4), ('L', 10), ('W', 0.3), ('M', 'smile'), ('L', 11), ('W', 0.3), ('L', 12), ('M', 'slip'), ('S', 'sfx_boing', 0.35), ('W', 0.3),
            ('M', 'f2'), ('L', 13), ('S', 'sfx_boing', 0.35), ('M', 'f3'), ('L', 14), ('S', 'sfx_clatter', 0.3), ('W', 0.4), ('L', 15), ('S', 'sfx_laugh_all', 0.3), ('W', 0.6)]),

# ---------------- Scene 4 — Salim helps (alley) ----------------
dict(sc=4, bg='alley', zoom=(1.0, 1.05), music=('motif_lulu', 0.35),
     actors=[A('bunduq', 260), A('filfoul', 420), A('lulu', 580, fx=[('hop', 'wow', 0.6)]), A('zaq', 760, y=280, hover=True),
             A('salim', 900, 300, fx=[('step', 0, 1.5, 1100, 900)])],
     props=[P('pots', 0, 690, 105, xs=[1150]), P('pebbles', 860, 690, 0, k=8, on='salim', toss=['p1', 'p2', 'p3'], picks=['p1', 'p2', 'p3'])],
     beats=[('W', 1.4), ('L', 16), ('W', 0.3), ('L', 17), ('S', 'sfx_laugh', 0.3), ('W', 0.3), ('L', 18), ('W', 0.2), ('M', 'p1'), ('L', 19), ('M', 'p2'), ('W', 0.8), ('M', 'p3'), ('W', 0.8),
            ('M', 'wow'), ('L', 20), ('S', 'sfx_shimmer', 0.3), ('W', 0.6)]),

# ---------------- Scene 5 — the "oops" moment (alley) ----------------
dict(sc=5, bg='alley', zoom=(1.05, 1.12), music=('oops_nahawand', 0.3),
     actors=[A('filfoul', 520, fx=[('nod', 'sorry', 1.0)]), A('salim', 820, 300, fx=[('hop', 'ok', 0.6)]), A('zaq', 680, y=300, hover=True, fx=[('nod', 'zs', 1.0)]),
             A('lulu', 300), A('bunduq', 150)],
     props=[P('heart', 0, 0, 0, on='salim', **{'from': 'ok'})],
     beats=[('W', 0.5), ('L', 21), ('W', 0.5), ('S', 'sting_oops', 0.35), ('M', 'sorry'), ('L', 22), ('W', 0.4), ('M', 'ok'), ('L', 23), ('W', 0.4), ('M', 'zs'), ('L', 24), ('W', 0.6)]),

# ---------------- Scene 6 — swapping games (square) ----------------
dict(sc=6, bg='square', zoom=(1.0, 1.05), music=('village_rast', 0.4),
     actors=[A('salim', 380, 300), A('bunduq', 600, fx=[('hop', 'b1', 0.4), ('munch', 'nut', 2.0)]), A('filfoul', 820, fx=[('hop', 'kites', 0.6)]), A('lulu', 1000),
             A('zaq', 1150, y=300, hover=True)],
     props=[P('pebbles', 600, 690, 0, k=8, on='bunduq', toss=['b1', 'b2', 'nut'], nut='nut', picks=['b1', 'b2']), P('sky_kites', 0, 0, 0, q=4, fx=[('rise', 'up', 3.0)])],
     beats=[('W', 0.4), ('L', 25), ('W', 0.2), ('M', 'b1'), ('L', 26), ('M', 'b2'), ('W', 0.3), ('M', 'nut'), ('S', 'sfx_crunch', 0.4), ('L', 27), ('W', 0.3), ('L', 28), ('S', 'sfx_laugh_all', 0.35), ('W', 0.3),
            ('M', 'kites'), ('L', 29), ('M', 'up'), ('S', 'sfx_whirr', 0.3), ('L', 30), ('W', 0.4), ('S', 'sting_news', 0.4), ('L', 31), ('S', 'sfx_applause', 0.35), ('W', 0.8)]),

# ---------------- Scene 7 — the story tree ----------------
dict(sc=7, bg='tree', zoom=(1.0, 1.06), tint='sunset', music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 260), A('lulu', 420), A('filfoul', 570), A('salim', 710, 300), A('bunduq', 860, 240), A('zaq', 1040, y=330, hover=True)],
     props=[], beats=[('W', 0.5), ('L', 32), ('W', 0.3), ('L', 33), ('S', 'sfx_laugh_nanaa', 0.3), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_hands_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
     beats=[('S', 'sfx_shimmer', 0.8), ('W', 2.2), ('L', 34), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.05, 1.1), tint='sunset',
     actors=[A('lulu', 420), A('filfoul', 570), A('salim', 710, 300, fx=[('hop', 'ha', 0.6)]), A('bunduq', 860, 240), A('zaq', 1000, y=320, hover=True), A('nanaa', 260)],
     props=[], beats=[('W', 0.3), ('M', 'ha'), ('L', 35), ('S', 'sfx_shimmer', 0.3), ('W', 0.4), ('L', 36), ('S', 'sfx_applause', 0.4), ('W', 1.0)]),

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
