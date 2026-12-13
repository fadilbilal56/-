# Episode 7 «أطول عبّاد شمس في عجيبان» — shot table and timeline.
# Same engine as Episode 1 (see episode01/src/episode.py for the beat format):
#   ('L', i) line i, ('W', s) hold, ('S', name, vol) sound, ('M', name) mark.
# Until the voices are recorded, vo_index.json holds estimated line lengths
# (file None): the animatic plays with subtitles, music and effects only.
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = {int(k): v for k, v in json.load(open(f'{ROOT}/src/vo_index.json')).items()}
LINES = json.load(open(f'{ROOT}/src/cast_lines.json'))['lines']
CHORUS = {41: 'all'}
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
# ---------------- Scene 1 — the contest ----------------
dict(sc=1, bg='garden', zoom=(1.0, 1.05), music=('village_rast', 0.35),
     actors=[A('filfoul', 300), A('lulu', 470), A('bunduq', 640, 250), A('zaq', 820, 150, y=420, hover=True),
             A('fahman', 1060, fx=[('enter_right', 0, 1.2, 1450, 1060)])],
     props=[P('hat', 930, 420, 120, glow=True, **{'from': 'hat'})],
     beats=[('W', 1.4), ('M', 'hat'), ('S', 'sfx_shimmer', 0.6), ('L', 0), ('M', 'f'), ('L', 1), ('S', 'sfx_boing', 0.5), ('W', 0.3)]),
