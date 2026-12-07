# Episode 1 «الورقة الأولى» — shot table and timeline.
# Every shot lists its background, actors, props and "beats".  Beats are played
# in order and give the shot its length:
#   ('L', i)          line i of the script (voice clip), then a short gap
#   ('W', s)          hold s seconds
#   ('S', name, vol)  sound effect / sting at this moment (no advance)
#   ('M', name)       remember this moment as a named mark (for animation)
# Actors and props animate against those marks.  render.py draws the frames,
# mix.py builds the sound from the same timeline.
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = {int(k): v for k, v in json.load(open(f'{ROOT}/src/vo_index.json')).items()}
LINES = json.load(open(f'{ROOT}/src/cast_lines.json'))['lines']
CHORUS = {15: 'filfoul lulu bunduq', 23: 'all', 76: 'all', 77: 'all'}
GAP = 0.38

NAMES = {'filfoul': 'فلفول', 'lulu': 'لولو', 'bunduq': 'بندق', 'zaq': 'زقزوق',
         'kaka': 'العم كعكة', 'nanaa': 'الجدة نعناعة', 'saeed': 'العم سعيد'}
COLORS = {'filfoul': (220, 40, 40), 'lulu': (20, 150, 140), 'bunduq': (150, 90, 30),
          'zaq': (30, 110, 220), 'kaka': (110, 70, 40), 'nanaa': (120, 90, 170), 'all': (200, 120, 20)}

# actor helper: name, x, height, extra options
def A(n, x, h=None, y=690, **kw):
    H = {'filfoul': 330, 'lulu': 330, 'bunduq': 250, 'zaq': 150, 'kaka': 470,
         'nanaa': 360, 'saeed': 380}
    d = dict(n=n, x=x, y=y, h=h or H[n]); d.update(kw); return d

def P(n, x, y, h, **kw):
    d = dict(n=n, x=x, y=y, h=h); d.update(kw); return d

