# Episode 4 «آلة الترتيب العجيبة» — shot table and timeline.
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
         'kaka': 'العم كعكة', 'nanaa': 'الجدة نعناعة', 'saeed': 'العم سعيد', 'rami': 'رامي'}
COLORS = {'filfoul': (220, 40, 40), 'lulu': (20, 150, 140), 'bunduq': (150, 90, 30),
          'zaq': (30, 110, 220), 'kaka': (110, 70, 40), 'nanaa': (120, 90, 170), 'all': (200, 120, 20)}

def A(n, x, h=None, y=690, **kw):
    H = {'filfoul': 330, 'lulu': 330, 'bunduq': 250, 'zaq': 150, 'kaka': 470,
         'nanaa': 360, 'saeed': 380, 'rami': 200}
    d = dict(n=n, x=x, y=y, h=h or H[n]); d.update(kw); return d

def P(n, x, y, h, **kw):
    d = dict(n=n, x=x, y=y, h=h); d.update(kw); return d

MACH = lambda x=820, h=330, **kw: P('machine', x, 690, h, **kw)

SHOTS = [
# ---------------- Scene 1 — the messy room ----------------
dict(sc=1, bg='room', zoom=(1.0, 1.05), music=('village_rast', 0.4),
     actors=[A('nanaa', 1080, fx=[('enter_right', 0, 1.0, 1400, 1080)]), A('filfoul', 460)],
     props=[P('clutter', 0, 0, 0)],
     beats=[('W', 1.0), ('L', 0), ('L', 1), ('S', 'sfx_boing', 0.6), ('W', 0.4)]),
dict(sc=1, bg='room', zoom=(1.15, 1.2), pan=(80, 40),
     actors=[A('bunduq', 700, 250, fx=[('hop', 0.4, 0.5)]), A('filfoul', 420),
             A('zaq', 1400, y=330, fx=[('fly_in', 'zq', 0.8, 1400, 980)], hover=True),
             A('lulu', 200, fx=[('enter_right', 'lu', 0.8, -150, 200)])],
     props=[P('clutter', 0, 0, 0)],
     beats=[('L', 2), ('M', 'zq'), ('S', 'sfx_flutter', 0.7), ('W', 0.6), ('L', 3), ('S', 'sting_news', 0.6), ('M', 'lu'), ('W', 0.8),
            ('L', 4), ('S', 'sting_idea', 0.7), ('W', 0.4)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — the Sorter 3000 ----------------
dict(sc=2, bg='lab', zoom=(1.0, 1.04), music=('motif_lulu', 0.4),
     actors=[A('lulu', 470, fx=[('goggles', 0.2)]), A('filfoul', 220), A('bunduq', 1100, 240)],
     props=[MACH(fx=[('pop_in', 'show', 0.7)])],
     beats=[('W', 0.4), ('L', 5), ('M', 'show'), ('S', 'sfx_pop', 0.8), ('W', 0.8), ('L', 6), ('L', 7), ('S', 'sfx_boing', 0.5), ('W', 0.3)]),
dict(sc=2, bg='lab', zoom=(1.12, 1.16), pan=(120, 20),
     actors=[A('lulu', 470), A('zaq', 1000, y=300, hover=True)],
     props=[MACH(fx=[('on', 'on'), ('roll', 'on', 3.0, 820, 1300)])],
     beats=[('L', 8), ('M', 'on'), ('S', 'sfx_beep', 0.8), ('S', 'sfx_whirr', 0.6), ('W', 0.6), ('L', 9), ('W', 1.0)]),

# ---------------- Scene 3 — very strange sorting ----------------
dict(sc=3, bg='room', zoom=(1.0, 1.04), music=('chase_loop', 0.35),
     actors=[A('filfoul', 300, fx=[('hop', 0.6, 0.5)]), A('lulu', 470), A('bunduq', 1120, 240)],
     props=[MACH(x=820, on=True, fx=[('roll', 0.0, 1.2, 1400, 820)]), P('clutter', 0, 0, 0, fx=[('tidy', 0.5, 6.0, 1.0, 0.45)]),
            P('pillow', 0, 0, 110, fx=[('fly', 'pil', 1.2, 820, 420, 1450, 300)], vanish=True)],
     beats=[('S', 'sfx_whirr', 0.5), ('W', 1.2), ('L', 10), ('S', 'sfx_beep', 0.6), ('M', 'pil'), ('W', 0.6), ('L', 11), ('L', 12), ('S', 'sfx_boing', 0.5),
            ('L', 13), ('L', 14), ('S', 'sfx_beep', 0.6), ('W', 0.4)]),
dict(sc=3, bg='room', zoom=(1.05, 1.08),
     actors=[A('zaq', 400, y=330, hover=True), A('lulu', 260)],
     props=[MACH(x=820, on=True, fx=[('roll', 0.4, 2.0, 820, 1500)]), P('clutter', 0, 0, 0, q=0.45)],
     beats=[('S', 'sfx_whirr', 0.6), ('W', 0.6), ('L', 15), ('S', 'sting_news', 0.6), ('W', 0.6)]),

# ---------------- Scene 4 — green goes to the garden ----------------
dict(sc=4, bg='garden', zoom=(1.12, 1.16), pan=(0, 0), music=('motif_filfoul', 0.4),
     actors=[],
     props=[P('cap_planted', 640, 520, 70)],
     beats=[('W', 0.6), ('L', 16), ('S', 'sfx_boing', 0.6), ('W', 0.4)]),
dict(sc=4, bg='garden', zoom=(1.05, 1.08),
     actors=[A('nanaa', 900), A('lulu', 330)],
     props=[P('cap_planted', 640, 560, 50), MACH(x=1180, h=280, on=True)],
     beats=[('L', 17), ('S', 'sfx_laugh_nanaa', 0.5), ('W', 0.3), ('L', 18), ('S', 'sfx_beep', 0.6), ('W', 0.5)]),
dict(sc=4, bg='bakery2', zoom=(1.0, 1.04), music=('village_rast', 0.35),
     actors=[A('kaka', 380, fx=[('enter_right', 0, 1.0, -200, 380)]), A('bunduq', 870, 140, y=212, fx=[('munch', 'bq', 3.0)])],
     props=[],
     beats=[('W', 1.0), ('L', 19), ('M', 'bq'), ('W', 0.3), ('L', 20), ('S', 'sfx_laugh', 0.5), ('W', 0.6)]),
dict(sc=4, bg='lab', zoom=(1.3, 1.36), pan=(-250, 0),
     actors=[A('zaq', 400, 150, y=560, fx=[('shiver', 0.0, 4.0)])],
     props=[P('pencil_cup', 400, 600, 200), P('pencil_cup_front', 400, 640, 200)],
     beats=[('W', 0.4), ('L', 21), ('S', 'sfx_squeak', 0.6), ('W', 0.5)]),
dict(sc=4, bg='square', zoom=(1.05, 1.08), music=('chase_loop', 0.35),
     actors=[A('lulu', 520, fx=[('shiver', 'lu', 1.5)])],
     props=[MACH(x=960, h=300, on=True, fx=[('roll', 0.0, 4.0, 1400, 960)])],
     beats=[('S', 'sfx_whirr', 0.5), ('L', 22), ('M', 'lu'), ('L', 23), ('S', 'sfx_beep', 0.6), ('W', 0.4)]),

# ---------------- Scene 5 — «أوبّا!» ----------------
dict(sc=5, bg='lab', zoom=(1.0, 1.04), music=('oops_nahawand', 0.4),
     actors=[A('zaq', 520, y=300, hover=True), A('lulu', 200, fx=[('run', 'run', 1.0, -150, 260)])],
     props=[P('notebook', 400, 470, 120, fx=[('tug', 'tug', 4.0)]),
            MACH(x=650, on=True, fx=[('roll', 0.0, 3.0, 1300, 650), ('off', 'stop')])],
     beats=[('S', 'sfx_whirr', 0.6), ('W', 0.5), ('L', 24), ('M', 'run'), ('M', 'tug'), ('L', 25), ('L', 26), ('M', 'stop'),
            ('S', 'sting_oops', 0.7), ('W', 0.8)]),
dict(sc=5, bg='lab', zoom=(1.3, 1.38), pan=(-180, 40),
     actors=[A('lulu', 380, fx=[('droop', 'dr', 1.0)])],
     props=[P('notebook', 560, 470, 120)],
     beats=[('W', 0.4), ('L', 27), ('S', 'sfx_laugh_all', 0.3), ('M', 'dr'), ('W', 0.8), ('L', 28), ('S', 'sfx_piano', 0.6), ('W', 1.0)]),

# ---------------- Scene 6 — the fix ----------------
dict(sc=6, bg='lab', zoom=(1.12, 1.18), pan=(100, 20), music=('motif_lulu', 0.4),
     actors=[A('lulu', 470, fx=[('goggles', 0.3)]), A('bunduq', 1120, 240)],
     props=[MACH(x=800, open=True, fx=[('fixgear', 'fix', 1.0)])],
     beats=[('W', 0.4), ('L', 29), ('M', 'fix'), ('S', 'sfx_clock', 0.5), ('S', 'sfx_shimmer', 0.6), ('W', 1.2), ('L', 30), ('S', 'sfx_laugh_all', 0.5), ('W', 0.4)]),
dict(sc=6, bg='room', zoom=(1.0, 1.04), music=('village_rast', 0.4),
     actors=[A('lulu', 470), A('filfoul', 260, fx=[('enter_right', 'ff', 0.8, -150, 260), ('hop', 'ffh', 0.6)]),
             A('zaq', 640, y=300, hover=True, fx=[('fly_in', 'zq', 0.8, 1400, 640)]), A('nanaa', 1100, fx=[('enter_right', 'nn', 1.0, 1450, 1100)]),
             A('bunduq', 900, 240, fx=[('enter_right', 'bq', 1.0, 1450, 900)])],
     props=[MACH(x=780, h=300, box=True, fx=[('roll', 0.0, 3.0, 1400, 780)]), P('clutter', 0, 0, 0, fx=[('tidy', 0.5, 8.0, 0.45, 0.0)])],
     beats=[('L', 31), ('M', 'ff'), ('W', 0.8), ('M', 'ffh'), ('L', 32), ('M', 'zq'), ('S', 'sfx_flutter', 0.6), ('W', 0.6), ('L', 33),
            ('M', 'nn'), ('W', 1.0), ('L', 34), ('M', 'bq'), ('W', 1.0), ('L', 35), ('S', 'sfx_laugh_all', 0.6), ('W', 0.5)]),

# ---------------- Scene 7 — the story tree ----------------
dict(sc=7, bg='tree', zoom=(1.0, 1.06), tint='sunset', music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 300), A('lulu', 470), A('filfoul', 620), A('bunduq', 760, 240), A('zaq', 1000, y=330, hover=True)],
     props=[], beats=[('W', 0.5), ('L', 36), ('W', 0.4), ('L', 37), ('S', 'sfx_laugh_all', 0.4), ('W', 0.3)]),
dict(sc=7, bg='tree', zoom=(1.25, 1.32), pan=(-60, 40), tint='sunset',
     actors=[A('lulu', 600, 380)],
     props=[], beats=[('W', 0.6), ('L', 38), ('W', 1.0)]),
dict(sc=7, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_gear_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
     beats=[('S', 'sfx_shimmer', 0.8), ('W', 2.2), ('L', 39), ('L', 40), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.05, 1.1), tint='sunset',
     actors=[A('lulu', 470), A('filfoul', 620), A('bunduq', 760, 240), A('zaq', 900, y=320, hover=True), A('nanaa', 300)],
     props=[], beats=[('W', 0.3), ('L', 41), ('S', 'sfx_laugh_all', 0.5), ('W', 1.0)]),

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
