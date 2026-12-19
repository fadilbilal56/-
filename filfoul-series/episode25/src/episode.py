# Episode 25 «يوم الحصاد» — shot table and timeline.
# Same engine as Episode 1 (see episode01/src/episode.py for the beat format):
#   ('L', i) line i, ('W', s) hold, ('S', name, vol) sound, ('M', name) mark.
# Until the voices are recorded, vo_index.json holds estimated line lengths
# (file None): the animatic plays with subtitles, music and effects only.
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = {int(k): v for k, v in json.load(open(f'{ROOT}/src/vo_index.json')).items()}
LINES = json.load(open(f'{ROOT}/src/cast_lines.json'))['lines']
CHORUS = {34: 'all'}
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
# ---------------- Scene 1 — the task (golden fields) ----------------
dict(sc=1, bg='hills', zoom=(1.0, 1.05), music=('village_rast', 0.35),
     actors=[A('bunduq', 200, fx=[('hop', 'bun', 0.5)]), A('filfoul', 380, fx=[('hop', 'dash', 0.6), ('shiver', 'go', 1.5)]), A('lulu', 560),
             A('zaq', 900, y=300, hover=True, fx=[('nod', 'news', 4.0)]), A('kaka', 1120)],
     props=[P('fruit_tree', 1000, 640, 330, q=10), P('checklist', 0, 0, 0, on='lulu', items=['خطة', 'خريطة', 'جدول', 'جدول للجدول'], ticks=['plan+1.5', 'plan+3.0', 'plan+4.6', 'plan+6.8'], **{'from': 'plan', 'until': 'news'}),
            P('ticker', 0, 0, 0, ty=40, msg='فريق الأصدقاء يبدأ العمل...   •   بعد هذا الخبر...   •   وهذا الخبر...   •   ', **{'from': 'news', 'until': 'bun'})],
     beats=[('W', 0.6), ('S', 'sting_idea', 0.3), ('L', 0), ('W', 0.3), ('M', 'dash'), ('L', 1), ('W', 0.2), ('M', 'plan'), ('L', 2), ('S', 'sfx_laugh', 0.2), ('W', 0.3),
            ('M', 'news'), ('S', 'sting_news', 0.3), ('L', 3), ('W', 0.3), ('M', 'bun'), ('L', 4), ('W', 0.1), ('M', 'go'), ('L', 5), ('W', 0.6)]),

# ---------------- Title ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — everyone and their old habit ----------------
dict(sc=2, bg='hills', zoom=(1.04, 1.08), music=('chase_loop', 0.3),
     actors=[A('filfoul', 250, fx=[('run', 'f', 2.6, 250, 740), ('topple', 'f+3.0', 1.4, -14), ('nod', 'slow', 1.5)])],
     props=[P('fruit_tree', 1000, 640, 380, q=14), P('basket', 820, 665, 90, until='f+3.0'),
            P('poms', 840, 660, 0, pts=[(0, 0), (50, 4), (-40, 2), (90, -2), (20, -26)], **{'from': 'f+3.0'})],
     beats=[('W', 0.3), ('M', 'f'), ('L', 6), ('S', 'sfx_clatter', 0.35), ('W', 0.4), ('M', 'slow'), ('L', 7), ('W', 0.5)]),
dict(sc=2, bg='hills', zoom=(1.03, 1.06), music=('motif_lulu', 0.3),
     actors=[A('lulu', 380, fx=[('nod', 'plan', 4.0), ('hop', 'enough', 0.5)]), A('bunduq', 620, fx=[('hop', 'b', 0.5), ('droop', 'cut+1.0', 1.0)]),
             A('zaq', 860, y=300, hover=True, fx=[('nod', 'zn', 5.0)]), A('filfoul', 1080, fx=[('face', 0, 0)])],
     props=[P('checklist', 0, 0, 0, on='lulu', items=['الخطة ١', 'الخطة ٢', 'الخطة ...', 'الخطة ٢٧'], ticks=['plan+0.5', 'plan+1.2', 'plan+2.0', 'plan+2.8'], **{'from': 'plan', 'until': 'enough'}),
            P('ticker', 0, 0, 0, ty=40, msg='وفي الأخبار أيضاً...   •   غيمة تشبه فطيرة!   •   وفي...   •   ', **{'from': 'zn', 'until': 'zq'})],
     beats=[('W', 0.4), ('M', 'plan'), ('L', 8), ('W', 0.3), ('M', 'enough'), ('L', 9), ('W', 0.3), ('M', 'zn'), ('L', 10), ('W', 0.2), ('M', 'zq'), ('L', 11), ('S', 'sfx_laugh', 0.25), ('W', 0.3),
            ('M', 'b'), ('L', 12), ('W', 0.1), ('M', 'cut'), ('L', 13), ('S', 'sting_idea', 0.3), ('W', 0.4)]),

