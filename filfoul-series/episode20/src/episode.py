# Episode 20 «المقايضة الكبرى» — shot table and timeline.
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


SEQ = [(0, 'walnut'), ('t1', 'comb'), ('t2', 'hat'), ('t3', 'basket'), ('t4', 'teapot'), ('t5', 'chair')]
PILE = [(0, 'chair'), ('p1', 'cushion'), ('p2', 'rug'), ('p3', 'umbrella'), ('p4', 'bucket')]

SHOTS = [
# ---------------- Scene 1 — trade day (square) ----------------
dict(sc=1, bg='square', zoom=(1.0, 1.04), music=('village_rast', 0.35),
     actors=[A('lulu', 230), A('filfoul', 380), A('bunduq', 560, fx=[('hop', 'dream', 0.6), ('hop', 'plan', 0.6)]), A('zaq', 720, y=300, hover=True), A('kaka', 1080)],
     props=[P('stall19', 1080, 650, 300), P('golden_pie', 0, 0, 40, on='kaka', dx=-110, hy=0.5),
            P('trade_stack', 0, 0, 0, on='bunduq', seq=[(0, 'walnut')], **{'from': 'nut'})],
     beats=[('W', 0.6), ('S', 'sfx_bell', 0.3), ('L', 0), ('S', 'sfx_shimmer', 0.3), ('W', 0.2), ('M', 'dream'), ('L', 1), ('W', 0.2), ('L', 2), ('W', 0.2), ('M', 'nut'), ('L', 3), ('W', 0.2),
            ('L', 4), ('W', 0.2), ('M', 'plan'), ('L', 5), ('W', 0.2), ('S', 'sting_news', 0.4), ('L', 6), ('W', 0.6)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — the chain of trades (square) ----------------
dict(sc=2, bg='square', zoom=(1.0, 1.05), music=('chase_loop', 0.35),
     actors=[A('lulu', 180), A('filfoul', 330), A('bunduq', 560, fx=[('hop', 't1', 0.5), ('hop', 't2', 0.5), ('hop', 't3', 0.5), ('hop', 't4', 0.5), ('hop', 't5', 0.5)]),
             A('zaq', 560, y=250, hover=True), A('nanaa', 780), A('saeed', 950, fx=[('nod', 't4', 1.4)]), A('kaka', 1150)],
     props=[P('trade_stack', 0, 0, 0, on='bunduq', seq=SEQ)],
     beats=[('W', 0.4), ('L', 7), ('M', 't1'), ('S', 'sfx_poof', 0.35), ('L', 8), ('W', 0.2), ('L', 9), ('M', 't2'), ('S', 'sfx_poof', 0.35), ('L', 10), ('W', 0.2),
            ('L', 11), ('M', 't3'), ('S', 'sfx_poof', 0.35), ('L', 12), ('W', 0.2), ('L', 13), ('M', 't4'), ('S', 'sfx_poof', 0.35), ('L', 14), ('W', 0.2),
            ('L', 15), ('M', 't5'), ('S', 'sfx_poof', 0.35), ('L', 16), ('S', 'sfx_laugh', 0.3), ('W', 0.6)]),

# ---------------- Scene 3 — a walking mountain (alley) ----------------
dict(sc=3, bg='alley', zoom=(1.0, 1.05), music=('chase_loop', 0.4),
     actors=[A('bunduq', 260, fx=[('walk', 0, 98, 220, 620)]), A('filfoul', 900), A('lulu', 1100), A('zaq', 760, y=280, hover=True)],
     props=[P('trade_stack', 0, 0, 0, on='bunduq', pile=PILE, sway=9)],
     beats=[('W', 0.5), ('L', 17), ('W', 0.2), ('S', 'sting_news', 0.4), ('L', 18), ('W', 0.2), ('L', 19), ('W', 0.2),
            ('M', 'p1'), ('S', 'sfx_poof', 0.3), ('L', 20), ('M', 'p2'), ('S', 'sfx_poof', 0.3), ('W', 0.4), ('M', 'p3'), ('S', 'sfx_poof', 0.3), ('W', 0.4), ('M', 'p4'), ('S', 'sfx_clatter', 0.25), ('W', 0.4),
            ('L', 21), ('W', 0.2), ('L', 22), ('S', 'sfx_laugh', 0.3), ('W', 0.3), ('L', 23), ('W', 0.4), ('L', 24), ('W', 0.6)]),

# ---------------- Scene 4 — the "oops" moment (square) ----------------
dict(sc=4, bg='square', zoom=(1.05, 1.12), music=('oops_nahawand', 0.35),
     actors=[A('bunduq', 520, fx=[('kneel', 'drop', 0.6)]), A('zaq', 820, y=380, hover=True), A('filfoul', 200), A('lulu', 1120)],
     props=[P('trade_stack', 0, 0, 0, on='bunduq', pile=PILE, sway=10, drop='drop'), P('trade_stack', 0, 0, 0, on='zaq', seq=[(0, 'walnut')], dx=40, hy=0.3, u=60)],
     beats=[('W', 0.6), ('L', 25), ('W', 0.5), ('L', 26), ('W', 0.4), ('M', 'drop'), ('S', 'sfx_clatter', 0.35), ('W', 0.8), ('L', 27), ('S', 'sfx_laugh_all', 0.3), ('W', 0.5),
            ('S', 'sting_oops', 0.35), ('L', 28), ('W', 0.8)]),

# ---------------- Scene 5 — everything to who needs it (square) ----------------
dict(sc=5, bg='square', zoom=(1.0, 1.05), music=('motif_lulu', 0.4),
     actors=[A('filfoul', 220, fx=[('hop', 'hat', 0.6)]), A('bunduq', 420, fx=[('walk', 'ch', 1.2, 420, 600), ('hop', 'mine', 0.6)]), A('nanaa', 780, fx=[('kneel', 'sit', 0.6)]),
             A('kaka', 1080), A('lulu', 320, 300, y=700), A('zaq', 940, y=300, hover=True)],
     props=[P('trade_stack', 0, 0, 0, on='filfoul', seq=[('hat', 'hat')], wear=True, hy=0.97, u=150),
            P('item20', 860, 600, 110, it='chair', **{'from': 'ch'}), P('golden_pie', 0, 0, 46, on='kaka', dx=-110, hy=0.5, fx=[('slice', 'cut')])],
     beats=[('W', 0.4), ('L', 29), ('M', 'hat'), ('S', 'sfx_poof', 0.3), ('L', 30), ('W', 0.3), ('M', 'ch'), ('L', 31), ('M', 'sit'), ('W', 0.4), ('L', 32), ('S', 'sfx_laugh_nanaa', 0.3), ('W', 0.3),
            ('S', 'sfx_shimmer', 0.3), ('L', 33), ('W', 0.2), ('M', 'mine'), ('L', 34), ('M', 'cut'), ('S', 'sfx_crunch', 0.4), ('W', 0.4), ('L', 35), ('S', 'sfx_laugh_all', 0.4), ('W', 0.6)]),

# ---------------- Scene 6 — the story tree ----------------
dict(sc=6, bg='tree', zoom=(1.0, 1.06), tint='sunset', music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 300), A('lulu', 470), A('filfoul', 620), A('bunduq', 780, 240), A('zaq', 1000, y=330, hover=True)],
     props=[P('trade_stack', 0, 0, 0, on='bunduq', seq=[(0, 'walnut')])], beats=[('W', 0.5), ('L', 36), ('W', 0.3), ('L', 37), ('S', 'sfx_applause', 0.3), ('W', 0.6)]),
dict(sc=6, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_scale_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
     beats=[('S', 'sfx_shimmer', 0.8), ('W', 2.2), ('L', 38), ('W', 0.6)]),
dict(sc=6, bg='tree', zoom=(1.05, 1.1), tint='sunset',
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
