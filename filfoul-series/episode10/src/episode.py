# Episode 10 «لولو لا تخطئ أبداً!» — shot table and timeline.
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

def P(n, x, y, h, **kw):
    d = dict(n=n, x=x, y=y, h=h); d.update(kw); return d


SHOTS = [
# ---------------- Scene 1 — the treasure trip ----------------
dict(sc=1, bg='forest', zoom=(1.0, 1.04), music=('village_rast', 0.35),
     actors=[A('bunduq', 300, 240, fx=[('walk', 'go', 2.4, 300, -250)]), A('filfoul', 460, fx=[('hop', 'f2', 0.5), ('walk', 'go', 2.4, 460, -200)]),
             A('lulu', 640, fx=[('walk', 'go', 2.4, 640, -150)]), A('zaq', 820, 150, y=400, hover=True, fx=[('fly_in', 'go', 2.4, 820, -120)]),
             A('fahman', 1050, 380)],
     props=[P('map', 0, 0, 96, on='lulu', dx=40, **{'from': 'give'})],
     beats=[('W', 0.4), ('L', 0), ('M', 'give'), ('S', 'sfx_shimmer', 0.5), ('L', 1), ('S', 'sting_calc', 0.4), ('M', 'f2'), ('L', 2), ('L', 3), ('S', 'sting_news', 0.5), ('L', 4), ('M', 'go'), ('W', 2.5)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — the laughing rock ----------------
dict(sc=2, bg='forest', zoom=(1.0, 1.04), music=('chase_loop', 0.3),
     actors=[A('bunduq', 380, 240, fx=[('walk', 0, 2.0, 1400, 380)]), A('filfoul', 540, fx=[('walk', 0, 2.2, 1500, 540)]),
             A('lulu', 720, fx=[('walk', 0, 2.4, 1600, 720)]), A('zaq', 860, 150, y=380, hover=True, fx=[('fly_in', 0, 2.4, 1500, 860)])],
     props=[P('rock', 1010, 600, 110, fx=[('laugh', 'l1', 2.6)]), P('map', 0, 0, 96, on='lulu', dx=40)],
     beats=[('W', 2.6), ('M', 'l1'), ('S', 'sfx_laugh', 0.4), ('L', 5), ('W', 0.3), ('L', 6), ('W', 0.3)]),
dict(sc=2, bg='forest', zoom=(1.5, 1.55), center=(640, 470),
     actors=[A('bunduq', 540, 240, fx=[('walk', 'go', 2.4, 540, -300)]), A('lulu', 740, fx=[('walk', 'go', 2.4, 740, -150)])],
     props=[P('map', 0, 0, 96, on='lulu', dx=40, fx=[('shake', 'sh', 1.0)]), P('qmarks', 0, 0, 0, on=['bunduq'], until='go')],
     beats=[('L', 7), ('M', 'sh'), ('L', 8), ('S', 'sting_oops', 0.4), ('L', 9), ('M', 'go'), ('W', 2.4)]),

# ---------------- Scene 3 — the second time ----------------
dict(sc=3, bg='forest', zoom=(1.0, 1.04), music=('chase_loop', 0.3),
     actors=[A('bunduq', 380, 240, fx=[('walk', 0, 2.0, 1400, 380), ('walk', 'go', 2.4, 380, -300)]), A('filfoul', 540, fx=[('walk', 0, 2.2, 1500, 540), ('walk', 'go', 2.4, 540, -200)]),
             A('lulu', 720, fx=[('walk', 0, 2.4, 1600, 720), ('walk', 'go', 2.4, 720, -150)]), A('zaq', 860, 150, y=380, hover=True, fx=[('fly_in', 0, 2.4, 1500, 860), ('fly_in', 'go', 2.4, 860, -120)]),
             A('fahman', 1190, 300, y=700, fx=[('walk', 0, 3.0, 1500, 1190)])],
     props=[P('rock', 1010, 600, 110, fx=[('laugh', 'l2', 2.4)]), P('map', 0, 0, 96, on='lulu', dx=40), P('qmarks', 0, 0, 0, on=['filfoul', 'bunduq'], **{'from': 'q'})],
     beats=[('W', 2.6), ('M', 'l2'), ('S', 'sfx_laugh', 0.4), ('L', 10), ('S', 'sting_news', 0.4), ('L', 11), ('M', 'q'), ('L', 12), ('L', 13),
            ('L', 14), ('L', 15), ('S', 'sting_oops', 0.4), ('M', 'go'), ('W', 2.5)]),

# ---------------- Scene 4 — the third time ----------------
dict(sc=4, bg='forest', zoom=(1.0, 1.04), music=('chase_loop', 0.3),
     actors=[A('bunduq', 380, 240, fx=[('walk', 0, 2.0, 1400, 380), ('kneel', 'sit', 0.6)]), A('filfoul', 560, fx=[('walk', 0, 2.2, 1500, 560), ('hop', 'f', 0.5)]),
             A('lulu', 740, fx=[('walk', 0, 2.4, 1600, 740)]), A('zaq', 870, 150, y=380, hover=True, fx=[('fly_in', 0, 2.4, 1500, 870)]),
             A('fahman', 1190, 300, y=700, fx=[('walk', 0, 3.0, 1500, 1190)])],
     props=[P('rock', 1010, 600, 110, fx=[('laugh', 'l3', 5.0)]), P('map', 0, 0, 96, on='lulu', dx=40), P('picnic', 170, 600, 0, **{'from': 'sit'})],
     beats=[('W', 2.6), ('M', 'l3'), ('S', 'sfx_laugh_all', 0.4), ('L', 16), ('S', 'sting_news', 0.5), ('L', 17), ('W', 0.3), ('M', 'sit'), ('S', 'sfx_poof', 0.3),
            ('L', 18), ('S', 'sting_hunger', 0.4), ('M', 'f'), ('L', 19), ('W', 0.3), ('L', 20), ('S', 'sfx_laugh', 0.3), ('W', 0.5)]),

# ---------------- Scene 5 — «أوبّا!» ----------------
dict(sc=5, bg='forest', zoom=(1.25, 1.3), center=(640, 420), music=('oops_nahawand', 0.4),
     actors=[A('lulu', 640, 340)],
     props=[P('map', 640, 550, 240, fx=[('turn', 'flip', 4.0)])],
     beats=[('W', 0.5), ('L', 21), ('W', 0.4), ('L', 22), ('W', 0.4), ('M', 'flip'), ('S', 'sfx_hum', 0.5), ('W', 4.2), ('S', 'sting_idea', 0.5), ('L', 23), ('W', 0.5)]),
dict(sc=5, bg='forest', zoom=(1.12, 1.16), center=(600, 460),
     actors=[A('bunduq', 380, 240, fx=[('kneel', 0, 0.1)]), A('filfoul', 220), A('lulu', 600), A('zaq', 800, 140, y=400, hover=True)],
     props=[P('map', 0, 0, 96, on='lulu', dx=40, up=False), P('picnic', 170, 600, 0)],
     beats=[('W', 0.3), ('L', 24), ('W', 0.3), ('L', 25), ('S', 'sfx_laugh_all', 0.3), ('W', 0.3), ('L', 26), ('S', 'sfx_piano', 0.3), ('W', 0.6)]),

# ---------------- Scene 6 — Bunduq's nose ----------------
dict(sc=6, bg='forest', zoom=(1.0, 1.04), music=('motif_bunduq', 0.45),
     actors=[A('bunduq', 420, 240, fx=[('walk', 0, 2.0, 1400, 420), ('walk', 'go', 2.6, 420, -300)]), A('lulu', 600, fx=[('walk', 0, 2.2, 1500, 600), ('walk', 'go', 2.6, 600, -200)]),
             A('filfoul', 760, fx=[('walk', 0, 2.4, 1600, 760), ('walk', 'go', 2.6, 760, -150)]), A('zaq', 900, 150, y=380, hover=True, fx=[('fly_in', 0, 2.4, 1500, 900), ('fly_in', 'go', 2.6, 900, -100)]),
             A('fahman', 1190, 300, y=700, fx=[('walk', 0, 3.0, 1500, 1190)])],
     props=[P('rock', 1010, 600, 110), P('map', 0, 0, 96, on='lulu', dx=40, up=False), P('sniff', 0, 0, 0, on='bunduq')],
     beats=[('W', 2.6), ('L', 27), ('S', 'sfx_flutter', 0.3), ('L', 28), ('S', 'sting_news', 0.4), ('L', 29), ('M', 'go'), ('W', 2.7)]),
dict(sc=6, bg='forest', zoom=(1.0, 1.04), music=('theme_short', 0.35),
     actors=[A('bunduq', 600, 240, fx=[('walk', 0, 2.0, 1400, 600)]), A('lulu', 770, fx=[('walk', 0, 2.2, 1500, 770)]),
             A('filfoul', 920, fx=[('walk', 0, 2.4, 1600, 920), ('hop', 'yay', 0.5)]), A('zaq', 1020, 150, y=380, hover=True, fx=[('fly_in', 0, 2.4, 1500, 1020)]),
             A('fahman', 1170, 340, y=700, fx=[('walk', 0, 3.0, 1500, 1170)])],
     props=[P('oak', 300, 600, 460), P('chest', 330, 625, 80, fx=[('open', 'op', 0.8)]), P('drawings', 330, 470, 110, **{'from': 'op'}), P('map', 0, 0, 96, on='lulu', dx=40, up=False)],
     beats=[('W', 2.6), ('M', 'yay'), ('L', 30), ('S', 'sting_idea', 0.4), ('L', 31), ('M', 'op'), ('S', 'sfx_shimmer', 0.7), ('W', 1.2), ('L', 32), ('L', 33),
            ('L', 34), ('S', 'sfx_applause', 0.5), ('W', 0.8)]),

# ---------------- Scene 7 — the story tree ----------------
dict(sc=7, bg='tree', zoom=(1.0, 1.06), tint='sunset', music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 300), A('lulu', 470), A('filfoul', 620), A('bunduq', 760, 240), A('zaq', 1000, y=330, hover=True)],
     props=[], beats=[('W', 0.5), ('L', 35), ('W', 0.3), ('L', 36), ('S', 'sfx_applause', 0.3), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_compass_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
     beats=[('S', 'sfx_shimmer', 0.8), ('W', 2.2), ('L', 37), ('W', 0.4), ('L', 38), ('S', 'sfx_laugh', 0.4), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.05, 1.1), tint='sunset',
     actors=[A('lulu', 470), A('filfoul', 620), A('bunduq', 760, 240), A('zaq', 900, y=320, hover=True), A('nanaa', 300)],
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
