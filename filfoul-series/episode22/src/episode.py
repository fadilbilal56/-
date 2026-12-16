# Episode 22 «زقزوق مراسل حقيقي» — shot table and timeline.
# Same engine as Episode 1 (see episode01/src/episode.py for the beat format):
#   ('L', i) line i, ('W', s) hold, ('S', name, vol) sound, ('M', name) mark.
# Until the voices are recorded, vo_index.json holds estimated line lengths
# (file None): the animatic plays with subtitles, music and effects only.
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = {int(k): v for k, v in json.load(open(f'{ROOT}/src/vo_index.json')).items()}
LINES = json.load(open(f'{ROOT}/src/cast_lines.json'))['lines']
CHORUS = {37: 'all'}
GAP = 0.38
SONG = []
NOTE = ('نسخة أولية للمراجعة — الحوار مكتوب على الشاشة، والأصوات تُسجَّل لاحقاً'
        if all(v['file'] is None for v in VO.values()) else 'نسخة أولية للمراجعة (أنيماتيك) — أصوات وتحريك مؤقتان')

NAMES = {'filfoul': 'فلفول', 'lulu': 'لولو', 'bunduq': 'بندق', 'zaq': 'زقزوق',
         'kaka': 'العم كعكة', 'nanaa': 'الجدة نعناعة', 'saeed': 'العم سعيد', 'rami': 'رامي', 'fahman': 'الأستاذ فهمان', 'salim': 'سليم'}
COLORS = {'filfoul': (220, 40, 40), 'lulu': (20, 150, 140), 'bunduq': (150, 90, 30),
          'zaq': (30, 110, 220), 'kaka': (110, 70, 40), 'nanaa': (120, 90, 170), 'fahman': (60, 120, 90), 'salim': (70, 140, 60), 'all': (200, 120, 20)}

def A(n, x, h=None, y=690, **kw):
    H = {'filfoul': 330, 'lulu': 330, 'bunduq': 250, 'zaq': 150, 'kaka': 470,
         'nanaa': 360, 'saeed': 380, 'rami': 200, 'fahman': 400, 'salim': 320}
    d = dict(n=n, x=x, y=y, h=h or H[n]); d.update(kw); return d

HM, SK = 0.66, (245, 195, 160)  # hush: hands over the mouth

def P(n, x, y, h, **kw):
    d = dict(n=n, x=x, y=y, h=h); d.update(kw); return d