dict(sc=1, bg='garden', zoom=(1.12, 1.18), pan=(-60, 20),
     actors=[A('filfoul', 360, fx=[('hop', 'h', 0.5)]), A('lulu', 560), A('bunduq', 760, 250, fx=[('droop', 'zz', 1.0)]), A('zaq', 960, 160, y=420, hover=True)],
     props=[P('zzz', 780, 440, 0, front=True)],
     beats=[('L', 2), ('M', 'h'), ('L', 3), ('S', 'sfx_squeak', 0.4), ('M', 'zz'), ('L', 4), ('S', 'sfx_snore', 0.4), ('L', 5), ('S', 'sting_news', 0.5), ('W', 0.4)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — too much care ----------------
dict(sc=2, bg='garden', zoom=(1.1, 1.15), music=('motif_filfoul', 0.4),
     actors=[A('filfoul', 430), A('nanaa', 1050)],
     props=[P('sprout', 640, 612, 98, fx=[('wobble', 'w', 3)]), P('puddle', 640, 616, 260, fx=[('grow', 'w', 4.0)]),
            P('water_can', 540, 540, 0, fx=[('pour', 'w', 4.5)])],
     beats=[('W', 0.3), ('M', 'w'), ('S', 'sfx_drip', 0.6), ('L', 6), ('S', 'sfx_squish', 0.5), ('L', 7), ('S', 'sfx_laugh_nanaa', 0.4), ('W', 0.4)]),
dict(sc=2, bg='garden', zoom=(1.05, 1.1),
     actors=[A('filfoul', 470, fx=[('kneel', 'k', 0.4)]), A('lulu', 220, fx=[('enter_right', 'lu', 0.8, -150, 220)])],
     props=[P('sprout', 640, 612, 98, fx=[('dig', 'dg', 1.0), ('move', 'm1', 0.8, 640, 900), ('move', 'm2', 0.8, 900, 500), ('move', 'm3', 0.8, 500, 760)])],
     beats=[('M', 'k'), ('L', 8), ('M', 'dg'), ('S', 'sfx_crunch', 0.6), ('M', 'lu'), ('W', 0.6), ('L', 9), ('S', 'sfx_boing', 0.4),
            ('M', 'm1'), ('L', 10), ('M', 'm2'), ('S', 'sfx_pop', 0.4), ('W', 0.4), ('M', 'm3'), ('S', 'sfx_pop', 0.4), ('W', 0.6)]),
dict(sc=2, bg='garden', zoom=(1.0, 1.05),
     actors=[A('filfoul', 560), A('zaq', 380, 160, y=420, hover=True), A('bunduq', 1060, 250, fx=[('droop', 0, 0.5)])],
     props=[P('sprout', 760, 612, 84), P('sprout', 940, 612, 154, smile=True), P('zzz', 1080, 430, 0, front=True)],
     beats=[('L', 11), ('S', 'sting_news', 0.5), ('W', 0.3), ('L', 12), ('S', 'sfx_snore', 0.5), ('S', 'sfx_laugh_all', 0.3), ('W', 0.6)]),

# ---------------- Scene 3 — the sunflowers turn ----------------
dict(sc=3, bg='garden', zoom=(1.05, 1.1), music=('chase_loop', 0.3),
     actors=[A('filfoul', 450, fx=[('hop', 'u', 0.5)])],
     props=[P('sunflower_row', 760, 560, 230, q=4, dx=140, tx=450),
            P('sprout', 640, 612, 98, fx=[('pull', 'g', 3.0)]), P('umbrella', 600, 612, 170, **{'from': 'u'}),
            P('fan', 820, 615, 130, **{'from': 'fn'}), P('grabber', 660, 470, 0, **{'from': 'g'})],
     beats=[('W', 0.3), ('M', 'u'), ('S', 'sting_idea', 0.6), ('L', 13), ('M', 'fn'), ('S', 'sfx_whirr', 0.5), ('W', 0.3), ('M', 'g'), ('L', 14), ('S', 'sfx_boing', 0.4), ('W', 0.4)]),
dict(sc=3, bg='garden', zoom=(1.0, 1.04),
     actors=[A('filfoul', 360), A('lulu', 180), A('zaq', 560, 150, y=400, hover=True), A('bunduq', 1150, 240)],
     props=[P('sunflower_row', 700, 560, 230, q=4, dx=130, tx=360, fx=[('turn', 'tn', 0.9)]),
            P('sprout', 520, 612, 98), P('umbrella', 480, 612, 170), P('fan', 640, 615, 130)],
     beats=[('L', 15), ('M', 'tn'), ('S', 'sfx_hum', 0.4), ('L', 16), ('S', 'sting_news', 0.4), ('L', 17), ('S', 'sfx_squeak', 0.4), ('W', 0.4)]),
dict(sc=3, bg='garden', zoom=(1.15, 1.2), pan=(-120, 20),
     actors=[A('filfoul', 360, fx=[('shiver', 0, 1.2)]), A('nanaa', 160, fx=[('enter_right', 0, 0.9, -150, 160)])],
     props=[P('sunflower_row', 700, 560, 230, q=4, dx=130, tx=360, fx=[('turn', -20, 0.0)])],
     beats=[('W', 0.3), ('L', 18), ('S', 'sfx_laugh_all', 0.3), ('W', 0.3), ('L', 19), ('W', 0.6)]),

# ---------------- Scene 4 — «أوبّا!» ----------------
dict(sc=4, bg='garden', zoom=(1.2, 1.26), pan=(40, 40), music=('oops_nahawand', 0.35),
     actors=[A('filfoul', 470, fx=[('kneel', 0, 0.6)]), A('nanaa', 880)],
     props=[P('sprout', 650, 612, 112, fx=[('droop', 0.3, 1.6)])],
     beats=[('W', 1.2), ('L', 20), ('W', 0.3), ('L', 21), ('W', 0.4), ('L', 22), ('S', 'sting_oops', 0.5), ('W', 0.5), ('L', 23), ('W', 0.8)]),

# ---------------- Scene 5 — Lulu's schedule ----------------
dict(sc=5, bg='garden', zoom=(1.05, 1.1), music=('motif_lulu', 0.4),
     actors=[A('filfoul', 380), A('lulu', 620), A('zaq', 1080, 150, y=420, hover=True, fx=[('fly_in', 'zq', 1.0, 1400, 1080)])],
     props=[P('chart', 880, 330, 0, step='st', **{'from': 'st'}), P('sprout', 500, 612, 112, droop=1.0)],
     beats=[('L', 24), ('M', 'st'), ('S', 'sfx_pop', 0.4), ('L', 25), ('W', 0.3), ('L', 26), ('S', 'sfx_boing', 0.3), ('L', 27), ('S', 'sfx_laugh', 0.4),
            ('M', 'zq'), ('S', 'sfx_flutter', 0.6), ('W', 0.8), ('L', 28), ('S', 'sting_news', 0.4), ('W', 0.3)]),
dict(sc=5, bg='garden', zoom=(1.2, 1.26), pan=(-40, 40), tint='dusk',
     actors=[A('filfoul', 450, fx=[('kneel', 0, 0.5)])],
     props=[P('sprout', 640, 612, 125, droop=1.0, fx=[('perk', 'pk', 2.0)])],
     beats=[('W', 0.6), ('L', 29), ('M', 'pk'), ('S', 'sfx_shimmer', 0.5), ('W', 2.4)]),

# ---------------- Scene 6 — measuring day ----------------
dict(sc=6, bg='garden', zoom=(1.0, 1.04), music=('village_rast', 0.35),
     actors=[A('fahman', 260), A('lulu', 470), A('filfoul', 700), A('bunduq', 1080, 240, fx=[('droop', 0, 0.5)])],
     props=[P('sunflower', 560, 615, 270), P('ruler', 610, 615, 300, **{'from': 'r1'}),
            P('sprout', 800, 615, 125), P('sunflower', 980, 625, 470, face=True), P('fence', 860, 625, 150, w=420), P('zzz', 1100, 440, 0, front=True)],
     beats=[('W', 0.4), ('M', 'r1'), ('L', 30), ('W', 0.3), ('L', 31), ('S', 'sfx_laugh', 0.3), ('W', 0.4), ('L', 32), ('S', 'sting_news', 0.4), ('W', 0.3)]),
dict(sc=6, bg='garden', zoom=(1.12, 1.18), pan=(120, 30),
     actors=[A('fahman', 620), A('bunduq', 900, 250), A('filfoul', 1130)],
     props=[P('sunflower', 760, 625, 470), P('hat', 900, 446, 110, glow=True, drop='win', **{'from': 'win'}), P('confetti', 0, 0, 0, at='win')],
     beats=[('L', 33), ('S', 'sfx_hum', 0.3), ('W', 0.3), ('L', 34), ('M', 'win'), ('S', 'sfx_applause', 0.7), ('S', 'sfx_shimmer', 0.5), ('W', 0.6),
            ('L', 35), ('W', 0.3)]),
dict(sc=6, bg='garden', zoom=(1.05, 1.1), tint='dusk',
     actors=[A('filfoul', 470), A('nanaa', 760)],
     props=[P('sprout', 620, 615, 125)],
     beats=[('L', 36), ('S', 'sfx_laugh_nanaa', 0.4), ('W', 0.8)]),

# ---------------- Scene 7 — the story tree ----------------
dict(sc=7, bg='tree', zoom=(1.0, 1.06), tint='sunset', music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 300), A('lulu', 470), A('filfoul', 620), A('bunduq', 760, 240), A('zaq', 1000, y=330, hover=True)],
     props=[], beats=[('W', 0.5), ('L', 37), ('W', 0.3), ('L', 38), ('S', 'sfx_laugh_all', 0.3), ('W', 0.4)]),
dict(sc=7, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_seed_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
     beats=[('S', 'sfx_shimmer', 0.8), ('W', 2.2), ('L', 39), ('W', 0.4), ('L', 40), ('S', 'sfx_laugh', 0.4), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.05, 1.1), tint='sunset',
     actors=[A('lulu', 470), A('filfoul', 620), A('bunduq', 760, 240), A('zaq', 900, y=320, hover=True), A('nanaa', 300)],
     props=[], beats=[('W', 0.3), ('L', 41), ('S', 'sfx_laugh_all', 0.5), ('W', 1.0)]),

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