SHOTS = [
# ---------------- Scene 1 — cold open, courtyard ----------------
dict(sc=1, bg='courtyard', zoom=(1.0, 1.08), music=('village_rast', 0.45),
     actors=[A('bunduq', 400, 120, y=262, sleep=True, perch=True)],
     props=[], beats=[('S', 'sfx_snore', 0.5), ('W', 2.6)]),
dict(sc=1, bg='courtyard', zoom=(1.25, 1.35), pan=(-160, -40),
     actors=[A('filfoul', 600, 420, y=760, fx=[('lean', 0, 2.0)])],
     props=[P('calendar', 860, 430, 240)],
     beats=[('W', 0.6), ('L', 0), ('M', 'shout'), ('S', 'sfx_boing', 0.9), ('W', 0.5)]),
dict(sc=1, bg='courtyard', zoom=(1.1, 1.14), pan=(-120, -20),
     actors=[A('bunduq', 400, 210, y=640, fx=[('fall', 0.2, 0.9, 300, 640)], sleep=True)],
     props=[], beats=[('W', 1.0), ('S', 'sfx_pop', 0.8), ('W', 0.9), ('L', 1), ('W', 1.0)]),

# ---------------- Title (0:30–0:50) ----------------
dict(sc=0, bg='title', music=('theme_short', 0.9), actors=[], props=[], beats=[('W', 20.0)]),

# ---------------- Scene 2 — the Filfoul idea ----------------
dict(sc=2, bg='courtyard', zoom=(1.0, 1.05), music=('village_rast', 0.4),
     actors=[A('filfoul', 640, fx=[('pace', 0, 6.5, 360, 900)])],
     props=[], beats=[('W', 0.4), ('L', 2), ('M', 'idea'), ('S', 'sting_idea', 0.8), ('S', 'sfx_boing', 0.8), ('L', 3)]),
dict(sc=2, bg='courtyard', zoom=(1.04, 1.08),
     actors=[A('filfoul', 420), A('lulu', 930, 280, y=470, fx=[('enter_up', 0, 0.6)])],
     props=[P('wall', 930, 470, 0)],
     beats=[('W', 0.6), ('L', 4), ('L', 5), ('L', 6), ('S', 'sting_calc', 0.8), ('W', 1.5), ('L', 7),
            ('L', 8), ('L', 9), ('L', 10)]),
dict(sc=2, bg='courtyard', zoom=(1.15, 1.2), pan=(-200, 30),
     actors=[A('bunduq', 520, 280, sleep_until='wake', fx=[('hop', 'wake', 0.5)])],
     props=[], beats=[('S', 'sting_hunger', 0.8), ('W', 1.2), ('M', 'wake'), ('L', 11)]),
dict(sc=2, bg='courtyard', zoom=(1.0, 1.04),
     actors=[A('filfoul', 360), A('bunduq', 640, 250), A('lulu', 900)],
     props=[], beats=[('L', 12), ('L', 13)]),
dict(sc=2, bg='courtyard', zoom=(1.02, 1.06),
     actors=[A('filfoul', 330), A('bunduq', 560, 250), A('lulu', 790),
             A('zaq', 1300, y=360, fx=[('fly_in', 0, 0.8, 1300, 1000)], hover=True)],
     props=[], beats=[('S', 'sting_news', 0.9), ('S', 'sfx_flutter', 0.8), ('W', 0.9), ('L', 14), ('W', 0.4),
                      ('L', 15), ('S', 'sfx_boing', 0.6), ('W', 0.3), ('L', 16), ('L', 17)]),
dict(sc=2, bg='courtyard', zoom=(1.0, 1.03),
     actors=[A('filfoul', 380, fx=[('run', 0.2, 1.4, 380, 1500)]),
             A('zaq', 380, y=370, fx=[('run', 0.2, 1.4, 380, 1500)], hover=True),
             A('lulu', 600, fx=[('run', 0.6, 1.8, 600, 1500)]),
             A('bunduq', 820, 250, fx=[('run', 1.0, 9.0, 820, 1500)])],
     props=[], beats=[('W', 1.6), ('L', 18), ('W', 0.6)]),

# ---------------- Scene 3 — the recipe ----------------
dict(sc=3, bg='bakery', zoom=(1.0, 1.06), music=('village_rast', 0.35),
     actors=[A('kaka', 760), A('filfoul', 330), A('lulu', 500)],
     props=[P('board', 1000, 330, 230, fx=[('pop_in', 'board', 0.5)])],
     beats=[('L', 19), ('M', 'board'), ('W', 0.4), ('L', 20)]),
dict(sc=3, bg='bakery', zoom=(1.3, 1.4), pan=(60, -20),
     actors=[A('kaka', 640, 600, y=820)],
     props=[P('yeast_jar', 820, 560, 210, fx=[('jiggle', 0, 99)])],
     beats=[('S', 'sfx_dough_bubbles', 0.4), ('W', 2.2)]),
dict(sc=3, bg='bakery', zoom=(1.0, 1.04),
     actors=[A('kaka', 800), A('filfoul', 330), A('lulu', 520),
             A('bunduq', 1180, 250, fx=[('enter_right', 0, 1.0, 1400, 1120)])],
     props=[P('board', 1000, 330, 230)],
     beats=[('W', 0.6), ('L', 21), ('L', 22), ('M', 'leave')]),
dict(sc=3, bg='bakery', zoom=(1.0, 1.02),
     actors=[A('filfoul', 300), A('lulu', 500), A('bunduq', 700, 250), A('zaq', 880, y=430, hover=True),
             A('kaka', 1050, fx=[('run', 1.6, 1.6, 1050, 1500)])],
     props=[P('board', 1000, 330, 230)],
     beats=[('L', 23), ('W', 0.8), ('S', 'sfx_bell', 0.7), ('W', 1.4)]),
dict(sc=3, bg='bakery', zoom=(1.08, 1.12),
     actors=[A('lulu', 900, fx=[('goggles', 0.3)]), A('filfoul', 420), A('bunduq', 610, 250, fx=[('white', 'flour', 0.3)])],
     props=[P('dough_bowl', 470, 690, 170), P('board', 1060, 300, 220)],
     beats=[('W', 0.4), ('S', 'sfx_click', 0.8), ('L', 24), ('M', 'flour'), ('S', 'sfx_poof', 0.9), ('W', 1.0), ('L', 25)]),
dict(sc=3, bg='bakery', zoom=(1.05, 1.15),
     actors=[A('lulu', 980), A('filfoul', 420, fx=[('tip', 'tip', 1.2)])],
     props=[P('dough_bowl', 520, 690, 170), P('board', 1100, 300, 220),
            P('yeast_jar', 330, 470, 110, fx=[('follow_tip', 'tip')])],
     beats=[('L', 26), ('L', 27), ('M', 'tip'), ('S', 'sfx_shimmer', 0.8), ('W', 1.2)]),
dict(sc=3, bg='bakery', zoom=(1.02, 1.06),
     actors=[A('lulu', 900, fx=[('hop', 0, 0.4)]), A('filfoul', 420)],
     props=[P('dough_bowl', 640, 690, 170, fx=[('bubble', 'blop', 0.6)])],
     beats=[('L', 28), ('L', 29), ('L', 30), ('L', 31), ('S', 'sting_oops', 0.5), ('W', 1.0), ('M', 'blop'),
            ('S', 'sfx_pop', 0.8), ('W', 1.6)]),

# ---------------- Scene 4 — the plan, Bunduq on guard ----------------
dict(sc=4, bg='bakery', zoom=(1.0, 1.05), music=('motif_lulu', 0.35),
     actors=[A('lulu', 640), A('zaq', 340, y=420, hover=True), A('filfoul', 900), A('bunduq', 1110, 250)],
     props=[P('dough_bowl', 220, 690, 150, dome=1.1)],
     beats=[('L', 32), ('L', 33), ('L', 34), ('L', 35), ('L', 36), ('L', 37), ('L', 38), ('L', 39)]),
dict(sc=4, bg='bakery', zoom=(1.12, 1.18), music=('stop', 0),
     actors=[A('bunduq', 820, 260)],
     props=[P('dough_bowl', 470, 690, 200, fx=[('dome', 0.5, 4.0, 1.05, 1.4)])],
     beats=[('S', 'sfx_clock', 0.6), ('W', 3.5), ('L', 40), ('S', 'sfx_pop', 0.8), ('W', 0.6), ('L', 41), ('M', 'poke'),
            ('S', 'sfx_squeak', 0.8), ('W', 1.8)]),
dict(sc=4, bg='bakery', zoom=(1.35, 1.4), pan=(-60, 40),
     actors=[A('bunduq', 640, 320, stuck=True)],
     props=[], beats=[('W', 1.0), ('L', 42), ('W', 1.2)]),

# ---------------- Scene 5 — garden, road, the dough grows ----------------
dict(sc=5, bg='garden', zoom=(1.0, 1.06), music=('motif_filfoul', 0.45),
     actors=[A('filfoul', 440, fx=[('pace', 0, 6, 330, 620)]), A('lulu', 880)],
     props=[P('flowers', 0, 0, 0)], beats=[('W', 7.0)]),
dict(sc=5, bg='alley', zoom=(1.0, 1.05), music=('motif_zaqzouq', 0.4),
     actors=[A('nanaa', 520, fx=[('walk', 0, 99, 360, 760)]), A('zaq', 760, y=330, hover=True, fx=[('walk', 0, 99, 600, 980)])],
     props=[], beats=[('L', 43), ('L', 44), ('L', 45), ('L', 46), ('W', 0.5), ('M', 'spot'), ('S', 'sfx_boing', 0.7), ('W', 1.0)]),
dict(sc=5, bg='square', zoom=(1.6, 1.75), pan=(300, -120),
     actors=[], props=[P('window_dough', 640, 360, 0, fx=[('press', 0, 3)])],
     beats=[('S', 'sfx_dough_bubbles', 0.6), ('W', 2.6)]),
dict(sc=5, bg='bakery', zoom=(1.0, 1.04), music=('chase_loop', 0.3),
     actors=[A('filfoul', 1150, fx=[('enter_right', 0, 0.6, 1400, 1120)]),
             A('bunduq', 620, 230, y=360, stuck_mass=True)],
     props=[P('dough_ball', 620, 720, 560, fx=[('breathe', 0, 99)])],
     beats=[('W', 0.8), ('S', 'sfx_dough_bubbles', 0.6), ('L', 47), ('L', 48)]),
dict(sc=5, bg='bakery', zoom=(1.0, 1.03),
     actors=[A('filfoul', 900, fx=[('push', 0.2, 1.6), ('white', 'bounce', 0.2)]),
             A('bunduq', 560, 230, y=360, stuck_mass=True)],
     props=[P('dough_ball', 560, 720, 580, fx=[('breathe', 0, 99)])],
     beats=[('W', 1.4), ('M', 'bounce'), ('S', 'sfx_boing', 0.9), ('S', 'sfx_poof', 0.8), ('W', 1.0), ('L', 49),
            ('S', 'sting_idea', 0.7), ('W', 0.4)]),
dict(sc=5, bg='bakery', zoom=(1.0, 1.04),
     actors=[A('filfoul', 640, 300, fx=[('rise', 0.5, 2.6, 690, 300), ('white', 0, 0.01)])],
     props=[P('dough_ball', 640, 720, 300, fx=[('grow', 0.5, 2.6, 300, 690)])],
     beats=[('S', 'sfx_dough_bubbles', 0.6), ('W', 2.8), ('L', 50), ('W', 0.4)]),
dict(sc=5, bg='bakery', zoom=(1.0, 1.03),
     actors=[A('lulu', 1100, fx=[('enter_right', 0, 0.6, 1400, 1080), ('goggles', 0.8), ('goggles', 1.4), ('goggles', 2.0)])],
     props=[P('dough_ball', 520, 720, 700, fx=[('breathe', 0, 99)])],
     beats=[('W', 0.8), ('S', 'sfx_click', 0.7), ('W', 0.6), ('S', 'sfx_click', 0.7), ('W', 0.6), ('S', 'sfx_click', 0.7), ('W', 0.4), ('L', 51)]),
dict(sc=5, bg='square', zoom=(1.0, 1.05), music=('stop', 0),
     actors=[A('zaq', 900, 170, y=300, hover=True)], props=[P('ticker', 0, 0, 0)],
     beats=[('S', 'sfx_bell3', 0.8), ('S', 'sting_news', 0.9), ('W', 1.2), ('L', 52), ('W', 0.8)]),

# ---------------- Scene 6 — the chase in the square ----------------
dict(sc=6, bg='square', zoom=(1.0, 1.04), music=('chase_loop', 0.55),
     actors=[A('bunduq', 1100, 150, y=360, fx=[('roll_with', 0, 'ball')])],
     props=[P('dough_ball', 1100, 690, 330, fx=[('roll', 0.3, 7.0, 1180, 880)])],
     beats=[('S', 'sfx_pop', 1.0), ('W', 1.4), ('L', 53), ('W', 2.0)]),
dict(sc=6, bg='square', zoom=(1.05, 1.08),
     actors=[A('filfoul', 1300, fx=[('run', 0, 1.6, 1300, 300), ('run', 1.8, 1.0, 300, 760)]),
             A('bunduq', 900, 150, y=360, fx=[('roll_with', 0, 'ball')])],
     props=[P('dough_ball', 900, 690, 330, fx=[('roll', 0, 9.0, 880, 720)])],
     beats=[('W', 2.9), ('L', 54), ('S', 'sfx_skid', 0.8), ('W', 1.4)]),
dict(sc=6, bg='square', zoom=(1.0, 1.03),
     actors=[A('lulu', 380, y=600, fx=[('hop', 0, 0.4)]), A('saeed', 160, fx=[('hand_awning', 'saeed', 1.0)])],
     props=[P('awning_stall', 160, 520, 0)],
     beats=[('W', 0.3), ('L', 55), ('S', 'sting_calc', 0.8), ('W', 1.4), ('L', 56), ('M', 'saeed'), ('W', 1.4)]),
dict(sc=6, bg='square', zoom=(1.0, 1.06),
     actors=[A('lulu', 520, y=640), A('filfoul', 760, y=640),
             A('bunduq', 1150, 150, y=360, fx=[('roll_with', 0, 'ball')])],
     props=[P('awning', 640, 250, 0), P('dough_ball', 1150, 690, 330, fx=[('roll', 0, 4.0, 1150, 860), ('squash', 4.0, 0.6)])],
     beats=[('W', 4.0), ('S', 'sfx_squish', 0.9), ('W', 1.0), ('S', 'sfx_drip', 0.7), ('W', 1.4), ('S', 'sfx_applause', 0.7), ('W', 2.2)]),
dict(sc=6, bg='square', zoom=(1.0, 1.04), music=('stop', 0),
     actors=[A('nanaa', 1180, fx=[('enter_right', 0, 1.2, 1400, 1120)]), A('filfoul', 700, fx=[('white', 0, 0.01)]),
             A('bunduq', 400, 150, y=360)],
     props=[P('dough_ball', 400, 690, 330)],
     beats=[('W', 1.6), ('L', 57), ('W', 0.8)]),

# ---------------- Scene 7 — the "oops" moment ----------------
dict(sc=7, bg='square', zoom=(1.1, 1.18), tint='soft', music=('oops_nahawand', 0.5),
     actors=[A('filfoul', 520, 380, fx=[('white', 0, 0.01)]), A('zaq', 620, 110, y=430, hover=True), A('nanaa', 960, 400)],
     props=[], beats=[('W', 0.5), ('L', 58), ('W', 0.6), ('S', 'sting_oops', 0.8), ('W', 1.0), ('L', 59), ('W', 1.2)]),
dict(sc=7, bg='square', zoom=(1.3, 1.36), pan=(0, 40), tint='soft',
     actors=[A('filfoul', 540, 460, y=780, fx=[('white', 0, 0.01)]), A('nanaa', 820, 520, y=800, fx=[('kneel', 0, 1.2)])],
     props=[], beats=[('W', 1.2), ('L', 60), ('S', 'sfx_piano', 0.5), ('W', 2.0)]),

# ---------------- Scene 8 — the fix ----------------
dict(sc=8, bg='square', zoom=(1.0, 1.05), music=('village_rast', 0.5),
     actors=[A('filfoul', 420, fx=[('hop', 0, 0.5), ('white', 0, 0.01)]), A('lulu', 640), A('zaq', 860, y=330, hover=True, fx=[('zigzag', 4.0, 5.0)]),
             A('nanaa', 1080)],
     props=[], beats=[('S', 'sfx_boing', 0.8), ('S', 'sting_idea', 0.8), ('W', 0.6), ('L', 61), ('L', 62), ('L', 63), ('L', 64)]),
dict(sc=8, bg='square', zoom=(1.0, 1.08), montage=True, music=('theme_short', 0.6),
     actors=[A('lulu', 280), A('filfoul', 520, fx=[('pace', 0, 6, 460, 900)]), A('bunduq', 1060, 250)],
     props=[P('pies', 640, 600, 0, fx=[('pies_grow', 0, 10)])],
     beats=[('W', 10.0)]),
dict(sc=8, bg='bakery', zoom=(1.05, 1.12),
     actors=[A('kaka', 900, fx=[('shuttle', 0, 8)]), A('filfoul', 260), A('lulu', 430)],
     props=[P('chalk_line', 640, 680, 0), P('pies', 980, 330, 0, tray=True)],
     beats=[('W', 2.0), ('S', 'sfx_laugh', 0.4), ('W', 2.0), ('L', 65), ('L', 66), ('W', 0.6)]),
dict(sc=8, bg='square', zoom=(1.0, 1.06), tint='dusk', music=('stop', 0),
     actors=[A('filfoul', 300), A('lulu', 470), A('bunduq', 640, 230), A('zaq', 780, y=380, hover=True),
             A('nanaa', 940), A('kaka', 1130)],
     props=[P('lanterns', 0, 0, 0), P('table', 640, 690, 0)],
     beats=[('M', 'song'), ('W', 13.5), ('S', 'sfx_laugh_nanaa', 0.6), ('W', 1.5)]),

# ---------------- Scene 9 — the story tree ----------------
dict(sc=9, bg='tree', zoom=(1.0, 1.06), music=('grandma_bayati', 0.4),
     actors=[A('nanaa', 300), A('lulu', 520), A('filfoul', 700), A('bunduq', 880, 240), A('zaq', 1040, y=420, hover=True)],
     props=[], beats=[('W', 0.6), ('L', 68), ('L', 69), ('L', 70), ('W', 0.4)]),
dict(sc=9, bg='tree', zoom=(1.2, 1.32), pan=(0, -80), music=('stop', 0),
     actors=[], props=[P('golden_leaf', 640, 330, 220, fx=[('leaf_grow', 0.8, 3.0)])],
     beats=[('S', 'sfx_hum', 0.5), ('W', 0.8), ('S', 'sting_story', 0.9), ('W', 3.4)]),
dict(sc=9, bg='tree', zoom=(1.04, 1.08), music=('grandma_bayati', 0.35),
     actors=[A('lulu', 380), A('filfoul', 560), A('bunduq', 730, 240), A('zaq', 900, y=360, hover=True), A('nanaa', 1080)],
     props=[P('golden_leaf', 640, 200, 110, fx=[('glow', 0, 99)])],
     beats=[('L', 71), ('L', 72), ('S', 'sfx_laugh_all', 0.5), ('W', 1.2), ('L', 73), ('L', 74), ('W', 0.4),
            ('L', 75), ('L', 76), ('W', 0.8)]),
dict(sc=10, bg='tree', zoom=(1.0, 1.1), tint='sunset', music=('theme_short', 0.5),
     actors=[A('lulu', 400), A('filfoul', 560), A('bunduq', 730, 240), A('zaq', 880, y=380, hover=True)],
     props=[P('golden_leaf', 640, 200, 110, fx=[('glow', 0, 99)])],
     beats=[('W', 0.6), ('L', 77), ('S', 'sting_story', 0.8), ('W', 1.4)]),
dict(sc=11, bg='end', actors=[], props=[], beats=[('W', 6.0)]),
]

SONG = ['يا نعناعة يا نعناعة...', 'ضحكتكِ أحلى ساعة!', 'كل سنة وأنتِ بخير...', 'والفطائر للجماعة!']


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
    for s in tl['shots']:
        print(f"{s['k']:2d} sc{s['sc']:<2d} {s['bg']:9s} {s['t0']:7.2f} +{s['dur']:5.2f}")
    print('total %.1f s = %d:%02d' % (tl['total'], tl['total'] // 60, tl['total'] % 60))