# ---------------- Scene 3 — the harvest machine ----------------
dict(sc=3, bg='hills', zoom=(1.0, 1.04), tint='sunset', music=('motif_zaqzouq', 0.3),
     actors=[A('bunduq', 140), A('filfoul', 300, fx=[('hop', 'run', 0.5)]), A('lulu', 470, fx=[('hop', 'run', 0.5)]), A('zaq', 1180, y=300, hover=True, fx=[('shiver', 'fly', 2.0)])],
     props=[P('fruit_tree', 1000, 640, 400, q=16, fx=[('shake', 'run', 12.0)]), P('harvest_machine', 720, 690, 220, fx=[('run', 'run', 0)]),
            P('pom_fly', 0, 0, 0, throws=[('run+0.6', 1.4, 720, 450, 1300, 300, 250), ('run+1.3', 1.4, 720, 450, -60, 260, 300), ('fly+0.2', 1.2, 720, 450, 1350, 120, 260),
                                          ('fly+1.0', 1.2, 720, 450, 200, -80, 200), ('fly+1.8', 1.3, 720, 450, 1100, -60, 240), ('fly+2.6', 1.2, 720, 450, 400, -80, 260)])],
     beats=[('W', 0.4), ('L', 14), ('W', 0.3), ('L', 15), ('M', 'run'), ('S', 'sfx_whirr', 0.4), ('W', 1.4), ('M', 'fly'), ('L', 16), ('S', 'sfx_pop', 0.3), ('W', 0.2), ('L', 17), ('W', 0.4)]),
dict(sc=3, bg='hills', zoom=(1.02, 1.05), tint='dusk', music=('chase_loop', 0.35),
     actors=[A('filfoul', 300, fx=[('hop', 'c+1.7', 0.5), ('hop', 'g+1.0', 0.6)]), A('lulu', 560, fx=[('hop', 'c+0.1', 0.5)]), A('bunduq', 860, fx=[('hop', 'c+0.9', 0.5)]),
             A('zaq', 760, y=330, hover=True, fx=[('topple', 'z+0.9', 0.8, 14), ('topple', 'z+2.0', 0.8, -14)])],
     props=[P('harvest_machine', 1050, 690, 200, fx=[('run', 0, 0)]), P('basket', 600, 690, 70), P('basket', 900, 690, 60),
            P('pom_fly', 0, 0, 0, throws=[('c+0.0', 0.9, 1050, 470, 560, 440, 200), ('c+0.8', 0.9, 1050, 470, 860, 500, 180), ('c+1.6', 0.9, 1050, 470, 300, 430, 220),
                                          ('z+0.2', 0.8, 1050, 470, 760, 340, 150), ('z+1.3', 0.8, 1050, 470, 760, 230, 150), ('z+2.5', 0.8, 1050, 470, 760, 220, 120),
                                          ('g+0.3', 1.1, 1050, 470, 300, 380, 280)]),
            P('poms', 300, 392, 0, pts=[(0, 0)], **{'from': 'g+1.4'})],
     beats=[('W', 0.3), ('M', 'c'), ('L', 18), ('S', 'sfx_pop', 0.3), ('W', 0.4), ('M', 'z'), ('L', 19), ('S', 'sfx_laugh_all', 0.3), ('W', 0.2), ('M', 'g'), ('W', 1.4), ('S', 'sfx_bell', 0.4), ('L', 20),
            ('S', 'sfx_applause', 0.4), ('W', 0.8)]),

# ---------------- Scene 4 — the "oops" moment ----------------
dict(sc=4, bg='hills', zoom=(1.05, 1.1), tint='dusk', music=('oops_nahawand', 0.25),
     actors=[A('lulu', 380), A('filfoul', 560, fx=[('face', 'see', 0)]), A('zaq', 740, y=330, hover=True), A('bunduq', 960, fx=[('droop', 0, 1.0), ('hop', 'big', 0.6)])],
     props=[P('basket', 230, 690, 80, fill=0.12)],
     beats=[('W', 0.6), ('L', 21), ('W', 0.4), ('M', 'see'), ('L', 22), ('W', 0.3), ('L', 23), ('W', 0.3), ('L', 24), ('W', 0.6), ('M', 'big'), ('S', 'sting_idea', 0.3), ('L', 25), ('W', 0.8)]),

