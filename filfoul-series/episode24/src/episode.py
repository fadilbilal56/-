# Episode 24 «فلفول المعلّم» — shot table and timeline.
# Same engine as Episode 1 (see episode01/src/episode.py for the beat format):
#   ('L', i) line i, ('W', s) hold, ('S', name, vol) sound, ('M', name) mark.
# Until the voices are recorded, vo_index.json holds estimated line lengths
# (file None): the animatic plays with subtitles, music and effects only.
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = {int(k): v for k, v in json.load(open(f'{ROOT}/src/vo_index.json')).items()}
LINES = json.load(open(f'{ROOT}/src/cast_lines.json'))['lines']
CHORUS = {35: 'all'}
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
# ---------------- Scene 1 — the task (school yard on the hill) ----------------
dict(sc=1, bg='hills', zoom=(1.0, 1.05), music=('motif_filfoul', 0.35),
     actors=[A('fahman', 1110), A('lulu', 330), A('filfoul', 540, fx=[('hop', 'me', 0.6), ('hop', 'fast', 0.5)]), A('rami', 730),
             A('bunduq', 870, fx=[('tip', 'eat', 1.0)]), A('zaq', 1000, y=300, hover=True, fx=[('nod', 'news', 2.0)])],
     props=[],
     beats=[('W', 0.6), ('S', 'sting_idea', 0.3), ('L', 0), ('W', 0.3), ('M', 'me'), ('L', 1), ('W', 0.3), ('L', 2), ('W', 0.2), ('M', 'fast'), ('L', 3), ('W', 0.3),
            ('M', 'eat'), ('L', 4), ('S', 'sfx_laugh', 0.25), ('W', 0.2), ('M', 'news'), ('S', 'sting_news', 0.3), ('L', 5), ('W', 0.7)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — the fast lesson ----------------
dict(sc=2, bg='hills', zoom=(1.04, 1.08), music=('village_rast', 0.3),
     actors=[A('lulu', 300), A('filfoul', 520, fx=[('walk', 'grab', 0.7, 520, 690), ('shiver', 'mine', 1.6)]), A('rami', 640),
             A('bunduq', 820, fx=[('munch', 'ball', 1.0)]), A('zaq', 990, y=330, hover=True, fx=[('topple', 'stick', 1.2, 12)])],
     props=[P('paper_hold', 0, 0, 0, on='filfoul', folds=['f0+2.4', 'f0+3.3'], until='grab'),
            P('paper_ball', 880, 690, 26, **{'from': 'ball+1.4', 'until': 'mine+0.6'})],
     beats=[('W', 0.5), ('M', 'f0'), ('L', 6), ('W', 0.3), ('M', 'ball'), ('S', 'sfx_crunch', 0.4), ('L', 7), ('S', 'sfx_laugh', 0.25), ('W', 0.2),
            ('M', 'grab'), ('L', 8), ('W', 0.2), ('M', 'stick'), ('S', 'sfx_clatter', 0.3), ('L', 9), ('W', 0.2), ('M', 'mine'), ('S', 'sfx_poof', 0.3), ('L', 10), ('W', 0.3)]),
dict(sc=2, bg='hills', zoom=(1.05, 1.1), music=('chase_loop', 0.3),
     actors=[A('lulu', 280, fx=[('nod', 'give', 2.0)]), A('filfoul', 560, fx=[('shiver', 0, 1.8), ('hop', 'give+0.3', 0.4), ('hop', 'give+4.6', 0.4)]), A('rami', 730),
             A('bunduq', 870), A('zaq', 1010, y=330, hover=True)],
     props=[P('kite_small', 770, 630, 30, pal=0, **{'from': 'give+0.2'}), P('kite_small', 920, 630, 30, pal=1, **{'from': 'give+1.5'}),
            P('kite_small', 1060, 630, 30, pal=2, **{'from': 'give+2.9'}), P('kite_small', 450, 630, 30, pal=3, **{'from': 'give+4.6'})],
     beats=[('W', 0.3), ('S', 'sfx_whirr', 0.4), ('W', 1.5), ('M', 'give'), ('S', 'sfx_pop', 0.3), ('L', 11), ('S', 'sfx_pop', 0.3), ('W', 0.5)]),

# ---------------- Scene 3 — copying, then the giant kite ----------------
dict(sc=3, bg='hills', zoom=(1.03, 1.06), music=('motif_zaqzouq', 0.3),
     actors=[A('lulu', 280, fx=[('hop', 'copy', 0.5)]), A('filfoul', 560, fx=[('hop', 'no', 0.5)]), A('rami', 730, fx=[('nod', 'copy', 2.5)]),
             A('bunduq', 870, fx=[('nod', 'copy', 2.5)]), A('zaq', 1010, y=330, hover=True, fx=[('nod', 'copy', 2.5)])],
     props=[P('kite_small', 770, 630, 30, pal=0), P('kite_small', 920, 630, 30, pal=1), P('kite_small', 1060, 630, 30, pal=2), P('kite_small', 450, 630, 30, pal=3),
            P('scratch', 0, 0, 0, on=['filfoul'], **{'from': 'hm', 'until': 'no'}), P('scratch', 0, 0, 0, on=['rami', 'bunduq', 'zaq'], **{'from': 'copy', 'until': 'stop'})],
     beats=[('W', 0.4), ('M', 'hm'), ('L', 12), ('W', 0.3), ('M', 'copy'), ('L', 13), ('S', 'sfx_laugh_all', 0.25), ('W', 0.2), ('M', 'no'), ('L', 14), ('M', 'stop'), ('W', 0.2), ('L', 15), ('W', 0.5)]),
dict(sc=3, bg='hills', zoom=(1.0, 1.04), music=('chase_loop', 0.35),
     actors=[A('lulu', 120), A('filfoul', 260, fx=[('skate', 'slide', 5.0, 260, 860)]), A('bunduq', 1170, 240, fx=[('tip', 'giant', 1.0)]),
             A('zaq', 1040, y=320, hover=True, fx=[('flyto', 'slide', 2.0, 1040, 320, 700, 260)])],
     props=[P('kite_small', 520, 630, 30, pal=0, fx=[('fly', 'wind', 1.6, 660, 300)], until='giant'), P('kite_small', 700, 630, 30, pal=1, fx=[('fly', 'wind', 1.8, 720, 270)], until='giant'),
            P('kite_small', 880, 630, 30, pal=2, fx=[('fly', 'wind', 1.5, 690, 330)], until='giant'), P('kite_small', 380, 630, 30, pal=3, fx=[('fly', 'wind', 2.0, 740, 320)], until='giant'),
            P('giant_kite', 0, 0, 0, on='filfoul', ox=300, oy=420, dust=True, **{'from': 'giant'})],
     beats=[('W', 0.3), ('M', 'wind'), ('S', 'sfx_whirr', 0.35), ('W', 1.6), ('L', 16), ('W', 0.2), ('M', 'giant'), ('S', 'sfx_poof', 0.3), ('L', 17), ('W', 0.2),
            ('M', 'slide'), ('S', 'sfx_skid', 0.4), ('L', 18), ('S', 'sfx_laugh_all', 0.3), ('W', 2.0)]),

# ---------------- Scene 4 — the "oops" moment ----------------
dict(sc=4, bg='hills', zoom=(1.06, 1.1), tint='soft', music=('oops_nahawand', 0.25),
     actors=[A('lulu', 360), A('filfoul', 580, fx=[('droop', 'real', 1.0), ('hop', 'again', 0.6)]), A('rami', 740), A('bunduq', 880),
             A('zaq', 1020, y=330, hover=True)],
     props=[],
     beats=[('W', 0.6), ('L', 19), ('W', 0.4), ('M', 'real'), ('L', 20), ('W', 0.3), ('L', 21), ('W', 0.4), ('L', 22), ('W', 0.3), ('M', 'again'), ('S', 'sting_idea', 0.3), ('L', 23), ('W', 0.6)]),

# ---------------- Scene 5 — step by step ----------------
dict(sc=5, bg='hills', zoom=(1.04, 1.08), music=('motif_lulu', 0.3),
     actors=[A('lulu', 320), A('filfoul', 540), A('rami', 720, fx=[('nod', 'p', 3.2)]), A('bunduq', 860, fx=[('hop', 'yay', 0.6), ('hop', 'yay+0.8', 0.6)]),
             A('zaq', 1010, y=330, hover=True, fx=[('nod', 'beak', 1.5)])],
     props=[P('paper_hold', 0, 0, 0, on='filfoul', folds=['p+0.4', 'p+2.2']), P('paper_hold', 0, 0, 0, on='rami', sz=22, folds=['p+0.9', 'p+2.6']),
            P('paper_hold', 0, 0, 0, on='bunduq', sz=24, folds=['p+1.1', 'p+2.8'])],
     beats=[('W', 0.4), ('L', 24), ('W', 0.4), ('M', 'p'), ('L', 25), ('W', 0.5), ('M', 'yay'), ('L', 26), ('S', 'sfx_applause', 0.2), ('W', 0.2), ('M', 'beak'), ('L', 27), ('S', 'sfx_laugh', 0.25), ('W', 0.4)]),
dict(sc=5, bg='hills', zoom=(1.0, 1.04), music=('village_rast', 0.3),
     actors=[A('lulu', 260, fx=[('hop', 'up+1.4', 0.5)]), A('filfoul', 450, fx=[('hop', 'up+1.0', 0.6)]), A('rami', 640, fx=[('hop', 'up', 0.6)]),
             A('bunduq', 830, fx=[('hop', 'bun', 0.5)]), A('zaq', 980, y=330, hover=True), A('fahman', 1130, fx=[('walk', 0, 1.6, 1420, 1130)])],
     props=[P('kite_small', 690, 600, 30, pal=1, crooked=True, on='rami', fx=[('fly', 'up', 2.2, 660, 240)]),
            P('kite_small', 880, 600, 30, pal=2, upside=True, on='bunduq', fx=[('fly', 'bun', 1.6, 900, 300)], **{'from': 'bun'})],
     beats=[('W', 1.0), ('L', 28), ('W', 0.4), ('M', 'up'), ('S', 'sfx_whirr', 0.3), ('W', 1.4), ('L', 29), ('S', 'sfx_applause', 0.35), ('W', 0.2), ('L', 30), ('W', 0.3),
            ('M', 'bun'), ('L', 31), ('S', 'sfx_laugh_all', 0.35), ('W', 0.8)]),

# ---------------- Scene 6 — the story tree ----------------
dict(sc=6, bg='tree', zoom=(1.05, 1.1), tint='sunset', music=('grandma_bayati', 0.3),
     actors=[A('nanaa', 260), A('lulu', 430), A('filfoul', 590, fx=[('hop', 'wise', 0.6)]), A('bunduq', 750, 240), A('rami', 880), A('zaq', 1010, y=320, hover=True)],
     props=[], beats=[('W', 0.5), ('L', 32), ('W', 0.3), ('M', 'wise'), ('L', 33), ('S', 'sfx_laugh_nanaa', 0.3), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_hand_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
     beats=[('S', 'sfx_shimmer', 0.8), ('W', 2.2), ('L', 34), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.05, 1.1), tint='sunset',
     actors=[A('lulu', 430, fx=[('hop', 'ha', 0.6)]), A('filfoul', 590), A('bunduq', 750, 240), A('rami', 880), A('zaq', 1010, y=320, hover=True), A('nanaa', 260)],
     props=[], beats=[('W', 0.3), ('M', 'ha'), ('L', 35), ('S', 'sfx_applause', 0.4), ('W', 1.0)]),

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
