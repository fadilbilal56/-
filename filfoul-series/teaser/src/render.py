# Teaser renderer: «تعرّفوا على أبطال عجيبان» — 1280x720 @30fps
# Characters are still images animated with motion (enter, bounce, talk-bob, squash & stretch).
import math, sys, subprocess, os
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda p: os.path.join(ROOT, 'assets', p)
W, H, FPS = 1280, 720, 30
DUR = 38.5
FT = A('fonts/Lalezar.ttf'); FB = A('fonts/CairoBold.ttf')

def font(path, size, _c={}):
    k = (path, size)
    if k not in _c: _c[k] = ImageFont.truetype(path, size)
    return _c[k]

def load_char(name, h):
    im = Image.open(A(f'cut_{name}.png')).convert('RGBA')
    im = im.crop(im.getbbox())
    r = h / im.height
    return im.resize((int(im.width * r), h), Image.LANCZOS)

BG_ALLEY = Image.open(A('bg_alley.png')).convert('RGB')
BG_TREE = Image.open(A('bg_tree.png')).convert('RGB')
CH = {
    'filfoul': load_char('filfoul', 540), 'lulu': load_char('lulu', 540),
    'bunduq': load_char('bunduq', 470), 'zaqzouq': load_char('zaqzouq', 430),
}
SMALL = {'filfoul': load_char('filfoul', 330), 'lulu': load_char('lulu', 330),
         'bunduq': load_char('bunduq', 290), 'zaqzouq': load_char('zaqzouq', 220)}

# ---------- easing ----------
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease_out_back(x):
    x = clamp(x); c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def ease_in_out(x): x = clamp(x); return x * x * (3 - 2 * x)
def ease_in(x): x = clamp(x); return x ** 3

# ---------- drawing helpers ----------
def bg_frame(bg, t, t0, dur, z0=1.0, z1=1.08, pan=(0, 0)):
    p = clamp((t - t0) / dur)
    z = z0 + (z1 - z0) * p
    w, h = int(W * z), int(H * z)
    im = bg.resize((w, h), Image.BILINEAR)
    ox = (w - W) // 2 + int(pan[0] * p); oy = (h - H) // 2 + int(pan[1] * p)
    return im.crop((ox, oy, ox + W, oy + H))

def vignette_layer():
    v = Image.new('L', (W, H), 0); d = ImageDraw.Draw(v)
    d.ellipse((-200, -150, W + 200, H + 150), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(120))
    dark = Image.new('RGBA', (W, H), (30, 10, 40, 150)); dark.putalpha(Image.eval(v, lambda a: int((255 - a) * 0.55)))
    return dark
VIG = vignette_layer()

def shadow(frame, cx, y, w, alpha):
    s = Image.new('RGBA', (int(w * 1.4), int(w * 0.3)), (0, 0, 0, 0))
    ImageDraw.Draw(s).ellipse((0, 0, s.width, s.height), fill=(40, 15, 10, int(110 * alpha)))
    s = s.filter(ImageFilter.GaussianBlur(10))
    frame.alpha_composite(s, (int(cx - s.width / 2), int(y - s.height / 2)))

def paste_char(frame, im, cx, by, sx=1.0, sy=1.0, rot=0.0, alpha=1.0, shadow_on=True):
    w, h = max(1, int(im.width * sx)), max(1, int(im.height * sy))
    c = im.resize((w, h), Image.BILINEAR)
    if rot: c = c.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1: c.putalpha(Image.eval(c.getchannel('A'), lambda a: int(a * alpha)))
    if shadow_on: shadow(frame, cx, by - 6, im.width * 0.55, alpha)
    frame.alpha_composite(c, (int(cx - c.width / 2), int(by - c.height)))

