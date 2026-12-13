# Episode 15 «بندق حارس الخبز» — shot table and timeline.
# Same engine as Episode 1 (see episode01/src/episode.py for the beat format):
#   ('L', i) line i, ('W', s) hold, ('S', name, vol) sound, ('M', name) mark.
# Until the voices are recorded, vo_index.json holds estimated line lengths
# (file None): the animatic plays with subtitles, music and effects only.
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = {int(k): v for k, v in json.load(open(f'{ROOT}/src/vo_index.json')).items()}
LINES = json.load(open(f'{ROOT}/src/cast_lines.json'))['lines']
CHORUS = {39: 'all'}
GAP = 0.38
SONG = []
NOTE = ('نسخة أولية للمراجعة — الحوار مكتوب على الشاشة، والأصوات تُسجَّل لاحقاً'
        if all(v['file'] is None for v in VO.values()) else 'نسخة أولية للمراجعة (أنيماتيك) — أصوات وتحريك مؤقتان')

NAMES = {'filfoul': 'فلفول', 'lulu': 'لولو', 'bunduq': 'بندق', 'zaq': 'زقزوق',
         'kaka': 'العم كعكة', 'nanaa': 'الجدة نعناعة', 'saeed': 'العم سعيد', 'rami': 'رامي', 'fahman': 'الأستاذ فهمان'}
COLORS = {'filfoul': (220, 40, 40), 'lulu': (20, 150, 140), 'bunduq': (150, 90, 30),
          'zaq': (30, 110, 220), 'kaka': (110, 70, 40), 'nanaa': (120, 90, 170), 'fahman': (60, 120, 90), 'all': (200, 120, 20)}

def A(n, x, h=None, y=690, **kw):
    H = {'filfoul': 330, 'lulu': 330, 'bunduq': 250, 'zaq': 150, 'kaka': 470,
         'nanaa': 360, 'saeed': 380, 'rami': 200, 'fahman': 400}
    d = dict(n=n, x=x, y=y, h=h or H[n]); d.update(kw); return d

HM, SK = 0.66, (245, 195, 160)  # hush: hands over the mouth

def P(n, x, y, h, **kw):
    d = dict(n=n, x=x, y=y, h=h); d.update(kw); return d


