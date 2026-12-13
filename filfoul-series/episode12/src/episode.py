# Episode 12 «الفطيرة المفقودة» — shot table and timeline.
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
# ---------------- Scene 1 — the pie disappears ----------------
dict(sc=1, bg='bakery2', zoom=(1.0, 1.04), music=('village_rast', 0.35),
     actors=[A('kaka', 760, fx=[('tip', 'gone', 0.6)]), A('zaq', 1000, 140, y=330, hover=True, fx=[('fly_in', 0, 1.4, 1400, 1000)])],
     props=[P('pie', 1160, 545, 44, steam=True, until='gone')],
     beats=[('W', 0.6), ('L', 0), ('W', 0.3), ('L', 1), ('S', 'sting_news', 0.4), ('W', 1.2), ('M', 'gone'), ('S', 'sfx_pop', 0.5), ('W', 0.8), ('L', 2), ('S', 'sting_oops', 0.4), ('L', 3), ('W', 0.4)]),
dict(sc=1, bg='bakery2', zoom=(1.05, 1.1), center=(600, 420),
     actors=[A('kaka', 950), A('bunduq', 360, 240, fx=[('droop', 'sad', 1.0)]), A('filfoul', 620, fx=[('run', 0, 1.2, -150, 620)])],
     props=[P('walnut', 420, 600, 40)],
     beats=[('W', 1.3), ('L', 4), ('S', 'sfx_shimmer', 0.4), ('L', 5), ('S', 'sting_calc', 0.4), ('L', 6), ('L', 7), ('M', 'sad'), ('S', 'sting_oops', 0.4), ('W', 1.2)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — the magnifying glass ----------------
dict(sc=2, bg='square', zoom=(1.0, 1.04), music=('motif_filfoul', 0.4),
     actors=[A('lulu', 280), A('filfoul', 620, fx=[('kneel', 'kn', 0.5)]), A('zaq', 860, 140, y=330, hover=True)],
     props=[P('lens', 0, 0, 34, on='filfoul', dx=-70, hy=0.55, wob=8),
            P('paws', 0, 0, 0, at=[(740, 612), (800, 600), (860, 590), (920, 600), (980, 588), (1040, 578), (1100, 588), (1160, 576)], **{'from': 'pw'})],
     beats=[('W', 0.4), ('L', 8), ('L', 9), ('S', 'sfx_shimmer', 0.5), ('M', 'pw'), ('M', 'kn'), ('L', 10), ('W', 0.3), ('L', 11), ('L', 12), ('S', 'sfx_boing', 0.4), ('S', 'sfx_laugh', 0.3), ('W', 0.6)]),

# ---------------- Scene 3 — interrogating the sunflower ----------------
dict(sc=3, bg='square', zoom=(1.15, 1.2), center=(760, 460), music=('chase_loop', 0.3),
     actors=[A('lulu', 420), A('filfoul', 760), A('zaq', 560, 120, y=330, hover=True)],
     props=[P('sunflower', 980, 650, 320, look=-0.6, fx=[('turn', 'away', 0.8, 1.0)]), P('lens', 0, 0, 40, on='filfoul', dx=80, hy=0.6, wob=6)],
     beats=[('W', 0.4), ('L', 13), ('W', 0.4), ('L', 14), ('S', 'sting_news', 0.4), ('L', 15), ('W', 0.5), ('M', 'away'), ('S', 'sfx_whirr', 0.4), ('W', 0.8), ('L', 16), ('L', 17), ('S', 'sfx_laugh_all', 0.3), ('W', 0.6)]),

# ---------------- Scene 4 — the bread basket ----------------
dict(sc=4, bg='bakery2', zoom=(1.1, 1.15), center=(600, 440), music=('motif_filfoul', 0.4),
     actors=[A('filfoul', 520, fx=[('hop', 'in', 0.5)]), A('bunduq', 300, 240)],
     props=[P('hide_basket', 720, 640, 150, fx=[('peek', 99, 0.1)])],
     beats=[('W', 0.3), ('L', 18), ('M', 'in'), ('S', 'sfx_boing', 0.5), ('W', 0.8)]),
dict(sc=4, bg='bakery2', zoom=(1.0, 1.03), music=('chase_loop', 0.3),
     actors=[A('kaka', 880, fx=[('walk', 0, 2.0, 1500, 880), ('walk', 'pick', 16.0, 880, 1500)]), A('bunduq', 300, 240), A('zaq', 460, 120, y=320, hover=True)],
     props=[P('hide_basket', 720, 640, 150, until='pick', fx=[('peek', 0, 0.4)]),
            P('hide_basket', 0, 0, 150, on='kaka', dx=-90, hy=0.42, fx=[('peek', 'pk', 0.4)], **{'from': 'pick'})],
     beats=[('W', 2.2), ('L', 19), ('M', 'pick'), ('M', 'pk'), ('S', 'sfx_boing', 0.4), ('L', 20), ('W', 0.3), ('L', 21), ('S', 'sting_news', 0.4), ('L', 22), ('S', 'sfx_laugh', 0.3), ('W', 0.6)]),

# ---------------- Scene 5 — «أوبّا!» ----------------
dict(sc=5, bg='bakery2', zoom=(1.0, 1.35), center=(300, 300), pan=(0, 0), music=('oops_nahawand', 0.35),
     actors=[A('lulu', 520), A('bunduq', 700, 240), A('kaka', 950), A('zaq', 830, 120, y=320, hover=True)],
     props=[P('shelf', 230, 250, 260), P('pie', 300, 248, 40), P('cat', 230, 252, 80)],
     beats=[('W', 0.6), ('L', 23), ('S', 'sting_idea', 0.5), ('W', 0.3), ('L', 24), ('W', 0.3), ('L', 25), ('S', 'sfx_applause', 0.3), ('W', 0.4)]),
dict(sc=5, bg='bakery2', zoom=(1.2, 1.25), center=(640, 430), music=('oops_nahawand', 0.3),
     actors=[A('filfoul', 540, fx=[('run', 0, 1.0, 1500, 540)]), A('bunduq', 760, 240, rot=0, fx=[('droop', 0, 0.1), ('hop', 'ok', 0.6)])],
     props=[P('pie', 0, 0, 26, on='bunduq', dx=-50, hy=0.42, **{'from': 'sniff'})],
     beats=[('W', 1.2), ('L', 26), ('W', 0.5), ('L', 27), ('S', 'sfx_piano', 0.3), ('W', 0.5), ('L', 28), ('W', 0.3), ('L', 29), ('M', 'ok'), ('L', 30), ('M', 'sniff'), ('S', 'sfx_laugh_all', 0.4), ('W', 0.8)]),

# ---------------- Scene 6 — the innocence certificate ----------------
dict(sc=6, bg='square', zoom=(1.0, 1.05), music=('theme_short', 0.4),
     actors=[A('kaka', 1000), A('filfoul', 500), A('bunduq', 700, 240, fx=[('hop', 'got', 0.6)]), A('lulu', 280), A('zaq', 860, 130, y=330, hover=True)],
     props=[P('pie', 0, 0, 40, on='kaka', dx=-110, hy=0.45, ribbon=True), P('cert', 0, 0, 170, on='filfoul', dx=110, hy=0.7, until='got'),
            P('cert', 0, 0, 170, on='bunduq', dx=0, hy=1.25, **{'from': 'got'}), P('confetti', 0, 0, 0, at='got')],
     beats=[('W', 0.4), ('L', 31), ('S', 'sfx_applause', 0.4), ('W', 0.3), ('L', 32), ('M', 'got'), ('S', 'sfx_shimmer', 0.6), ('L', 33), ('W', 0.3), ('L', 34), ('S', 'sting_news', 0.4), ('S', 'sfx_laugh_all', 0.3), ('W', 0.8)]),

# ---------------- Scene 7 — the story tree ----------------
dict(sc=7, bg='tree', zoom=(1.0, 1.06), tint='sunset', music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 300), A('lulu', 470), A('filfoul', 620), A('bunduq', 760, 240), A('zaq', 1000, y=330, hover=True)],
     props=[], beats=[('W', 0.5), ('L', 35), ('W', 0.3), ('L', 36), ('S', 'sfx_applause', 0.3), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_lens_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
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
