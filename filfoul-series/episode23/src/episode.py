# Episode 23 «الطاحونة القديمة» — shot table and timeline.
# Same engine as Episode 1 (see episode01/src/episode.py for the beat format):
#   ('L', i) line i, ('W', s) hold, ('S', name, vol) sound, ('M', name) mark.
# Until the voices are recorded, vo_index.json holds estimated line lengths
# (file None): the animatic plays with subtitles, music and effects only.
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = {int(k): v for k, v in json.load(open(f'{ROOT}/src/vo_index.json')).items()}
LINES = json.load(open(f'{ROOT}/src/cast_lines.json'))['lines']
CHORUS = {38: 'all'}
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
# ---------------- Scene 1 — the plan (square, afternoon) ----------------
dict(sc=1, bg='square', zoom=(1.0, 1.05), music=('motif_lulu', 0.35),
     actors=[A('lulu', 520, fx=[('hop', 0, 0.6), ('hop', 'list', 0.5)]), A('filfoul', 300, fx=[('hop', 'rain', 0.5)]), A('bunduq', 1030, fx=[('tip', 'snack', 1.0)]),
             A('zaq', 1150, y=280, hover=True)],
     props=[P('checklist', 0, 0, 0, on='lulu', items=['تلسكوب', 'بطانية', 'فانوس', 'جوز لبندق', 'نخبر ماما والجدة'], **{'from': 'list'})],
     beats=[('W', 0.6), ('S', 'sting_idea', 0.35), ('L', 0), ('W', 0.3), ('M', 'rain'), ('L', 1), ('W', 0.3), ('L', 2), ('W', 0.3), ('M', 'snack'), ('L', 3), ('S', 'sfx_laugh', 0.25), ('W', 0.3),
            ('M', 'list'), ('L', 4), ('W', 0.4), ('L', 5), ('S', 'sting_news', 0.3), ('W', 0.3), ('L', 6), ('W', 0.8)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — at the old mill (hills, dusk) ----------------
dict(sc=2, bg='hills', zoom=(1.0, 1.05), tint='dusk', music=('village_rast', 0.3),
     actors=[A('filfoul', 380, fx=[('walk', 0, 1.6, -100, 380)]), A('lulu', 560, fx=[('walk', 0, 1.6, -150, 560)]), A('bunduq', 900, fx=[('walk', 0, 2.0, -200, 900)]),
             A('zaq', 700, y=300, hover=True, fx=[('flyto', 0, 1.5, -100, 200, 700, 300)])],
     props=[P('mill', 1080, 560, 430, spd=10), P('flour_sack', 1010, 640, 0)],
     beats=[('W', 2.0), ('L', 7), ('W', 0.4), ('L', 8), ('S', 'sfx_snore', 0.25), ('W', 0.6)]),
dict(sc=2, bg='hills', zoom=(1.04, 1.08), tint='night', music=('motif_zaqzouq', 0.3),
     actors=[A('lulu', 420, fx=[('hop', 'star', 0.6)]), A('filfoul', 250), A('zaq', 640, y=280, hover=True, fx=[('nod', 'count', 3.0)])],
     props=[P('night_sky', 0, 0, 0, hmax=300), P('mill', 1080, 560, 430, spd=10, window=True), P('telescope', 560, 650, 170), P('blanket', 330, 690, 0),
            P('flour_sack', 1010, 640, 0, zzz=True)],
     beats=[('W', 0.6), ('M', 'star'), ('L', 9), ('S', 'sfx_shimmer', 0.3), ('W', 0.3), ('M', 'count'), ('L', 10), ('W', 0.3), ('L', 11), ('W', 0.2), ('L', 12), ('S', 'sfx_laugh_all', 0.3), ('W', 0.6)]),

# ---------------- Scene 3 — the village with lanterns ----------------
dict(sc=3, bg='square', zoom=(1.0, 1.05), tint='night', music=('oops_nahawand', 0.25),
     actors=[A('nanaa', 520, fx=[('walk', 0, 2.0, 300, 520)]), A('kaka', 840, fx=[('walk', 0, 2.0, 1100, 840)])],
     props=[P('night_sky', 0, 0, 0, hmax=160, moon=False), P('lantern_hold', 0, 0, 0, on='nanaa'), P('lantern_hold', 0, 0, 0, on='kaka', side=-1)],
     beats=[('W', 1.6), ('L', 13), ('W', 0.3), ('L', 14), ('W', 0.3), ('L', 15), ('W', 0.3), ('L', 16), ('W', 0.6)]),

# ---------------- Scene 4 — the gentle ghost and the oops (hills, night) ----------------
dict(sc=4, bg='hills', zoom=(1.0, 1.05), tint='night', music=('chase_loop', 0.25),
     actors=[A('filfoul', 380, fx=[('hop', 'ha', 0.6)]), A('lulu', 560), A('zaq', 720, y=300, hover=True),
             A('bunduq', 1010, fx=[('white', 0, 0, 8), ('hop', 'ghost', 0.7)], **{'from': 'ghost'})],
     props=[P('night_sky', 0, 0, 0, hmax=300), P('mill', 1180, 560, 430, spd=10, window=True), P('flour_sack', 1010, 640, 0, until='ghost', fx=[('wobble', 0.3, 1.2)])],
     beats=[('W', 1.4), ('M', 'ghost'), ('S', 'sfx_poof', 0.5), ('L', 17), ('W', 0.3), ('M', 'ha'), ('L', 18), ('S', 'sfx_laugh_all', 0.35), ('W', 0.3), ('L', 19), ('S', 'sfx_laugh', 0.25), ('W', 0.6)]),
dict(sc=4, bg='hills', zoom=(1.08, 1.16), pan=(-60, -20), tint='night', music=('oops_nahawand', 0.3),
     actors=[A('lulu', 520, fx=[('nod', 'oops', 1.2)]), A('filfoul', 300)],
     props=[P('night_sky', 0, 0, 0, hmax=260), P('lantern_hold', 0, 0, 0, on='lulu', side=-1, r=90),
            P('checklist', 0, 0, 0, on='lulu', side=1, ticks=[4.4, 6.3, 8.6], hi='oops')],
     beats=[('W', 0.6), ('L', 20), ('W', 0.3), ('M', 'oops'), ('S', 'sting_oops', 0.35), ('L', 21), ('W', 0.5), ('L', 22), ('W', 0.4), ('L', 23), ('W', 0.4)]),
dict(sc=4, bg='hills', zoom=(1.0, 1.04), tint='night',
     actors=[A('lulu', 520, fx=[('walk', 'go', 2.5, 520, -150)]), A('filfoul', 360, fx=[('walk', 'go', 2.5, 360, -250)]), A('bunduq', 700, fx=[('white', 0, 0, 8), ('walk', 'go', 2.8, 700, -100)]),
             A('zaq', 400, y=280, hover=True, fx=[('flyto', 'go', 2.5, 400, 280, -150, 220)])],
     props=[P('night_sky', 0, 0, 0, hmax=300), P('mill', 1080, 560, 430, spd=10, window=True), P('lantern_hold', 0, 0, 0, on='lulu', side=-1)],
     beats=[('W', 0.3), ('L', 24), ('S', 'sfx_flutter', 0.5), ('M', 'go'), ('W', 2.6)]),

# ---------------- Scene 5 — halfway (hills, night) ----------------
dict(sc=5, bg='hills', zoom=(1.0, 1.05), pan=(80, 0), tint='night', music=('grandma_bayati', 0.3),
     actors=[A('nanaa', 300, fx=[('walk', 0, 2.0, -150, 300)]), A('kaka', 130, fx=[('walk', 0, 2.0, -350, 130)]),
             A('lulu', 620, fx=[('walk', 0, 2.2, 1400, 620), ('nod', 'sorry', 1.2)]), A('filfoul', 790, fx=[('walk', 0, 2.2, 1550, 790)]),
             A('bunduq', 960, fx=[('white', 0, 0, 8), ('walk', 0, 2.4, 1650, 960), ('hop', 'me', 0.6)]), A('zaq', 1100, y=280, hover=True, fx=[('flyto', 0, 2.0, 1450, 200, 1100, 280)])],
     props=[P('night_sky', 0, 0, 0, hmax=300), P('lantern_hold', 0, 0, 0, on='nanaa'), P('lantern_hold', 0, 0, 0, on='kaka'), P('lantern_hold', 0, 0, 0, on='lulu', side=-1),
            P('heart', 0, 0, 0, on='nanaa', **{'from': 'hug'})],
     beats=[('W', 2.0), ('L', 25), ('W', 0.5), ('M', 'sorry'), ('L', 26), ('W', 0.3), ('L', 27), ('W', 0.4), ('M', 'hug'), ('L', 28), ('W', 0.4),
            ('L', 29), ('W', 0.2), ('M', 'me'), ('L', 30), ('S', 'sfx_laugh_all', 0.35), ('W', 0.3), ('L', 31), ('W', 0.6)]),

# ---------------- Scene 6 — another night, all together ----------------
dict(sc=6, bg='hills', zoom=(1.0, 1.06), tint='night', music=('theme_short', 0.3),
     actors=[A('nanaa', 200), A('kaka', 360), A('lulu', 540), A('filfoul', 690, fx=[('hop', 'look', 0.6)]), A('bunduq', 840, 240), A('zaq', 980, y=300, hover=True)],
     props=[P('night_sky', 0, 0, 0, hmax=280), P('star_rain', 0, 0, 0, k=10, **{'from': 'look'}), P('mill', 1160, 560, 400, spd=8, window=True), P('blanket', 620, 690, 0, w=420),
            P('lantern_hold', 0, 0, 0, on='nanaa'), P('lantern_hold', 0, 0, 0, on='kaka')],
     beats=[('W', 0.8), ('M', 'look'), ('S', 'sfx_shimmer', 0.6), ('L', 32), ('W', 1.0), ('L', 33), ('W', 0.4), ('L', 34), ('S', 'sfx_laugh_all', 0.3), ('W', 2.0)]),

# ---------------- Scene 7 — the story tree ----------------
dict(sc=7, bg='tree', zoom=(1.0, 1.06), tint='sunset', music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 260), A('lulu', 430, fx=[('nod', 'wise', 1.0)]), A('filfoul', 580), A('bunduq', 740, 240), A('zaq', 920, y=330, hover=True)],
     props=[], beats=[('W', 0.5), ('L', 35), ('W', 0.3), ('M', 'wise'), ('L', 36), ('S', 'sfx_laugh_nanaa', 0.3), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_mill_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
     beats=[('S', 'sfx_shimmer', 0.8), ('W', 2.2), ('L', 37), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.05, 1.1), tint='sunset',
     actors=[A('lulu', 430, fx=[('hop', 'ha', 0.6)]), A('filfoul', 580), A('bunduq', 740, 240), A('zaq', 920, y=320, hover=True), A('nanaa', 260)],
     props=[], beats=[('W', 0.3), ('M', 'ha'), ('L', 38), ('S', 'sfx_applause', 0.4), ('W', 1.0)]),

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
