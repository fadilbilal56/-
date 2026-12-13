# Episode 9 «بندق والجسر الخشبي» — shot table and timeline.
# Same engine as Episode 1 (see episode01/src/episode.py for the beat format):
#   ('L', i) line i, ('W', s) hold, ('S', name, vol) sound, ('M', name) mark.
# Until the voices are recorded, vo_index.json holds estimated line lengths
# (file None): the animatic plays with subtitles, music and effects only.
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = {int(k): v for k, v in json.load(open(f'{ROOT}/src/vo_index.json')).items()}
LINES = json.load(open(f'{ROOT}/src/cast_lines.json'))['lines']
CHORUS = {40: 'all'}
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
# ---------------- Scene 1 — the flying cap ----------------
dict(sc=1, bg='bridge', zoom=(1.0, 1.04), music=('village_rast', 0.35),
     actors=[A('lulu', 200), A('filfoul', 400, fx=[('hop', 'th', 0.5)]), A('bunduq', 600, 240), A('zaq', 820, 150, y=430, hover=True)],
     props=[P('cap', 0, 0, 40, fx=[('fly', 'th', 3.2, 420, 330, 1110, 395, 260)])],
     beats=[('W', 0.4), ('L', 0), ('S', 'sfx_boing', 0.3), ('L', 1), ('L', 2), ('M', 'th'), ('S', 'sfx_whirr', 0.6), ('W', 0.6), ('L', 3), ('S', 'sting_news', 0.5), ('W', 0.3)]),