# ---------------- Scene 5 — Bunduq in front ----------------
dict(sc=5, bg='hills', zoom=(1.0, 1.04), tint='dusk', music=('motif_bunduq', 0.35),
     actors=[A('bunduq', 200, fx=[('step', 'go', 7.0, 200, 820)]), A('filfoul', -60, fx=[('step', 'go', 7.0, -60, 600)]), A('lulu', -240, fx=[('step', 'go', 7.0, -240, 430)]),
             A('zaq', -100, y=300, hover=True, fx=[('flyto', 'go', 7.0, -100, 300, 700, 300)])],
     props=[],
     beats=[('W', 0.4), ('L', 26), ('M', 'go'), ('W', 1.5), ('L', 27), ('S', 'sfx_laugh', 0.25), ('W', 2.0)]),
dict(sc=5, bg='hills', zoom=(1.02, 1.06), tint='dusk', music=('village_rast', 0.3),
     actors=[A('lulu', 200), A('filfoul', 360, fx=[('hop', 'shk+0.5', 0.6)]), A('bunduq', 540, fx=[('hop', 'here', 0.5), ('hop', 'give+0.2', 0.4), ('hop', 'give+1.6', 0.4)]),
             A('zaq', 560, y=260, hover=True), A('nanaa', 1010, fx=[('walk', 'shk', 1.6, 1400, 1010)]), A('kaka', 1170, fx=[('walk', 'shk', 1.8, 1500, 1170)])],
     props=[P('fruit_tree', 770, 640, 520, fruit='nut', q=20, fx=[('shake', 'shk', 1.5)]), P('basket', 420, 690, 80, fx=[('fill', 'shk+0.5', 1.5, 0.1, 1.0)]),
            P('walnut', 0, 0, 36, appear=True, vanish=True, fx=[('fly', 'give+0.3', 1.0, 560, 520, 1150, 450)]),
            P('walnut', 0, 0, 36, appear=True, vanish=True, fx=[('fly', 'give+1.6', 1.0, 560, 520, 1000, 470)]),
            P('walnut', 0, 0, 36, appear=True, vanish=True, fx=[('fly', 'give+3.0', 0.9, 560, 520, 360, 470)]),
            P('walnut', 0, 0, 36, appear=True, vanish=True, fx=[('fly', 'give+3.2', 0.9, 560, 520, 200, 480)])],
     beats=[('W', 0.4), ('M', 'here'), ('L', 28), ('W', 0.2), ('M', 'shk'), ('S', 'sfx_clatter', 0.35), ('W', 1.8), ('L', 29), ('W', 0.3), ('M', 'give'), ('L', 30), ('S', 'sfx_applause', 0.35), ('W', 0.8)]),

# ---------------- Scene 6 — the story tree ----------------
dict(sc=6, bg='tree', zoom=(1.05, 1.1), tint='sunset', music=('grandma_bayati', 0.3),
     actors=[A('nanaa', 260), A('lulu', 420), A('bunduq', 590, fx=[('hop', 'wise', 0.6)]), A('filfoul', 760), A('zaq', 920, y=320, hover=True), A('kaka', 1110)],
     props=[], beats=[('W', 0.5), ('L', 31), ('W', 0.3), ('M', 'wise'), ('L', 32), ('S', 'sfx_laugh_nanaa', 0.3), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.2, 1.3), pan=(-200, -120), tint='sunset', music=('theme_short', 0.35),
     actors=[], props=[P('golden_wheat_leaf', 560, 300, 170, fx=[('leaf_grow', 0.3, 1.5)])],
     beats=[('S', 'sfx_shimmer', 0.8), ('W', 2.2), ('L', 33), ('W', 0.6)]),
dict(sc=7, bg='tree', zoom=(1.05, 1.1), tint='sunset',
     actors=[A('lulu', 420, fx=[('hop', 'ha', 0.6)]), A('bunduq', 590), A('filfoul', 760), A('zaq', 920, y=320, hover=True), A('nanaa', 260), A('kaka', 1110)],
     props=[], beats=[('W', 0.3), ('M', 'ha'), ('L', 34), ('S', 'sfx_applause', 0.4), ('W', 1.0)]),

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
