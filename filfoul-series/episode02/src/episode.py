# Episode 2 «خبر عاجل... نصفه صحيح!» — shot table and timeline.
# Same engine as Episode 1 (see episode01/src/episode.py for the beat format):
#   ('L', i) line i, ('W', s) hold, ('S', name, vol) sound, ('M', name) mark.
# Until the voices are recorded, vo_index.json holds estimated line lengths
# (file None): the animatic plays with subtitles, music and effects only.
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = {int(k): v for k, v in json.load(open(f'{ROOT}/src/vo_index.json')).items()}
LINES = json.load(open(f'{ROOT}/src/cast_lines.json'))['lines']
CHORUS = {48: 'all'}
GAP = 0.38
SONG = []
NOTE = ('نسخة أولية للمراجعة — الحوار مكتوب على الشاشة، والأصوات تُسجَّل لاحقاً'
        if all(v['file'] is None for v in VO.values()) else 'نسخة أولية للمراجعة (أنيماتيك) — أصوات وتحريك مؤقتان')

NAMES = {'filfoul': 'فلفول', 'lulu': 'لولو', 'bunduq': 'بندق', 'zaq': 'زقزوق',
         'kaka': 'العم كعكة', 'nanaa': 'الجدة نعناعة', 'saeed': 'العم سعيد'}
COLORS = {'filfoul': (220, 40, 40), 'lulu': (20, 150, 140), 'bunduq': (150, 90, 30),
          'zaq': (30, 110, 220), 'kaka': (110, 70, 40), 'nanaa': (120, 90, 170), 'all': (200, 120, 20)}

def A(n, x, h=None, y=690, **kw):
    H = {'filfoul': 330, 'lulu': 330, 'bunduq': 250, 'zaq': 150, 'kaka': 470,
         'nanaa': 360, 'saeed': 380}
    d = dict(n=n, x=x, y=y, h=h or H[n]); d.update(kw); return d

def P(n, x, y, h, **kw):
    d = dict(n=n, x=x, y=y, h=h); d.update(kw); return d

PILE = lambda q=1.0, **kw: P('pile', 640, 690, 0, q=q, ph=72, **kw)

