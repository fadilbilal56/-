# Episode 13 «زقزوق يغني وحده» — shot table and timeline.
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
# ---------------- Scene 1 — the spring song ----------------
dict(sc=1, bg='square', zoom=(1.0, 1.05), music=('village_rast', 0.35),
     actors=[A('lulu', 300), A('filfoul', 520), A('bunduq', 740, 240, fx=[('hop', 'add', 0.6)]), A('zaq', 960, 140, y=330, hover=True, fx=[('fly_in', 0, 1.4, 1400, 960)])],
     props=[P('bunting', 0, 70, 0), P('walnut', 820, 640, 40)],
     beats=[('W', 0.8), ('L', 0), ('W', 0.3), ('L', 1), ('S', 'sting_news', 0.4), ('L', 2), ('W', 0.3), ('L', 3), ('L', 4), ('W', 0.4), ('M', 'add'), ('L', 5), ('S', 'sfx_laugh', 0.4), ('W', 0.6)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — the new version ----------------
dict(sc=2, bg='square', zoom=(1.1, 1.15), center=(620, 430), music=('motif_zaqzouq', 0.4),
     actors=[A('lulu', 380, fx=[('hush', 'shh', 2.6, HM, SK)]), A('filfoul', 600, fx=[('hush', 'shh', 2.6, HM, SK)]), A('bunduq', 820, 240, fx=[('hush', 'shh', 2.6, 0.62, (175, 120, 60))]),
             A('zaq', 1000, 140, y=330, hover=True, fx=[('flyto', 0, 1.4, 1300, 200, 1000, 330)])],
     props=[P('songsheet', 0, 0, 110, on='lulu', dx=85, hy=0.62, **{'from': 'give'})],
     beats=[('W', 1.2), ('L', 6), ('S', 'sting_news', 0.4), ('M', 'give'), ('S', 'sfx_flutter', 0.5), ('W', 0.6), ('L', 7), ('S', 'sting_oops', 0.3), ('L', 8), ('M', 'shh'), ('L', 9), ('W', 0.4), ('L', 10), ('S', 'sfx_laugh', 0.4), ('W', 0.6)]),

# ---------------- Scene 3 — the rehearsal ----------------
dict(sc=3, bg='square', zoom=(1.0, 1.04), music=('motif_zaqzouq', 0.25),
     actors=[A('lulu', 250), A('filfoul', 420), A('bunduq', 1060, 240), A('zaq', 840, 150, y=420, hover=True, fx=[('balloon', 'ln', 99, 70)])],
     props=[P('notes', 0, 0, 24, on='zaq', count=5, **{'from': 'ln'}), P('fountain_dance', 650, 470, 230, **{'from': 'fd'}),
            P('spray', 0, 0, 0, **{'from': 'spr'})],
     beats=[('W', 0.5), ('M', 'ln'), ('S', 'sfx_longnote', 0.5), ('L', 11), ('S', 'sfx_boing', 0.3), ('L', 12), ('L', 13), ('M', 'fd'), ('S', 'sfx_whirr', 0.3), ('W', 0.6),
            ('L', 14), ('M', 'spr'), ('S', 'sfx_splash', 0.6), ('L', 15), ('S', 'sfx_laugh_all', 0.4), ('W', 0.8)]),
dict(sc=3, bg='square', zoom=(1.12, 1.18), center=(640, 430), music=('chase_loop', 0.3),
     actors=[A('lulu', 300), A('filfoul', 520, fx=[('hush', 'sh', 2.8, HM, SK)]), A('zaq', 720, 140, y=330, hover=True), A('bunduq', 940, 240, sleep=True)],
     props=[P('notes', 0, 0, 20, on='zaq', count=3)],
     beats=[('W', 0.4), ('L', 16), ('M', 'sh'), ('L', 17), ('S', 'sfx_boing', 0.3), ('W', 0.4), ('S', 'sfx_snore', 0.4), ('L', 18), ('W', 0.3), ('L', 19), ('S', 'sfx_laugh', 0.4), ('W', 0.6)]),

# ---------------- Scene 4 — «أوبّا!» ----------------
dict(sc=4, bg='square', zoom=(1.0, 1.06), tint='dusk', music=('motif_zaqzouq', 0.15),
     actors=[A('lulu', 220, fx=[('hush', 0, 99, HM, SK)]), A('filfoul', 390, fx=[('hush', 0, 99, HM, SK)]), A('bunduq', 1060, 240, fx=[('hush', 0, 99, 0.62, (175, 120, 60))]), A('zaq', 700, 150, y=380, hover=True)],
     props=[P('lanterns', 0, 0, 0), P('notes', 0, 0, 16, on='zaq', count=2, **{'from': 'sing'})],
     beats=[('W', 0.5), ('S', 'sfx_applause', 0.4), ('L', 20), ('M', 'sing'), ('S', 'sfx_tune', 0.12), ('L', 21), ('W', 1.4), ('L', 22), ('S', 'sting_oops', 0.4), ('W', 0.3), ('L', 23), ('W', 0.6)]),
dict(sc=4, bg='square', zoom=(1.2, 1.26), center=(640, 420), tint='dusk', music=('oops_nahawand', 0.35),
     actors=[A('lulu', 380), A('zaq', 640, 150, y=360, hover=True, fx=[('droop', 'oo', 1.0)]), A('bunduq', 880, 240, sleep_until='wake')],
     props=[P('lanterns', 0, 0, 0)],
     beats=[('W', 0.5), ('L', 24), ('M', 'oo'), ('W', 0.4), ('L', 25), ('S', 'sting_idea', 0.4), ('W', 0.4), ('L', 26), ('M', 'wake'), ('S', 'sfx_boing', 0.4), ('L', 27), ('S', 'sfx_laugh_all', 0.4), ('W', 0.6)]),

# ---------------- Scene 5 — the whole song ----------------
dict(sc=5, bg='square', zoom=(1.15, 1.2), center=(430, 430), tint='dusk', music=('motif_filfoul', 0.55),
     actors=[A('lulu', 260), A('filfoul', 450, fx=[('hop', 0.2, 0.6)]), A('zaq', 640, 140, y=340, hover=True), A('bunduq', 820, 240)],
     props=[P('lanterns', 0, 0, 0), P('notes', 0, 0, 24, on='filfoul', count=4)],
     beats=[('W', 0.5), ('L', 28), ('W', 0.6)]),
dict(sc=5, bg='square', zoom=(1.15, 1.2), center=(330, 430), tint='dusk', music=('motif_lulu', 0.55),
     actors=[A('lulu', 260, fx=[('hop', 0.2, 0.6)]), A('filfoul', 450), A('zaq', 640, 140, y=340, hover=True), A('bunduq', 820, 240)],
     props=[P('lanterns', 0, 0, 0), P('notes', 0, 0, 24, on='lulu', count=4)],
     beats=[('W', 0.5), ('L', 29), ('W', 0.6)]),
dict(sc=5, bg='square', zoom=(1.15, 1.2), center=(800, 430), tint='dusk', music=('motif_bunduq', 0.55),
     actors=[A('lulu', 260), A('filfoul', 450), A('zaq', 640, 140, y=340, hover=True), A('bunduq', 820, 240, fx=[('hop', 0.2, 0.6)])],
     props=[P('lanterns', 0, 0, 0), P('notes', 0, 0, 24, on='bunduq', count=4)],
     beats=[('W', 0.5), ('L', 30), ('W', 0.6)]),
dict(sc=5, bg='square', zoom=(1.15, 1.2), center=(640, 400), tint='dusk', music=('motif_zaqzouq', 0.55),
     actors=[A('lulu', 260), A('filfoul', 450), A('zaq', 640, 140, y=340, hover=True, fx=[('puff', 0.2, 0.8)]), A('bunduq', 820, 240)],
     props=[P('lanterns', 0, 0, 0), P('notes', 0, 0, 24, on='zaq', count=4)],
     beats=[('W', 0.5), ('L', 31), ('S', 'sting_news', 0.3), ('W', 0.6)]),
dict(sc=5, bg='square', zoom=(1.0, 1.06), tint='dusk', music=('theme_short', 0.5),
     actors=[A('nanaa', 1080, fx=[('walk', 0, 2.0, 1450, 1080)]), A('lulu', 260), A('filfoul', 450), A('zaq', 640, 140, y=340, hover=True), A('bunduq', 820, 240)],
     props=[P('lanterns', 0, 0, 0), P('fountain_dance', 650, 470, 200, **{'from': 'all'}), P('confetti', 0, 0, 0, at='all'),
            P('notes', 0, 0, 22, on=['lulu', 'filfoul', 'zaq', 'bunduq', 'nanaa'], count=3, **{'from': 'all'})],
     beats=[('W', 2.2), ('L', 32), ('M', 'all'), ('S', 'sfx_tune', 0.5), ('S', 'sfx_applause', 0.3), ('W', 7.0)]),

# ---------------- Scene 6 — the story tree ----------------
dict(sc=6, bg='tree', zoom=(1.0, 1.06), tint='sunset', music=('grandma_bayati', 0.35),
     actors=[A('nanaa', 300), A('lulu', 470), A('filfoul', 620), A('bunduq', 760, 240), A('zaq', 1000, y=330, hover=True)],
     props=[], beats=[('W', 0.5), ('L', 33), ('W', 0.3), ('L', 34), ('S', 'sfx_applause', 0.3), ('W', 0.6)]),
dict(sc=6, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_note_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
     beats=[('S', 'sfx_shimmer', 0.8), ('W', 2.2), ('L', 35), ('W', 0.4), ('L', 36), ('W', 0.3), ('L', 37), ('S', 'sfx_laugh', 0.4), ('W', 0.6)]),
dict(sc=6, bg='tree', zoom=(1.05, 1.1), tint='sunset',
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
