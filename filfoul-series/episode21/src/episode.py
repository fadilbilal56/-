# Episode 21 «الكلمة التي جرحت» — shot table and timeline.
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
# ---------------- Scene 1 — the little windmill (roof) ----------------
dict(sc=1, bg='roof', zoom=(1.0, 1.04), music=('village_rast', 0.3),
     actors=[A('lulu', 300, fx=[('hop', 'show', 0.6), ('droop', 'sad', 0.8), ('walk', 'leave', 2.2, 300, -160)]), A('bunduq', 900, fx=[('hop', 'nut', 0.5)]),
             A('filfoul', 1080, fx=[('hop', 'haha', 0.5)]), A('zaq', 780, y=300, hover=True)],
     props=[P('windmill', 600, 640, 300, seq=[(0, 0), ('spin', 160), ('slow', 50), ('stop', 0)])],
     beats=[('W', 0.5), ('M', 'show'), ('L', 0), ('S', 'sfx_shimmer', 0.3), ('W', 0.2), ('M', 'nut'), ('L', 1), ('W', 0.2), ('L', 2), ('M', 'spin'), ('S', 'sfx_whirr', 0.35), ('W', 0.6),
            ('L', 3), ('M', 'slow'), ('W', 0.5), ('M', 'stop'), ('S', 'sfx_squeak', 0.35), ('W', 0.4), ('M', 'haha'), ('L', 4), ('W', 0.3), ('L', 5), ('W', 0.3),
            ('M', 'sad'), ('W', 0.4), ('L', 6), ('M', 'leave'), ('W', 2.0)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — the quiet roof ----------------
dict(sc=2, bg='roof', zoom=(1.04, 1.08),
     actors=[A('zaq', 520, y=330, hover=True), A('filfoul', 760, fx=[('hop', 'fix', 0.6)]), A('bunduq', 980, fx=[('nod', 'heavy', 1.0)])],
     props=[P('windmill', 330, 640, 300, seq=[(0, 0)])],
     beats=[('W', 0.8), ('L', 7), ('W', 0.4), ('L', 8), ('W', 0.4), ('M', 'heavy'), ('L', 9), ('W', 0.5), ('M', 'fix'), ('L', 10), ('W', 0.6)]),

# ---------------- Scene 3 — the paper storm (roof) ----------------
dict(sc=3, bg='roof', zoom=(1.0, 1.05), music=('chase_loop', 0.35),
     actors=[A('filfoul', 470, fx=[('shiver', 'tight', 1.2), ('hop', 'plan2', 0.5)]), A('bunduq', 1000, fx=[('zigzag', 'storm', 98)]),
             A('zaq', 780, y=320, hover=True, fx=[('flyto', 'go', 1.4, 780, 320, 1420, 160)])],
     props=[P('windmill', 640, 640, 300, seq=[(0, 0), ('back', -260)]), P('paper_storm', 640, 300, 0, **{'from': 'storm'})],
     beats=[('W', 0.4), ('M', 'tight'), ('S', 'sfx_click', 0.35), ('L', 11), ('M', 'back'), ('S', 'sfx_whirr', 0.4), ('W', 0.4), ('L', 12), ('M', 'storm'), ('W', 0.3),
            ('L', 13), ('S', 'sfx_laugh', 0.25), ('W', 0.3), ('M', 'plan2'), ('L', 14), ('W', 0.2), ('L', 15), ('M', 'go'), ('S', 'sfx_boing', 0.3), ('W', 1.2)]),

# ---------------- Scene 4 — the wrong message and the worse joke (courtyard) ----------------
dict(sc=4, bg='courtyard', zoom=(1.0, 1.05), music=('chase_loop', 0.3),
     actors=[A('lulu', 950), A('zaq', 760, y=320, hover=True, fx=[('flyto', 0, 1.2, -100, 200, 760, 320)]),
             A('filfoul', 300, fx=[('run', 'run', 1.0, -150, 380), ('hop', 'joke', 0.5), ('shiver', 'no', 1.0)])],
     props=[],
     beats=[('W', 1.2), ('S', 'sting_news', 0.4), ('L', 16), ('W', 0.3), ('L', 17), ('W', 0.2), ('M', 'run'), ('W', 0.8), ('M', 'joke'), ('L', 18), ('W', 0.4), ('L', 19), ('W', 0.3),
            ('L', 20), ('S', 'sfx_squeak', 0.3), ('W', 0.6), ('L', 21), ('W', 0.4), ('M', 'no'), ('L', 22), ('W', 0.6)]),

# ---------------- Scene 5 — the "oops" moment (courtyard) ----------------
dict(sc=5, bg='courtyard', zoom=(1.05, 1.12), music=('oops_nahawand', 0.3),
     actors=[A('bunduq', 230), A('filfoul', 500, fx=[('step', 'go', 1.4, 500, 720), ('nod', 'sorry', 1.0)]), A('lulu', 950, fx=[('hop', 'better', 0.6)])],
     props=[P('heart', 0, 0, 0, on='lulu', **{'from': 'better'})],
     beats=[('W', 0.5), ('L', 23), ('W', 0.4), ('L', 24), ('W', 0.4), ('L', 25), ('W', 0.6), ('S', 'sting_oops', 0.35), ('L', 26), ('W', 0.6),
            ('M', 'go'), ('W', 1.4), ('M', 'sorry'), ('L', 27), ('W', 0.4), ('L', 28), ('W', 0.6), ('M', 'better'), ('S', 'sfx_shimmer', 0.3), ('L', 29), ('W', 0.7)]),

# ---------------- Scene 6 — fix it together (roof) ----------------
dict(sc=6, bg='roof', zoom=(1.0, 1.05), music=('motif_lulu', 0.4),
     actors=[A('lulu', 380, fx=[('hop', 'flip', 0.6)]), A('filfoul', 860, fx=[('hop', 'see', 0.5)]), A('zaq', 640, y=250, hover=True),
             A('bunduq', 1040, fx=[('walk', 'pile', 1.4, 1400, 1040), ('hop', 'one', 0.5)])],
     props=[P('windmill', 620, 640, 300, gear=True, flip=('flip', 0.8), seq=[(0, 0), ('fwd', 170)], lamp='fwd'),
            P('paper_pile', 0, 0, 0, on='bunduq', dx=-80, hy=0.22)],
     beats=[('W', 0.4), ('L', 30), ('W', 0.3), ('M', 'see'), ('L', 31), ('W', 0.2), ('L', 32), ('M', 'flip'), ('S', 'sfx_click', 0.4), ('W', 0.9), ('M', 'fwd'), ('S', 'sfx_whirr', 0.4), ('S', 'sfx_bell', 0.3),
            ('L', 33), ('S', 'sfx_applause', 0.3), ('W', 0.3), ('M', 'pile'), ('W', 1.0), ('L', 34), ('M', 'one'), ('S', 'sfx_crunch', 0.4), ('S', 'sfx_laugh_all', 0.35), ('W', 0.6)]),

# ---------------- Scene 7 — the story tree ----------------
dict(sc=7, bg='tree', zoom=(1.0, 1.06), tint='sunset', music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 300), A('lulu', 470), A('filfoul', 620), A('bunduq', 780, 240), A('zaq', 1000, y=330, hover=True)],
     props=[], beats=[('W', 0.5), ('L', 35), ('W', 0.3), ('L', 36), ('S', 'sfx_laugh_nanaa', 0.3), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_flower_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
     beats=[('S', 'sfx_shimmer', 0.8), ('W', 2.2), ('L', 37), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.05, 1.1), tint='sunset',
     actors=[A('lulu', 470), A('filfoul', 620), A('bunduq', 780, 240, fx=[('hop', 'ha', 0.6)]), A('zaq', 920, y=320, hover=True), A('nanaa', 300)],
     props=[], beats=[('W', 0.3), ('M', 'ha'), ('L', 38), ('S', 'sfx_laugh_all', 0.4), ('W', 0.4), ('L', 39), ('S', 'sfx_applause', 0.4), ('W', 1.0)]),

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
