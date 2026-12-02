# -*- coding: utf-8 -*-
"""Promo video renderer for «صحيفة نهض الجزيرة» — 60s, 1920x1080, 30fps.
Every frame is drawn procedurally (PIL) at 2x and reduced for anti-aliasing.
Usage: python3 render.py [start_sec end_sec]   -> out/video_silent.mp4
"""
import math, random, sys, os, subprocess
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance, ImageChops

FPS = 30
DUR = 60
OW, OH = 1920, 1080
WW, HH = 3840, 2160          # working (supersampled) canvas
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', 'poster', 'Cairo.ttf')
AMIRI = os.path.join(HERE, '..', 'poster', 'Amiri-Bold.ttf')

# ---- palette (sampled from the newspaper page) ----
TEAL = (35, 114, 119)
TEAL_L = (67, 174, 180)
TEAL_D = (18, 66, 70)
NILE = (40, 110, 230)        # Nile-blue light line
NILE_GLOW = (110, 190, 255)
GOLD = (232, 190, 90)
CREAM = (250, 244, 230)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, t): return a + (b - a) * t
def lerpc(c1, c2, t): return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def ease_io3(t):
    t = clamp(t)
    return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2
def prog(t, a, b): return clamp((t - a) / (b - a))

_fonts = {}
def font(size, weight=800, path=FONT):
    k = (size, weight, path)
    if k not in _fonts:
        f = ImageFont.truetype(path, size)
        if path == FONT:
            f.set_variation_by_axes([weight, 0])
        _fonts[k] = f
    return _fonts[k]

_txt = {}
def text_img(s, size, color, weight=800, path=FONT):
    """RGBA image of shaped Arabic text, tightly cropped (cached)."""
    k = (s, size, color, weight, path)
    if k in _txt: return _txt[k]
    f = font(size, weight, path)
    bb = f.getbbox(s, direction='rtl', language='ar')
    w, h = bb[2] - bb[0] + 40, bb[3] - bb[1] + 40
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((20 - bb[0], 20 - bb[1]), s, font=f, fill=color,
                            direction='rtl', language='ar')
    _txt[k] = im
    return im

def paste_c(base, im, cx, cy, alpha=1.0, scale=1.0):
    if alpha <= 0.003: return
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if alpha < 1:
        a = im.getchannel('A').point(lambda v: int(v * alpha))
        im = im.copy(); im.putalpha(a)
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2))) if base.mode == 'RGBA' \
        else base.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)

def vgrad(w, h, stops):
    """vertical gradient; stops = [(pos, color), ...]"""
    col = Image.new('RGB', (1, 256))
    px = col.load()
    for i in range(256):
        p = i / 255
        for j in range(len(stops) - 1):
            if stops[j][0] <= p <= stops[j + 1][0]:
                tt = (p - stops[j][0]) / max(1e-6, stops[j + 1][0] - stops[j][0])
                px[0, i] = lerpc(stops[j][1], stops[j + 1][1], tt); break
    return col.resize((w, h), Image.BILINEAR)

def radial(w, h, inner, outer, power=1.6):
    g = Image.radial_gradient('L').resize((w, h), Image.BILINEAR)  # 0 centre -> 255 edge
    g = g.point(lambda v: int(255 * clamp(v / 200) ** power))
    return Image.composite(Image.new('RGB', (w, h), outer), Image.new('RGB', (w, h), inner), g)

VIGNETTE = Image.radial_gradient('L').resize((OW, OH)).point(lambda v: int(255 * clamp((v - 90) / 140) ** 1.5))
def vignette(img, strength=0.6):
    dark = Image.new('RGB', img.size, (0, 0, 0))
    m = VIGNETTE.point(lambda v: int(v * strength))
    return Image.composite(dark, img, m)

def grade(img, sat=1.0, bright=1.0, contrast=1.0, tint=None, tint_amt=0.0):
    if sat != 1: img = ImageEnhance.Color(img).enhance(sat)
    if contrast != 1: img = ImageEnhance.Contrast(img).enhance(contrast)
    if bright != 1: img = ImageEnhance.Brightness(img).enhance(bright)
    if tint and tint_amt > 0: img = Image.blend(img, Image.new('RGB', img.size, tint), tint_amt)
    return img

def finish(work):  # working -> output
    return work.reduce(2)

# ============================================================ assets
PAGE = Image.open(os.path.join(HERE, 'assets', 'page.jpg')).convert('RGB')
GATE = PAGE.crop((95, 292, 1545, 1180))
HEADLINE = PAGE.crop((55, 1235, 1830, 1340))
PEOPLE = [PAGE.crop(b) for b in [(1345, 1384, 1815, 1752), (63, 1384, 546, 1752),
                                  (63, 2101, 501, 2464), (1428, 2101, 1815, 2464)]]
COLUMN = PAGE.crop((560, 1365, 1330, 2000))