SHOTS = [
# ---------------- Scene 1 — the official task (bakery) ----------------
dict(sc=1, bg='bakery2', zoom=(1.0, 1.04), music=('village_rast', 0.3),
     actors=[A('kaka', 330), A('bunduq', 760, fx=[('hop', 'rd', 0.6), ('hop', 'mem', 0.5)]), A('zaq', 1060, 130, y=320, hover=True)],
     props=[P('bread_basket', 560, 610, 120, **{'from': 'bk'})],
     beats=[('W', 0.8), ('L', 0), ('W', 0.2), ('M', 'rd'), ('L', 1), ('S', 'sfx_boing', 0.3), ('L', 2), ('M', 'bk'), ('S', 'sfx_poof', 0.3), ('W', 0.3), ('L', 3), ('W', 0.2),
            ('M', 'mem'), ('L', 4), ('W', 0.3), ('L', 5), ('S', 'sting_news', 0.4), ('W', 0.6)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — first stop (square) ----------------
dict(sc=2, bg='square', zoom=(1.0, 1.06), music=('motif_bunduq', 0.4),
     actors=[A('bunduq', 520, fx=[('munch', 'b1', 1.6)]), A('zaq', 820, 130, y=330, hover=True), A('lulu', 1080, fx=[('run', 'lu', 0.9, 1400, 1080)])],
     props=[P('bread_basket', 0, 0, 110, on='bunduq', dx=40, hy=0.12, front=True, steps=[('b1', 9)]), P('bread_count', 0, 0, 0, on='zaq', steps=[('b1', 9)])],
     beats=[('W', 0.5), ('L', 6), ('W', 0.2), ('L', 7), ('M', 'b1'), ('S', 'sfx_crunch', 0.5), ('W', 0.8), ('L', 8), ('L', 9), ('W', 0.2), ('M', 'lu'), ('S', 'sfx_bell', 0.3), ('W', 0.6), ('L', 10), ('W', 0.4)]),

# ---------------- Scene 3 — second stop (alley) ----------------
dict(sc=3, bg='alley', zoom=(1.0, 1.05), music=('motif_bunduq', 0.4),
     actors=[A('bunduq', 520, fx=[('munch', 'b2', 1.4)]), A('zaq', 780, 130, y=330, hover=True), A('filfoul', 980, fx=[('hop', 'idea', 0.6)]), A('lulu', 1170)],
     props=[P('bread_basket', 0, 0, 110, on='bunduq', dx=40, hy=0.12, front=True, count=9, steps=[('b2', 8), ('b3', 7)]),
            P('bread_count', 0, 0, 0, on='zaq', count=9, steps=[('b2', 8), ('b3', 7)]), P('cart', 1500, 690, 150, fx=[('move', 'ct', 3.0, 1500, 1000)])],
     beats=[('W', 0.4), ('L', 11), ('M', 'b2'), ('S', 'sfx_crunch', 0.5), ('W', 0.5), ('L', 12), ('M', 'b3'), ('S', 'sfx_crunch', 0.4), ('W', 0.4), ('M', 'idea'), ('L', 13), ('M', 'ct'), ('S', 'sfx_squeak', 0.4),
            ('L', 14), ('W', 1.2)]),

# ---------------- Scene 4 — the slow cart (garden) ----------------
dict(sc=4, bg='garden', zoom=(1.0, 1.05), music=('chase_loop', 0.3),
     actors=[A('lulu', 140, fx=[('step', 0, 28, 140, 560)]), A('filfoul', 260, fx=[('step', 0, 28, 260, 680)]),
             A('bunduq', 420, 230, y=575, fx=[('step', 0, 28, 420, 840), ('munch', 'b4', 1.4)]), A('zaq', 700, 120, y=300, hover=True)],
     props=[P('cart', 420, 655, 150, front=True, fx=[('move', 0, 28, 420, 840)]),
            P('bread_basket', 0, 0, 100, on='bunduq', dx=10, hy=0.3, front=True, count=7, steps=[('b4', 6), ('b5', 5)]),
            P('bread_count', 0, 0, 0, on='zaq', count=7, steps=[('b4', 6), ('b5', 5)]), P('butterfly', 0, 0, 34, fx=[('fly', 'bf', 3.5, 150, 1400, 420)])],
     beats=[('W', 0.6), ('L', 15), ('S', 'sfx_whirr', 0.3), ('W', 0.3), ('L', 16), ('M', 'bf'), ('L', 17), ('S', 'sting_news', 0.3), ('W', 0.4), ('L', 18), ('M', 'b4'), ('S', 'sfx_crunch', 0.5),
            ('W', 0.6), ('L', 19), ('S', 'sting_oops', 0.3), ('M', 'b5'), ('L', 20), ('S', 'sfx_crunch', 0.4), ('W', 1.0)]),

# ---------------- Scene 5 — the "oops" moment (school yard) ----------------
dict(sc=5, bg='courtyard', zoom=(1.0, 1.05), music=('village_rast', 0.3),
     actors=[A('fahman', 1000), A('bunduq', 300, fx=[('walk', 0, 1.6, -100, 560), ('droop', 'oo', 1.0)]), A('lulu', 180, fx=[('walk', 0, 1.6, -300, 300)]), A('filfoul', 60, fx=[('walk', 0, 1.6, -450, 160)])],
     props=[P('bell', 1180, 300, 110, rope=True, swing=True), P('bread_basket', 0, 0, 110, on='bunduq', dx=40, hy=0.12, front=True, count=5)],
     beats=[('S', 'sfx_bell3', 0.4), ('W', 1.8), ('L', 21), ('W', 0.3), ('L', 22), ('W', 0.4), ('L', 23), ('S', 'sting_oops', 0.4), ('W', 0.5), ('M', 'oo'), ('L', 24), ('W', 0.4),
            ('L', 25), ('W', 0.3), ('L', 26), ('S', 'sfx_piano', 0.3), ('W', 0.6)]),

# ---------------- Scene 6 — making it right (bakery) ----------------
dict(sc=6, bg='bakery2', zoom=(1.0, 1.05), music=('grandma_bayati', 0.3),
     actors=[A('kaka', 300), A('bunduq', 650, y=600, fx=[('hop', 'kn', 0.4)])],
     props=[P('trough', 650, 625, 120, front=True, fx=[('knead', 'kn', 6.5)]), P('basket', 1000, 690, 130, fx=[('fill', 'wn', 1.2, 0.0, 0.4)])],
     beats=[('W', 0.5), ('L', 27), ('W', 0.4), ('L', 28), ('S', 'sfx_click', 0.3), ('W', 0.3), ('M', 'kn'), ('S', 'sfx_squish', 0.4), ('L', 29), ('S', 'sfx_squish', 0.4), ('W', 0.5),
            ('M', 'wn'), ('S', 'sfx_clatter', 0.4), ('L', 30), ('S', 'sfx_shimmer', 0.4), ('W', 0.6)]),

# ---------------- Scene 7 — next day (school yard) ----------------
dict(sc=7, bg='courtyard', zoom=(1.0, 1.05), music=('motif_zaqzouq', 0.35),
     actors=[A('bunduq', 520, fx=[('hop', 'ok', 0.6)]), A('zaq', 760, 130, y=320, hover=True), A('fahman', 1020)],
     props=[P('bread_basket', 0, 0, 120, on='bunduq', dx=40, hy=0.12, front=True, count=10), P('bread_count', 0, 0, 0, on='zaq', count=10),
            P('basket', 300, 680, 110, fill=0.4), P('bell', 1180, 300, 110, rope=True)],
     beats=[('W', 0.4), ('L', 31), ('S', 'sfx_applause', 0.3), ('W', 0.3), ('L', 32), ('W', 0.2), ('M', 'ok'), ('L', 33), ('S', 'sfx_laugh_all', 0.4), ('W', 0.6)]),

# ---------------- Scene 8 — the story tree ----------------
dict(sc=8, bg='tree', zoom=(1.0, 1.06), tint='sunset', music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 300), A('lulu', 470), A('filfoul', 620), A('bunduq', 780, 240), A('zaq', 1000, y=330, hover=True)],
     props=[], beats=[('W', 0.5), ('L', 34), ('W', 0.3), ('L', 35), ('S', 'sfx_applause', 0.3), ('W', 0.6)]),
dict(sc=8, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_bread_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
     beats=[('S', 'sfx_shimmer', 0.8), ('W', 2.2), ('L', 36), ('W', 0.4), ('L', 37), ('S', 'sfx_laugh', 0.4), ('W', 0.3), ('L', 38), ('S', 'sfx_laugh_all', 0.4), ('W', 0.6)]),
dict(sc=8, bg='tree', zoom=(1.05, 1.1), tint='sunset',
     actors=[A('lulu', 470), A('filfoul', 620), A('bunduq', 780, 240), A('zaq', 920, y=320, hover=True), A('nanaa', 300)],
     props=[], beats=[('W', 0.3), ('L', 39), ('S', 'sfx_laugh_all', 0.5), ('W', 1.0)]),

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