SHOTS = [
# ---------------- Scene 1 — the rumor (square, morning) ----------------
dict(sc=1, bg='square', zoom=(1.0, 1.05), music=('village_rast', 0.35),
     actors=[A('bunduq', 260, fx=[('hop', 0, 0.6), ('shiver', 'nobody', 1.2)]), A('lulu', 470), A('filfoul', 680, fx=[('hop', 'cancel', 0.6)]),
             A('zaq', 900, y=300, hover=True, fx=[('flyto', 'go', 1.2, 900, 300, 1450, 120)])],
     props=[],
     beats=[('W', 0.6), ('S', 'sting_news', 0.35), ('L', 0), ('W', 0.3), ('L', 1), ('W', 0.3), ('M', 'nobody'), ('L', 2), ('S', 'sfx_laugh', 0.25), ('W', 0.3),
            ('M', 'cancel'), ('L', 3), ('W', 0.3), ('L', 4), ('M', 'go'), ('S', 'sfx_flutter', 0.6), ('W', 1.2)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — wait... wait! (above the square) ----------------
dict(sc=2, bg='square', zoom=(1.15, 1.2), pan=(0, -60), music=('motif_zaqzouq', 0.35),
     actors=[A('zaq', 640, 190, y=330, hover=True, fx=[('flyto', 0, 1.0, 1400, 150, 640, 330), ('shiver', 'stop', 0.8)])],
     props=[P('ticker', 0, 0, 0, ty=40, msg='النهر سيفيـ...   •   النهر سيفيـ...   •   ')],
     beats=[('W', 1.1), ('S', 'sting_news', 0.4), ('L', 5), ('M', 'stop'), ('S', 'sfx_skid', 0.4), ('W', 0.4), ('L', 6), ('W', 0.5)]),
dict(sc=2, bg='square', zoom=(1.0, 1.04),
     actors=[A('bunduq', 260, fx=[('hop', 'nut', 0.6)]), A('lulu', 470, fx=[('hop', 'probe', 0.6)]), A('filfoul', 680, fx=[('nod', 'bell', 1.0)]),
             A('zaq', 900, y=320, hover=True, fx=[('flyto', 0, 1.0, 1400, 140, 900, 320), ('nod', 'wise', 1.0)])],
     props=[P('mic', 0, 0, 0, on='zaq', side=-1, **{'from': 'give'})],
     beats=[('W', 1.0), ('M', 'bell'), ('L', 7), ('S', 'sfx_bell', 0.3), ('W', 0.3), ('M', 'wise'), ('L', 8), ('W', 0.3), ('M', 'probe'), ('L', 9), ('W', 0.3),
            ('L', 10), ('W', 0.2), ('M', 'nut'), ('L', 11), ('M', 'give'), ('S', 'sfx_pop', 0.4), ('S', 'sfx_laugh', 0.25), ('W', 0.8)]),

# ---------------- Scene 3 — the interviews ----------------
dict(sc=3, bg='garden', zoom=(1.0, 1.05), music=('chase_loop', 0.3),
     actors=[A('zaq', 520, y=330, hover=True, fx=[('flyto', 0, 1.0, -100, 200, 520, 330)]), A('nanaa', 820), A('filfoul', 220), A('lulu', 340)],
     props=[P('mic', 0, 0, 0, on='zaq')],
     beats=[('W', 1.0), ('L', 12), ('W', 0.3), ('L', 13), ('W', 0.4)]),
dict(sc=3, bg='bakery', zoom=(1.0, 1.05),
     actors=[A('zaq', 520, y=330, hover=True, fx=[('flyto', 0, 1.0, -100, 200, 520, 330)]), A('kaka', 860, fx=[('munch', 'knead', 2.5)])],
     props=[P('mic', 0, 0, 0, on='zaq')],
     beats=[('W', 1.0), ('L', 14), ('W', 0.3), ('M', 'knead'), ('L', 15), ('W', 0.4)]),
dict(sc=3, bg='garden', zoom=(1.05, 1.1), pan=(-120, 0),
     actors=[A('zaq', 520, y=360, hover=True, fx=[('flyto', 0, 1.0, -100, 200, 520, 360)]), A('filfoul', 230)],
     props=[P('puddle', 790, 600, 130), P('frogs', 0, 0, 0, at=[(790, 590)], notes=False), P('sunflower', 1060, 690, 330, look=-0.2, fx=[('turn', 'turn', 0.8, 0.9)]),
            P('mic', 0, 0, 0, on='zaq')],
     beats=[('W', 1.0), ('L', 16), ('W', 0.3), ('S', 'sfx_croak', 0.7), ('W', 0.9), ('L', 17), ('S', 'sfx_laugh', 0.25), ('W', 0.3),
            ('L', 18), ('W', 0.3), ('M', 'turn'), ('W', 1.0), ('L', 19), ('S', 'sfx_laugh_all', 0.3), ('W', 0.6)]),

# ---------------- Scene 4 — the source (hills by the river) ----------------
dict(sc=4, bg='hills', zoom=(1.0, 1.05), music=('motif_lulu', 0.35),
     actors=[A('lulu', 260, fx=[('hop', 0.3, 0.6)]), A('filfoul', 420), A('bunduq', 560, fx=[('hop', 'dinner', 0.6)]),
             A('zaq', 760, y=330, hover=True), A('rami', 1000, 230, fx=[('nod', 'shake', 1.2)])],
     props=[P('river', 0, 585, 55, fish='fish', fx0=180, fdx=280), P('fish_drawing', 0, 0, 0, on='rami', fx=[('raise', 'raise', 0.8)]),
            P('mic', 0, 0, 0, on='zaq')],
     beats=[('W', 0.6), ('L', 20), ('W', 0.3), ('L', 21), ('W', 0.3), ('M', 'shake'), ('L', 22), ('M', 'raise'), ('S', 'sfx_pop', 0.3), ('W', 0.6),
            ('L', 23), ('W', 0.2), ('M', 'fish'), ('S', 'sfx_splash', 0.35), ('L', 24), ('W', 0.3), ('M', 'dinner'), ('L', 25), ('S', 'sfx_laugh_all', 0.3), ('W', 0.3),
            ('L', 26), ('W', 0.6)]),

# ---------------- Scene 5 — the true breaking news (tower top) ----------------
dict(sc=5, bg='tower', zoom=(1.0, 1.08), pan=(-150, 40), music=('motif_zaqzouq', 0.4),
     actors=[A('zaq', 410, 170, y=478, hover=True)],
     props=[P('mic', 0, 0, 0, on='zaq'), P('ticker', 0, 0, 0, ty=40, msg='النهر لن يغرق الحقول   •   النهر سيفيض بالسمك!   •   الدليل: رسمة رامي   •   ')],
     beats=[('W', 0.6), ('S', 'sfx_bell3', 0.5), ('W', 0.4), ('L', 27), ('W', 0.3), ('L', 28), ('S', 'sfx_applause', 0.3), ('W', 0.5)]),
dict(sc=5, bg='square', zoom=(1.0, 1.05), music=('village_rast', 0.35),
     actors=[A('kaka', 300, fx=[('hop', 'pie', 0.6)]), A('nanaa', 540), A('bunduq', 760, fx=[('hop', 'net', 0.6)]), A('filfoul', 920), A('lulu', 1080),
             A('zaq', 640, y=280, hover=True)],
     props=[],
     beats=[('W', 0.4), ('M', 'pie'), ('L', 29), ('W', 0.3), ('L', 30), ('W', 0.3), ('M', 'net'), ('L', 31), ('S', 'sfx_laugh_all', 0.3), ('W', 0.6)]),

# ---------------- Scene 6 — the story tree ----------------
dict(sc=6, bg='tree', zoom=(1.0, 1.06), tint='sunset', music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 260), A('lulu', 420), A('filfoul', 570), A('bunduq', 730, 240), A('zaq', 920, y=330, hover=True, fx=[('nod', 'wise', 1.0)])],
     props=[], beats=[('W', 0.5), ('L', 32), ('W', 0.3), ('M', 'wise'), ('L', 33), ('S', 'sfx_laugh_nanaa', 0.3), ('W', 0.6)]),
dict(sc=6, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_feather_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
     beats=[('S', 'sfx_shimmer', 0.8), ('W', 2.2), ('L', 34), ('W', 0.6)]),
dict(sc=6, bg='tree', zoom=(1.05, 1.1), tint='sunset',
     actors=[A('lulu', 420), A('filfoul', 570), A('bunduq', 730, 240), A('zaq', 920, y=320, hover=True, fx=[('hop', 'ha', 0.6)]), A('nanaa', 260)],
     props=[P('heart', 0, 0, 0, on='zaq', **{'from': 'ha'})],
     beats=[('W', 0.3), ('L', 35), ('W', 0.3), ('M', 'ha'), ('L', 36), ('S', 'sfx_shimmer', 0.3), ('W', 0.4), ('L', 37), ('S', 'sfx_applause', 0.4), ('W', 1.0)]),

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