def text(frame, s, x, y, path, size, fill, stroke=6, sc=(60, 20, 40), scale=1.0, alpha=1.0, anchor='mm'):
    if scale <= 0.01 or alpha <= 0.01: return
    f = font(path, max(8, int(size * scale)))
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    d.text((x, y), s, font=f, fill=fill, anchor=anchor, direction='rtl', language='ar',
           stroke_width=max(1, int(stroke * scale)), stroke_fill=sc)
    if alpha < 1: layer.putalpha(Image.eval(layer.getchannel('A'), lambda a: int(a * alpha)))
    frame.alpha_composite(layer)

def pill(frame, x, y, w, h, color, scale=1.0):
    if scale <= 0.01: return
    w2, h2 = int(w * scale), int(h * scale)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    d.rounded_rectangle((x - w2 // 2 + 6, y - h2 // 2 + 8, x + w2 // 2 + 6, y + h2 // 2 + 8), radius=h2 // 2, fill=(40, 10, 30, 110))
    d.rounded_rectangle((x - w2 // 2, y - h2 // 2, x + w2 // 2, y + h2 // 2), radius=h2 // 2, fill=color, outline=(255, 255, 255), width=max(1, int(5 * scale)))
    frame.alpha_composite(layer)

def star(d, x, y, r, col):
    pts = []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5; rr = r if k % 2 == 0 else r * 0.42
        pts.append((x + rr * math.cos(a), y - rr * math.sin(a)))
    d.polygon(pts, fill=col)

def sparkles(frame, t, t0, cx, cy, n=14, spread=170, col=(255, 222, 90), seed=1, life=1.6):
    p = (t - t0) / life
    if p < 0 or p > 1: return
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    for k in range(n):
        a = (k / n) * 2 * math.pi + seed
        dist = spread * ease_in_out(p) * (0.6 + 0.4 * math.sin(k * 7.3 + seed))
        r = 14 * (1 - p) * (0.6 + 0.4 * math.cos(k * 3.1))
        star(d, cx + dist * math.cos(a), cy + dist * math.sin(a) - 30 * p, max(1, r), col + (int(255 * (1 - p * 0.7)),))
    frame.alpha_composite(layer)

def drift_motes(frame, t, n=40, seed=3):
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    for k in range(n):
        x = (k * 97.3 + seed * 31) % W + 20 * math.sin(t * 0.7 + k)
        y = H - ((t * (14 + k % 7 * 4) + k * 53) % (H + 40))
        r = 2 + (k % 3)
        a = int(140 + 100 * math.sin(t * 2 + k))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 225, 140, max(0, min(255, a))))
    frame.alpha_composite(layer.filter(ImageFilter.GaussianBlur(1)))

# ---------- timeline ----------
VO = [  # (start, dur) — must match build.sh
    (0.8, 4.28), (7.0, 1.88), (12.0, 2.59), (17.0, 3.24), (22.3, 2.59), (30.0, 7.39)]
def talking(t, i):
    s, d = VO[i]; return s <= t <= s + d

def hero_scene(frame, t, t0, t1, name, label, color, line, side, vo_i, extra=None):
    """One character intro: enters, bounces, talks, exits."""
    lt = t - t0
    im = CH[name]
    home_x = 420 if side == 'left' else 860
    card_x = 900 if side == 'left' else 400
    enter = ease_out_back(lt / 0.7)
    start_x = -350 if side == 'left' else W + 350
    x = start_x + (home_x - start_x) * enter
    exit_p = ease_in((t - (t1 - 0.45)) / 0.45)
    x += (-(W) if side == 'left' else W) * exit_p
    by = 690
    hop = abs(math.sin(lt * 9)) * 40 * clamp(1 - lt / 0.9)
    breathe = 1 + 0.012 * math.sin(lt * 3.2)
    sx = sy = breathe
    rot = 0
    if talking(t, vo_i):
        k = math.sin((t - VO[vo_i][0]) * 2 * math.pi * 3.3)
        sy *= 1 + 0.035 * k; sx *= 1 - 0.022 * k; rot = 1.5 * math.sin(t * 5)
    land = lt - 0.7
    if 0 < land < 0.25:  # squash on landing
        q = math.sin(land / 0.25 * math.pi); sy *= 1 - 0.07 * q; sx *= 1 + 0.06 * q
    paste_char(frame, im, x, by - hop, sx, sy, rot)
    # name card + line
    cs = ease_out_back((lt - 0.55) / 0.5) * (1 - ease_in((t - (t1 - 0.5)) / 0.35))
    pill(frame, card_x, 250, 360, 120, color, cs)
    text(frame, label, card_x, 244, FT, 92, (255, 255, 255), stroke=5, sc=(70, 20, 50), scale=cs)
    ls = ease_out_back((t - VO[vo_i][0] + 0.1) / 0.4) * (1 - ease_in((t - (t1 - 0.5)) / 0.35))
    text(frame, line, card_x, 380, FB, 50, (255, 248, 220), stroke=6, sc=(60, 20, 40), scale=ls)
    if extra: extra(frame, t, lt, x, by)

def ex_filfoul(frame, t, lt, x, by):
    s = VO[1][0]
    sparkles(frame, t, s + 0.5, x + 40, by - 560, n=16, spread=190, seed=0.5)
    if s + 0.4 < t < s + 3.0:
        p = ease_out_back((t - s - 0.4) / 0.4)
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        cx, cy = x + 175, by - 520 + 6 * math.sin(t * 6); r = 38 * p
        d.ellipse((cx - r * 1.8, cy - r * 1.8, cx + r * 1.8, cy + r * 1.8), fill=(255, 240, 120, 70))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 226, 70, 255), outline=(255, 255, 255), width=4)
        d.rectangle((cx - r * 0.45, cy + r * 0.8, cx + r * 0.45, cy + r * 1.35), fill=(150, 150, 165, 255))
        frame.alpha_composite(layer)

