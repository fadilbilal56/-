# Episode 6 «سرّ الجدة نعناعة» — shot table and timeline.
# Same engine as Episode 1 (see episode01/src/episode.py for the beat format):
#   ('L', i) line i, ('W', s) hold, ('S', name, vol) sound, ('M', name) mark.
# Until the voices are recorded, vo_index.json holds estimated line lengths
# (file None): the animatic plays with subtitles, music and effects only.
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = {int(k): v for k, v in json.load(open(f'{ROOT}/src/vo_index.json')).items()}
LINES = json.load(open(f'{ROOT}/src/cast_lines.json'))['lines']
CHORUS = {37: 'all', 43: 'all'}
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
# ---------------- Scene 1 — the secret ----------------
dict(sc=1, bg='garden', zoom=(1.05, 1.1), music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 520), A('zaq', 1300, 190, y=420, hover=True, fx=[('fly_in', 'zq', 1.0, 1300, 820)])],
     props=[],
     beats=[('W', 0.5), ('L', 0), ('M', 'zq'), ('S', 'sfx_flutter', 0.7), ('W', 1.0), ('L', 1), ('S', 'sfx_squeak', 0.5), ('W', 0.3)]),
dict(sc=1, bg='garden', zoom=(1.2, 1.26), pan=(40, 30),
     actors=[A('nanaa', 520), A('zaq', 820, 190, y=420, hover=True, fx=[('hush', 'lock', 1.4)])],
     props=[P('bubble', 650, 200, 0, t='سرّ!', **{'from': 'sec', 'until': 'lock'})],
     beats=[('M', 'sec'), ('L', 2), ('L', 3), ('M', 'lock'), ('L', 4), ('S', 'sfx_click', 0.7), ('W', 0.8)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — a very small secret ----------------
dict(sc=2, bg='square', zoom=(1.1, 1.16), music=('motif_zaqzouq', 0.4),
     actors=[A('zaq', 640, 200, y=430, hover=True, fx=[('puff', 0.3, 5.0), ('crest', 0.3, 5.0)])],
     props=[],
     beats=[('W', 0.4), ('L', 5), ('S', 'sfx_hum', 0.4), ('W', 0.6)]),
dict(sc=2, bg='square', zoom=(1.05, 1.1),
     actors=[A('bunduq', 420, 250), A('zaq', 700, 180, y=430, hover=True, fx=[('puff', 0, 2.5)])],
     props=[P('bubble', 600, 250, 0, t='حفلة!', tail=-60, **{'from': 'tell', 'until': 'end1'})],
     beats=[('L', 6), ('M', 'tell'), ('L', 7), ('S', 'sfx_pop', 0.5), ('M', 'end1'), ('L', 8), ('S', 'sfx_crunch', 0.5), ('W', 0.4)]),
dict(sc=2, bg='square', zoom=(1.0, 1.05),
     actors=[A('bunduq', 900, 250, fx=[('enter_right', 0, 0.8, 1400, 900)]), A('filfoul', 560, fx=[('hop', 'yay', 0.5)]),
             A('lulu', 250, fx=[('enter_right', 'lu', 0.8, -150, 250)])],
     props=[P('bubble', 760, 260, 0, t='حفلة!', tail=40, **{'from': 'b1', 'until': 'b2'}), P('bubble', 410, 260, 0, t='سرّ!', tail=40, **{'from': 'b2', 'until': 'b3'})],
     beats=[('W', 0.8), ('M', 'b1'), ('L', 9), ('M', 'yay'), ('M', 'b2'), ('M', 'lu'), ('L', 10), ('S', 'sfx_boing', 0.5), ('M', 'b3'),
            ('L', 11), ('L', 12), ('S', 'sfx_laugh_all', 0.3), ('W', 0.4)]),

# ---------------- Scene 3 — Zaq won't talk ----------------
dict(sc=3, bg='square', zoom=(1.0, 1.04), music=('chase_loop', 0.3),
     actors=[A('lulu', 230), A('filfoul', 430), A('bunduq', 610, 240), A('zaq', 780, 160, y=430, hover=True),
             A('fahman', 1100, fx=[('enter_right', 'fh', 1.4, 1450, 1080)])],
     props=[],
     beats=[('L', 13), ('S', 'sting_news', 0.5), ('M', 'fh'), ('W', 1.4), ('L', 14), ('L', 15), ('L', 16), ('S', 'sfx_laugh_all', 0.3), ('W', 0.3)]),
dict(sc=3, bg='square', zoom=(1.2, 1.28), pan=(150, 0), music=('oops_nahawand', 0.3),
     actors=[A('zaq', 700, 200, y=440, hover=True, fx=[('hush', 0, 99), ('crest', 'cr', 99)]), A('fahman', 1000)],
     props=[P('thermo', 760, 395, 0, rot=70, **{'from': 'th'})],
     beats=[('W', 0.3), ('L', 17), ('L', 18), ('S', 'sfx_piano', 0.4), ('M', 'cr'), ('L', 19), ('L', 20), ('M', 'th'), ('S', 'sfx_squeak', 0.5),
            ('W', 0.6), ('L', 21), ('S', 'sfx_boing', 0.5), ('W', 0.4)]),
dict(sc=3, bg='square', zoom=(1.05, 1.1), pan=(60, 0),
     actors=[A('lulu', 420), A('zaq', 620, 160, y=430, hover=True), A('fahman', 950)],
     props=[],
     beats=[('L', 22), ('W', 0.3), ('L', 23), ('S', 'sfx_laugh', 0.4), ('W', 0.8)]),

# ---------------- Scene 4 — «أوبّا!» ----------------
dict(sc=4, bg='garden', zoom=(1.18, 1.24), pan=(40, 30), music=('oops_nahawand', 0.35),
     actors=[A('nanaa', 520), A('zaq', 820, 190, y=440, hover=True, fx=[('droop', 0, 1.0)])],
     props=[],
     beats=[('W', 0.6), ('L', 24), ('L', 25), ('W', 0.3), ('L', 26), ('S', 'sting_oops', 0.5), ('W', 0.5), ('L', 27), ('L', 28), ('S', 'sfx_laugh_nanaa', 0.5),
            ('W', 0.3), ('L', 29), ('S', 'sfx_hum', 0.4), ('W', 0.8)]),

# ---------------- Scene 5 — the surprise team ----------------
dict(sc=5, bg='garden', zoom=(1.0, 1.05), music=('motif_filfoul', 0.4),
     actors=[A('filfoul', 300, fx=[('hop', 'f', 0.6)]), A('lulu', 470), A('bunduq', 650, 240, fx=[('hop', 'b', 0.6)]),
             A('zaq', 800, 170, y=420, hover=True, fx=[('hop', 'z', 0.6)]), A('nanaa', 1060)],
     props=[],
     beats=[('W', 0.4), ('M', 'f'), ('L', 30), ('S', 'sting_idea', 0.6), ('L', 31), ('M', 'b'), ('L', 32), ('S', 'sfx_crunch', 0.4),
            ('M', 'z'), ('L', 33), ('S', 'sfx_click', 0.6), ('W', 0.3)]),
dict(sc=5, bg='garden', zoom=(1.15, 1.2), pan=(160, 20),
     actors=[A('bunduq', 650, 240), A('nanaa', 1000)],
     props=[P('cake', 840, 600, 140)],
     beats=[('L', 34), ('L', 35), ('S', 'sfx_laugh_all', 0.4), ('W', 0.8)]),

# ---------------- Scene 6 — the surprise ----------------
dict(sc=6, bg='garden', zoom=(1.0, 1.05), tint='dusk', music=('village_rast', 0.4),
     actors=[A('fahman', 1100, fx=[('enter_right', 0, 1.4, 1450, 1100)])],
     props=[P('bunting', 0, 60, 0), P('balloons', 180, 330, 0), P('balloons', 980, 300, 0, q=4), P('cake', 600, 610, 140), P('gift', 800, 615, 110)],
     beats=[('W', 1.6), ('L', 36), ('W', 0.4)]),
dict(sc=6, bg='garden', zoom=(1.02, 1.06), tint='dusk',
     actors=[A('filfoul', 260, fx=[('enter_up', 0, 0.5)]), A('lulu', 420, fx=[('enter_up', 0, 0.6)]), A('bunduq', 560, 240, fx=[('enter_up', 0, 0.7)]),
             A('zaq', 700, 160, y=380, hover=True), A('nanaa', 880), A('fahman', 1100)],
     props=[P('bunting', 0, 60, 0), P('balloons', 180, 330, 0), P('cake', 640, 620, 120), P('confetti', 0, 0, 0, at=0.2)],
     beats=[('S', 'sfx_pop', 0.8), ('L', 37), ('S', 'sfx_applause', 0.7), ('W', 0.5), ('L', 38), ('S', 'sfx_laugh_all', 0.5), ('L', 39), ('W', 1.0)]),

# ---------------- Scene 7 — the story tree ----------------
dict(sc=7, bg='tree', zoom=(1.0, 1.06), tint='sunset', music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 300), A('lulu', 470), A('filfoul', 620), A('bunduq', 760, 240), A('zaq', 1000, y=330, hover=True)],
     props=[], beats=[('W', 0.5), ('L', 40), ('W', 0.3), ('L', 41), ('S', 'sfx_laugh_all', 0.3), ('W', 0.4)]),
dict(sc=7, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_gift_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
     beats=[('S', 'sfx_shimmer', 0.8), ('W', 2.2), ('L', 42), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.05, 1.1), tint='sunset',
     actors=[A('lulu', 470), A('filfoul', 620), A('bunduq', 760, 240), A('zaq', 900, y=320, hover=True), A('nanaa', 300)],
     props=[], beats=[('W', 0.3), ('L', 43), ('S', 'sfx_laugh_all', 0.5), ('W', 1.0)]),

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
