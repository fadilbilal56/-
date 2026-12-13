# Episode 3 «مخزن بندق العظيم» — shot table and timeline.
# Same engine as Episode 1 (see episode01/src/episode.py for the beat format):
#   ('L', i) line i, ('W', s) hold, ('S', name, vol) sound, ('M', name) mark.
# Until the voices are recorded, vo_index.json holds estimated line lengths
# (file None): the animatic plays with subtitles, music and effects only.
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = {int(k): v for k, v in json.load(open(f'{ROOT}/src/vo_index.json')).items()}
LINES = json.load(open(f'{ROOT}/src/cast_lines.json'))['lines']
CHORUS = {47: 'all'}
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

DOOR = lambda x=1080, h=400, **kw: P('store_door', x, 690, h, **kw)
NUT = lambda t, x0, y0, x1, y1, h=40, **kw: P('walnut', x0, y0, h, fx=[('fly', t, 0.9, x0, y0, x1, y1)], appear=True, vanish=True, **kw)

SHOTS = [
# ---------------- Scene 1 — basket day ----------------
dict(sc=1, bg='courtyard', zoom=(1.0, 1.05), music=('village_rast', 0.4),
     actors=[A('lulu', 820), A('filfoul', 470), A('kaka', 1110)],
     props=[P('basket', 640, 690, 170, fill=0.0), DOOR(b=0.3, x=1220, h=330)],
     beats=[('W', 0.6), ('L', 0), ('L', 1), ('S', 'sfx_boing', 0.6), ('L', 2), ('M', 'bread'), ('S', 'sfx_pop', 0.6), ('W', 0.5)]),
dict(sc=1, bg='courtyard', zoom=(1.2, 1.25), pan=(0, 60),
     actors=[A('zaq', 1400, y=360, fx=[('fly_in', 0, 0.8, 1400, 860)], hover=True)],
     props=[P('basket', 640, 690, 200, bread=True)],
     beats=[('S', 'sfx_flutter', 0.8), ('W', 0.8), ('S', 'sting_news', 0.8), ('L', 3), ('W', 0.4)]),
dict(sc=1, bg='courtyard', zoom=(1.05, 1.1), pan=(120, 20),
     actors=[A('filfoul', 330), A('lulu', 520), A('bunduq', 860, 250, fx=[('hop', 'mine', 0.5)])],
     props=[P('basket', 640, 690, 150, bread=True), DOOR(b=0.3)],
     beats=[('L', 4), ('M', 'mine'), ('L', 5), ('S', 'sfx_squeak', 0.5), ('L', 6), ('L', 7), ('S', 'sting_hunger', 0.8), ('W', 0.5)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — the swelling door ----------------
dict(sc=2, bg='courtyard', zoom=(1.25, 1.32), pan=(260, 40), music=('motif_bunduq', 0.4),
     actors=[A('bunduq', 830, 260)],
     props=[DOOR(fx=[('bulge', 0.5, 4.0, 0.3, 0.5)]), NUT(0.6, 830, 520, 1050, 470), NUT(1.8, 830, 520, 1060, 480),
            NUT(3.0, 830, 520, 1040, 490)],
     beats=[('W', 0.6), ('L', 8), ('S', 'sfx_squeak', 0.5), ('W', 0.5)]),
dict(sc=2, bg='courtyard', zoom=(1.1, 1.15), pan=(160, 20),
     actors=[A('lulu', 560, fx=[('enter_right', 0, 0.8, -100, 560)]), A('bunduq', 830, 250), A('zaq', 700, y=340, hover=True)],
     props=[DOOR(b=0.5)],
     beats=[('W', 0.8), ('L', 9), ('S', 'sfx_boing', 0.5), ('L', 10), ('S', 'sting_news', 0.6), ('L', 11), ('W', 0.4)]),
dict(sc=2, bg='courtyard', zoom=(1.12, 1.18), pan=(140, 30),
     actors=[A('filfoul', 520), A('bunduq', 830, 250, fx=[('hop', 'hide', 0.5)])],
     props=[DOOR(fx=[('bulge', 'hide', 1.0, 0.5, 0.65)]), NUT('hide', 830, 520, 1050, 480), NUT('hide2', 830, 520, 1060, 470)],
     beats=[('L', 12), ('L', 13), ('M', 'hide'), ('W', 0.4), ('M', 'hide2'), ('S', 'sfx_squeak', 0.6), ('W', 1.2)]),

# ---------------- Scene 3 — the nut collector ----------------
dict(sc=3, bg='alley', zoom=(1.0, 1.05), music=('chase_loop', 0.35),
     actors=[A('bunduq', 600, 250, fx=[('walk', 0.0, 2.0, 1300, 600)]), A('zaq', 450, y=380, hover=True)],
     props=[NUT(2.2, 200, 400, 600, 520), NUT(3.2, 1000, 620, 600, 520), NUT(4.3, 430, 380, 600, 520)],
     beats=[('W', 2.0), ('L', 14), ('S', 'sfx_boing', 0.7), ('L', 15), ('W', 0.4)]),
dict(sc=3, bg='alley', zoom=(1.05, 1.08),
     actors=[A('nanaa', 900, fx=[('enter_right', 0, 1.0, 1400, 900)]), A('bunduq', 520, 250)],
     props=[P('nut_heap', 520, 700, 0, count=18, w=200)],
     beats=[('W', 1.0), ('L', 16), ('L', 17), ('L', 18), ('L', 19), ('S', 'sting_hunger', 0.6), ('W', 0.5)]),

# ---------------- Scene 4 — the river of nuts ----------------
dict(sc=4, bg='courtyard', zoom=(1.25, 1.3), pan=(260, 40), music=('chase_loop', 0.35),
     actors=[A('bunduq', 900, 250, fx=[('push_door', 0.4, 99)]), A('lulu', 520)],
     props=[DOOR(fx=[('bulge', 0.0, 3.5, 0.65, 1.0), ('burst', 'burst')]), P('nut_river', 1000, 700, 0, start='burst', dir=-1, y0=430, front=True)],
     beats=[('W', 0.4), ('L', 20), ('L', 21), ('M', 'burst'), ('S', 'sfx_pop', 1.0), ('S', 'sfx_clatter', 0.8), ('W', 2.4)]),
dict(sc=4, bg='courtyard', zoom=(1.0, 1.03), music=('motif_filfoul', 0.4),
     actors=[A('filfoul', 380, fx=[('hop', 0.2, 0.6), ('hop', 1.2, 0.6)]), A('zaq', 700, y=330, hover=True)],
     props=[DOOR(opened=True, fx=[('burst', 0)]), P('nut_river', 1000, 710, 0, dir=-1, wrap=True, front=True)],
     beats=[('S', 'sfx_clatter', 0.6), ('L', 22), ('S', 'sting_news', 0.6), ('L', 23), ('W', 0.4)]),
dict(sc=4, bg='alley', zoom=(1.0, 1.04),
     actors=[A('kaka', 600, fx=[('skate', 0.0, 9.0, 1350, 80)]), A('nanaa', 1500, fx=[('skate', 'gran', 2.6, 1500, -200)])],
     props=[P('nut_river', 1280, 715, 0, dir=-1, wrap=True, front=True)],
     beats=[('S', 'sfx_clatter', 0.5), ('W', 0.6), ('L', 24), ('W', 0.3), ('M', 'gran'), ('L', 25), ('S', 'sfx_flutter', 0.5), ('W', 1.0)]),
dict(sc=4, bg='alley', zoom=(1.05, 1.1),
     actors=[A('filfoul', 380, fx=[('skate', 0.0, 3.0, 300, 460)]), A('lulu', 620, fx=[('skate', 0.0, 3.0, 560, 640)]),
             A('nanaa', 950, fx=[('skate', 'boast', 2.0, 1100, 950)])],
     props=[P('nut_river', 1280, 715, 0, dir=-1, wrap=True, front=True, count=90)],
     beats=[('L', 26), ('L', 27), ('M', 'boast'), ('W', 0.3), ('L', 28), ('S', 'sfx_laugh_all', 0.6), ('W', 0.6)]),

# ---------------- Scene 5 — «أوبّا!» ----------------
dict(sc=5, bg='square', zoom=(1.0, 1.04), music=('oops_nahawand', 0.4),
     actors=[A('bunduq', 700, 250, fx=[('droop', 0.4, 1.2)]), A('rami', 220, fx=[('walk', 'kid', 2.0, -120, 480)])],
     props=[P('nut_heap', 640, 710, 0, count=120)],
     beats=[('W', 0.6), ('L', 29), ('W', 0.6), ('M', 'kid'), ('W', 2.2), ('S', 'sfx_piano', 0.6), ('W', 0.6)]),
dict(sc=5, bg='square', zoom=(1.3, 1.38), pan=(0, 60),
     actors=[A('bunduq', 760, 260), A('rami', 520, fx=[('hop', 0.2, 0.5)])],
     props=[P('nut_heap', 640, 715, 0, count=60), P('walnut', 600, 560, 44)],
     beats=[('W', 0.8), ('L', 30), ('W', 0.6), ('L', 31), ('W', 0.8)]),
dict(sc=5, bg='square', zoom=(1.12, 1.18), pan=(-60, 20),
     actors=[A('filfoul', 260, fx=[('walk', 0.0, 1.0, -100, 260)]), A('rami', 520, fx=[('hop', 'give', 0.6)]), A('bunduq', 760, 250)],
     props=[P('nut_heap', 640, 715, 0, count=80), NUT('give', 720, 520, 540, 560, 44)],
     beats=[('W', 0.6), ('L', 32), ('L', 33), ('M', 'give'), ('S', 'sting_idea', 0.7), ('W', 1.4)]),

# ---------------- Scene 6 — the big basket ----------------
dict(sc=6, bg='square', zoom=(1.0, 1.03), music=('motif_bunduq', 0.4),
     actors=[A('bunduq', 860, 250), A('filfoul', 300), A('lulu', 470), A('zaq', 640, y=300, hover=True)],
     props=[P('nut_heap', 640, 715, 0, count=120, fx=[('shrink', 1.0, 9.0, 1.0, 0.0)]),
            P('basket', 640, 690, 200, fx=[('fill', 1.0, 9.0, 0.1, 1.0)]),
            NUT(1.5, 300, 520, 620, 500), NUT(2.4, 860, 560, 660, 500), NUT(3.6, 470, 520, 640, 500), NUT(4.8, 860, 560, 620, 490)],
     beats=[('L', 34), ('L', 35), ('S', 'sfx_clatter', 0.4), ('L', 36), ('S', 'sting_news', 0.6), ('W', 0.6)]),
dict(sc=6, bg='square', zoom=(1.05, 1.08), music=('village_rast', 0.4),
     actors=[A('kaka', 1050), A('nanaa', 230), A('bunduq', 640, 250, fx=[('hop', 0.3, 0.5), ('hop', 'k', 0.5)])],
     props=[P('basket', 640, 690, 150, fill=1.0), NUT(0.6, 640, 520, 230, 470), NUT('k', 640, 520, 1000, 420)],
     beats=[('L', 37), ('M', 'k'), ('L', 38), ('S', 'sfx_laugh_all', 0.6), ('W', 0.6)]),
dict(sc=6, bg='courtyard', zoom=(1.12, 1.18), pan=(200, 30),
     actors=[A('lulu', 620, fx=[('goggles', 0.2)]), A('bunduq', 830, 250)],
     props=[DOOR(opened=True, fx=[('burst', 0)]), P('shelves', 1080, 520, 220, front=True, fx=[('pop_in', 0.6, 0.6)])],
     beats=[('S', 'sfx_pop', 0.6), ('W', 1.0), ('L', 39), ('L', 40), ('L', 41), ('S', 'sfx_laugh_all', 0.6), ('W', 0.6)]),

# ---------------- Scene 7 — the story tree ----------------
dict(sc=7, bg='tree', zoom=(1.0, 1.06), tint='sunset', music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 300), A('lulu', 470), A('filfoul', 620), A('bunduq', 760, 240), A('zaq', 1000, y=330, hover=True)],
     props=[], beats=[('W', 0.5), ('L', 42), ('W', 0.4), ('L', 43), ('S', 'sfx_laugh_all', 0.4), ('W', 0.3)]),
dict(sc=7, bg='tree', zoom=(1.25, 1.32), pan=(80, 40), tint='sunset',
     actors=[A('bunduq', 700, 280, fx=[('munch', 0.3, 2.0)])],
     props=[], beats=[('S', 'sfx_crunch', 0.6), ('W', 1.2), ('L', 44), ('W', 0.8)]),
dict(sc=7, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_nut_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
     beats=[('S', 'sfx_shimmer', 0.8), ('W', 2.2), ('L', 45), ('L', 46), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.05, 1.1), tint='sunset',
     actors=[A('lulu', 470), A('filfoul', 620), A('bunduq', 760, 240), A('zaq', 900, y=320, hover=True), A('nanaa', 300)],
     props=[], beats=[('W', 0.3), ('L', 47), ('S', 'sfx_laugh_all', 0.5), ('W', 1.0)]),

dict(sc=9, bg='end', music=('theme_short', 0.6), actors=[], props=[], beats=[('W', 6.0)]),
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
