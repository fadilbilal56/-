# Episode 17 «اختراع لكل شيء» — shot table and timeline.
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
# ---------------- Scene 1 — the roof lab ----------------
dict(sc=1, bg='roof17', zoom=(1.0, 1.04), music=('motif_lulu', 0.35),
     actors=[A('lulu', 330, fx=[('hop', 'g1', 0.5), ('hop', 'g3', 0.5)]), A('filfoul', 1050), A('zaq', 1150, 120, y=300, hover=True)],
     props=[P('gadget', 560, 600, 150, label='مُعير الملح', col=(90, 160, 200), **{'from': 'g1'}, fx=[('buzz', 'g1', 0.8)]),
            P('gadget', 720, 600, 150, label='ناقل الفطائر', col=(220, 140, 70), **{'from': 'g2'}, fx=[('buzz', 'g2', 0.8)]),
            P('gadget', 880, 600, 150, label='مُحيّي الصباح', col=(150, 110, 200), **{'from': 'g3'}, fx=[('buzz', 'g3', 0.8)])],
     beats=[('W', 0.8), ('L', 0), ('W', 0.2), ('L', 1), ('W', 0.3), ('M', 'g1'), ('S', 'sfx_poof', 0.4), ('L', 2), ('M', 'g2'), ('S', 'sfx_poof', 0.4), ('L', 3), ('M', 'g3'), ('S', 'sfx_poof', 0.4), ('L', 4),
            ('W', 0.3), ('L', 5), ('S', 'sting_news', 0.4), ('W', 0.6)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — installing (alley) ----------------
dict(sc=2, bg='alley', zoom=(1.0, 1.05), music=('village_rast', 0.35),
     actors=[A('kaka', 250), A('bunduq', 540, fx=[('hop', 'pie', 0.6)]), A('nanaa', 1100), A('lulu', 820)],
     props=[P('pie_rope', 120, 210, 0, x1=1160, y1=240, pies=3, fx=[('ride', 0)]), P('gadget', 420, 640, 120, label='مُعير الملح', fx=[('buzz', 'bt', 1.0)])],
     beats=[('W', 0.6), ('M', 'bt'), ('S', 'sfx_click', 0.4), ('L', 6), ('W', 0.3), ('M', 'pie'), ('L', 7), ('S', 'sfx_boing', 0.3), ('W', 0.4), ('L', 8), ('W', 0.4), ('L', 9), ('W', 0.2), ('L', 10), ('W', 0.6)]),

# ---------------- Scene 3 — all machines at once (alley) ----------------
dict(sc=3, bg='alley', zoom=(1.0, 1.06), music=('chase_loop', 0.4),
     actors=[A('kaka', 220, fx=[('hop', 'sg', 0.5)]), A('bunduq', 520, fx=[('hop', 'tg', 0.6)]), A('filfoul', 760), A('lulu', 980), A('zaq', 1150, 120, y=300, hover=True)],
     props=[P('pie_rope', 120, 210, 0, x1=1160, y1=240, pies=3, fx=[('ride', 0), ('tangle', 'tg', 1.5)]),
            P('salt_fly', 1150, 400, 0, x1=150, y1=420, fx=[('fly', 'sg', 2.0)]),
            P('cat_nap', 900, 645, 90), P('greet', 1000, 300, 0, targets=[(900, 520), (640, 600), (300, 560)], fx=[('spam', 'gr', 98)])],
     beats=[('W', 0.4), ('L', 11), ('S', 'sfx_whirr', 0.4), ('M', 'tg'), ('S', 'sfx_squeak', 0.4), ('L', 12), ('W', 0.3), ('M', 'sg'), ('S', 'sfx_poof', 0.4), ('L', 13), ('W', 0.3),
            ('M', 'gr'), ('L', 14), ('L', 15), ('S', 'sfx_laugh', 0.3), ('W', 0.3), ('L', 16), ('W', 0.3), ('L', 17), ('W', 0.6)]),

# ---------------- Scene 4 — the quiet alley ----------------
dict(sc=4, bg='alley', zoom=(1.08, 1.0), tint='soft', music=('oops_nahawand', 0.3),
     actors=[A('bunduq', 400), A('kaka', 900), A('zaq', 650, 120, y=300, hover=True)],
     props=[P('pie_rope', 120, 210, 0, x1=1160, y1=240, pies=3, fx=[('ride', 0)]), P('gadget', 700, 650, 110, label='مُعير الملح')],
     beats=[('W', 1.2), ('L', 18), ('W', 0.4), ('L', 19), ('W', 0.4), ('L', 20), ('W', 0.8)]),

# ---------------- Scene 5 — the "oops" moment (courtyard) ----------------
dict(sc=5, bg='courtyard', zoom=(1.05, 1.12), music=('oops_nahawand', 0.35),
     actors=[A('nanaa', 720), A('lulu', 300, fx=[('walk', 0, 1.5, -100, 420)]), A('filfoul', 160, fx=[('walk', 0, 1.6, -250, 200)])],
     props=[P('pie', 860, 610, 26)],
     beats=[('W', 2.0), ('L', 21), ('W', 0.4), ('L', 22), ('W', 0.6), ('S', 'sting_oops', 0.4), ('L', 23), ('W', 0.6), ('L', 24), ('W', 0.8)]),

# ---------------- Scene 6 — the invitation bell (alley) ----------------
dict(sc=6, bg='alley', zoom=(1.0, 1.05), music=('motif_lulu', 0.4),
     actors=[A('lulu', 640, fx=[('hop', 'b1', 0.6)]), A('kaka', 300), A('bunduq', 900, fx=[('hop', 'rg', 0.6)]), A('nanaa', 1120), A('zaq', 470, 120, y=300, hover=True)],
     props=[P('bell', 640, 260, 120, rope=True, **{'from': 'b1'}, fx=[('lower', 'b1', 1.0, -100, 260)]), P('gadget', 160, 660, 100, label='للأشياء الثقيلة', **{'from': 'hv'})],
     beats=[('W', 0.4), ('L', 25), ('M', 'b1'), ('S', 'sfx_shimmer', 0.4), ('W', 0.8), ('L', 26), ('S', 'sfx_bell', 0.4), ('W', 0.2), ('L', 27), ('M', 'hv'), ('L', 28), ('S', 'sfx_poof', 0.3),
            ('M', 'rg'), ('S', 'sfx_bell3', 0.4), ('L', 29), ('W', 0.2), ('L', 30), ('W', 0.3), ('L', 31), ('S', 'sfx_laugh_nanaa', 0.4), ('W', 0.2), ('L', 32), ('S', 'sfx_laugh_all', 0.4), ('W', 0.6)]),

# ---------------- Scene 7 — the story tree ----------------
dict(sc=7, bg='tree', zoom=(1.0, 1.06), tint='sunset', music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 300), A('lulu', 470), A('filfoul', 620), A('bunduq', 780, 240), A('zaq', 1000, y=330, hover=True)],
     props=[], beats=[('W', 0.5), ('L', 33), ('W', 0.3), ('L', 34), ('S', 'sfx_applause', 0.3), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_door_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
     beats=[('S', 'sfx_shimmer', 0.8), ('W', 2.2), ('L', 35), ('W', 0.4), ('L', 36), ('S', 'sfx_laugh', 0.4), ('W', 0.3), ('L', 37), ('S', 'sting_news', 0.3), ('W', 0.2), ('L', 38), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.05, 1.1), tint='sunset',
     actors=[A('lulu', 470), A('filfoul', 620), A('bunduq', 780, 240), A('zaq', 920, y=320, hover=True), A('nanaa', 300)],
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