def ex_lulu(frame, t, lt, x, by):
    s = VO[2][0]
    for k, sym in enumerate(['٣', '+', '٤', '=', '؟']):
        tt = t - (s + 0.3 + k * 0.18)
        if 0 < tt < 3.0:
            a = clamp(tt / 0.3) * clamp((3.0 - tt) / 0.4)
            text(frame, sym, x - 120 + k * 60, by - 590 - 25 * math.sin(tt * 3 + k), FT, 64,
                 (255, 255, 255), stroke=5, sc=(30, 110, 120), alpha=a)

def ex_bunduq(frame, t, lt, x, by):
    s = VO[3][0]
    if lt < s - 16.0 + 0.9 or t < s:  # sleepy Zzz before he speaks
        for k in range(3):
            tt = (t * 0.9 + k * 0.4) % 1.2
            text(frame, 'z', x + 120 + tt * 50, by - 470 - tt * 90, FT, 40 + k * 10, (255, 255, 255),
                 stroke=4, sc=(120, 70, 30), alpha=clamp(1 - tt / 1.2))
    if t > s + 1.9:
        sparkles(frame, t, s + 1.9, x, by - 300, n=10, spread=150, col=(255, 190, 90), seed=2)

def ex_zaq_bar(frame, t, t0, t1):
    s = VO[4][0]
    p = ease_out_back((t - s) / 0.4) * (1 - ease_in((t - (t1 - 0.4)) / 0.3))
    if p <= 0.01: return
    y = H - 70 + int((1 - p) * 120)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    d.rectangle((0, y, W, y + 70), fill=(205, 35, 45, 235))
    frame.alpha_composite(layer)
    tick = 'زقزوق يعلن: شيء ما يحدث في عجيبان... لكن لا أحد يعرف ما هو!'
    text(frame, tick, W - 260 - 500 + (t - s) * 170, y + 33, FB, 34, (255, 255, 255), stroke=0, anchor='rm')
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    d.rectangle((W - 230, y, W, y + 70), fill=(255, 210, 40, 255))
    frame.alpha_composite(layer)
    text(frame, 'عاجل!', W - 115, y + 33, FT, 48, (150, 20, 30), stroke=0, sc=(0, 0, 0))

