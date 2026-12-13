# Episode 8 «تجربة الأستاذ فهمان» — shot table and timeline.
# Same engine as Episode 1 (see episode01/src/episode.py for the beat format):
#   ('L', i) line i, ('W', s) hold, ('S', name, vol) sound, ('M', name) mark.
# Until the voices are recorded, vo_index.json holds estimated line lengths
# (file None): the animatic plays with subtitles, music and effects only.
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = {int(k): v for k, v in json.load(open(f'{ROOT}/src/vo_index.json')).items()}
LINES = json.load(open(f'{ROOT}/src/cast_lines.json'))['lines']
CHORUS = {40: 'all'}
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

def P(n, x, y, h, **kw):
    d = dict(n=n, x=x, y=y, h=h); d.update(kw); return d


SHOTS = [
# ---------------- Scene 1 — the promise ----------------
dict(sc=1, bg='classroom', zoom=(1.0, 1.05), music=('village_rast', 0.35),
     actors=[A('fahman', 880), A('filfoul', 300), A('lulu', 460), A('bunduq', 610, 240), A('zaq', 1120, 150, y=430, hover=True)],
     props=[P('chalk', 675, 255, 0, t='تجربة الفقاعات العملاقة', sz=40), P('bucket', 980, 470, 50), P('soap', 1030, 470, 60), P('bubbles', 1000, 450, 0, q=6, w=120, hh=200)],
     beats=[('W', 0.6), ('L', 0), ('S', 'sfx_shimmer', 0.5), ('L', 1), ('S', 'sfx_boing', 0.4), ('W', 0.3), ('L', 2), ('S', 'sfx_laugh', 0.3), ('W', 0.3)]),
dict(sc=1, bg='classroom', zoom=(1.12, 1.18), pan=(120, 20),
     actors=[A('fahman', 880, fx=[('walk', 'out', 2.0, 880, 1450)]), A('zaq', 1120, 150, y=430, hover=True)],
     props=[P('chalk', 675, 255, 0, t='تجربة الفقاعات العملاقة', sz=40), P('bucket', 980, 470, 50), P('soap', 1030, 470, 60)],
     beats=[('L', 3), ('M', 'out'), ('W', 2.0), ('L', 4), ('S', 'sting_news', 0.5), ('W', 0.4)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — the idea ----------------
dict(sc=2, bg='classroom', zoom=(1.08, 1.14), pan=(60, 20), music=('motif_filfoul', 0.4),
     actors=[A('filfoul', 560, fx=[('hop', 'h', 0.5)]), A('lulu', 760), A('bunduq', 300, 240, fx=[('munch', 'mu', 60)])],
     props=[P('chalk', 675, 255, 0, t='تجربة الفقاعات العملاقة', sz=40), P('bucket', 980, 470, 50), P('soap', 1030, 470, 60)],
     beats=[('M', 'h'), ('L', 5), ('S', 'sting_idea', 0.6), ('L', 6), ('W', 0.3), ('L', 7), ('L', 8), ('S', 'sfx_piano', 0.3), ('L', 9), ('S', 'sfx_boing', 0.4),
            ('M', 'mu'), ('L', 10), ('S', 'sfx_crunch', 0.5), ('W', 0.4)]),

# ---------------- Scene 3 — the soap cloud ----------------
dict(sc=3, bg='classroom', zoom=(1.05, 1.1), pan=(80, 0), music=('chase_loop', 0.35),
     actors=[A('filfoul', 760), A('lulu', 560)],
     props=[P('bucket', 980, 470, 50), P('soap', 1030, 470, 60), P('bubbles', 980, 450, 0, q=26, w=300, hh=420, **{'from': 'b'}),
            P('foam', 0, 800, 0, fx=[('rise', 'b', 6.0, 820, 520)])],
     beats=[('L', 11), ('M', 'b'), ('S', 'sfx_dough_bubbles', 0.6), ('L', 12), ('L', 13), ('S', 'sfx_pop', 0.4), ('W', 0.6)]),
dict(sc=3, bg='classroom', zoom=(1.0, 1.04),
     actors=[A('filfoul', 420, fx=[('zigzag', 'sw', 4.0)]), A('lulu', 820), A('zaq', 830, 160, y=300, hover=True)],
     props=[P('chalk', 560, 255, 0, t='بث مباشر!', sz=48), P('bubbles', 640, 600, 0, q=30, w=1200, hh=600), P('foam', 0, 540, 0)],
     beats=[('L', 14), ('S', 'sting_news', 0.5), ('M', 'sw'), ('L', 15), ('S', 'sfx_laugh_all', 0.4), ('W', 0.6)]),
dict(sc=3, bg='classroom', zoom=(1.08, 1.14), pan=(-60, -30), music=('motif_bunduq', 0.4),
     actors=[A('bunduq', 300, 230, fx=[('float', 0, 14.0, 300, 900, 520, 420), ('munch', 0, 60)]), A('zaq', 830, 150, y=250, hover=True)],
     props=[P('chalk', 560, 255, 0, t='بث مباشر!', sz=48), P('foam', 0, 560, 0), P('big_bubble', 0, 0, 0, on='bunduq'), P('bubbles', 640, 650, 0, q=20, w=1200, hh=600)],
     beats=[('W', 0.6), ('L', 16), ('S', 'sfx_pop', 0.3), ('L', 17), ('S', 'sfx_crunch', 0.5), ('W', 0.4), ('L', 18), ('S', 'sting_news', 0.4), ('W', 0.6)]),

# ---------------- Scene 4 — «أوبّا!» ----------------
dict(sc=4, bg='classroom', zoom=(1.0, 1.04), music=('oops_nahawand', 0.35),
     actors=[A('fahman', 1050, fx=[('enter_right', 0, 1.2, 1450, 1050)]), A('filfoul', 420), A('lulu', 620)],
     props=[P('foam', 0, 470, 0, a=0.97), P('paper', 0, 0, 0, on='fahman', dx=-70)],
     beats=[('W', 1.4), ('L', 19), ('W', 0.4), ('S', 'sfx_hum', 0.4), ('L', 20), ('S', 'sting_oops', 0.5), ('W', 1.0)]),
dict(sc=4, bg='classroom', zoom=(1.15, 1.2), pan=(-40, 20),
     actors=[A('filfoul', 500, fx=[('droop', 0, 0.8)]), A('lulu', 700), A('fahman', 1000)],
     props=[P('foam', 0, 600, 0)],
     beats=[('L', 21), ('W', 0.4), ('L', 22), ('W', 0.3), ('L', 23), ('W', 0.4), ('L', 24), ('S', 'sfx_laugh', 0.3), ('W', 0.6)]),

# ---------------- Scene 5 — the clean-up ----------------
dict(sc=5, bg='classroom', zoom=(1.0, 1.05), music=('motif_lulu', 0.4),
     actors=[A('filfoul', 380), A('lulu', 620), A('bunduq', 900, 230, fx=[('float', 'dn', 2.0, 900, 900, 420, 690)]), A('zaq', 1150, 150, y=420, hover=True)],
     props=[P('foam', 0, 600, 0, fx=[('drain', 'cl', 6.0)]), P('mop', 0, 0, 0, on='filfoul', dx=80), P('mop', 0, 0, 0, on='lulu', dx=70, sponge=True),
            P('big_bubble', 0, 0, 0, on='bunduq', until='pop')],
     beats=[('L', 25), ('M', 'cl'), ('L', 26), ('S', 'sfx_squish', 0.5), ('M', 'dn'), ('L', 27), ('M', 'pop'), ('S', 'sfx_pop', 0.7), ('W', 0.4), ('L', 28), ('S', 'sting_news', 0.4), ('W', 0.6)]),

# ---------------- Scene 6 — the right experiment ----------------
dict(sc=6, bg='classroom', zoom=(1.06, 1.12), pan=(80, 10), music=('village_rast', 0.35),
     actors=[A('fahman', 860), A('lulu', 620), A('filfoul', 420)],
     props=[P('chalk', 675, 240, 0, t='١ ماء  ٢ صابون  ٣ إذن الأستاذ', sz=28), P('bucket', 980, 470, 50), P('soap', 1030, 470, 60), P('paper', 0, 0, 0, on='fahman', dx=-70)],
     beats=[('L', 29), ('S', 'sfx_drip', 0.5), ('L', 30), ('S', 'sfx_click', 0.5), ('L', 31), ('S', 'sfx_laugh', 0.3), ('W', 0.3)]),
dict(sc=6, bg='classroom', zoom=(1.0, 1.05),
     actors=[A('fahman', 1040), A('lulu', 840), A('filfoul', 400), A('bunduq', 180, 230)],
     props=[P('big_bubble', 0, 0, 0, on='filfoul', dx=190, r=0.55), P('bubbles', 640, 600, 0, q=16, w=1000, hh=500)],
     beats=[('L', 32), ('S', 'sfx_shimmer', 0.6), ('W', 0.8), ('L', 33), ('S', 'sfx_applause', 0.5), ('L', 34), ('S', 'sfx_laugh_all', 0.4), ('W', 0.8)]),

# ---------------- Scene 7 — the story tree ----------------
dict(sc=7, bg='tree', zoom=(1.0, 1.06), tint='sunset', music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 300), A('lulu', 470), A('filfoul', 620), A('bunduq', 760, 240), A('zaq', 1000, y=330, hover=True)],
     props=[], beats=[('W', 0.5), ('L', 35), ('W', 0.3), ('L', 36), ('S', 'sfx_laugh_all', 0.3), ('W', 0.4)]),
dict(sc=7, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_flask_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
     beats=[('S', 'sfx_shimmer', 0.8), ('W', 2.2), ('L', 37), ('W', 0.4), ('L', 38), ('S', 'sfx_laugh', 0.4), ('W', 0.4), ('L', 39), ('W', 0.5)]),
dict(sc=7, bg='tree', zoom=(1.05, 1.1), tint='sunset',
     actors=[A('lulu', 470), A('filfoul', 620), A('bunduq', 760, 240), A('zaq', 900, y=320, hover=True), A('nanaa', 300)],
     props=[], beats=[('W', 0.3), ('L', 40), ('S', 'sfx_laugh_all', 0.5), ('W', 1.0)]),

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