dict(sc=1, bg='bridge', zoom=(1.1, 1.16), center=(500, 420),
     actors=[A('lulu', 220, fx=[('walk', 'go', 2.0, 220, -200)]), A('filfoul', 420, fx=[('walk', 'go', 2.0, 420, -150)]), A('bunduq', 640, 240, fx=[('shiver', 'sh', 2.0)])],
     props=[P('cap', 1110, 395, 40)],
     beats=[('S', 'sfx_bell3', 0.6), ('W', 0.6), ('L', 4), ('L', 5), ('W', 0.3), ('L', 6), ('M', 'sh'), ('L', 7), ('S', 'sting_oops', 0.4), ('M', 'go'), ('W', 2.2)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — the first try ----------------
dict(sc=2, bg='bridge', zoom=(1.12, 1.18), center=(420, 440), music=('motif_zaqzouq', 0.4),
     actors=[A('bunduq', 330, 240), A('zaq', 540, 160, y=450, hover=True, fx=[('fly_in', 0, 1.0, 900, 540)])],
     props=[P('cap', 1110, 395, 40)],
     beats=[('W', 0.6), ('L', 8), ('S', 'sfx_flutter', 0.5), ('L', 9), ('W', 0.3), ('L', 10), ('S', 'sfx_boing', 0.4), ('W', 0.3)]),
dict(sc=2, bg='bridge', zoom=(1.45, 1.5), center=(420, 340),
     actors=[A('bunduq', 250, 130, y=382, fx=[('crawl', 0, 9.0, 250, 400)]), A('zaq', 470, 90, y=250, hover=True)],
     props=[],
     beats=[('W', 0.4), ('L', 11), ('S', 'sfx_squeak', 0.6), ('W', 0.5), ('S', 'sfx_squeak', 0.4), ('L', 12), ('S', 'sfx_laugh', 0.3), ('W', 0.4)]),

# ---------------- Scene 3 — the funny tries ----------------
dict(sc=3, bg='bridge', zoom=(1.45, 1.5), center=(400, 340), music=('chase_loop', 0.3),
     actors=[A('bunduq', 300, 130, y=382, fx=[('back', 'b', 3.0, 300, 250)]), A('zaq', 470, 90, y=250, hover=True)],
     props=[],
     beats=[('L', 13), ('M', 'b'), ('L', 14), ('S', 'sfx_squeak', 0.4), ('W', 0.3), ('L', 15), ('S', 'sfx_boing', 0.4), ('W', 0.3)]),
dict(sc=3, bg='bridge', zoom=(1.4, 1.45), center=(420, 340),
     actors=[A('bunduq', 300, 130, y=382, fx=[('circle', 'c', 6.0, 320, 70)]), A('zaq', 520, 90, y=250, hover=True)],
     props=[P('loop_path', 320, 386, 70, **{'from': 'c'})],
     beats=[('L', 16), ('M', 'c'), ('L', 17), ('S', 'sfx_hum', 0.3), ('W', 0.4), ('L', 18), ('S', 'sting_news', 0.4), ('L', 19), ('S', 'sfx_laugh_all', 0.3), ('W', 0.5)]),

# ---------------- Scene 4 — the music frogs ----------------
dict(sc=4, bg='bridge', zoom=(1.15, 1.2), center=(640, 400), music=('motif_bunduq', 0.45),
     actors=[A('bunduq', 260, 140, y=382, fx=[('step', 'st', 8.0, 260, 470)]), A('zaq', 620, 100, y=240, hover=True)],
     props=[P('frogs', 0, 0, 0, at=[(840, 460), (950, 470), (750, 500)], **{'from': 'fr'}), P('heart', 0, 0, 0, on='bunduq', **{'from': 'hb'})],
     beats=[('L', 20), ('M', 'fr'), ('S', 'sfx_boing', 0.4), ('W', 0.8), ('L', 21), ('M', 'st'), ('W', 0.6), ('L', 22), ('W', 0.8), ('M', 'hb'), ('L', 23), ('W', 1.0)]),

# ---------------- Scene 5 — «أوبّا!» ----------------
dict(sc=5, bg='bridge', zoom=(1.08, 1.12), center=(480, 420), tint='dusk', music=('oops_nahawand', 0.35),
     actors=[A('bunduq', 330, 240), A('filfoul', 560, fx=[('run', 0, 1.4, -150, 560)])],
     props=[P('heart', 0, 0, 0, on='bunduq', until='calm'), P('cap', 1110, 395, 40)],
     beats=[('W', 1.4), ('L', 24), ('W', 0.4), ('L', 25), ('W', 0.4), ('L', 26), ('S', 'sfx_piano', 0.3), ('W', 0.4), ('L', 27), ('M', 'calm'), ('L', 28), ('L', 29), ('S', 'sfx_laugh', 0.3), ('W', 0.4)]),

# ---------------- Scene 6 — the crossing ----------------
dict(sc=6, bg='bridge', zoom=(1.0, 1.05), tint='dusk', music=('motif_bunduq', 0.45),
     actors=[A('filfoul', 230, 190, y=376, fx=[('step', 0, 15.0, 230, 990)]), A('bunduq', 270, 130, y=384, fx=[('step', 0, 15.0, 270, 1040)]),
             A('zaq', 640, 100, y=230, hover=True)],
     props=[P('frogs', 0, 0, 0, at=[(840, 460), (950, 470), (750, 500)], bpm=0.8), P('cap', 1110, 395, 40)],
     beats=[('W', 1.4), ('L', 30), ('S', 'sting_news', 0.4), ('W', 0.6), ('L', 31), ('W', 0.8), ('L', 32), ('W', 4.0)]),
dict(sc=6, bg='bridge', zoom=(1.6, 1.65), center=(980, 330), tint='dusk', music=('theme_short', 0.35),
     actors=[A('filfoul', 960, 190, y=378), A('bunduq', 1060, 130, y=392, fx=[('hop', 'got', 0.6)])],
     props=[P('cap', 1110, 395, 40, until='got'), P('cap', 0, 0, 40, on='bunduq', dx=-6, hy=1.0, **{'from': 'got'})],
     beats=[('W', 0.3), ('L', 33), ('M', 'got'), ('S', 'sfx_shimmer', 0.6), ('W', 0.4), ('L', 34), ('S', 'sfx_applause', 0.5), ('L', 35), ('S', 'sfx_laugh_all', 0.4), ('W', 0.6)]),

# ---------------- Scene 7 — the story tree ----------------
dict(sc=7, bg='tree', zoom=(1.0, 1.06), tint='sunset', music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 300), A('lulu', 470), A('filfoul', 620), A('bunduq', 760, 240), A('zaq', 1000, y=330, hover=True)],
     props=[], beats=[('W', 0.5), ('L', 36), ('W', 0.3), ('L', 37), ('S', 'sfx_applause', 0.3), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_bridge_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
     beats=[('S', 'sfx_shimmer', 0.8), ('W', 2.2), ('L', 38), ('W', 0.4), ('L', 39), ('S', 'sfx_laugh', 0.4), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.05, 1.1), tint='sunset',
     actors=[A('lulu', 470), A('filfoul', 620), A('bunduq', 760, 240), A('zaq', 900, y=320, hover=True), A('nanaa', 300)],
     props=[], beats=[('W', 0.3), ('L', 40), ('S', 'sfx_laugh_all', 0.5), ('W', 1.0)]),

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