# ---------------- coffee cup + Sudanese jebena (vector, any transform)
def draw_cup(d, cx, cy, u, surface_ripple=0.0):
    """cup centred at (cx,cy); u = pixels per unit (cup ~2.4u wide)."""
    # saucer
    d.ellipse([cx - 2.1 * u, cy + 0.85 * u, cx + 2.1 * u, cy + 1.45 * u], fill=(225, 222, 215))
    d.ellipse([cx - 1.9 * u, cy + 0.88 * u, cx + 1.9 * u, cy + 1.32 * u], fill=(245, 243, 238))
    # handle
    d.ellipse([cx + 0.95 * u, cy - 0.45 * u, cx + 1.75 * u, cy + 0.45 * u], outline=(240, 238, 232), width=int(.2 * u))
    # body
    d.polygon([(cx - 1.25 * u, cy - 0.75 * u), (cx + 1.25 * u, cy - 0.75 * u),
               (cx + 0.95 * u, cy + 0.95 * u), (cx - 0.95 * u, cy + 0.95 * u)], fill=(248, 246, 241))
    d.ellipse([cx - 0.95 * u, cy + 0.8 * u, cx + 0.95 * u, cy + 1.1 * u], fill=(248, 246, 241))
    d.polygon([(cx + 0.6 * u, cy - 0.75 * u), (cx + 1.25 * u, cy - 0.75 * u),
               (cx + 0.95 * u, cy + 0.95 * u), (cx + 0.5 * u, cy + 1.0 * u)], fill=(222, 219, 212))
    # gold band
    d.line([(cx - 1.19 * u, cy - 0.5 * u), (cx + 1.19 * u, cy - 0.5 * u)], fill=(200, 160, 70), width=max(1, int(.06 * u)))
    # rim + coffee
    d.ellipse([cx - 1.25 * u, cy - 0.98 * u, cx + 1.25 * u, cy - 0.52 * u], fill=(236, 233, 226))
    d.ellipse([cx - 1.12 * u, cy - 0.92 * u, cx + 1.12 * u, cy - 0.58 * u], fill=(38, 20, 10))
    d.ellipse([cx - 0.7 * u, cy - 0.86 * u, cx + 0.2 * u, cy - 0.74 * u], fill=(70, 40, 22))
    if surface_ripple > 0:
        for k in range(3):
            r = (surface_ripple + k * 0.33) % 1.0
            a = int(140 * (1 - r))
            rw, rh = 1.05 * r * u, 0.16 * r * u
            d.ellipse([cx - rw, cy - 0.75 * u - rh, cx + rw, cy - 0.75 * u + rh], outline=(120 + a // 2, 80 + a // 3, 50), width=max(1, int(.03 * u)))

def jebena_spout(cx, cy, u):  # spout tip position relative to cup
    return cx + 0.15 * u, cy - 2.25 * u

def draw_jebena(d, cx, cy, u):
    bx, by = cx + 1.9 * u, cy - 3.6 * u      # body centre
    clay, clay_d, clay_l = (60, 34, 22), (38, 20, 12), (96, 58, 36)
    tx, ty = jebena_spout(cx, cy, u)
    # spout (tapering)
    d.polygon([(bx - 0.55 * u, by + 0.15 * u), (bx - 0.2 * u, by + 0.55 * u), (tx + 0.06 * u, ty + 0.02 * u), (tx - 0.06 * u, ty - 0.08 * u)], fill=clay_d)
    # neck
    d.polygon([(bx - 0.28 * u, by - 0.7 * u), (bx + 0.28 * u, by - 0.7 * u), (bx + 0.18 * u, by - 1.9 * u), (bx - 0.18 * u, by - 1.9 * u)], fill=clay)
    d.ellipse([bx - 0.32 * u, by - 2.05 * u, bx + 0.32 * u, by - 1.8 * u], fill=clay_l)
    # handle
    d.arc([bx + 0.1 * u, by - 1.7 * u, bx + 1.4 * u, by + 0.3 * u], -100, 80, fill=clay_d, width=int(.16 * u))
    # body
    d.ellipse([bx - 1.05 * u, by - 1.0 * u, bx + 1.05 * u, by + 1.0 * u], fill=clay)
    d.ellipse([bx - 0.75 * u, by - 0.8 * u, bx - 0.05 * u, by - 0.2 * u], fill=clay_l)
    d.line([(bx - 0.95 * u, by + 0.1 * u), (bx + 0.95 * u, by + 0.1 * u)], fill=(150, 110, 60), width=max(1, int(.05 * u)))

def draw_drop(d, x, y, r, col=(52, 28, 14), hi=(150, 100, 70)):
    d.ellipse([x - r, y - r * 1.25, x + r, y + r * 1.25], fill=col)
    d.ellipse([x - r * .45, y - r * .8, x - r * .05, y - r * .3], fill=hi)

# ================================================================ SCENE 1
def build_room():
    W, H = WW, HH
    im = vgrad(W, H, [(0, (58, 66, 70)), (0.78, (40, 46, 50)), (0.78, (52, 38, 30)), (1, (34, 24, 20))])
    d = ImageDraw.Draw(im)
    # wall stripes
    for x in range(0, W, 160): d.line([(x, 0), (x, int(H * .78))], fill=(54, 62, 66), width=6)
    # window (upright, later rotated 180)
    wx0, wy0, wx1, wy1 = 2600, 300, 3600, 1300
    sky = vgrad(wx1 - wx0, wy1 - wy0, [(0, (70, 90, 120)), (0.6, (200, 150, 120)), (1, (240, 200, 150))])
    im.paste(sky, (wx0, wy0))
    rnd = random.Random(3)
    x = wx0
    while x < wx1:   # skyline
        bw = rnd.randint(60, 150); bh = rnd.randint(120, 520)
        col = (rnd.randint(40, 60),) * 3
        d.rectangle([x, wy1 - bh, x + bw, wy1], fill=col)
        for yy in range(wy1 - bh + 20, wy1 - 10, 40):
            for xx in range(x + 12, x + bw - 12, 30):
                if rnd.random() < .35: d.rectangle([xx, yy, xx + 12, yy + 18], fill=(230, 190, 110))
        x += bw + rnd.randint(0, 20)
    # minaret
    d.rectangle([3300, wy1 - 760, 3340, wy1], fill=(45, 45, 48)); d.polygon([(3290, wy1 - 760), (3350, wy1 - 760), (3320, wy1 - 860)], fill=(45, 45, 48))
    d.rectangle([wx0 - 30, wy0 - 30, wx1 + 30, wy1 + 30], outline=(30, 26, 24), width=40)
    d.line([((wx0 + wx1) // 2, wy0), ((wx0 + wx1) // 2, wy1)], fill=(30, 26, 24), width=24)
    d.line([(wx0, (wy0 + wy1) // 2), (wx1, (wy0 + wy1) // 2)], fill=(30, 26, 24), width=24)
    # picture frame
    d.rectangle([400, 500, 900, 850], fill=(30, 26, 24));
    im.paste(vgrad(440, 290, [(0, (110, 150, 170)), (1, (200, 210, 160))]), (430, 530))
    d.polygon([(430, 820), (600, 640), (720, 760), (800, 690), (870, 820)], fill=(70, 110, 70))
    # pendant lamp
    d.line([(1100, 0), (1100, 520)], fill=(20, 20, 20), width=10)
    d.polygon([(960, 680), (1240, 680), (1160, 520), (1040, 520)], fill=(190, 150, 80))
    d.ellipse([1060, 660, 1140, 720], fill=(255, 230, 160))
    # floor rug + plant
    d.polygon([(900, 2080), (2900, 2080), (2650, 1760), (1150, 1760)], fill=(110, 46, 40))
    d.rectangle([3330, 1700, 3530, 1980], fill=(120, 70, 45))
    for k in range(9):
        a = math.radians(200 + k * 17)
        d.line([(3430, 1700), (3430 + math.cos(a) * 380, 1700 + math.sin(a) * 420)], fill=(50, 100, 55), width=28)
    # bookshelf
    d.rectangle([200, 1200, 800, 1700], fill=(48, 34, 26))
    for sy in (1360, 1530):
        d.rectangle([200, sy, 800, sy + 16], fill=(30, 22, 16))
    for i in range(16):
        bx = 220 + i * 36; d.rectangle([bx, 1220 + (i % 3) * 20, bx + 28, 1358], fill=[(140, 40, 40), (40, 90, 120), (190, 160, 90)][i % 3])
    # clock face (hands drawn per frame)
    d.ellipse([1600, 250, 2000, 650], fill=(230, 225, 210), outline=(30, 26, 24), width=24)
    for k in range(12):
        a = math.radians(k * 30); r1, r2 = 160, 185 if k % 3 else 150
        d.line([(1800 + math.sin(a) * r1, 450 - math.cos(a) * r1), (1800 + math.sin(a) * 185, 450 - math.cos(a) * 185)], fill=(30, 26, 24), width=10 if k % 3 else 18)
    d.text((1800, 330), '12', font=font(70, 700), fill=(30, 26, 24), anchor='mm')
    im = im.transpose(Image.ROTATE_180).filter(ImageFilter.GaussianBlur(3))
    return im
ROOM = None
CLOCK_C = (WW - 1800, HH - 450)  # after rotation

def scene1(t):
    # camera: closeup on cup then pull back
    cupx, cupy = 1920, 1300
    p = ease_io3(prog(t, 4.0, 10.0))
    cw = lerp(1750, WW, p)
    ccx = lerp(cupx + 120, WW / 2, p); ccy = lerp(cupy - 140, HH / 2, p)
    z = WW / cw
    ch = cw * HH / WW
    box = (ccx - cw / 2, ccy - ch / 2, ccx + cw / 2, ccy + ch / 2)
    img = ROOM.crop(tuple(int(v) for v in box)).resize((WW, HH), Image.BILINEAR)
    if p < 0.6:  # depth of field in closeup
        img = img.filter(ImageFilter.GaussianBlur(int(18 * (1 - p / .6))))
    d = ImageDraw.Draw(img)
    S = lambda x, y: ((x - box[0]) * z, (y - box[1]) * z)
    # clock hands running backwards (clock is upside down)
    cxs, cys = S(*CLOCK_C)
    for length, speed, w in ((150, -0.7, 18), (110, -0.06, 26)):
        a = math.radians(180 + t * speed * 360 / 6)
        d.line([(cxs, cys), (cxs + math.sin(a) * length * z, cys - math.cos(a) * length * z)], fill=(30, 26, 24), width=max(2, int(w * z / 2)))
    u = 230 * z
    cx, cy = S(cupx, cupy)
    draw_jebena(d, cx, cy, u)
    draw_cup(d, cx, cy, u, surface_ripple=(1 - (t * 0.35) % 1))  # contracting = reversed ripples
    # drops rising slowly from coffee into the spout (time reversed)
    sx, sy = jebena_spout(cx, cy, u)
    n = 7
    for i in range(n):
        q = (t * 0.11 + i / n) % 1.0
        qe = q
        x = lerp(cx - 0.05 * u, sx, qe) + math.sin(q * 6 + i) * 0.04 * u
        y = lerp(cy - 0.78 * u, sy + 0.05 * u, qe)
        r = 0.075 * u * (1.0 - 0.35 * q)
        draw_drop(d, x, y, r)
    out = finish(img)
    out = grade(out, sat=0.55, bright=0.85, tint=(30, 60, 80), tint_amt=0.12)
    out = vignette(out, 0.75)
    out = Image.blend(Image.new('RGB', out.size), out, ease(prog(t, 0, 1.2)))  # fade in
    return out

# ================================================================ SCENE 2 / 3 market world
BIG = 4480
def build_market(sat_world=True):
    W = H = BIG
    oy = (H - HH) // 2  # area that maps to screen when centred
    im = vgrad(W, H, [(0, (120, 170, 210)), (0.47, (235, 210, 170)), (0.62, (235, 210, 170)), (0.62, (200, 170, 130)), (1, (170, 140, 105))])
    d = ImageDraw.Draw(im)
    ground = oy + 1700
    rnd = random.Random(7)
    # sun
    d.ellipse([3200, oy + 300, 3500, oy + 600], fill=(255, 235, 170))
    # back buildings
    x = -100
    while x < W:
        bw = rnd.randint(260, 520); bh = rnd.randint(500, 900)
        c = rnd.choice([(214, 190, 150), (200, 175, 135), (225, 205, 170), (190, 160, 120)])
        d.rectangle([x, ground - bh, x + bw, ground], fill=c)
        d.rectangle([x, ground - bh, x + bw, ground - bh + 30], fill=tuple(v - 25 for v in c))
        for wy in range(ground - bh + 90, ground - 300, 150):
            for wx in range(x + 40, x + bw - 80, 110):
                d.rectangle([wx, wy, wx + 55, wy + 80], fill=(90, 110, 120))
        x += bw + rnd.randint(-20, 30)
    # minaret + dome
    mx = 1250
    d.rectangle([mx, ground - 1500, mx + 110, ground], fill=(235, 230, 215))
    d.rectangle([mx - 30, ground - 1150, mx + 140, ground - 1110], fill=(210, 200, 180))
    d.polygon([(mx - 10, ground - 1500), (mx + 120, ground - 1500), (mx + 55, ground - 1720)], fill=(60, 140, 120))
    d.pieslice([mx + 300, ground - 1050, mx + 900, ground - 450], 180, 360, fill=(60, 140, 120))
    d.rectangle([mx + 300, ground - 750, mx + 900, ground], fill=(235, 230, 215))
    # market arcade with awnings
    ax = 0
    while ax < W:
        c = rnd.choice([(190, 60, 50), (40, 120, 120), (220, 160, 40), (60, 90, 150)])
        d.rectangle([ax, ground - 420, ax + 300, ground], fill=(120, 80, 55))
        d.polygon([(ax - 10, ground - 430), (ax + 310, ground - 430), (ax + 340, ground - 330), (ax - 40, ground - 330)], fill=c)
        for s in range(0, 300, 60):
            d.polygon([(ax + s, ground - 430), (ax + s + 30, ground - 430), (ax + s + 30 + 6, ground - 330), (ax + s - 6, ground - 330)], fill=tuple(min(255, v + 40) for v in c))
        # goods
        for g in range(6):
            gx = ax + 20 + g * 45
            d.ellipse([gx, ground - 140, gx + 40, ground - 100], fill=rnd.choice([(230, 120, 40), (90, 160, 60), (200, 40, 40), (240, 200, 80)]))
        ax += 330
    # street
    d.rectangle([0, ground, W, H], fill=(150, 125, 95))
    d.rectangle([0, ground, W, ground + 40], fill=(120, 100, 75))
    for k in range(0, W, 300): d.rectangle([k, ground + 260, k + 160, ground + 280], fill=(225, 215, 190))
    return im, ground

MARKET = None; GROUND = None

def draw_walker(d, x, ground, h, phase, col):
    """simple silhouette, feet on ground, upright in world space."""
    hip = ground - h * 0.48
    sh = ground - h * 0.82
    head_r = h * 0.075
    sw = math.sin(phase) * 0.35
    d.ellipse([x - head_r, sh - head_r * 2.6, x + head_r, sh - head_r * 0.6], fill=col)
    d.line([(x, sh), (x, hip)], fill=col, width=int(h * 0.11))
    for s in (sw, -sw):
        d.line([(x, hip), (x + math.sin(s) * h * 0.48, ground)], fill=col, width=int(h * 0.07))
        d.line([(x, sh + h * 0.03), (x - math.sin(s) * h * 0.3, sh + h * 0.33)], fill=col, width=int(h * 0.055))
    # jalabiya hem
    d.polygon([(x - h * 0.09, sh), (x + h * 0.09, sh), (x + h * 0.15, hip + h * 0.22), (x - h * 0.15, hip + h * 0.22)], fill=col)

WALKERS = [(random.Random(i).uniform(0, BIG), random.Random(i + 50).choice([-1, 1]) * random.Random(i + 9).uniform(140, 220),
            random.Random(i + 3).uniform(330, 520), random.Random(i + 4).uniform(0, 6)) for i in range(16)]

HEADLINES = ['عاجل!', 'خبر غير مؤكد', 'شائعة', 'تريند', 'مصدر مجهول', 'تداول واسع', '?????', 'لا تعليق',
             'منشور محذوف', 'قيل وقال', 'بث مباشر', 'أكثر مشاهدة', 'تسريب', '!!!']
_blurs = {}
def blurred_head(i, level):
    k = (i, level)
    if k not in _blurs:
        im = text_img(HEADLINES[i], 120, (235, 235, 235, 255), 700)
        pad = Image.new('RGBA', (im.width + 160, im.height + 160), (0, 0, 0, 0)); pad.alpha_composite(im, (80, 80))
        _blurs[k] = pad.filter(ImageFilter.GaussianBlur(level * 6)) if level else pad
    return _blurs[k]

def floating_headlines(img, t, t0, density=1.0):
    rnd = random.Random(11)
    for j in range(int(26 * density)):
        start = t0 + rnd.uniform(-1, 11); life = rnd.uniform(2.5, 4.0)
        x = rnd.uniform(250, WW - 250); y = rnd.uniform(300, HH - 300); i = rnd.randrange(len(HEADLINES))
        sc = rnd.uniform(0.55, 1.15)
        q = (t - start) / life
        if not (0 <= q <= 1): continue
        a = math.sin(q * math.pi) * 0.55
        lvl = min(4, int(q * 5))
        paste_c(img, blurred_head(i, lvl), x + q * 120, y - q * 260, a, sc * (1 + q * 0.3))

def notif_icons(img, t, t0):
    d = ImageDraw.Draw(img)
    rnd = random.Random(21)
    for j in range(40):
        st = t0 + rnd.uniform(0, 6); x = rnd.uniform(200, WW - 200); y = rnd.uniform(200, HH - 200)
        q = (t - st) / 0.7
        if not (0 <= q <= 1): continue
        r = 46 * (0.6 + 0.6 * ease(q * 2)); a = int(200 * (1 - q))
        ov = Image.new('RGBA', (220, 220), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.rounded_rectangle([110 - r * 1.6, 110 - r, 110 + r * 1.6, 110 + r], radius=r * .5, fill=(255, 255, 255, a // 2))
        od.ellipse([110 + r * 1.2, 110 - r * 1.3, 110 + r * 1.9, 110 - r * .6], fill=(230, 50, 50, a))
        img.alpha_composite(ov, (int(x - 110), int(y - 110))) if img.mode == 'RGBA' else img.paste(ov, (int(x - 110), int(y - 110)), ov)

def market_world(t, walkers_speed=1.0, man=None):
    """returns BIG x BIG upright world with walkers (and optional man+line)."""
    w = MARKET.copy()
    d = ImageDraw.Draw(w)
    for (x0, v, h, ph) in WALKERS:
        x = (x0 + v * t * walkers_speed) % (BIG + 600) - 300
        draw_walker(d, x, GROUND + 140 + (h - 330) * 0.6, h, ph + t * abs(v) / 40, (60, 45, 40))
    if man: man(w, d)
    return w

def scene2(t):
    if t < 16.3:   # 2A: University of Gezira gate, upside down
        q = prog(t, 10, 16.3)
        z = 1.0 + 0.12 * q
        base = GATE.resize((int(WW * z), int(WW * z * GATE.height / GATE.width)), Image.BICUBIC)
        oy = (base.height - HH) // 2 + int(80 * q)
        ox = (base.width - WW) // 2
        img = base.crop((ox, oy, ox + WW, oy + HH)).transpose(Image.ROTATE_180).convert('RGBA')
        floating_headlines(img, t, 10)
        out = finish(img.convert('RGB'))
        out = grade(out, sat=0.35, bright=0.8, contrast=0.9, tint=(40, 60, 80), tint_amt=0.15)
        out = vignette(out, 0.8)
        if t > 15.8:  # cross-fade into market
            out = Image.blend(out, scene2_market(t), prog(t, 15.8, 16.3))
        return out
    return scene2_market(t)

def scene2_market(t):
    w = market_world(t)
    o = (BIG - WW) // 2; oy = (BIG - HH) // 2
    img = w.crop((o, oy, o + WW, oy + HH)).transpose(Image.ROTATE_180).convert('RGBA')
    floating_headlines(img, t, 14, 1.2)
    notif_icons(img, t, 16)
    out = finish(img.convert('RGB'))
    out = grade(out, sat=0.35, bright=0.78, contrast=0.9, tint=(40, 60, 80), tint_amt=0.15)
    return vignette(out, 0.8)

# ---------------- scene 3: the young man and the Nile-blue line
MANX = BIG // 2 - 120
def man_painter(t):
    def paint(w, d):
        g = GROUND + 300
        h = 900; x = MANX
        col = (24, 30, 40)
        hip = g - h * 0.48; sh = g - h * 0.82; hr = h * 0.07
        d.ellipse([x - hr, sh - hr * 2.7, x + hr, sh - hr * 0.6], fill=col)
        d.polygon([(x - h * .12, sh), (x + h * .12, sh), (x + h * .1, hip + 20), (x - h * .1, hip + 20)], fill=col)
        for s in (-1, 1):
            d.line([(x + s * h * .05, hip), (x + s * h * .09, g)], fill=col, width=int(h * .075))
        # left arm down
        d.line([(x - h * .11, sh + 15), (x - h * .16, sh + h * .36)], fill=col, width=int(h * .06))
        # right arm raising (22.5 -> 26)
        a = math.radians(lerp(10, 125, ease_io3(prog(t, 22.5, 26.5))))
        L = h * 0.4
        hx, hy = x + h * .11 + math.sin(a) * L, sh + 15 + math.cos(a) * L
        d.line([(x + h * .11, sh + 15), (hx, hy)], fill=col, width=int(h * .06))
        d.ellipse([hx - 22, hy - 22, hx + 22, hy + 22], fill=col)
        # the light line
        lx = hx + 70
        reveal = ease_io3(prog(t, 26.2, 27.6))
        if reveal > 0:
            half = reveal * BIG * 0.6
            y0, y1 = max(0, hy - half), min(BIG, hy + half)
            glow = Image.new('L', (260, int(y1 - y0) + 1), 0)
            ImageDraw.Draw(glow).rectangle([118, 0, 142, glow.height], fill=255)
            glow = glow.filter(ImageFilter.GaussianBlur(28))
            w.paste(Image.new('RGB', glow.size, NILE_GLOW), (int(lx - 130), int(y0)), glow)
            d.rectangle([lx - 9, y0, lx + 9, y1], fill=(235, 245, 255))
            d.rectangle([lx - 4, y0, lx + 4, y1], fill=(255, 255, 255))
    return paint

def scene3(t):
    w = market_world(t, walkers_speed=1.0 if t < 28 else 0.9, man=man_painter(t))
    # rotation 180 -> 0 between 28.0 and 28.6, with motion blur
    r0, r1 = 28.0, 28.6
    if t < r0: angles = [180]
    elif t > r1: angles = [0]
    else:
        dt = 1 / FPS
        angles = [180 * (1 - ease_io3(prog(t - dt * k / 4, r0, r1))) for k in range(4)]
    frames = []
    for ang in angles:
        rw = w if ang == 0 else (w.transpose(Image.ROTATE_180) if ang == 180 else w.rotate(ang, resample=Image.BILINEAR))
        o = (BIG - WW) // 2; oy = (BIG - HH) // 2
        frames.append(rw.crop((o, oy, o + WW, oy + HH)).reduce(2))
    out = frames[0]
    for k, f in enumerate(frames[1:], 2): out = Image.blend(out, f, 1 / k)
    # colour: grey & inverted -> saturated & bright after the flip
    c = ease(prog(t, 28.6, 32.5))
    out = grade(out, sat=lerp(0.35, 1.25, c), bright=lerp(0.75, 1.08, c), contrast=lerp(0.9, 1.08, c),
                tint=(40, 60, 80), tint_amt=0.15 * (1 - c))
    out = vignette(out, lerp(0.85, 0.35, c))
    # impact flash
    fl = clamp(1 - abs(t - 28.6) / 0.25)
    if fl > 0: out = Image.blend(out, Image.new('RGB', out.size, (225, 240, 255)), fl * 0.7)
    # newspaper column grid grows out of the line (31 -> 34)
    g = ease(prog(t, 31.2, 33.4))
    if g > 0:
        ov = Image.new('RGBA', out.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        for k, xx in enumerate((300, 640, 1280, 1620)):
            hh = OH * clamp(g * 1.4 - k * 0.12)
            od.rectangle([xx - 2, OH / 2 - hh / 2, xx + 2, OH / 2 + hh / 2], fill=(255, 255, 255, 170))
        for k, yy in enumerate((150, 930)):
            ww = OW * clamp(g * 1.3 - .2)
            od.rectangle([OW / 2 - ww / 2, yy - 2, OW / 2 + ww / 2, yy + 2], fill=(255, 255, 255, 170))
        out = Image.alpha_composite(out.convert('RGBA'), ov).convert('RGB')
    if t > 33.6: out = Image.blend(out, Image.new('RGB', out.size, (255, 255, 255)), prog(t, 33.6, 34.0))
    return out

# ================================================================ SCENE 4 (bright world)
WARM_BG = None
def build_warm():
    im = radial(WW, HH, (255, 220, 160), (190, 110, 50), 1.3)
    d = ImageDraw.Draw(im, 'RGBA')
    rnd = random.Random(5)
    for k in range(40):
        x, y, r = rnd.uniform(0, WW), rnd.uniform(0, HH * .6), rnd.uniform(40, 160)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 240, 200, rnd.randint(30, 90)))
    d.rectangle([0, int(HH * .72), WW, HH], fill=(120, 70, 40, 255))
    d.rectangle([0, int(HH * .72), WW, int(HH * .72) + 20], fill=(150, 95, 55, 255))
    return im.filter(ImageFilter.GaussianBlur(14))

def shot_coffee(t, t0):
    q = t - t0
    img = WARM_BG.copy()
    d = ImageDraw.Draw(img)
    u = 330 * (1 + 0.04 * q)
    cx, cy = WW / 2 - 100, HH * .64
    draw_jebena(d, cx, cy, u)
    sx, sy = jebena_spout(cx, cy, u)
    # last drops fall *into* the cup, then the surface settles
    for i in range(3):
        st = 0.2 + i * 0.55
        k = (q - st) / 0.45
        if 0 <= k <= 1:
            y = lerp(sy + 0.05 * u, cy - 0.78 * u, k * k)
            draw_drop(d, sx + (cx - sx) * k, y, 0.075 * u, (60, 32, 15), (190, 130, 80))
    draw_cup(d, cx, cy, u, surface_ripple=(q * 0.6) % 1 if q < 2.2 else 0)
    # steam
    for s in range(3):
        pts = [(cx - 0.4 * u + s * 0.4 * u + math.sin(yy / 90 + q * 2 + s) * 40, cy - 1.0 * u - yy) for yy in range(0, 700, 20)]
        d.line(pts, fill=(255, 250, 240), width=10)
    out = finish(img)
    return grade(out, sat=1.2, contrast=1.05)

PAGE_CANVAS = None; PC_OFF = (1650, 170)
def build_page_canvas():
    cw, ch = 5200, 2900
    bg = radial(cw, ch, TEAL_L, TEAL_D, 1.2).convert('RGBA')
    sh = Image.new('RGBA', (PAGE.width + 300, PAGE.height + 300), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([150, 175, PAGE.width + 150, PAGE.height + 175], fill=(0, 0, 0, 150))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(45)), (PC_OFF[0] - 150, PC_OFF[1] - 150))
    bg = bg.convert('RGB'); bg.paste(PAGE, PC_OFF)
    return bg

def page_cam(box):
    """box = (x0, y0, x1) in page coords; returns 16:9 view."""
    x0, y0, x1 = box
    w = x1 - x0; h = w * OH / OW
    ox, oy = PC_OFF
    return PAGE_CANVAS.crop((int(x0 + ox), int(y0 + oy), int(x1 + ox), int(y0 + oy + h))).resize((OW, OH), Image.BICUBIC)

def shot_page(t, t0, t1, box_from, box_to):
    q = ease_io3(prog(t, t0, t1))
    return grade(page_cam([lerp(a, b, q) for a, b in zip(box_from, box_to)]), sat=1.08, contrast=1.04)

FULL_PAGE = (-1400, -110, 3300)          # whole page in frame
HEAD_BOX = (20, 1080, 1880)              # gate bottom + headline
QUOTE_L = (20, 1380, 1000)               # left photos + quotes
QUOTE_R = (900, 1380, 1880)              # right photos + quotes
GATE_BOX = (60, 250, 1580)

def shot_page_old(t, t0, t1, src_box_from, src_box_to):
    q = ease_io3(prog(t, t0, t1))
    bg = radial(OW, OH, TEAL_L, TEAL_D, 1.2)
    b = [lerp(a, c, q) for a, c in zip(src_box_from, src_box_to)]
    # keep 16:9 window over the page
    bw = b[2] - b[0]; bh = bw * OH / OW
    cy = (b[1] + b[3]) / 2
    crop = PAGE.crop((int(b[0]), int(cy - bh / 2), int(b[2]), int(cy + bh / 2))).resize((int(OW * .86), int(OH * .86)), Image.BICUBIC)
    sh = Image.new('RGBA', (crop.width + 120, crop.height + 120), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([60, 70, crop.width + 60, crop.height + 70], fill=(0, 0, 0, 130))
    sh = sh.filter(ImageFilter.GaussianBlur(25))
    bg = bg.convert('RGBA'); bg.alpha_composite(sh, ((OW - sh.width) // 2, (OH - sh.height) // 2))
    bg = bg.convert('RGB'); bg.paste(crop, ((OW - crop.width) // 2, (OH - crop.height) // 2))
    return bg

def shot_canal(t, t0):
    q = t - t0
    W, H = WW, HH
    hz = int(H * 0.42)
    img = vgrad(W, H, [(0, (110, 170, 230)), (0.42, (255, 214, 150)), (0.42, (90, 160, 60)), (1, (40, 120, 40))])
    d = ImageDraw.Draw(img, 'RGBA')
    sunx, suny = W * 0.66, hz - 120 - q * 25
    for r, a in ((420, 40), (260, 80), (150, 255)):
        d.ellipse([sunx - r, suny - r, sunx + r, suny + r], fill=(255, 240, 190, a))
    vx = W / 2
    # crop rows converging
    for k in range(-30, 31):
        x2 = vx + k * 260
        d.line([(vx + k * 8, hz), (x2, H)], fill=(60, 130, 45, 255) if k % 2 else (120, 180, 70, 255), width=14)
    # tree line
    rnd = random.Random(2)
    for k in range(70):
        x = rnd.uniform(0, W); r = rnd.uniform(30, 75)
        d.ellipse([x - r, hz - r * 1.5, x + r, hz + 10], fill=(40, 90, 40, 255))
    # canal
    cw0, cw1 = 70, 1500
    d.polygon([(vx - cw0, hz), (vx + cw0, hz), (vx + cw1, H), (vx - cw1, H)], fill=(120, 95, 60, 255))
    d.polygon([(vx - cw0 * .8, hz), (vx + cw0 * .8, hz), (vx + cw1 * .85, H), (vx - cw1 * .85, H)], fill=(40, 120, 175, 255))
    # sun reflection + flowing sparkles (water moving toward the viewer)
    rnd = random.Random(9)
    for k in range(260):
        p0 = rnd.random(); lat = rnd.uniform(-0.8, 0.8)
        p = (p0 + q * 0.12) % 1.0
        depth = p ** 2.2
        y = hz + depth * (H - hz)
        half = lerp(cw0 * .8, cw1 * .85, depth)
        x = vx + lat * half
        L = 8 + 90 * depth
        tw = 0.5 + 0.5 * math.sin(q * 9 + k)
        d.line([(x - L, y), (x + L, y)], fill=(255, 250, 220, int(200 * tw)), width=max(2, int(10 * depth)))
    img = img.filter(ImageFilter.GaussianBlur(1))
    out = finish(img)
    return grade(out, sat=1.25, contrast=1.05)

def shot_gate(t, t0, t1):
    q = prog(t, t0, t1)
    z = 1.04 + 0.08 * q
    g = GATE.resize((int(OW * z), int(OW * z * GATE.height / GATE.width)), Image.BICUBIC)
    ox = (g.width - OW) // 2; oy = (g.height - OH) // 2
    img = grade(g.crop((ox, oy, ox + OW, oy + OH)), sat=1.25, contrast=1.08, bright=1.05)
    # headline strip slides in
    s = ease_io3(prog(t, t0 + 0.2, t0 + 0.8))
    hl = HEADLINE.resize((int(OW * .82), int(OW * .82 * HEADLINE.height / HEADLINE.width)))
    band = Image.new('RGB', (OW, hl.height + 60), (255, 255, 255))
    band.paste(hl, ((OW - hl.width) // 2, 30))
    img.paste(band, (int(lerp(OW, 0, s)), OH - band.height - 70))
    return img

def shot_newsroom(t, t0):
    q = t - t0
    img = Image.new('RGB', (WW, HH), (236, 243, 243))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, WW, 900], fill=(214, 232, 232))
    for x in range(0, WW, 480): d.rectangle([x + 40, 120, x + 400, 760], fill=(250, 252, 252))  # windows
    d.rectangle([0, 1500, WW, HH], fill=(200, 215, 215))
    screens = [PEOPLE[0], COLUMN, HEADLINE, PEOPLE[3]]
    for i in range(3):
        bx = 380 + i * 1150
        # desk
        d.rectangle([bx - 120, 1420, bx + 900, 1480], fill=(70, 80, 85))
        d.rectangle([bx - 80, 1480, bx - 40, 1900], fill=(70, 80, 85)); d.rectangle([bx + 820, 1480, bx + 860, 1900], fill=(70, 80, 85))
        # monitor with newspaper content
        d.rectangle([bx + 150, 820, bx + 830, 1240], fill=(30, 35, 40))
        scr = screens[i].resize((640, 380), Image.BICUBIC)
        # scroll effect
        img.paste(scr, (bx + 170, 840))
        d.rectangle([bx + 470, 1240, bx + 510, 1420], fill=(30, 35, 40))
        d.rectangle([bx + 360, 1400, bx + 620, 1425], fill=(30, 35, 40))
        # person (seated, typing)
        px = bx + 60; bob = math.sin(q * 6 + i * 2) * 6
        col = (TEAL_D if i != 1 else (40, 50, 60))
        d.ellipse([px - 85, 870 + bob, px + 85, 1050 + bob], fill=col)
        d.rounded_rectangle([px - 150, 1050, px + 150, 1450], radius=80, fill=col)
        d.line([(px + 100, 1150), (px + 330, 1380 + math.sin(q * 14 + i) * 8)], fill=col, width=60)
        d.rectangle([px - 60, 1450, px + 140, 1500], fill=(50, 50, 55))
        d.rectangle([px + 230, 1395, px + 470, 1420], fill=(200, 205, 210))  # keyboard
    out = finish(img)
    return grade(out, sat=1.15, contrast=1.04)

# --- map of Gezira (stylised, approximate geography)
def ll(lon, lat):
    k = 470
    return (OW / 2 + (lon - 33.2) * k) * 2, (OH / 2 - (lat - 14.65) * k) * 2
STATE = [(32.62, 15.45), (33.05, 15.35), (33.35, 15.15), (33.85, 14.85), (34.0, 14.35), (33.8, 13.92),
         (33.0, 13.8), (32.55, 13.92), (32.45, 14.5), (32.5, 15.15)]
BLUE_NILE = [(34.25, 13.55), (33.85, 13.95), (33.52, 14.38), (33.38, 14.72), (33.2, 15.05), (32.95, 15.35), (32.55, 15.6)]
WHITE_NILE = [(32.35, 13.55), (32.42, 14.2), (32.47, 14.9), (32.52, 15.3), (32.55, 15.6)]
CITIES = [('ود مدني', 33.52, 14.40, True), ('الحصاحيصا', 33.30, 14.75, False), ('الكاملين', 33.18, 15.07, False),
          ('رفاعة', 33.45, 14.77, False), ('المناقل', 32.98, 14.25, False), ('أبو قوتة', 32.75, 14.9, False)]
VILLAGES = []
_r = random.Random(4)
while len(VILLAGES) < 26:
    lon, lat = _r.uniform(32.6, 33.85), _r.uniform(13.95, 15.25)
    if lat < 15.3 - (lon - 32.6) * 0.25 + 0.1 and lon < 33.9 - (14.2 - lat) * 0.3: VILLAGES.append((lon, lat))
EDGES = [(0, 1), (1, 2), (1, 3), (0, 3), (0, 4), (4, 5), (5, 2), (4, 1), (0, 5)]

def shot_map(t, t0, t1):
    q = (t - t0) / (t1 - t0)
    img = radial(WW, HH, (20, 80, 86), (6, 30, 34), 1.2)
    d = ImageDraw.Draw(img, 'RGBA')
    for x in range(0, WW, 120): d.line([(x, 0), (x, HH)], fill=(255, 255, 255, 10), width=2)
    for y in range(0, HH, 120): d.line([(0, y), (WW, y)], fill=(255, 255, 255, 10), width=2)
    d.polygon([ll(*p) for p in STATE], fill=(30, 110, 100, 255), outline=(232, 190, 90, 255))
    d.line([ll(*p) for p in STATE] + [ll(*STATE[0])], fill=(232, 190, 90, 255), width=8)
    for river in (BLUE_NILE, WHITE_NILE):
        d.line([ll(*p) for p in river], fill=(80, 170, 255, 255), width=18, joint='curve')
    cpos = [ll(lon, lat) for _, lon, lat, _ in CITIES]
    # village links light up progressively
    for i, v in enumerate(VILLAGES):
        vp = ll(*v)
        near = min(range(len(cpos)), key=lambda j: (cpos[j][0] - vp[0]) ** 2 + (cpos[j][1] - vp[1]) ** 2)
        a = clamp(q * 2.2 - i / len(VILLAGES))
        if a > 0:
            c = cpos[near]
            d.line([vp, (lerp(vp[0], c[0], a), lerp(vp[1], c[1], a))], fill=(160, 230, 255, 160), width=4)
            d.ellipse([vp[0] - 9, vp[1] - 9, vp[0] + 9, vp[1] + 9], fill=(200, 240, 255, int(255 * a)))
    for k, (i, j) in enumerate(EDGES):
        a = clamp(q * 2.5 - k * 0.12)
        if a <= 0: continue
        p1, p2 = cpos[i], cpos[j]
        e = (lerp(p1[0], p2[0], a), lerp(p1[1], p2[1], a))
        d.line([p1, e], fill=(110, 200, 255, 120), width=22)
        d.line([p1, e], fill=(220, 245, 255, 255), width=7)
        if a >= 1:  # travelling pulse
            s = (t * 0.8 + k * 0.17) % 1
            px, py = lerp(p1[0], p2[0], s), lerp(p1[1], p2[1], s)
            d.ellipse([px - 16, py - 16, px + 16, py + 16], fill=(255, 255, 255, 230))
    out = finish(img).convert('RGBA')
    for n, (name, lon, lat, cap) in enumerate(CITIES):
        x, y = ll(lon, lat); x /= 2; y /= 2
        a = clamp(q * 3 - n * 0.25)
        pulse = 1 + 0.25 * math.sin(t * 5 + n)
        r = (16 if cap else 10) * pulse
        dd = ImageDraw.Draw(out)
        dd.ellipse([x - r * 2, y - r * 2, x + r * 2, y + r * 2], fill=(232, 190, 90, int(60 * a)))
        dd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 225, 140, int(255 * a)))
        paste_c(out, text_img(name, 40 if cap else 32, (255, 255, 255, 255), 800), x - 95 if lon < 33.4 else x + 95, y - 4, a)
    paste_c(out, text_img('ولاية الجزيرة', 64, GOLD + (255,), 900), OW * 0.18, OH * 0.12, clamp(q * 3))
    return out.convert('RGB')

CUTS = (36.0, 38.6, 40.6, 42.6, 44.0, 45.6)
def scene4(t):
    if t < 36.0: out = shot_coffee(t, 34.0)
    elif t < 38.6: out = shot_page(t, 36.0, 38.6, FULL_PAGE, HEAD_BOX)        # the page itself
    elif t < 40.6: out = shot_canal(t, 38.6)
    elif t < 42.6: out = shot_page(t, 40.6, 42.6, QUOTE_L, QUOTE_R)           # voices from the report
    elif t < 44.0: out = shot_gate(t, 42.6, 44.0)
    elif t < 45.6: out = shot_newsroom(t, 44.0)
    else: out = shot_map(t, 45.6, 48.0)
    if t < 34.4: out = Image.blend(Image.new('RGB', out.size, (255, 255, 255)), out, prog(t, 34.0, 34.4))
    # fast flash cuts on the beat between shots
    for cut in CUTS:
        f = clamp(1 - abs(t - cut) / 0.07)
        if f > 0: out = Image.blend(out, Image.new('RGB', out.size, (255, 255, 255)), f * 0.6)
    return vignette(out, 0.3)

# ================================================================ SCENE 5 aerial + logo
FIELDS = None
def build_fields():
    N = 5200
    im = Image.new('RGB', (N, N), (80, 140, 60))
    d = ImageDraw.Draw(im)
    rnd = random.Random(8)
    greens = [(70, 140, 55), (95, 160, 60), (120, 170, 70), (60, 120, 50), (150, 175, 80), (180, 170, 100)]
    step = 400
    for gx in range(0, N, step):
        for gy in range(0, N, step):
            # strips inside each block
            horiz = rnd.random() < .5
            for s in range(0, step, 50):
                c = rnd.choice(greens)
                if horiz: d.rectangle([gx, gy + s, gx + step, gy + s + 48], fill=c)
                else: d.rectangle([gx + s, gy, gx + s + 48, gy + step], fill=c)
    for k in range(0, N, step):  # canals
        d.line([(k, 0), (k, N)], fill=(60, 140, 200), width=14)
        d.line([(0, k), (N, k)], fill=(170, 150, 110), width=8)
    d.line([(N * .3, 0), (N * .55, N)], fill=(50, 130, 205), width=60)   # main canal
    for v in range(22):  # villages
        vx, vy = rnd.uniform(0, N), rnd.uniform(0, N)
        for h in range(40):
            hx, hy = vx + rnd.gauss(0, 70), vy + rnd.gauss(0, 70)
            d.rectangle([hx, hy, hx + 22, hy + 22], fill=rnd.choice([(220, 200, 160), (200, 180, 140), (240, 230, 210)]))
    return im

LOGO_MASK = None; LOGO_GLOW = None
def build_logo():
    f = font(250, 1000)
    s = 'صَحِيفَةُ نَهْضِ الجَزِيرَةِ'
    bb = f.getbbox(s, direction='rtl', language='ar')
    w, h = bb[2] - bb[0] + 200, bb[3] - bb[1] + 200
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).text((100 - bb[0], 100 - bb[1]), s, font=f, fill=255, direction='rtl', language='ar')
    glow = m.filter(ImageFilter.GaussianBlur(30))
    return m, glow

def gold_text(mask, shimmer):
    w, h = mask.size
    g = vgrad(w, h, [(0, (255, 240, 170)), (0.45, (232, 190, 90)), (0.55, (200, 150, 50)), (1, (150, 100, 30))])
    band = Image.new('L', (w, h), 0)
    bx = lerp(-0.3 * w, 1.3 * w, shimmer)
    ImageDraw.Draw(band).polygon([(bx - 120, 0), (bx + 40, 0), (bx - 80, h), (bx - 240, h)], fill=200)
    band = band.filter(ImageFilter.GaussianBlur(25))
    g = Image.composite(Image.new('RGB', (w, h), (255, 255, 240)), g, band)
    out = Image.new('RGBA', (w, h)); out.paste(g, (0, 0)); out.putalpha(mask)
    return out

def scene5(t):
    if t < 50.4:
        pg = shot_page(t, 48.0, 50.4, GATE_BOX, FULL_PAGE)
        if t < 49.8: return pg
        return Image.blend(pg, scene5_aerial(t), ease(prog(t, 49.8, 50.4)))
    return scene5_aerial(t)

def scene5_aerial(t, logo=True):
    # aerial rise over the fields
    q = ease_io3(prog(t, 49.8, 53.8))
    N = FIELDS.width
    span = lerp(900, 4200, q)       # visible width in field pixels
    ang = lerp(0, 12, q)
    cx = cy = N / 2
    box = (cx - span * .6, cy - span * .6, cx + span * .6, cy + span * .6)
    sq = FIELDS.crop(tuple(int(v) for v in box)).resize((1400, 1400), Image.BILINEAR).rotate(ang, Image.BILINEAR)
    k = 1400 / (span * 1.2)
    vw = int(OW / (OW / (span * k)) )
    vw = int(span * k); vh = int(vw * OH / OW)
    o = (1400 - vw) // 2; oy = (1400 - vh) // 2
    img = sq.crop((o, oy, o + vw, oy + vh)).resize((OW, OH), Image.BILINEAR)
    img = grade(img, sat=1.2, contrast=1.05)
    # haze to newspaper colours, horizon glow
    sky = radial(OW, OH, (90, 190, 190), TEAL_D, 1.1)
    h = ease(prog(t, 51.5, 54.0))
    img = Image.blend(img, sky, h * 0.92)
    img = img.convert('RGBA')
    # gold particles
    d = ImageDraw.Draw(img)
    rnd = random.Random(13)
    for k in range(70):
        x = rnd.uniform(0, OW); y0 = rnd.uniform(0, OH); sp = rnd.uniform(15, 50)
        y = (y0 - (t - 48) * sp) % OH
        a = int(160 * h * (0.5 + 0.5 * math.sin(t * 3 + k)))
        r = rnd.uniform(2, 5)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 220, 130, a))
    # logo
    la = ease(prog(t, 52.6, 54.2))
    if logo and la > 0:
        sc = lerp(0.82, 0.62, ease_io3(prog(t, 52.6, 56)))
        glow = Image.new('RGBA', LOGO_GLOW.size, (255, 200, 90, 0)); glow.putalpha(LOGO_GLOW.point(lambda v: int(v * 0.8 * la)))
        paste_c(img, glow, OW / 2, OH * 0.44, 1.0, sc)
        gt = gold_text(LOGO_MASK, prog(t, 53.4, 55.4))
        paste_c(img, gt, OW / 2, OH * 0.44, la, sc)
        # gold rules
        rl = ease_io3(prog(t, 54.0, 55.0))
        dd = ImageDraw.Draw(img)
        for yy in (OH * 0.44 - 150, OH * 0.44 + 140):
            dd.rectangle([OW / 2 - 520 * rl, yy - 2, OW / 2 + 520 * rl, yy + 2], fill=(232, 190, 90, 220))
        ta = ease(prog(t, 55.0, 56.0))
        paste_c(img, text_img('نُعيدُ للحقيقةِ استقامتَها', 66, (255, 255, 255, 255), 600), OW / 2, OH * 0.66, ta)
        paste_c(img, text_img('العدد الأول  •  ديسمبر 2026', 34, (232, 190, 90, 255), 600), OW / 2, OH * 0.75, ta * 0.9)
    out = img.convert('RGB')
    if t > 59.3: out = Image.blend(out, Image.new('RGB', out.size), prog(t, 59.3, 60.0) * 0.9)
    return out

# ================================================================ driver
def frame(i):
    t = i / FPS
    if t < 10: f = scene1(t)
    elif t < 22: f = scene2(t)
    elif t < 34: f = scene3(t)
    elif t < 48: f = scene4(t)
    else: f = scene5(t)
    return f.tobytes()

def init_assets():
    global ROOM, MARKET, GROUND, WARM_BG, FIELDS, LOGO_MASK, LOGO_GLOW
    ROOM = build_room()
    MARKET, GROUND = build_market()
    WARM_BG = build_warm()
    FIELDS = build_fields()
    LOGO_MASK, LOGO_GLOW = build_logo()
    global PAGE_CANVAS; PAGE_CANVAS = build_page_canvas()

if __name__ == '__main__':
    a = float(sys.argv[1]) if len(sys.argv) > 1 else 0
    b = float(sys.argv[2]) if len(sys.argv) > 2 else DUR
    stills = '--stills' in sys.argv
    init_assets()
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    if stills:
        for s in [float(x) for x in sys.argv[3:] if x != '--stills']:
            Image.frombytes('RGB', (OW, OH), frame(int(s * FPS))).save(os.path.join(HERE, 'out', 'still_%05.1f.jpg' % s), quality=88)
        sys.exit()
    out = os.path.join(HERE, 'out', 'video_silent.mp4')
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}',
                           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out],
                          stdin=subprocess.PIPE)
    idx = range(int(a * FPS), int(b * FPS))
    with Pool(4) as pool:
        for n, buf in enumerate(pool.imap(frame, idx, chunksize=4)):
            ff.stdin.write(buf)
            if n % 60 == 0: print('frame', idx[0] + n, flush=True)
    ff.stdin.close(); ff.wait()
    print('done', out)