def zaq_scene(frame, t, t0, t1):
    lt = t - t0
    im = CH['zaqzouq']
    p = ease_in_out(lt / 1.2)
    x = W + 300 + (760 - W - 300) * p
    y = 560 - 260 * math.sin(p * math.pi) * (1 - p) + 10 * math.sin(lt * 7)
    exit_p = ease_in((t - (t1 - 0.5)) / 0.5)
    x -= 1500 * exit_p; y -= 250 * exit_p
    sx = sy = 1 + 0.015 * math.sin(lt * 14)
    rot = 6 * math.sin(lt * 8) * (1 - p * 0.7)
    if talking(t, 4):
        k = math.sin((t - VO[4][0]) * 2 * math.pi * 5); sy *= 1 + 0.05 * k; rot += 3 * k
    paste_char(frame, im, x, y + 120, sx, sy, rot, shadow_on=False)
    cs = ease_out_back((lt - 0.9) / 0.5) * (1 - ease_in((t - (t1 - 0.5)) / 0.35))
    pill(frame, 340, 220, 380, 120, (40, 120, 215), cs)
    text(frame, 'زقزوق', 340, 214, FT, 92, (255, 255, 255), stroke=5, sc=(20, 40, 90), scale=cs)
    ls = ease_out_back((t - VO[4][0] + 0.1) / 0.4) * (1 - ease_in((t - (t1 - 0.5)) / 0.35))
    text(frame, 'خبر عاجل! خبر عاجل!', 340, 350, FB, 52, (255, 248, 220), stroke=6, sc=(60, 20, 40), scale=ls)
    sparkles(frame, t, t0 + 1.2, x, y - 100, n=12, spread=160, col=(120, 200, 255), seed=4)
    ex_zaq_bar(frame, t, t0, t1)