SHOTS = [
# ---------------- Scene 1 — cold open: half a sentence ----------------
dict(sc=1, bg='tower_top', zoom=(1.0, 1.1), pan=(-150, 40), music=('motif_zaqzouq', 0.4),
     actors=[A('zaq', 410, 150, y=478, sleep_until='hear')],
     props=[], beats=[('S', 'sfx_snore', 0.3), ('W', 1.8), ('L', 0), ('M', 'hear'), ('S', 'sfx_bell', 1.0), ('W', 0.8),
                      ('L', 1), ('S', 'sfx_boing', 0.7), ('W', 0.3)]),
dict(sc=1, bg='tower_top', zoom=(1.1, 1.1), pan=(-150, 40),
     actors=[A('zaq', 410, 150, y=478, fx=[('flyto', 0.3, 0.9, 410, 478, 1500, 200)], hover=True)],
     props=[], beats=[('S', 'sfx_flutter', 0.9), ('W', 1.4)]),
dict(sc=1, bg='square', zoom=(1.12, 1.16), pan=(260, 20),
     actors=[A('kaka', 860), A('saeed', 1060)],
     props=[], beats=[('W', 0.4), ('L', 2), ('W', 0.4)]),
dict(sc=1, bg='square', zoom=(1.0, 1.02),
     actors=[A('zaq', -100, y=200, fx=[('flyto', 0.0, 2.2, -100, 200, 1400, 160)], hover=True)],
     props=[], beats=[('S', 'sting_news', 0.9), ('L', 3), ('W', 0.8)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — the news lands ----------------
dict(sc=2, bg='courtyard', zoom=(1.0, 1.05), music=('village_rast', 0.4),
     actors=[A('filfoul', 420), A('lulu', 660), A('bunduq', 900, 240, sleep=True),
             A('zaq', 1400, y=360, fx=[('fly_in', 0, 0.8, 1400, 1080)], hover=True)],
     props=[], beats=[('S', 'sting_news', 0.9), ('S', 'sfx_flutter', 0.8), ('W', 0.9), ('L', 4), ('S', 'sfx_boing', 0.7),
                      ('L', 5), ('L', 6), ('L', 7)]),
dict(sc=2, bg='courtyard', zoom=(1.2, 1.26), pan=(-60, 20),
     actors=[A('filfoul', 470, fx=[('hop', 'idea', 0.5)]), A('lulu', 760), A('zaq', 1010, y=380, hover=True)],
     props=[], beats=[('L', 8), ('L', 9), ('M', 'idea'), ('S', 'sting_idea', 0.8), ('S', 'sfx_boing', 0.8), ('W', 0.5)]),
dict(sc=2, bg='courtyard', zoom=(1.15, 1.2), pan=(200, 30),
     actors=[A('bunduq', 820, 280, sleep_until='wake', fx=[('hop', 'wake', 0.5)]), A('filfoul', 500)],
     props=[], beats=[('S', 'sting_hunger', 0.8), ('M', 'wake'), ('L', 10), ('L', 11), ('S', 'sting_idea', 0.6)]),
dict(sc=2, bg='courtyard', zoom=(1.3, 1.36), pan=(200, 60),
     actors=[A('bunduq', 820, 280)],
     props=[P('pillow', 760, 640, 140, front=True)],
     beats=[('L', 12), ('S', 'sfx_snore', 0.5), ('W', 1.4)]),

# ---------------- Scene 3 — the broken telephone ----------------
dict(sc=3, bg='alley', zoom=(1.0, 1.06), music=('chase_loop', 0.35),
     actors=[A('zaq', 1300, y=380, fx=[('flyto', 0.0, 1.0, 1300, 300, 900, 380)], hover=True)],
     props=[], beats=[('S', 'sfx_flutter', 0.8), ('W', 1.0), ('S', 'sfx_bell', 0.4), ('L', 13), ('W', 0.3)]),
dict(sc=3, bg='alley', zoom=(1.08, 1.14), pan=(-120, 0),
     actors=[A('zaq', 900, y=380, fx=[('flyto', 0.0, 1.0, 900, 380, 420, 360)], hover=True)],
     props=[], beats=[('S', 'sfx_flutter', 0.8), ('W', 1.0), ('S', 'sfx_bell', 0.4), ('L', 14), ('W', 0.3)]),
dict(sc=3, bg='alley', zoom=(1.15, 1.22), pan=(100, -20),
     actors=[A('zaq', 420, y=360, fx=[('zigzag', 0, 3.5)], hover=True)],
     props=[], beats=[('S', 'sfx_flutter', 0.8), ('L', 15), ('S', 'sting_news', 0.6), ('W', 0.3)]),
dict(sc=3, bg='alley', zoom=(1.05, 1.08),
     actors=[A('nanaa', 880, fx=[('enter_right', 0, 1.0, 1400, 880)]), A('zaq', 420, y=380, hover=True)],
     props=[], beats=[('W', 1.0), ('L', 16), ('W', 0.4), ('L', 17), ('S', 'sfx_boing', 0.6)]),

# ---------------- Scene 4 — the pillow mountain ----------------
dict(sc=4, bg='square', zoom=(1.0, 1.04), music=('motif_filfoul', 0.4),
     actors=[A('filfoul', 260, fx=[('walk', 0.2, 6.0, 160, 420)]), A('lulu', 1060)],
     props=[PILE(fx=[('grow', 0.0, 7.0, 0.0, 0.35)]),
            P('pillow', 0, 0, 110, c='pillow_r', fx=[('fly', 1.0, 1.2, 300, 520, 620, 650)], vanish=True),
            P('pillow', 0, 0, 110, c='pillow_b', fx=[('fly', 2.6, 1.2, 300, 520, 700, 640)], vanish=True),
            P('pillow', 0, 0, 110, c='pillow_y', fx=[('fly', 4.2, 1.2, 300, 520, 560, 640)], vanish=True)],
     beats=[('W', 0.8), ('L', 18), ('S', 'sfx_pop', 0.6), ('W', 0.6)]),
dict(sc=4, bg='square', zoom=(1.1, 1.14), pan=(-160, 20),
     actors=[A('bunduq', 330, 250, fx=[('shiver', 0.0, 0.8)])],
     props=[PILE(0.35)], beats=[('L', 19), ('S', 'sfx_squeak', 0.6), ('W', 0.4)]),
dict(sc=4, bg='square', zoom=(1.0, 1.03), music=('chase_loop', 0.3),
     actors=[A('lulu', 1080, fx=[('goggles', 0.2)]), A('filfoul', 200)],
     props=[PILE(fx=[('grow', 0.0, 4.0, 0.35, 1.0)])],
     beats=[('W', 0.6), ('S', 'sting_calc', 0.8), ('L', 20), ('L', 21), ('S', 'sfx_boing', 0.6)]),
dict(sc=4, bg='square', zoom=(1.15, 1.2), pan=(300, 30),
     actors=[A('lulu', 1080), A('zaq', 900, y=330, hover=True)],
     props=[PILE()], beats=[('L', 22), ('L', 23), ('S', 'sting_news', 0.6), ('W', 0.4)]),
dict(sc=4, bg='square', zoom=(1.3, 1.45), pan=(0, -150),
     actors=[A('bunduq', 640, 150, y=300, sleep=True)],
     props=[PILE()], beats=[('S', 'sfx_snore', 0.6), ('W', 1.0), ('L', 24), ('W', 0.8)]),
dict(sc=4, bg='square', zoom=(1.0, 1.04), music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 1120, fx=[('enter_right', 0, 1.2, 1420, 1120)]), A('zaq', 960, y=320, hover=True),
             A('bunduq', 640, 120, y=295, sleep=True)],
     props=[PILE()], beats=[('W', 1.2), ('L', 25), ('L', 26), ('S', 'sfx_boing', 0.5), ('W', 0.6)]),

# ---------------- Scene 5 — the next day: the bell comes down ----------------
dict(sc=5, bg='square', zoom=(1.0, 1.03), tint='soft', music=('chase_loop', 0.35),
     actors=[A('filfoul', 220, fx=[('hop', 0.3, 0.5)]), A('lulu', 380), A('zaq', 330, y=330, hover=True),
             A('bunduq', 640, 120, y=295, sleep=True)],
     props=[PILE()], beats=[('W', 0.4), ('L', 27), ('S', 'sfx_clock', 0.6), ('L', 28), ('W', 0.8)]),
dict(sc=5, bg='square', zoom=(1.25, 1.35), pan=(380, -80), music=('stop', 0),
     actors=[A('kaka', 920), A('saeed', 1180)],
     props=[P('bell', 1060, 0, 170, rope=True, swing=True, fx=[('lower', 0.3, 5.0, 140, 640)])],
     beats=[('W', 2.0), ('S', 'sfx_squeak', 0.5), ('W', 2.4), ('S', 'sfx_bell', 0.5), ('W', 1.4)]),
dict(sc=5, bg='square', zoom=(1.0, 1.02), music=('village_rast', 0.35),
     actors=[A('kaka', 940, fx=[('tip', 1.0, 1.0)]), A('saeed', 1180), A('filfoul', 220), A('lulu', 380),
             A('zaq', 330, y=330, hover=True), A('bunduq', 640, 120, y=295, sleep_until='wake2')],
     props=[PILE(), P('bell', 1060, 690, 170, front=True)],
     beats=[('W', 0.5), ('L', 29), ('S', 'sfx_laugh', 0.5), ('L', 30), ('L', 31), ('S', 'sting_oops', 0.7),
            ('L', 32), ('M', 'wake2'), ('L', 33), ('W', 0.6)]),

# ---------------- Scene 6 — «أوبّا!» ----------------
dict(sc=6, bg='square', zoom=(1.35, 1.45), pan=(-280, -40), music=('oops_nahawand', 0.4),
     actors=[A('zaq', 330, 190, y=420, fx=[('droop', 0.3, 1.2)])],
     props=[], beats=[('W', 1.2), ('L', 34), ('W', 0.8), ('L', 35), ('W', 1.4)]),
dict(sc=6, bg='square', zoom=(1.1, 1.14), pan=(-120, 0),
     actors=[A('nanaa', 620), A('zaq', 380, 170, y=420, hover=True)],
     props=[], beats=[('S', 'sfx_piano', 0.6), ('L', 36), ('W', 0.4), ('L', 37), ('S', 'sting_idea', 0.6), ('W', 0.4)]),

# ---------------- Scene 7 — fixing the news ----------------
dict(sc=7, bg='alley', zoom=(1.0, 1.05), music=('motif_zaqzouq', 0.4),
     actors=[A('zaq', 1300, y=360, fx=[('flyto', 0.0, 1.2, 1300, 300, 700, 380)], hover=True),
             A('filfoul', 380, fx=[('walk', 0.2, 2.0, -100, 380)])],
     props=[P('pillow', 0, 0, 120, c='pillow_b', fx=[('fly', 0.6, 1.6, -100, 560, 380, 560)])],
     beats=[('W', 1.2), ('L', 38), ('S', 'sting_news', 0.5), ('L', 39), ('S', 'sfx_laugh_nanaa', 0.6), ('W', 0.4)]),
dict(sc=7, bg='square', zoom=(1.0, 1.04),
     actors=[A('filfoul', 260), A('lulu', 470), A('zaq', 330, y=320, hover=True)],
     props=[PILE(fx=[('shrink', 0.0, 6.0, 0.5, 0.0)])],
     beats=[('W', 0.4), ('L', 40), ('S', 'sfx_laugh_all', 0.5), ('L', 41), ('S', 'sting_calc', 0.6), ('W', 0.5)]),
dict(sc=7, bg='square', zoom=(1.15, 1.2), pan=(200, 0),
     actors=[A('kaka', 1130), A('filfoul', 300), A('lulu', 470), A('bunduq', 930, 240)],
     props=[P('bell', 700, 640, 260, fx=[('polish', 0.5, 4.0)])],
     beats=[('S', 'sfx_squeak', 0.4), ('W', 1.2), ('S', 'sfx_shimmer', 0.6), ('W', 1.0), ('L', 42), ('L', 43),
            ('S', 'sfx_laugh_all', 0.6), ('W', 0.6)]),

# ---------------- Scene 8 — the story tree ----------------
dict(sc=8, bg='tree', zoom=(1.0, 1.06), tint='sunset', music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 300), A('lulu', 470), A('filfoul', 620), A('bunduq', 760, 240), A('zaq', 1000, y=330, hover=True)],
     props=[], beats=[('W', 0.5), ('L', 44), ('W', 0.4)]),
dict(sc=8, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_bell_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
     beats=[('S', 'sfx_shimmer', 0.8), ('W', 2.6), ('L', 45), ('W', 0.6)]),
dict(sc=8, bg='tree', zoom=(1.05, 1.1), tint='sunset',
     actors=[A('lulu', 470), A('filfoul', 620), A('bunduq', 760, 240), A('zaq', 900, y=320, hover=True), A('nanaa', 300)],
     props=[], beats=[('L', 46), ('W', 0.4), ('L', 47), ('S', 'sfx_laugh_all', 0.5), ('W', 0.3), ('L', 48), ('W', 1.0)]),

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
