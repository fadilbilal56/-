# Episode 14 «مطر العطسة» — shot table and timeline.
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
# ---------------- Scene 1 — the small task (roof) ----------------
dict(sc=1, bg='roof', zoom=(1.0, 1.04), music=('grandma_bayati', 0.3),
     actors=[A('nanaa', 230), A('filfoul', 1010, fx=[('hop', 'look', 0.6)])],
     props=[P('dates_tray', 470, 575, 210), P('dates_tray', 740, 582, 210), P('cloud', 820, 150, 130)],
     beats=[('W', 0.8), ('L', 0), ('W', 0.3), ('L', 1), ('S', 'sfx_boing', 0.4), ('L', 2), ('W', 0.3), ('M', 'look'), ('L', 3), ('L', 4), ('W', 0.3), ('L', 5), ('S', 'sfx_shimmer', 0.4), ('W', 0.6)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — hopscotch (alley) ----------------
dict(sc=2, bg='alley', zoom=(1.0, 1.05), music=('motif_filfoul', 0.4),
     actors=[A('lulu', 330), A('filfoul', 630, fx=[('hop', 'r1', 0.6), ('hop', 'r2', 0.6), ('hop', 'r3', 0.6), ('hop', 'r4', 0.6)]), A('bunduq', 900, 240, fx=[('hop', 'bq', 0.5)]),
             A('zaq', 1060, 130, y=330, hover=True)],
     props=[P('hopscotch', 630, 668, 120), P('cloud', 960, 110, 100, fx=[('itch', 'it', 5.0)])],
     beats=[('W', 0.4), ('L', 6), ('W', 0.2), ('L', 7), ('M', 'r1'), ('S', 'sfx_boing', 0.3), ('W', 0.5), ('M', 'bq'), ('L', 8), ('L', 9), ('S', 'sting_news', 0.4),
            ('M', 'r2'), ('L', 10), ('M', 'r3'), ('S', 'sfx_boing', 0.3), ('W', 0.4), ('L', 11), ('M', 'it'), ('W', 0.3), ('L', 12), ('M', 'r4'), ('S', 'sfx_boing', 0.3), ('W', 1.4)]),

# ---------------- Scene 3 — the cloud itches ----------------
dict(sc=3, bg='roof', zoom=(1.6, 1.7), center=(820, 190), music=('chase_loop', 0.25),
     actors=[A('zaq', 1090, 110, y=330, hover=True)],
     props=[P('cloud', 820, 175, 170, fx=[('itch', 0, 4.5), ('ahh', 'ah', 4.0), ('grey', 'ah', 3.0)])],
     beats=[('W', 0.5), ('L', 13), ('W', 0.3), ('M', 'ah'), ('L', 14), ('W', 0.4)]),
dict(sc=3, bg='alley', zoom=(1.15, 1.2), center=(640, 420), music=('chase_loop', 0.35),
     actors=[A('lulu', 380), A('filfoul', 640, fx=[('run', 'go', 1.3, 640, 1500)]), A('bunduq', 880, 240)],
     props=[P('hopscotch', 640, 668, 120)],
     beats=[('W', 0.3), ('S', 'sting_oops', 0.4), ('L', 15), ('M', 'go'), ('S', 'sfx_whirr', 0.4), ('W', 1.3)]),
dict(sc=3, bg='roof', zoom=(1.6, 1.7), center=(820, 190), tint='soft',
     actors=[A('zaq', 1090, 110, y=330, hover=True)],
     props=[P('cloud', 820, 175, 170, grey=0.8, fx=[('ahh', 0, 1.3), ('sneeze', 'sn', 0.9)]), P('rain', 0, 0, 0, **{'from': 'sn'})],
     beats=[('W', 0.3), ('S', 'sfx_sneeze', 0.8), ('W', 1.0), ('M', 'sn'), ('W', 0.4), ('L', 16), ('S', 'sfx_rain', 0.5), ('W', 0.8)]),

# ---------------- Scene 4 — the chain (roof, light rain) ----------------
dict(sc=4, bg='roof', zoom=(1.0, 1.04), tint='soft', music=('chase_loop', 0.3),
     actors=[A('lulu', 260, fx=[('walk', 0, 1.2, -150, 260)]), A('filfoul', 520, fx=[('walk', 0, 1.0, -150, 520), ('pace', 'calm', 4.0, 460, 600)]),
             A('bunduq', 905, 240, fx=[('hop', 'tail', 0.5)]), A('zaq', 1120, 120, y=300, hover=True)],
     props=[P('rain', 0, 0, 0, count=70), P('dates_tray', 660, 572, 200, fx=[('wet', 0, 30.0), ('cover', 'cv')]), P('dates_tray', 905, 580, 200, fx=[('wet', 0, 30.0)]),
            P('cloud', 920, 120, 140, grey=0.8, fx=[('sneeze', 'sn2', 0.9)]),
            P('carry', 0, 0, 120, on='filfoul', kind='umbrella', dx=30, hy=0.95, until='chain'), P('carry', 0, 0, 90, on='filfoul', kind='pan', dx=-60, hy=0.45, **{'from': 'chain'}),
            P('carry', 0, 0, 70, on='lulu', kind='pot', dx=60, hy=0.45), P('tail_shield', 0, 0, 0, on='bunduq', dx=30, **{'from': 'tail'})],
     beats=[('W', 1.2), ('S', 'sfx_rain', 0.4), ('L', 17), ('S', 'sfx_clatter', 0.3), ('L', 18), ('M', 'chain'), ('M', 'cv'), ('S', 'sfx_poof', 0.3), ('W', 0.3), ('M', 'tail'), ('L', 19), ('S', 'sfx_boing', 0.3),
            ('L', 20), ('S', 'sfx_laugh', 0.4), ('S', 'sfx_rain', 0.4), ('L', 21), ('W', 0.4), ('L', 22), ('M', 'sn2'), ('S', 'sfx_sneeze', 0.6), ('W', 1.5), ('M', 'calm'), ('L', 23), ('S', 'sfx_laugh_all', 0.3), ('W', 0.8)]),

# ---------------- Scene 5 — «أوبّا!» (roof) ----------------
dict(sc=5, bg='roof', zoom=(1.05, 1.1), center=(640, 420), music=('oops_nahawand', 0.35),
     actors=[A('nanaa', 300, fx=[('walk', 0, 2.0, -150, 300)]), A('filfoul', 560, fx=[('droop', 'oo', 1.0), ('hop', 'dry', 0.5)]), A('bunduq', 900, 240), A('lulu', 1090)],
     props=[P('dates_tray', 720, 578, 200, fx=[('wet', 0, 0.1), ('dry', 'dry', 4.0)], sun_from='dry'), P('cloud', 1000, 110, 110, grey=0.6, fx=[('clear', 0, 3.0), ('drift', 0, 40.0, 1000, 1500)])],
     beats=[('W', 2.0), ('L', 24), ('W', 0.4), ('L', 25), ('M', 'oo'), ('W', 0.5), ('L', 26), ('S', 'sting_oops', 0.4), ('W', 0.6), ('L', 27), ('S', 'sfx_piano', 0.3), ('W', 0.3),
            ('L', 28), ('M', 'dry'), ('S', 'sfx_shimmer', 0.5), ('W', 0.6), ('L', 29), ('L', 30), ('S', 'sfx_laugh_all', 0.4), ('W', 0.6)]),

# ---------------- Scene 6 — the cloud alarm ----------------
dict(sc=6, bg='roof', zoom=(1.0, 1.05), music=('motif_lulu', 0.4),
     actors=[A('lulu', 300), A('filfoul', 540, fx=[('hop', 'ring', 0.6)]), A('zaq', 820, 120, y=310, hover=True)],
     props=[P('dates_tray', 760, 580, 200, sun_from=0), P('cloud_bell', 1010, 575, 110, fx=[('ring', 'ring', 2.5)])],
     beats=[('W', 0.4), ('L', 31), ('S', 'sting_idea', 0.4), ('W', 0.3), ('M', 'ring'), ('S', 'sfx_bell3', 0.5), ('W', 1.4), ('L', 32), ('W', 0.3), ('L', 33), ('S', 'sfx_laugh_all', 0.4), ('W', 0.6)]),

# ---------------- Scene 7 — the story tree ----------------
dict(sc=7, bg='tree', zoom=(1.0, 1.06), tint='sunset', music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 300), A('lulu', 470), A('filfoul', 620), A('bunduq', 760, 240), A('zaq', 1000, y=330, hover=True)],
     props=[], beats=[('W', 0.5), ('L', 34), ('W', 0.3), ('L', 35), ('S', 'sfx_applause', 0.3), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_drop_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
     beats=[('S', 'sfx_shimmer', 0.8), ('W', 2.2), ('L', 36), ('W', 0.4), ('L', 37), ('S', 'sfx_laugh', 0.4), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.05, 1.1), tint='sunset',
     actors=[A('lulu', 470), A('filfoul', 620), A('bunduq', 760, 240), A('zaq', 900, y=320, hover=True), A('nanaa', 300)],
     props=[], beats=[('W', 0.3), ('L', 38), ('S', 'sfx_laugh_all', 0.5), ('W', 1.0)]),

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