def lineup(frame, t, t0, t1):
    lt = t - t0
    order = [('lulu', 330), ('filfoul', 560), ('bunduq', 800), ('zaqzouq', 1010)]
    for k, (n, cx) in enumerate(order):
        p = ease_out_back((lt - k * 0.18) / 0.5)
        if p <= 0: continue
        im = SMALL[n]
        hop = abs(math.sin((lt - k * 0.18) * 6)) * 18 * clamp(1 - lt / 1.6)
        by = 640 if n != 'zaqzouq' else 520
        paste_char(frame, im, cx, by - hop, p, p, 0, shadow_on=(n != 'zaqzouq'))
        if n == 'zaqzouq' and p > 0.5:
            pass
    s = ease_out_back((lt - 0.8) / 0.5)
    text(frame, 'أبطال عجيبان', W // 2, 120, FT, 96, (255, 214, 60), stroke=8, sc=(110, 30, 40), scale=s)
    sparkles(frame, t, t0 + 0.9, W // 2, 120, n=18, spread=320, seed=1.3)

def outro(frame, t, t0):
    lt = t - t0
    drift_motes(frame, t)
    s = ease_out_back((lt - 0.2) / 0.6)
    text(frame, 'فلفول', 860, 150, FT, 140, (255, 214, 60), stroke=10, sc=(110, 30, 40), scale=s)
    text(frame, 'والعالم العجيب', 860, 255, FT, 78, (255, 255, 255), stroke=8, sc=(110, 30, 40), scale=ease_out_back((lt - 0.6) / 0.6))
    l1 = clamp((t - (VO[5][0] + 2.3)) / 0.5); l2 = clamp((t - (VO[5][0] + 4.9)) / 0.5)
    text(frame, 'كل مغامرة تعلّمنا شيئاً...', 860, 400, FB, 50, (255, 248, 225), stroke=6, sc=(70, 20, 50), alpha=l1, scale=0.9 + 0.1 * l1)
    text(frame, 'وكل خطأ وراءه حكاية!', 860, 470, FB, 50, (255, 230, 120), stroke=6, sc=(70, 20, 50), alpha=l2, scale=0.9 + 0.1 * l2)
    # golden leaf falls onto the stone bench
    p = clamp((t - (VO[5][0] + 5.6)) / 1.6)
    if p > 0:
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        lx = 470 + 40 * math.sin(p * 9) * (1 - p); ly = 260 + 230 * ease_in_out(p)
        d.ellipse((lx - 28, ly - 13, lx + 28, ly + 13), fill=(255, 205, 60, 255), outline=(255, 245, 190), width=3)
        d.line((lx - 28, ly, lx + 28, ly), fill=(200, 140, 30), width=2)
        frame.alpha_composite(layer)
        if p >= 1: sparkles(frame, t, VO[5][0] + 7.2, lx, ly, n=16, spread=140, seed=0.9, life=1.4)

def render(i):
    t = i / FPS
    if t < 29.5:
        frame = bg_frame(BG_ALLEY, t, 0, 29.5, 1.0, 1.12, (0, -20)).convert('RGBA')
    else:
        frame = bg_frame(BG_TREE, t, 29.5, 9.0, 1.06, 1.0).convert('RGBA')
    if t < 6.0:  # intro
        lt = t
        s = ease_out_back((lt - 0.4) / 0.7) * (1 - ease_in((t - 5.4) / 0.5))
        dim = Image.new('RGBA', (W, H), (40, 15, 50, int(90 * clamp(1 - (t - 5) / 1))))
        frame.alpha_composite(dim)
        text(frame, 'فلفول', W // 2, 260, FT, 170, (255, 214, 60), stroke=11, sc=(110, 30, 40), scale=s)
        text(frame, 'والعالم العجيب', W // 2, 390, FT, 92, (255, 255, 255), stroke=9, sc=(110, 30, 40),
             scale=ease_out_back((lt - 0.9) / 0.6) * (1 - ease_in((t - 5.4) / 0.5)))
        a = clamp((t - 1.2) / 0.4) * clamp((5.6 - t) / 0.4)
        text(frame, 'في قرية اسمها عجيبان... كل يوم مغامرة جديدة!', W // 2, 560, FB, 42, (255, 248, 225), stroke=5, alpha=a)
        sparkles(frame, t, 0.6, W // 2, 260, n=20, spread=380, seed=0.2, life=2.0)
    elif t < 11.0:
        hero_scene(frame, t, 6.0, 11.0, 'filfoul', 'فلفول', (225, 50, 45), 'عندي فكرة فلفوليّة!', 'left', 1, ex_filfoul)
    elif t < 16.0:
        hero_scene(frame, t, 11.0, 16.0, 'lulu', 'لولو', (25, 160, 155), 'لحظة! دعني أحسبها...', 'right', 2, ex_lulu)
    elif t < 21.5:
        hero_scene(frame, t, 16.0, 21.5, 'bunduq', 'بندق', (190, 120, 30), 'هل قال أحدكم... طعام؟', 'left', 3, ex_bunduq)
    elif t < 26.5:
        zaq_scene(frame, t, 21.5, 26.5)
    elif t < 29.5:
        lineup(frame, t, 26.5, 29.5)
    else:
        outro(frame, t, 29.5)
    frame.alpha_composite(VIG)
    # fades: in at start, crossfade-ish dip at 29.5, out at end
    fade = clamp(t / 0.6) * clamp((DUR - t) / 1.0)
    dip = 1 - 0.85 * clamp(1 - abs(t - 29.5) / 0.35)
    k = fade * dip
    out = frame.convert('RGB')
    if k < 1: out = Image.blend(Image.new('RGB', (W, H), (0, 0, 0)), out, k)
    return out.tobytes()

if __name__ == '__main__':
    dst = sys.argv[1]
    n = int(DUR * FPS)
    if len(sys.argv) > 2:  # preview stills: render.py out.png t1 t2 ...
        for tt in sys.argv[2:]:
            Image.frombytes('RGB', (W, H), render(int(float(tt) * FPS))).save(dst.replace('.png', f'_{tt}.png'))
        sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                           '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for k, b in enumerate(pool.imap(render, range(n), chunksize=8)):
            ff.stdin.write(b)
            if k % 150 == 0: print(f'frame {k}/{n}', flush=True)
    ff.stdin.close(); ff.wait(); print('video done')
