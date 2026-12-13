# Episode 16 «يوم بلا لاحقاً» — shot table and timeline.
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
# ---------------- Scene 1 — war on "later" (courtyard) ----------------
dict(sc=1, bg='courtyard', zoom=(1.0, 1.04), music=('village_rast', 0.3),
     actors=[A('nanaa', 260), A('filfoul', 620, fx=[('hop', 'no', 0.6), ('hop', 'now', 0.7)]), A('lulu', 900), A('zaq', 1100, 130, y=320, hover=True)],
     props=[P('notebook2', 470, 615, 60), P('plant_pot', 1000, 650, 110), P('kite_scrib', 760, 400, 140)],
     beats=[('W', 0.8), ('L', 0), ('W', 0.3), ('M', 'no'), ('L', 1), ('S', 'sting_oops', 0.3), ('W', 0.2), ('M', 'now'), ('L', 2), ('S', 'sfx_boing', 0.4), ('W', 0.3), ('L', 3), ('W', 0.2),
            ('L', 4), ('W', 0.3), ('L', 5), ('S', 'sting_news', 0.4), ('W', 0.6)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — the little whirlwind (courtyard) ----------------
dict(sc=2, bg='courtyard', zoom=(1.0, 1.06), music=('chase_loop', 0.45),
     actors=[A('filfoul', 640, fx=[('zigzag', 0, 98)]), A('lulu', 180), A('nanaa', 1130, fx=[('step', 'nn', 1.5, 1400, 1130)]), A('zaq', 900, 120, y=300, hover=True)],
     props=[P('notebook2', 435, 625, 60, fx=[('wet', 'wt')]), P('water_can', 330, 640, 80, fx=[('pour', 'wt', 2.5)]),
            P('plant_pot', 820, 650, 110, fx=[('bread', 'br')]), P('kite_scrib', 300, 400, 130, fx=[('scrib', 'sc')]),
            P('veg_basket', 1000, 680, 110, fx=[('socks', 'sk')]), P('whirl', 0, 0, 0, on='filfoul')],
     beats=[('W', 0.5), ('L', 6), ('M', 'wt'), ('S', 'sfx_splash', 0.4), ('W', 0.4), ('L', 7), ('S', 'sting_news', 0.3), ('M', 'sc'), ('L', 8), ('L', 9), ('S', 'sfx_whirr', 0.4),
            ('M', 'nn'), ('W', 0.6), ('L', 10), ('M', 'sk'), ('S', 'sfx_poof', 0.4), ('L', 11), ('W', 0.3), ('L', 12), ('S', 'sfx_laugh_nanaa', 0.4), ('M', 'br'), ('S', 'sfx_poof', 0.3),
            ('L', 13), ('W', 0.3), ('L', 14), ('W', 0.8)]),

# ---------------- Scene 3 — Lulu's list (courtyard) ----------------
dict(sc=3, bg='courtyard', zoom=(1.05, 1.1), music=('motif_lulu', 0.4),
     actors=[A('lulu', 380), A('filfoul', 700, fx=[('step', 'ch', 1.0, 700, 900), ('face', 'ch')]), A('zaq', 560, 120, y=300, hover=True)],
     props=[P('paper', 0, 0, 0, on='lulu', dx=70, until='gv'), P('paper', 0, 0, 0, on='filfoul', dx=-60, **{'from': 'gv'}),
            P('chest2', 1050, 660, 110, fx=[('gulp', 'gp', 1.6)])],
     beats=[('W', 0.4), ('L', 15), ('M', 'gv'), ('S', 'sfx_click', 0.3), ('L', 16), ('W', 0.3), ('L', 17), ('S', 'sting_oops', 0.3), ('W', 0.2), ('M', 'ch'), ('L', 18), ('M', 'gp'), ('S', 'sfx_clatter', 0.4),
            ('W', 0.6), ('L', 19), ('S', 'sting_news', 0.3), ('W', 0.6)]),

# ---------------- Scene 4 — Bunduq's philosophy (alley) ----------------
dict(sc=4, bg='alley', zoom=(1.0, 1.05), music=('motif_bunduq', 0.4),
     actors=[A('bunduq', 420, 240, sleep_until='wk'), A('filfoul', 900, fx=[('run', 0, 1.2, 1400, 800)])],
     props=[P('whirl', 0, 0, 0, on='filfoul', until='st')],
     beats=[('W', 1.4), ('M', 'st'), ('M', 'wk'), ('L', 20), ('W', 0.2), ('L', 21), ('W', 0.3), ('L', 22), ('S', 'sfx_snore', 0.3), ('W', 0.4), ('L', 23), ('W', 0.4), ('L', 24), ('S', 'sfx_laugh', 0.4), ('W', 0.6)]),

# ---------------- Scene 5 — the "oops" moment (courtyard) ----------------
dict(sc=5, bg='courtyard', zoom=(1.1, 1.2), music=('oops_nahawand', 0.35),
     actors=[A('filfoul', 640, fx=[('kneel', 0, 1.0), ('droop', 'oo', 1.0)]), A('lulu', 980, fx=[('step', 'lu', 1.5, 1300, 980)])],
     props=[P('notebook2', 420, 615, 60, fx=[('wet', 0)]), P('kite_scrib', 860, 420, 120, fx=[('scrib', 0)]), P('veg_basket', 250, 640, 100, fx=[('socks', 0)])],
     beats=[('W', 1.0), ('L', 25), ('S', 'sfx_squish', 0.3), ('W', 0.3), ('L', 26), ('W', 0.3), ('M', 'oo'), ('L', 27), ('S', 'sting_oops', 0.4), ('W', 0.6), ('M', 'lu'), ('W', 0.8), ('L', 28), ('W', 0.6)]),

# ---------------- Scene 6 — the list of three (courtyard) ----------------
dict(sc=6, bg='courtyard', zoom=(1.0, 1.04), music=('motif_filfoul', 0.4),
     actors=[A('lulu', 200), A('filfoul', 470, fx=[('hop', 'c1', 0.5), ('hop', 'c2', 0.5), ('hop', 'c3', 0.6)]), A('nanaa', 1150, fx=[('step', 'nn', 1.5, 1400, 1150)]), A('zaq', 1150, 120, y=280, hover=True)],
     props=[P('list3', 820, 300, 0, **{'from': 'ls'}, steps=[('c1', 1), ('c2', 2), ('c3', 3)]),
            P('notebook2', 690, 610, 60, fx=[('wet', 0), ('dry', 'c1'), ('done', 'c1')]), P('plant_pot', 900, 650, 110, fx=[('bread', 0), ('nobread', 'c2'), ('water', 'c2')]),
            P('veg_basket', 1010, 680, 100, fx=[('socks', 0), ('nosocks', 'c2')]), P('kite_scrib', 500, 380, 130, **{'from': 'c3'}, fx=[('fly', 'c3', 3.0, 380, 220)])],
     beats=[('W', 0.4), ('M', 'ls'), ('S', 'sfx_shimmer', 0.3), ('L', 29), ('W', 0.4), ('M', 'c1'), ('S', 'sfx_bell', 0.3), ('L', 30), ('W', 0.4), ('M', 'c2'), ('S', 'sfx_bell', 0.3), ('L', 31),
            ('M', 'nn'), ('W', 0.6), ('L', 32), ('W', 0.3), ('M', 'c3'), ('S', 'sfx_bell3', 0.4), ('L', 33), ('W', 0.4), ('L', 34), ('S', 'sfx_laugh_all', 0.4), ('W', 0.8)]),

# ---------------- Scene 7 — the story tree ----------------
dict(sc=7, bg='tree', zoom=(1.0, 1.06), tint='sunset', music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 300), A('lulu', 470), A('filfoul', 620), A('bunduq', 780, 240), A('zaq', 1000, y=330, hover=True)],
     props=[], beats=[('W', 0.5), ('L', 35), ('W', 0.3), ('L', 36), ('S', 'sfx_applause', 0.3), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_hourglass_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
     beats=[('S', 'sfx_shimmer', 0.8), ('W', 2.2), ('L', 37), ('W', 0.4), ('L', 38), ('S', 'sfx_laugh_all', 0.4), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.05, 1.1), tint='sunset',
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
