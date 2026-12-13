# Episode 18 «زقزوق والقطة النائمة» — shot table and timeline.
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

HM, SK = 0.66, (245, 195, 160)  # hush: hands over the mouth

def P(n, x, y, h, **kw):
    d = dict(n=n, x=x, y=y, h=h); d.update(kw); return d


SHOTS = [
# ---------------- Scene 1 — the stuck ball (square) ----------------
dict(sc=1, bg='square', zoom=(1.0, 1.04), music=('motif_lulu', 0.35),
     actors=[A('lulu', 250), A('filfoul', 420), A('bunduq', 580, fx=[('hop', 'sad', 0.6)]),
             A('zaq', 700, y=330, hover=True, fx=[('zigzag', 'pz', 2.0), ('flyto', 'pz2', 0.8, 700, 330, 620, 300)])],
     props=[P('umbrella_hi', 960, 650, 430), P('cat18', 1130, 645, 110)],
     beats=[('W', 0.8), ('L', 0), ('W', 0.2), ('S', 'sfx_meow', 0.25), ('L', 1), ('M', 'sad'), ('L', 2), ('W', 0.2), ('M', 'pz'), ('S', 'sfx_boing', 0.35), ('L', 3), ('M', 'pz2'), ('L', 4),
            ('W', 0.2), ('S', 'sting_news', 0.4), ('L', 5), ('W', 0.2), ('L', 6), ('W', 0.3), ('L', 7), ('S', 'sfx_laugh', 0.3), ('W', 0.6)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — three disguises (square) ----------------
dict(sc=2, bg='square', zoom=(1.0, 1.06), music=('chase_loop', 0.35),
     actors=[A('filfoul', 220), A('lulu', 360), A('bunduq', 520, fx=[('hop', 'pi2', 0.5), ('walk', 'pi2', 1.4, 520, 640)]),
             A('zaq', 760, y=330, hover=True, fx=[('flyto', 'run', 0.9, 760, 330, 920, 250), ('upside', 'up', 7.0)])],
     props=[P('cat18', 1140, 645, 110), P('disguise', 0, 0, 0, on='zaq', fx=[('leaf', 'lf', 'pi'), ('pie', 'pi', 'up')])],
     beats=[('W', 0.4), ('M', 'lf'), ('S', 'sfx_poof', 0.4), ('L', 8), ('W', 0.2), ('L', 9), ('S', 'sfx_laugh', 0.3), ('W', 0.3), ('M', 'pi'), ('S', 'sfx_poof', 0.4), ('L', 10),
            ('M', 'pi2'), ('L', 11), ('M', 'run'), ('S', 'sfx_squeak', 0.4), ('L', 12), ('W', 0.3), ('M', 'up'), ('S', 'sfx_whirr', 0.3), ('L', 13), ('W', 0.4), ('L', 14), ('W', 0.3), ('L', 15), ('W', 0.6)]),

# ---------------- Scene 3 — the rumour flies (alley) ----------------
dict(sc=3, bg='alley', zoom=(1.0, 1.05), music=('village_rast', 0.3),
     actors=[A('bunduq', 400, fx=[('hop', 'nut', 0.5)]), A('lulu', 640), A('nanaa', 950)],
     props=[P('nut_pile', 240, 650, 60), P('rumor_fly', 1350, 170, 0, x1=-150, y1=230, fx=[('fly', 'rm', 5.0)])],
     beats=[('W', 0.4), ('M', 'rm'), ('S', 'sfx_whirr', 0.25), ('L', 16), ('W', 0.4), ('L', 17), ('W', 0.3), ('M', 'nut'), ('L', 18), ('W', 0.4), ('L', 19), ('W', 0.8)]),

# ---------------- Scene 4 — the "oops" moment (square) ----------------
dict(sc=4, bg='square', zoom=(1.04, 1.12), tint='soft', music=('oops_nahawand', 0.35),
     actors=[A('filfoul', 200), A('zaq', 380, fx=[('float', 0, 4.0, 380, 650, 300, 430)])],
     props=[P('umbrella_hi', 1060, 650, 430), P('cat18', 880, 645, 130, look=(0.8, -0.9), fx=[('wake', 0)])],
     beats=[('W', 0.6), ('L', 20), ('S', 'sfx_meow', 0.3), ('W', 0.4), ('L', 21), ('W', 0.6), ('S', 'sting_oops', 0.4), ('L', 22), ('W', 0.4), ('L', 23), ('W', 0.4), ('L', 24), ('W', 0.8)]),

# ---------------- Scene 5 — light bag and string (square) ----------------
dict(sc=5, bg='square', zoom=(1.0, 1.05), music=('motif_lulu', 0.4),
     actors=[A('filfoul', 180, fx=[('hop', 'up', 0.5)]), A('lulu', 380), A('bunduq', 560, fx=[('hop', 'land', 0.6)]),
             A('zaq', 600, y=420, hover=True, fx=[('hop', 'ok', 0.5), ('flyto', 'up', 2.0, 600, 420, 1090, 205), ('flyto', 'down', 3.0, 1090, 205, 760, 460),
                                                  ('flyto', 'sit', 1.0, 760, 460, 880, 560), ('hop', 'joy', 0.6)])],
     props=[P('umbrella_hi', 1060, 650, 430, ball_until='grab'), P('cat18', 900, 645, 140, look=(0.8, -0.9), ball_from='land', fx=[('wake', 0), ('happy', 'purr')]),
            P('yarn_bag', 0, 0, 0, on='zaq', to='lulu', **{'from': 'bag'}, until='land', fx=[('full', 'grab')])],
     beats=[('W', 0.4), ('S', 'sting_news', 0.35), ('L', 25), ('W', 0.3), ('M', 'bag'), ('L', 26), ('M', 'ok'), ('L', 27), ('W', 0.2), ('M', 'up'), ('S', 'sfx_whirr', 0.3), ('L', 28), ('W', 1.2),
            ('M', 'grab'), ('S', 'sfx_click', 0.4), ('L', 29), ('W', 0.2), ('M', 'down'), ('L', 30), ('W', 1.0), ('M', 'land'), ('S', 'sfx_boing', 0.3), ('L', 31),
            ('M', 'purr'), ('S', 'sfx_purr', 0.5), ('W', 0.4), ('L', 32), ('W', 0.2), ('M', 'sit'), ('L', 33), ('M', 'joy'), ('L', 34), ('S', 'sfx_laugh_all', 0.4), ('W', 0.6)]),

# ---------------- Scene 6 — the story tree ----------------
dict(sc=6, bg='tree', zoom=(1.0, 1.06), tint='sunset', music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 300), A('lulu', 470), A('filfoul', 620), A('bunduq', 780, 240), A('zaq', 1000, y=330, hover=True)],
     props=[], beats=[('W', 0.5), ('L', 35), ('W', 0.3), ('L', 36), ('S', 'sfx_applause', 0.3), ('W', 0.6)]),
dict(sc=6, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_yarn_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
     beats=[('S', 'sfx_shimmer', 0.8), ('W', 2.2), ('L', 37), ('W', 0.6)]),
dict(sc=6, bg='tree', zoom=(1.05, 1.1), tint='sunset',
     actors=[A('lulu', 470), A('filfoul', 620), A('bunduq', 780, 240, fx=[('hop', 'out', 0.6)]), A('zaq', 920, y=320, hover=True), A('nanaa', 300)],
     props=[P('nut_pile', 1150, 615, 45, fx=[('out', 'out', 1.0)])],
     beats=[('W', 0.3), ('M', 'out'), ('S', 'sfx_boing', 0.3), ('L', 38), ('S', 'sfx_laugh', 0.3), ('W', 0.4), ('L', 39), ('S', 'sfx_laugh_all', 0.5), ('W', 1.0)]),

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
