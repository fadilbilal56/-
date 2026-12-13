# Episode 19 «الهدية الكبيرة جداً» — shot table and timeline.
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
# ---------------- Scene 1 — tomorrow is Mother's Day (courtyard) ----------------
dict(sc=1, bg='courtyard', zoom=(1.0, 1.04), music=('motif_lulu', 0.35),
     actors=[A('lulu', 300), A('filfoul', 540, fx=[('hop', 'big', 0.6), ('hop', 'pay', 0.6)]), A('bunduq', 760), A('zaq', 960, y=320, hover=True)],
     props=[P('paper', 0, 0, 0, on='lulu', dx=70)],
     beats=[('W', 0.8), ('L', 0), ('W', 0.3), ('M', 'big'), ('L', 1), ('W', 0.2), ('L', 2), ('W', 0.2), ('L', 3), ('S', 'sfx_laugh', 0.3), ('W', 0.2),
            ('S', 'sting_news', 0.4), ('L', 4), ('W', 0.2), ('M', 'pay'), ('L', 5), ('W', 0.6)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — the big trade (square, Uncle Saeed's stall) ----------------
dict(sc=2, bg='square', zoom=(1.0, 1.05), music=('village_rast', 0.35),
     actors=[A('lulu', 200), A('filfoul', 380), A('bunduq', 560, fx=[('hop', 'wow', 0.5)]), A('zaq', 640, y=260, hover=True),
             A('saeed', 1170, fx=[('nod', 'nod', 1.6)])],
     props=[P('stall19', 1060, 650, 300), P('vase_big', 800, 650, 380),
            P('treasures', 300, 625, 0, x1=1120, fx=[('give', 'give', 2.0)]), P('paper', 0, 0, 0, on='lulu', dx=70, **{'from': 'letter'})],
     beats=[('W', 0.5), ('L', 6), ('W', 0.2), ('M', 'wow'), ('L', 7), ('S', 'sfx_laugh', 0.3), ('W', 0.2), ('M', 'give'), ('S', 'sfx_clatter', 0.25), ('L', 8), ('W', 0.4), ('L', 9), ('W', 0.2), ('L', 10),
            ('W', 0.2), ('M', 'nod'), ('L', 11), ('W', 0.3), ('S', 'sfx_shimmer', 0.3), ('L', 12), ('W', 0.4), ('M', 'letter'), ('L', 13), ('W', 0.3), ('L', 14), ('W', 0.6)]),

# ---------------- Scene 3 — the vase will not go in (grandma's garden) ----------------
dict(sc=3, bg='garden', zoom=(1.0, 1.04), music=('chase_loop', 0.35),
     actors=[A('lulu', 120), A('bunduq', 250, fx=[('hop', 'drop', 0.6)]), A('filfoul', 380, fx=[('walk', 'in', 1.2, 380, 560)]),
             A('zaq', 960, 130, y=150, hover=True, **{'from': 'roof'})],
     props=[P('gate_wall', 960, 650, 330, w=500, dw=140), P('mint_bed', 640, 645, 260),
            P('vase_big', 640, 650, 380, rope_until='drop', fx=[('slide', 'door', 1.2, 640, 960), ('wobble', 'no', 1.2), ('lift', 'lift', 2.0, 650, 380),
                                                                ('slide', 'move', 1.4, 960, 640), ('lift', 'drop', 0.8, 380, 645), ('rope', 'lift')])],
     beats=[('W', 0.4), ('L', 15), ('W', 0.2), ('M', 'door'), ('L', 16), ('W', 0.4), ('M', 'no'), ('S', 'sfx_boing', 0.4), ('L', 17), ('W', 0.2), ('L', 18), ('W', 0.2), ('L', 19),
            ('S', 'sfx_laugh', 0.3), ('W', 0.2), ('L', 20), ('M', 'roof'), ('S', 'sfx_whirr', 0.3), ('W', 0.3), ('M', 'lift'), ('L', 21), ('M', 'move'), ('W', 1.4), ('M', 'drop'), ('S', 'sfx_squish', 0.5),
            ('L', 22), ('S', 'sfx_laugh_all', 0.3), ('W', 0.3), ('M', 'in'), ('L', 23), ('W', 0.2), ('L', 24), ('W', 0.6)]),

# ---------------- Scene 4 — the "oops" moment (grandma's door) ----------------
dict(sc=4, bg='garden', zoom=(1.05, 1.12), music=('oops_nahawand', 0.35),
     actors=[A('lulu', 220), A('bunduq', 380), A('zaq', 560, y=300, hover=True), A('nanaa', 1180, fx=[('walk', 'gr', 1.6, 1350, 1180)])],
     props=[P('gate_wall', 960, 650, 330, w=500, dw=140), P('vase_big', 960, 650, 380, fx=[('head', 0), ('wobble', 'wb', 1.5)]),
            P('door_jambs', 960, 650, 257, dw=140)],
     beats=[('W', 0.8), ('M', 'wb'), ('L', 25), ('W', 0.3), ('S', 'sting_news', 0.4), ('L', 26), ('W', 0.4), ('M', 'gr'), ('W', 1.6), ('L', 27), ('W', 0.5), ('S', 'sting_oops', 0.35), ('L', 28),
            ('W', 0.5), ('L', 29), ('W', 0.5), ('L', 30), ('W', 0.8)]),

# ---------------- Scene 5 — the small box (courtyard) ----------------
dict(sc=5, bg='courtyard', zoom=(1.0, 1.05), music=('motif_lulu', 0.4),
     actors=[A('lulu', 260), A('bunduq', 400, fx=[('hop', 'pop', 0.6)]),
             A('filfoul', 560, **{'from': 'pop'}, fx=[('flyto', 'pop', 0.8, 820, 420, 600, 690), ('hop', 'open', 0.5)]),
             A('nanaa', 1100, **{'from': 'gr'}, fx=[('walk', 'gr', 1.4, 1350, 1100)])],
     props=[P('vase_big', 820, 650, 380, head_until='pop', fx=[('head', 0), ('wobble', 0, 2.5)]),
            P('gift_box', 0, 0, 70, on='filfoul', dx=-70, hy=0.45, **{'from': 'box'}, fx=[('open', 'open')])],
     beats=[('W', 0.4), ('L', 31), ('M', 'pop'), ('S', 'sfx_poof', 0.5), ('S', 'sfx_boing', 0.4), ('W', 1.0), ('L', 32), ('W', 0.3), ('M', 'box'), ('S', 'sfx_shimmer', 0.3), ('L', 33), ('W', 0.3),
            ('M', 'open'), ('L', 34), ('M', 'gr'), ('W', 1.4), ('L', 35), ('S', 'sfx_laugh_nanaa', 0.3), ('W', 0.6)]),

# ---------------- Scene 6 — the story tree ----------------
dict(sc=6, bg='tree', zoom=(1.0, 1.06), tint='sunset', music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 300), A('lulu', 470), A('filfoul', 620), A('bunduq', 780, 240), A('zaq', 1000, y=330, hover=True)],
     props=[P('gift_box', 0, 0, 60, on='nanaa', dx=80, hy=0.45, fx=[('open', 0)])],
     beats=[('W', 0.5), ('L', 36), ('W', 0.3), ('L', 37), ('S', 'sfx_applause', 0.3), ('W', 0.6)]),
dict(sc=6, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_heart_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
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
