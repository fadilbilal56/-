# Episode renderer (shared engine, Episode 7 copy) — 1280x720 @ 24 fps.  Draws every frame from the shot table
# in episode.py: background + camera, actors (still cut-outs animated with motion),
# props, subtitles, title and end cards.
#   python3 src/render.py out.mp4            full episode (video only)
#   python3 src/render.py stills.png t1 t2…  contact sheet of single frames
import math, os, sys, subprocess, functools
from multiprocessing import Pool
from PIL import ImageChops, Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import episode as E

ROOT = E.ROOT; SERIES = os.path.dirname(ROOT)
W, H, FPS = 1280, 720, 24
FT = f'{SERIES}/teaser/assets/fonts/Lalezar.ttf'; FB = f'{SERIES}/teaser/assets/fonts/CairoBold.ttf'
TL = E.build(); SH = TL['shots']; TOTAL = TL['total']

BGS = {'courtyard': f'{SERIES}/concept_art/env/ENV_Courtyard_r01.png', 'bakery': f'{SERIES}/concept_art/env/ENV_BakeryInt_r01.png',
       'square': f'{SERIES}/concept_art/env/ENV_Square_r01.png', 'garden': f'{SERIES}/concept_art/env/ENV_GrandmaGarden_r01.png',
       'tree': f'{SERIES}/teaser/assets/bg_tree.png', 'alley': f'{SERIES}/teaser/assets/bg_alley.png',
       'bakery2': f'{SERIES}/episode04/assets/env/bakery2.png', 'roof': f'{ROOT}/assets/env/roof.png',
       'tower': f'{SERIES}/episode02/assets/env/tower_top.png', 'hills': f'{SERIES}/episode05/assets/env/hills.png'}

@functools.lru_cache(None)
def bg(name): return Image.open(BGS[name]).convert('RGB').resize((W, H))

@functools.lru_cache(None)
def font(path, size): return ImageFont.truetype(path, size)

@functools.lru_cache(None)
def cut(name): return Image.open(f'{ROOT}/assets/cut/{name}.png').convert('RGBA')

@functools.lru_cache(512)
def sized(name, h, white=0, flip=False, top=1.0):
    im = cut(name); r = h / im.height
    im = im.resize((max(1, int(im.width * r)), max(1, int(h))), Image.LANCZOS)
    if white:
        wl = Image.new('RGBA', im.size, (250, 248, 240, 255))
        a = im.getchannel('A'); im = Image.blend(im, wl, white / 10); im.putalpha(a)
    if flip: im = ImageOps.mirror(im)
    if top < 1: im = im.crop((0, 0, im.width, int(im.height * top)))
    return im

# ---------- easing ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def ein(x): x = clamp(x); return x ** 3
def eob(x):
    x = clamp(x); c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def lerp(a, b, p): return a + (b - a) * p

def mt(m, s):
    """Mark name or number → seconds within shot."""
    if isinstance(m, str) and '+' in m: a_, b_ = m.split('+'); return s['marks'].get(a_, 0.0) + float(b_)
    return s['marks'].get(m, 0.0) if isinstance(m, str) else float(m)

# ---------- drawing ----------
def shadow(fr, cx, y, w, a=1.0):
    s = Image.new('RGBA', (int(w * 1.3) + 2, int(w * 0.28) + 2), (0, 0, 0, 0))
    ImageDraw.Draw(s).ellipse((0, 0, s.width - 1, s.height - 1), fill=(30, 15, 10, int(100 * a)))
    s = s.filter(ImageFilter.GaussianBlur(8)); fr.alpha_composite(s, (int(cx - s.width / 2), int(y - s.height / 2)))

def paste(fr, im, cx, by, sx=1.0, sy=1.0, rot=0.0, alpha=1.0, shad=True):
    w, h = max(1, int(im.width * sx)), max(1, int(im.height * sy))
    c = im.resize((w, h), Image.BILINEAR) if (w, h) != im.size else im
    if rot: c = c.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1: c = c.copy(); c.putalpha(Image.eval(c.getchannel('A'), lambda a: int(a * alpha)))
    if shad: shadow(fr, cx, by - 4, im.width * 0.5 * sx, alpha)
    fr.alpha_composite(c, (int(cx - c.width / 2), int(by - c.height)))

def star(d, x, y, r, col):
    pts = [(x + (r if k % 2 == 0 else r * 0.42) * math.cos(math.pi / 2 + k * math.pi / 5),
            y - (r if k % 2 == 0 else r * 0.42) * math.sin(math.pi / 2 + k * math.pi / 5)) for k in range(10)]
    d.polygon(pts, fill=col)

def sparkles(fr, t, cx, cy, n=16, spread=160, seed=1, col=(255, 222, 90)):
    d = ImageDraw.Draw(fr)
    for k in range(n):
        ph = (t * 0.6 + k / n) % 1.0
        a = k * 2.399 + seed
        dist = spread * (0.3 + 0.7 * ph)
        r = 9 * (1 - ph) + 2
        star(d, cx + dist * math.cos(a), cy + dist * math.sin(a) - 40 * ph, r, col + (int(255 * (1 - ph)),))

def glow(fr, cx, cy, r, col=(255, 210, 90), a=150):
    R = int(r * 1.8); g = Image.new('RGBA', (2 * R, 2 * R), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((R - r, R - r, R + r, R + r), fill=col + (a,))
    g = g.filter(ImageFilter.GaussianBlur(r * 0.35))
    ox, oy = int(cx - R), int(cy - R)
    l, t = max(0, -ox), max(0, -oy); rr, bb = min(2 * R, W - ox), min(2 * R, H - oy)
    if rr > l and bb > t: fr.alpha_composite(g.crop((l, t, rr, bb)), (ox + l, oy + t))

@functools.lru_cache(256)
def text_img(s, path, size, fill, stroke, sc):
    f = font(path, size)
    l, t, r, b = f.getbbox(s, direction='rtl', language='ar', stroke_width=stroke)
    im = Image.new('RGBA', (r - l + 8, b - t + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4 - t), s, font=f, fill=fill, direction='rtl', language='ar', stroke_width=stroke, stroke_fill=sc)
    return im

def text(fr, s, x, y, path, size, fill=(255, 255, 255), stroke=5, sc=(50, 20, 40), alpha=1.0, scale=1.0):
    if alpha <= 0.02 or scale <= 0.05: return
    im = text_img(s, path, max(8, int(size * scale)), fill, max(1, int(stroke * scale)), sc)
    if alpha < 1: im = im.copy(); im.putalpha(Image.eval(im.getchannel('A'), lambda a: int(a * alpha)))
    fr.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))

# ---------- procedural props ----------
@functools.lru_cache(None)
def calendar_img():
    im = Image.new('RGBA', (200, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 10, 199, 239), 12, fill=(252, 247, 232), outline=(150, 110, 70), width=4)
    d.rectangle((4, 14, 195, 60), fill=(200, 60, 50))
    for r in range(4):
        for c in range(5):
            x, y = 22 + c * 36, 84 + r * 38; d.rounded_rectangle((x - 12, y - 12, x + 12, y + 12), 4, fill=(225, 215, 195))
    x, y = 22 + 2 * 36, 84 + 2 * 38
    d.ellipse((x - 24, y - 24, x + 24, y + 24), outline=(220, 30, 30), width=5)
    d.rectangle((x + 30, y - 4, x + 52, y + 12), fill=(240, 180, 90)); d.rectangle((x + 30, y - 10, x + 52, y - 4), fill=(255, 240, 240))
    d.ellipse((x + 52, y - 26, x + 70, y - 8), fill=(90, 190, 120))
    for k in (60, 140): d.ellipse((k - 8, 2, k + 8, 18), fill=(120, 120, 120))
    return im

@functools.lru_cache(None)
def board_img():
    im = Image.new('RGBA', (300, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 299, 219), 14, fill=(120, 75, 40)); d.rounded_rectangle((12, 12, 287, 207), 8, fill=(38, 58, 48))
    rows = [('الفطيرة الذهبية', 30), ('١- كوبان من الطحين', 22), ('٢- ملعقة صغيرة واحدة', 22), ('    من الخميرة!', 22), ('٣- اعجن وغطِّ العجين', 22)]
    y = 40
    for s, sz in rows:
        f = font(FB, sz); d.text((150, y), s, font=f, fill=(240, 240, 225), anchor='mm', direction='rtl', language='ar'); y += 38
    d.line((70, 58, 230, 58), fill=(240, 220, 120), width=2)
    return im

def stripes(w, h, n=8, c1=(205, 45, 45), c2=(245, 232, 205)):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(n): d.rectangle((k * w / n, 0, (k + 1) * w / n, h - 18), fill=c1 if k % 2 == 0 else c2)
    for k in range(n): d.pieslice((k * w / n, h - 36, (k + 1) * w / n, h), 0, 180, fill=c1 if k % 2 == 0 else c2)
    return im

@functools.lru_cache(None)
def pie_img(r=26, shape=0):
    im = Image.new('RGBA', (r * 2 + 4, r * 2 + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if shape == 1: star(d, r + 2, r + 2, r, (214, 150, 60, 255)); star(d, r + 2, r + 2, r * 0.7, (240, 190, 90, 255))
    elif shape == 2:
        d.ellipse((2, 2, 2 * r, 2 * r), fill=(214, 150, 60)); d.ellipse((r * 0.7, -2, 2 * r + 8, 2 * r - 6), fill=(0, 0, 0, 0))
    else:
        d.ellipse((2, 2, 2 * r + 2, 2 * r + 2), fill=(200, 135, 55)); d.ellipse((7, 7, 2 * r - 3, 2 * r - 3), fill=(240, 190, 90))
        for k in range(5): d.ellipse((r - 2 + 9 * math.cos(k * 1.3), r - 2 + 9 * math.sin(k * 1.3), r + 2 + 9 * math.cos(k * 1.3), r + 2 + 9 * math.sin(k * 1.3)), fill=(255, 245, 210))
    return im

# ---------- actors ----------
@functools.lru_cache(None)
def map_img(w):
    h = int(w * 0.72); g = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.rounded_rectangle((0, 0, w - 1, h - 1), int(w * 0.05), fill=(240, 220, 170), outline=(150, 110, 60), width=max(2, w // 60))
    u = w / 100
    d.ellipse((78 * u, 6 * u, 92 * u, 20 * u), fill=(250, 200, 40))  # sun (top right)
    d.rectangle((22 * u, 20 * u, 27 * u, 34 * u), fill=(120, 80, 40)); d.ellipse((12 * u, 5 * u, 37 * u, 24 * u), fill=(60, 140, 70))  # oak
    d.line((20 * u, 30 * u, 26 * u, 36 * u), fill=(200, 40, 40), width=max(2, w // 40)); d.line((26 * u, 30 * u, 20 * u, 36 * u), fill=(200, 40, 40), width=max(2, w // 40))  # X
    pts = [(50 * u, 66 * u), (58 * u, 56 * u), (46 * u, 46 * u), (34 * u, 38 * u)]
    for a_, b_ in zip(pts, pts[1:]): d.line((a_, b_), fill=(120, 90, 60), width=max(2, w // 70))
    d.polygon([(34 * u, 38 * u), (42 * u, 37 * u), (37 * u, 44 * u)], fill=(120, 90, 60))
    d.ellipse((42 * u, 58 * u, 62 * u, 70 * u), fill=(150, 150, 160)); d.arc((47 * u, 61 * u, 57 * u, 68 * u), 20, 160, fill=(60, 40, 40), width=max(1, w // 80))  # rock
    return g

def actor_state(a, s, lt):
    x, y, h = a['x'], a['y'], a['h']; sx = sy = 1.0; rot = a.get('rot', 0.0); white = 0; flip = False; vis = True
    if 'from' in a and lt < mt(a['from'], s): vis = False
    for f in a.get('fx', []):
        k = f[0]; m = mt(f[1], s)
        d = f[2] if len(f) > 2 and isinstance(f[2], (int, float)) else 1.0
        if d >= 98: d = max(0.1, s['dur'] - m)
        p = (lt - m) / d if d else 1.0
        if k == 'fall':
            y = lerp(f[3], f[4], ein(p)); rot = lerp(a.get('rot', 0), 0, eio(p))
            if 1 < p < 1.6: q = (p - 1) / 0.6; sy *= 1 - 0.18 * math.sin(math.pi * q); sx *= 1 + 0.12 * math.sin(math.pi * q)
        elif k == 'lean' and 0 <= p <= 1: x += 30 * eio(p)
        elif k == 'pace' and 0 <= p <= 1:
            u = (lt - m) / 1.6; q = u % 2; x = lerp(f[3], f[4], eio(q if q < 1 else 2 - q)); flip = q >= 1
            y -= abs(math.sin(u * math.pi * 2)) * 14
        elif k == 'enter_up': y += 220 * (1 - eob(p)) if p < 1 else 0
        elif k == 'hop' and 0 <= p <= 1: y -= 70 * math.sin(math.pi * p); sy *= 1 + 0.06 * math.sin(math.pi * p)
        elif k in ('fly_in', 'enter_right'): x = lerp(f[3], f[4], eob(p) if k == 'enter_right' else eio(p))
        elif k in ('run', 'walk'):
            if p > 0:
                x = lerp(f[3], f[4], eio(p) if k == 'walk' else ein(clamp(p)) * 0.6 + clamp(p) * 0.4)
                if p < 1: y -= abs(math.sin((lt - m) * (9 if k == 'run' else 5))) * (22 if k == 'run' else 10)
                flip = f[4] < f[3]
        elif k == 'goggles' and 0 <= p <= 1: y -= 18 * math.sin(math.pi * p / 0.35) if p < 0.35 else 0
        elif k == 'white': white = max(white, int((f[3] if len(f) > 3 else 3) * clamp(p if d > 0.05 else 1)))
        elif k == 'tip' and 0 <= p <= 1: rot = -8 * math.sin(math.pi * p)
        elif k == 'push' and p >= 0:
            if p < 0.6: x -= 70 * eio(p / 0.6)
            elif p < 1.0: x = x - 70 + 330 * eob((p - 0.6) / 0.4); rot = 14 * math.sin(math.pi * (p - 0.6) / 0.4)
            else: x += 260
        elif k == 'rise' and p >= 0: y = lerp(f[3], f[4], eio(p))
        elif k == 'hand_awning' and 0 <= p <= 1: y -= 30 * math.sin(math.pi * p)
        elif k == 'kneel' and p >= 0: y += 50 * eio(p); sy *= 1 - 0.06 * eio(p)
        elif k == 'zigzag' and 0 <= p <= 1: x += 260 * math.sin(lt * 5); y += 40 * math.sin(lt * 11); flip = math.cos(lt * 5) < 0
        elif k == 'shuttle' and 0 <= p <= 1: x = lerp(760, 1100, eio((math.sin((lt - m) * 1.4) + 1) / 2))
        elif k == 'droop' and p >= 0: q = eio(clamp(p)); y += 12 * q; sy *= 1 - 0.07 * q; rot = -6 * q
        elif k == 'shiver' and 0 <= p <= 1: x += 6 * math.sin(lt * 40)
        elif k == 'topple' and 0 <= p <= 1:
            q = eio(clamp(p / 0.25)) * (1 - eio(clamp((p - 0.75) / 0.25))); rot = f[3] * q; y += 30 * q; x += (-1 if f[3] > 0 else 1) * 60 * q
        elif k == 'flyto' and p >= 0:
            q = eio(clamp(p)); x = lerp(f[3], f[5], q); y = lerp(f[4], f[6], q) - 80 * math.sin(math.pi * clamp(p)); flip = f[5] < f[3]
        elif k == 'skate' and p >= 0:
            q = clamp(p); x = lerp(f[3], f[4], q); y -= 6 * math.sin(lt * 7); rot = 7 if f[4] > f[3] else -7; flip = f[4] < f[3]
        elif k == 'munch' and 0 <= p <= 1: sy *= 1 + 0.03 * abs(math.sin(lt * 14))
        elif k == 'push_door' and 0 <= p <= 1: x += 10 * math.sin(lt * 18) - 20 * p; rot = 6
        elif k == 'balloon' and 0 <= p <= 1:
            g = eio(clamp(min(1.0, p / 0.3, (1 - p) / 0.15))); sx *= 1 + 0.55 * g; sy *= 1 + 0.42 * g
            y -= (f[3] if len(f) > 3 else 120) * g + 10 * math.sin(lt * 3) * g; rot += 6 * math.sin(lt * 2) * g
        elif k == 'puff' and 0 <= p <= 1: g = math.sin(math.pi * p); sx *= 1 + 0.3 * g; sy *= 1 + 0.22 * g
        elif k == 'crest' and 0 <= p <= 1: sy *= 1 + 0.12 * math.sin(lt * 9); rot += 6 * math.sin(lt * 5)
        elif k == 'spacehop' and p >= 0:
            q = clamp(p); x = lerp(f[3], f[4], q); n_ = f[5] if len(f) > 5 else 4
            if p < 1: y -= 150 * abs(math.sin(math.pi * n_ * q)); rot = -5 + 3 * math.sin(lt * 4)
            flip = f[4] < f[3]
        elif k == 'circle' and 0 <= p <= 1: a_ = 2 * math.pi * eio(p); x = f[3] + f[4] * math.sin(a_); y += 10 * (1 - math.cos(a_)) - 5 * abs(math.sin(lt * 8)); flip = math.cos(a_) < 0
        elif k == 'crawl' and p >= 0: x = lerp(f[3], f[4], clamp(p)); sy *= 0.72; sx *= 1.12; y -= 3 * abs(math.sin(lt * 6)) if p < 1 else 0
        elif k == 'back' and p >= 0: x = lerp(f[3], f[4], clamp(p)); flip = f[4] > f[3]; y -= 5 * abs(math.sin(lt * 5)) if p < 1 else 0
        elif k == 'step' and p >= 0: x = lerp(f[3], f[4], clamp(p)); flip = f[4] < f[3]; y -= 6 * max(0, math.sin(lt * math.pi * 1.2)) if p < 1 else 0
        elif k == 'face' and lt >= m: flip = True
        elif k == 'float' and p >= 0: q = eio(clamp(p)); x = lerp(f[3], f[4], q); y = lerp(f[5], f[6], q) + 14 * math.sin(lt * 1.6); rot = 5 * math.sin(lt * 1.1)
        elif k == 'nod' and 0 <= p <= 1: rot = 5 * math.sin(lt * 9)
        elif k == 'upside' and 0 <= p <= 1: rot = 180 * eio(clamp(min(p * 5, (1 - p) * 5)))
        elif k == 'sink' and p >= 0: y += 70 * eio(clamp(p)); rot = 0
        elif k == 'roll_with':
            bx, by_, bh = prop_ball(s, lt); x = bx; y = by_ - bh * 0.86
    if a.get('hover'): y += 9 * math.sin(lt * 6 + a['x']); sx *= 1 + 0.03 * math.sin(lt * 30)
    return x, y, h, sx, sy, rot, white, flip, vis

def speaking(s, lt, n):
    for a0, a1, who, i in s['spk']:
        if a0 <= lt <= a1 and (who == n or (i in E.CHORUS and n in ('filfoul', 'lulu', 'bunduq', 'zaq'))): return lt - a0
    return None

def draw_actor(fr, a, s, lt):
    n = a['n']; x, y, h, sx, sy, rot, white, flip, vis = actor_state(a, s, lt)
    if not vis: return
    sp = speaking(s, lt, n)
    if sp is not None:  # talking bob: quick squash-stretch rhythm
        sy *= 1 + 0.025 * abs(math.sin(sp * 11)); sx *= 1 - 0.012 * abs(math.sin(sp * 11)); rot += 1.5 * math.sin(sp * 3.1)
    elif not a.get('sleep'):
        sy *= 1 + 0.008 * math.sin(lt * 2.2 + x)  # breathing
    top = 0.52 if a.get('stuck_mass') else 1.0
    im = sized(n, int(h), white, flip, top)
    sleep = a.get('sleep') or ('sleep_until' in a and lt < mt(a['sleep_until'], s))
    if a.get('stuck_mass'):
        paste(fr, im, x, y + im.height * 0.0 + h * 0.48, sx, sy, rot, shad=False)
    else:
        paste(fr, im, x, y, sx, sy, rot, shad=not a.get('hover') and y > 500)
    for f in a.get('fx', []):
        if f[0] == 'hush':
            m = mt(f[1], s)
            if m <= lt <= m + f[2]:
                d = ImageDraw.Draw(fr); cx, cy = x + (h * 0.01), y - h * (f[3] if len(f) > 3 else 0.49)
                for sgn in (-1, 1):
                    d.ellipse((cx + sgn * h * 0.07 - h * 0.11, cy - h * 0.05, cx + sgn * h * 0.07 + h * 0.11, cy + h * 0.05), fill=(f[4] if len(f) > 4 else (40, 110, 220)), outline=(120, 80, 60), width=3)
    if a.get('stuck'):
        dough = sized('dough_ball', int(h * 0.32))
        for dx, dy, sc in ((-0.28, 0.55, 1.0), (0.3, 0.5, 0.9), (0.0, 0.83, 0.8), (0.12, 0.05, 0.7)):
            paste(fr, dough, x + dx * h, y - dy * h + dough.height * sc / 2, sc, sc, shad=False)
    if sleep:
        for k in range(3):
            ph = (lt * 0.5 + k / 3) % 1
            text(fr, 'z', x + 40 + 40 * ph, y - h - 10 - 70 * ph, FT, int(26 + 20 * ph), (255, 255, 255), 3, (60, 60, 120), alpha=1 - ph)

# ---------- props ----------
def prop_ball(s, lt):
    for p in s['props']:
        if p['n'] == 'dough_ball':
            x, y, h = p['x'], p['y'], p['h']
            for f in p.get('fx', []):
                m = mt(f[1], s); d = f[2]; q = clamp((lt - m) / d)
                if f[0] == 'roll': x = lerp(f[3], f[4], eio(q) * 0.3 + q * 0.7)
                if f[0] == 'grow': h = lerp(f[3], f[4], eio(q))
            return x, y, h
    return 640, 690, 300

def actor_at(s, lt, name):
    for a in s['actors']:
        if a['n'] == name:
            x, y, h, sx, sy, rot, white, flip, vis = actor_state(a, s, lt); return x, y, h, flip
    return None

def kite_state(p, s, lt):
    x, y, rot, air = p['x'], p['y'], p.get('rot', 0.0), p.get('air', False)
    for f in p.get('fx', []):
        if f[0] in ('follow', 'anchor'): continue
        m = mt(f[1], s); d = f[2]; q = (lt - m) / d if d else 1
        if f[0] == 'drag' and q >= 0:
            x = lerp(f[3], f[4], clamp(q)); air = False
            rot = 70 + (6 * math.sin(lt * 14) if q < 1 else 0); y = p['y'] - (abs(math.sin(lt * 9)) * 10 if q < 1 else 0)
        elif f[0] == 'lift' and q >= 0:
            x = lerp(f[3], f[5], eio(q)); y = lerp(f[4], f[6], eio(q)); air = True; rot = lerp(70, 0, eio(q))
    for f in p.get('fx', []):
        if f[0] == 'follow' and lt >= mt(f[4] if len(f) > 4 else 0, s):
            a = actor_at(s, lt, f[1])
            if a: x, y, air, rot = a[0] + f[2], a[1] - a[2] + f[3], True, 0
            if a and len(f) > 5 and lt >= mt(f[5], s):  # dropped: lies on the hay beside the actor
                return a[0] + f[2] + 90, a[1] - 40, 65, False
    if air: x += 12 * math.sin(lt * 1.7); y += 10 * math.sin(lt * 2.3); rot += 7 * math.sin(lt * 1.9)
    return x, y, rot, air

def kite_diamond(d, x, y, r, cols):
    t, rr, b, l = (x, y - r * 1.25), (x + r * 0.85, y - r * 0.2), (x, y + r), (x - r * 0.85, y - r * 0.2)
    c = (x, y - r * 0.2)
    for k, (a, b_) in enumerate([(t, rr), (rr, b), (b, l), (l, t)]): d.polygon([c, a, b_], fill=cols[k % len(cols)])
    d.line([t, b], fill=(90, 60, 30), width=2); d.line([l, rr], fill=(90, 60, 30), width=2)

# ---------- EP7 plants ----------
def draw_flower_at(fr, x, y, h, look=0.0, ph=0.0, face=True, droop=0.0, sc=1.0):
    """Sunflower: stem from (x,y) up h; head turns by look (-1..1), droops by droop (0..1)."""
    d = ImageDraw.Draw(fr); sw = 1 + 0.02 * math.sin(ph * 1.3)
    hx = x + 18 * math.sin(ph * 0.9) * 0.3 + look * 10 + droop * h * 0.25; hy = y - h + droop * h * 0.3
    d.line((x, y, (x + hx) / 2 - 8, (y + hy) / 2, hx, hy), fill=(70, 140, 50), width=max(4, int(h * 0.045)))
    for k in (0, 1):
        ly = y - h * (0.35 + 0.2 * k); sgn = 1 if k else -1
        d.ellipse((x + sgn * h * 0.02 - (h * 0.14 if sgn < 0 else 0), ly - h * 0.04, x + sgn * h * 0.02 + (h * 0.14 if sgn > 0 else 0), ly + h * 0.04), fill=(90, 170, 60))
    R = h * 0.2 * sc; wx = 1 - 0.35 * abs(look)
    for k in range(16):
        a = k * math.pi / 8 + droop * 0.6
        px, py = hx + math.cos(a) * R * wx, hy + math.sin(a) * R
        d.ellipse((px - R * 0.38 * wx, py - R * 0.38, px + R * 0.38 * wx, py + R * 0.38), fill=(255, 205, 30), outline=(220, 150, 10))
    cx = hx + look * R * 0.25; r = R * 0.62
    d.ellipse((cx - r * wx, hy - r, cx + r * wx, hy + r), fill=(120, 70, 30), outline=(90, 50, 20), width=2)
    if face:
        ex = r * 0.35 * wx; ey = hy - r * 0.15 + droop * r * 0.3
        for sg in (-1, 1): d.ellipse((cx + sg * ex - r * 0.1 + look * r * 0.2, ey - r * 0.13, cx + sg * ex + r * 0.1 + look * r * 0.2, ey + r * 0.13), fill=(30, 20, 10))
        my = hy + r * 0.3
        if droop > 0.5: d.arc((cx - r * 0.3, my, cx + r * 0.3, my + r * 0.4), 200, 340, fill=(30, 20, 10), width=3)
        else: d.arc((cx - r * 0.35 + look * r * 0.2, my - r * 0.3, cx + r * 0.35 + look * r * 0.2, my + r * 0.15), 20, 160, fill=(30, 20, 10), width=3)

def draw_sunflower(fr, p, s, lt, f_):
    h = p['h']; look = p.get('look', 0.0)
    f = f_('grow')
    if f: h = lerp(f[3], h, eio(clamp((lt - mt(f[1], s)) / f[2])))
    f = f_('turn')
    if f: look = lerp(look, f[3], eio(clamp((lt - mt(f[1], s)) / f[2])))
    draw_flower_at(fr, p['x'], p['y'], h, look, lt + p['x'] * 0.01, face=p.get('face', True))

def draw_sprout(fr, p, s, lt, f_):
    x, y, h = p['x'], p['y'], p['h']; dr = p.get('droop', 0.0); smile = p.get('smile', True)
    for f in p.get('fx', []):
        m = mt(f[1], s); q = clamp((lt - m) / f[2]) if f[2] > 0 else (1.0 if lt >= m else 0.0)
        if f[0] == 'droop' and lt >= m: dr = eio(q)
        if f[0] == 'perk' and lt >= m: dr = dr * (1 - eio(q))
        if f[0] == 'move' and lt >= m: x = lerp(f[3], f[4], eio(q)); y -= 50 * math.sin(math.pi * q) if q < 1 else 0
        if f[0] == 'wobble' and 0 <= q < 1: x += 8 * math.sin(lt * 30)
        if f[0] == 'pull' and 0 <= q < 1: h *= 1 + 0.25 * abs(math.sin(lt * 6))
        if f[0] == 'dig' and 0 <= q < 1:
            y -= 40 * math.sin(math.pi * q); d = ImageDraw.Draw(fr)
            for k in range(14):
                a = k * 0.45 + 0.2; r = 30 + 160 * q
                d.ellipse((p['x'] + math.cos(a) * r * 0.9 - 6, p['y'] - math.sin(a) * r * (1 - q) * 1.2 - 6, p['x'] + math.cos(a) * r * 0.9 + 6, p['y'] - math.sin(a) * r * (1 - q) * 1.2 + 6), fill=(120, 80, 45))
    d = ImageDraw.Draw(fr)
    d.chord((p['x'] - 55, p['y'] - 24, p['x'] + 55, p['y'] + 24), 180, 360, fill=(125, 85, 50))
    tx = x + dr * h * 0.5; ty = y - h * (1 - 0.45 * dr)
    d.line((x, y, x + dr * h * 0.1, y - h * 0.5, tx, ty), fill=(80, 160, 60), width=7)
    sw = math.sin(lt * 2.2) * 4
    for sg in (-1, 1):
        lx, ly = tx, ty
        d.ellipse((lx + (sg * 4 if sg > 0 else -40) , ly - 14 + sw * sg + dr * 18, lx + (40 if sg > 0 else -4), ly + 6 + sw * sg + dr * 18), fill=(110, 195, 70), outline=(60, 130, 40))
    if smile:
        for sg in (-1, 1): d.ellipse((tx + sg * 9 - 3, ty - 12, tx + sg * 9 + 3, ty - 6), fill=(30, 40, 20))
        if dr > 0.5: d.arc((tx - 8, ty - 2, tx + 8, ty + 8), 200, 340, fill=(30, 40, 20), width=2)
        else: d.arc((tx - 8, ty - 8, tx + 8, ty + 2), 20, 160, fill=(30, 40, 20), width=2)

def draw_note(d, x, y, sz, col, beam=0):
    sz = max(4, sz); w_ = max(2, int(sz / 6))
    d.ellipse((x - sz * 0.55, y - sz * 0.38, x + sz * 0.45, y + sz * 0.38), fill=col, outline=(40, 30, 30), width=1)
    d.line((x + sz * 0.4, y, x + sz * 0.4, y - sz * 1.7), fill=col, width=w_)
    if beam:
        d.ellipse((x + sz * 0.9, y - sz * 0.25 - sz * 0.3, x + sz * 1.9, y + sz * 0.5 - sz * 0.3), fill=col, outline=(40, 30, 30), width=1)
        d.line((x + sz * 1.85, y - sz * 0.3, x + sz * 1.85, y - sz * 2.0), fill=col, width=w_)
        d.line((x + sz * 0.4, y - sz * 1.7, x + sz * 1.85, y - sz * 2.0), fill=col, width=w_ * 2)
    else: d.line((x + sz * 0.4, y - sz * 1.7, x + sz * 1.0, y - sz * 1.1), fill=col, width=w_)

def yarn(d, x, y, r, col=(90, 140, 230), dk=(40, 80, 170)):
    d.ellipse((x - r, y - r, x + r, y + r), fill=col, outline=dk, width=3)
    for k in range(3): d.arc((x - r * (0.9 - k * 0.2), y - r * 0.8, x + r * (0.5 + k * 0.15), y + r * 0.9), 200 + k * 25, 340 + k * 15, fill=dk, width=2)
    d.arc((x - r * 0.7, y - r * 0.9, x + r * 0.9, y + r * 0.4), 30, 150, fill=dk, width=2)

def heart(d, x, y, r, col):
    d.ellipse((x - r, y - r * 0.6, x, y + r * 0.3), fill=col); d.ellipse((x, y - r * 0.6, x + r, y + r * 0.3), fill=col)
    d.polygon([(x - r * 0.95, y), (x + r * 0.95, y), (x, y + r * 1.1)], fill=col)

def item20(fr, it, x, y, u, rot=0.0):
    """Trade items of EP20, drawn centred on (x, y) at size u."""
    if it in ('walnut', 'basket'):
        paste(fr, sized(it, int(u * (0.8 if it == 'walnut' else 1.2))), x, y + u * 0.45, rot=rot, shad=False); return
    im = Image.new('RGBA', (int(u * 1.6), int(u * 1.6)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = u * 0.8; w = max(2, int(u / 25))
    if it == 'comb':
        d.rounded_rectangle((c - u * 0.45, c - u * 0.18, c + u * 0.45, c - u * 0.02), 6, fill=(200, 120, 80), outline=(120, 60, 30), width=w)
        for k in range(10): xx = c - u * 0.4 + k * u * 0.088; d.line((xx, c - u * 0.02, xx, c + u * 0.2), fill=(200, 120, 80), width=w + 1)
    elif it == 'hat':
        d.ellipse((c - u * 0.6, c - u * 0.05, c + u * 0.6, c + u * 0.22), fill=(235, 200, 110), outline=(160, 120, 50), width=w)
        d.chord((c - u * 0.3, c - u * 0.35, c + u * 0.3, c + u * 0.2), 180, 360, fill=(240, 210, 120), outline=(160, 120, 50), width=w)
        d.line((c - u * 0.3, c + u * 0.0, c + u * 0.3, c + u * 0.0), fill=(200, 70, 60), width=w * 2)
    elif it == 'teapot':
        d.ellipse((c - u * 0.35, c - u * 0.25, c + u * 0.35, c + u * 0.3), fill=(200, 170, 60), outline=(120, 90, 20), width=w)
        d.polygon([(c + u * 0.3, c), (c + u * 0.6, c - u * 0.28), (c + u * 0.62, c - u * 0.2), (c + u * 0.32, c + u * 0.12)], fill=(200, 170, 60), outline=(120, 90, 20))
        d.arc((c - u * 0.6, c - u * 0.2, c - u * 0.2, c + u * 0.2), 90, 270, fill=(120, 90, 20), width=w + 2)
        d.chord((c - u * 0.18, c - u * 0.4, c + u * 0.18, c - u * 0.15), 180, 360, fill=(220, 190, 80), outline=(120, 90, 20), width=w)
    elif it == 'chair':
        col, dk = (170, 110, 60), (100, 60, 30)
        d.rectangle((c - u * 0.35, c - u * 0.05, c + u * 0.35, c + u * 0.07), fill=col, outline=dk, width=w)
        for xx in (-0.3, 0.27): d.rectangle((c + u * xx, c + u * 0.07, c + u * xx + u * 0.06, c + u * 0.5), fill=col, outline=dk)
        d.rectangle((c - u * 0.35, c - u * 0.55, c - u * 0.27, c - u * 0.05), fill=col, outline=dk)
        for yy in (-0.5, -0.3): d.rectangle((c - u * 0.35, c + u * yy, c + u * 0.1, c + u * yy + u * 0.06), fill=col, outline=dk)
    elif it == 'cushion':
        d.rounded_rectangle((c - u * 0.45, c - u * 0.2, c + u * 0.45, c + u * 0.2), int(u * 0.15), fill=(210, 70, 80), outline=(130, 30, 40), width=w)
        d.ellipse((c - 5, c - 5, c + 5, c + 5), fill=(250, 210, 90))
    elif it == 'rug':
        d.rounded_rectangle((c - u * 0.55, c - u * 0.14, c + u * 0.55, c + u * 0.14), int(u * 0.13), fill=(70, 110, 180), outline=(30, 50, 110), width=w)
        for k in range(5): xx = c - u * 0.4 + k * u * 0.2; d.line((xx, c - u * 0.13, xx, c + u * 0.13), fill=(240, 200, 80), width=w + 1)
    elif it == 'umbrella':
        d.line((c - u * 0.5, c + u * 0.1, c + u * 0.45, c + u * 0.1), fill=(90, 60, 40), width=w + 1)
        d.polygon([(c - u * 0.35, c + u * 0.1), (c + u * 0.3, c - u * 0.06), (c + u * 0.3, c + u * 0.26)], fill=(90, 170, 110), outline=(40, 100, 60))
        d.arc((c - u * 0.6, c + u * 0.05, c - u * 0.4, c + u * 0.25), 90, 270, fill=(90, 60, 40), width=w + 1)
    elif it == 'bucket':
        d.polygon([(c - u * 0.3, c - u * 0.25), (c + u * 0.3, c - u * 0.25), (c + u * 0.22, c + u * 0.28), (c - u * 0.22, c + u * 0.28)], fill=(160, 170, 180), outline=(90, 100, 110))
        d.arc((c - u * 0.3, c - u * 0.55, c + u * 0.3, c + u * 0.05), 200, 340, fill=(90, 100, 110), width=w)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC)
    fr.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))

def draw_prop(fr, p, s, lt, front):

    n = p['n']; fx = p.get('fx', [])
    is_front = p.get('front', False) or n in ('pom_fly', 'poms', 'kite_small', 'paper_ball', 'paper_hold', 'scratch', 'giant_kite', 'flour_sack', 'checklist', 'lantern_hold', 'mic', 'fish_drawing', 'pots', 'pebbles', 'paper_storm', 'paper_pile', 'trade_stack', 'golden_pie', 'door_jambs', 'gift_box', 'disguise', 'yarn_bag', 'rumor_fly', 'greet', 'salt_fly', 'pie_rope', 'whirl', 'list3', 'bread_count', 'cart', 'butterfly', 'rain', 'carry', 'tail_shield', 'notes', 'spray', 'songsheet', 'lens', 'cert', 'hide_basket', 'map', 'drawings', 'sniff', 'qmarks', 'hay', 'confetti', 'thermo', 'heart', 'cap', 'foam', 'big_bubble', 'mop', 'paper', 'water_can', 'grabber', 'hat', 'chart', 'zzz', 'pencil_cup_front', 'wall', 'awning', 'table', 'window_dough', 'ticker', 'flowers', 'lanterns')
    if is_front != front: return
    def f_(k):
        for f in fx:
            if f[0] == k: return f
    if n == 'calendar':
        paste(fr, calendar_img().resize((int(200 * p['h'] / 240), p['h'])), p['x'], p['y'] + p['h'] / 2, shad=False)
    elif n == 'board':
        im = board_img(); r = p['h'] / im.height; sc = 1.0
        f = f_('pop_in')
        if f: sc = eob((lt - mt(f[1], s)) / f[2]) if lt > mt(f[1], s) else 0
        if sc > 0.02: paste(fr, im, p['x'], p['y'] + p['h'] / 2, r * sc, r * sc, shad=False)
    elif n == 'yeast_jar':
        im = sized('yeast_jar', p['h']); rot = 0; x, y = p['x'], p['y']
        if f_('jiggle'): rot = 6 * math.sin(lt * 17) * (0.5 + 0.5 * math.sin(lt * 1.3))
        f = f_('follow_tip')
        if f:
            m = mt(f[1], s); q = clamp((lt - m) / 0.6)
            x = lerp(330, 470, eio(q)); y = lerp(470, 440, q); rot = lerp(0, 125, eio(q))
            if lt > m + 0.4:
                d = ImageDraw.Draw(fr)
                for k in range(26):
                    ph = (lt * 1.8 + k / 26) % 1; xx = 500 + 12 * math.sin(k * 3.7); yy = 450 + 190 * ph
                    d.ellipse((xx - 4, yy - 4, xx + 4, yy + 4), fill=(255, 215, 80, 230))
                sparkles(fr, lt, 500, 600, 10, 90, 3)
        paste(fr, im, x, y + im.height / 2, rot=rot, shad=False)
        glow(fr, x, y, p['h'] * 0.6, a=60)
    elif n == 'bell':
        y = p['y']; f = f_('lower')
        if f: y = lerp(f[3], f[4], eio(clamp((lt - mt(f[1], s)) / f[2])))
        if p.get('rope'): ImageDraw.Draw(fr).line((p['x'], -10, p['x'], y - p['h'] + 10), fill=(150, 110, 60), width=6)
        g = p.get('shine', 0); f = f_('polish')
        if f: g = clamp((lt - mt(f[1], s)) / f[2])
        if g > 0: glow(fr, p['x'], y - p['h'] / 2, p['h'] * 0.8, (255, 220, 120), int(150 * g))
        sw = 3 * math.sin(lt * 2) if p.get('swing') else 0
        paste(fr, sized('bell', p['h']), p['x'], y, rot=sw, shad=False)
        if g > 0.3: sparkles(fr, lt, p['x'], y - p['h'] / 2, 12, p['h'] * 0.7, 4)
    elif n == 'pillow':
        x, y = p['x'], p['y']; f = f_('fly')
        if f:
            q = clamp((lt - mt(f[1], s)) / f[2]); x = lerp(f[3], f[5], eio(q)); y = lerp(f[4], f[6], eio(q)) - 120 * math.sin(math.pi * q)
            if q >= 1 and p.get('vanish'): return
        paste(fr, sized(p.get('c', 'pillow'), p['h']), x, y, rot=10 * math.sin(lt * 4 + p['x']), shad=False)
    elif n == 'pile':
        q = p.get('q', 1.0); f = f_('grow')
        if f: q = lerp(f[3], f[4], eio(clamp((lt - mt(f[1], s)) / f[2])))
        f = f_('shrink')
        if f: q = lerp(f[3], f[4], eio(clamp((lt - mt(f[1], s)) / f[2])))
        cols = ('pillow_r', 'pillow_y', 'pillow_b', 'pillow_g', 'pillow'); ph = p.get('ph', 70)
        k = 0; nshow = int(43 * q + 0.5)
        for r in range(9):
            nrow = 9 - r
            for c in range(nrow):
                if k >= nshow: break
                xx = p['x'] + (c - (nrow - 1) / 2) * ph * 1.25 + 8 * math.sin(k * 2.3); yy = p['y'] - r * ph * 0.62
                paste(fr, sized(cols[k % 5], ph), xx, yy, rot=9 * math.sin(k * 1.7), shad=False); k += 1
    elif n == 'dough_bowl':
        dome = p.get('dome', 1.0); f = f_('dome')
        if f: dome = lerp(f[3], f[4], eio((lt - mt(f[1], s)) / f[2]))
        f = f_('bubble'); pulse = 0
        if f and lt > mt(f[1], s): pulse = 0.08 * math.exp(-3 * (lt - mt(f[1], s))) * math.sin((lt - mt(f[1], s)) * 25)
        im = sized('dough_bowl', p['h'])
        paste(fr, im, p['x'], p['y'], 1 + pulse, dome * (1 - pulse))
    elif n == 'dough_ball':
        x, y, h = prop_ball(s, lt); sx = sy = 1.0; rot = 0
        if f_('breathe'): b = 0.025 * math.sin(lt * 2.4); sx += b; sy -= b * 0.6
        f = f_('roll')
        if f: dist = x - f[3]; rot = math.degrees(dist / (h / 2)) * 1.0
        f = f_('squash')
        if f and lt > mt(f[1], s):
            q = clamp((lt - mt(f[1], s)) / f[2]); sx *= 1 + 0.16 * math.sin(math.pi * q) * (1 - q * 0.5); sy *= 1 - 0.12 * math.sin(math.pi * q)
        paste(fr, sized('dough_ball', int(h)), x, y, sx, sy, rot)
    elif n in ('golden_leaf', 'golden_bell_leaf', 'golden_bread_leaf', 'golden_hourglass_leaf', 'golden_door_leaf'):
        f = f_('leaf_grow'); sc = 1.0
        if f: m = mt(f[1], s); sc = eob((lt - m) / f[2]) if lt > m else 0
        if sc > 0.02:
            glow(fr, p['x'], p['y'], p['h'] * (0.9 + 0.1 * math.sin(lt * 3)) * sc, a=120)
            paste(fr, sized('golden_leaf', p['h']), p['x'], p['y'] + p['h'] * sc / 2, sc, sc, 8 * math.sin(lt * 1.5), shad=False)
            if n == 'golden_bell_leaf' and sc > 0.3:
                b = sized('bell', int(p['h'] * 0.32 * sc)); b2 = ImageEnhance.Brightness(b).enhance(1.3)
                paste(fr, b2, p['x'], p['y'] + p['h'] * sc * 0.28, shad=False)
            if n == 'golden_bread_leaf' and sc > 0.3:
                d = ImageDraw.Draw(fr); cx, cy, r = p['x'], p['y'] + p['h'] * sc * 0.25, p['h'] * 0.2 * sc
                d.ellipse((cx - r, cy - r * 0.6, cx + r, cy + r * 0.45), fill=(255, 205, 90), outline=(190, 130, 30), width=3)
                d.arc((cx - r * 0.6, cy - r * 0.5, cx + r * 0.1, cy), 200, 340, fill=(255, 240, 180), width=3)
            if n == 'golden_hourglass_leaf' and sc > 0.3:
                d = ImageDraw.Draw(fr); cx, cy, r = p['x'], p['y'] + p['h'] * sc * 0.25, p['h'] * 0.18 * sc
                d.rectangle((cx - r, cy - r * 1.3, cx + r, cy - r * 1.1), fill=(170, 110, 30)); d.rectangle((cx - r, cy + r * 1.1, cx + r, cy + r * 1.3), fill=(170, 110, 30))
                d.polygon([(cx - r * 0.8, cy - r * 1.1), (cx + r * 0.8, cy - r * 1.1), (cx, cy), (cx + r * 0.8, cy + r * 1.1), (cx - r * 0.8, cy + r * 1.1), (cx, cy)], fill=(255, 235, 160), outline=(170, 110, 30))
                d.polygon([(cx - r * 0.5, cy + r * 1.1), (cx + r * 0.5, cy + r * 1.1), (cx, cy + r * 0.4)], fill=(240, 190, 70))
            if n == 'golden_door_leaf' and sc > 0.3:
                d = ImageDraw.Draw(fr); cx, cy, r = p['x'], p['y'] + p['h'] * sc * 0.25, p['h'] * 0.16 * sc
                d.rounded_rectangle((cx - r * 0.8, cy - r * 1.4, cx + r * 0.8, cy + r * 1.2), int(r * 0.6), fill=(255, 215, 110), outline=(170, 110, 30), width=3)
                d.polygon([(cx - r * 0.8, cy - r * 1.3), (cx + r * 0.2, cy - r * 1.1), (cx + r * 0.2, cy + r * 1.1), (cx - r * 0.8, cy + r * 1.2)], fill=(200, 140, 50))
                d.ellipse((cx, cy - 4, cx + 8, cy + 4), fill=(170, 110, 30))
            sparkles(fr, lt, p['x'], p['y'], 18, p['h'] * 1.1 * sc, 7)
    elif n == 'walnut':
        x, y = p['x'], p['y']; f = f_('fly')
        if f:
            m = mt(f[1], s)
            if lt < m and p.get('appear'): return
            q = clamp((lt - m) / f[2]); x = lerp(f[3], f[5], eio(q)); y = lerp(f[4], f[6], eio(q)) - 140 * math.sin(math.pi * q)
            if q >= 1 and p.get('vanish'): return
        paste(fr, sized('walnut', p['h']), x, y, rot=lt * 200 if f else 0, shad=False)
    elif n == 'store_door':
        b = p.get('b', 0.0); f = f_('bulge')
        if f: b = lerp(f[3], f[4], eio(clamp((lt - mt(f[1], s)) / f[2])))
        fb = f_('burst'); burst = fb is not None and lt >= mt(fb[1], s)
        if fb is not None and p.get('opened'): burst = True
        im = sized('store_door', p['h']); hx = p['x'] - im.width * 0.07; hy = p['y'] - im.height * 0.37
        rx, ry = im.width * 0.26, im.height * 0.2
        if not burst:
            sh = 4 * b * math.sin(lt * 30) if b > 0.5 else 0
            paste(fr, im, p['x'] + sh, p['y'], 1 + 0.06 * b * (1 + 0.5 * math.sin(lt * 5)), 1 + 0.03 * b, shad=False)
            if b > 0.35:  # nuts peeking out round the door
                for k in range(int(10 * b)):
                    a_ = k * 0.63 + 0.3; paste(fr, sized('walnut', 30), hx + rx * 1.02 * math.cos(a_), hy + ry * 1.02 * math.sin(a_) + 15, rot=k * 40, shad=False)
        else:
            paste(fr, im, p['x'], p['y'], shad=False)
            ImageDraw.Draw(fr).ellipse((hx - rx, hy - ry, hx + rx, hy + ry), fill=(45, 28, 18, 255))
            if not p.get('opened'):
                q = clamp((lt - mt(fb[1], s)) / 1.4)
                if q < 1:
                    door = im.crop((int(im.width / 2 - im.width * 0.07 - rx), int(im.height * 0.63 - ry), int(im.width / 2 - im.width * 0.07 + rx), int(im.height * 0.63 + ry)))
                    paste(fr, door, hx + 700 * q, hy + ry - 520 * math.sin(math.pi * q * 0.9) + 200 * q * q, rot=540 * q, shad=False)
    elif n == 'nut_river':
        m = mt(p.get('start', 0), s); sx0 = p['x']; dr = p.get('dir', 1); wrap = p.get('wrap', False)
        if lt < m: return
        u = lt - m; nk = p.get('count', 140); amt = p.get('q', 1.0)
        f = f_('ebb')
        if f: amt = lerp(1.0, 0.0, clamp((lt - mt(f[1], s)) / f[2]))
        for k in range(int(nk * amt)):
            dl = (k * 0.618) % 1 * p.get('spread', 2.5); ph = u - dl
            if ph < 0 and not wrap: continue
            v = 260 + 140 * ((k * 0.37) % 1)
            x = sx0 + dr * ph * v
            if wrap: x = (x + 100) % (W + 200) - 100
            elif not (-60 < x < W + 60): continue
            yb = p['y'] - 70 * ((k * 0.73) % 1)
            y = yb - abs(math.sin(ph * 6 + k)) * 18
            if not wrap and ph < 0.4: y = lerp(p.get('y0', yb), yb, ph / 0.4) - 60 * math.sin(math.pi * ph / 0.4)
            paste(fr, sized('walnut', 34 + (k % 4) * 4), x, y, rot=ph * 400 * dr, shad=False)
    elif n == 'nut_heap':
        q = p.get('q', 1.0); f = f_('shrink')
        if f: q = lerp(f[3], f[4], eio(clamp((lt - mt(f[1], s)) / f[2])))
        for k in range(int(p.get('count', 90) * q)):
            x = p['x'] + (((k * 0.618) % 1) - 0.5) * p.get('w', 1100); y = p['y'] - 60 * ((k * 0.41) % 1)
            paste(fr, sized('walnut', 30 + (k % 3) * 5), x, y, rot=k * 37, shad=False)
    elif n == 'basket':
        fill = p.get('fill', 0.0); f = f_('fill')
        if f: fill = lerp(f[3], f[4], eio(clamp((lt - mt(f[1], s)) / f[2])))
        im = sized('basket', p['h']); rim = p['y'] - im.height * 0.78; w = im.width * 0.62
        nn = int(40 * fill); k = 0
        for r in range(8):
            for c in range(8 - r):
                if k >= nn: break
                xx = p['x'] + (c - (7 - r) / 2) * w / 7.5; yy = rim + 10 - r * 20 * (1 + fill)
                paste(fr, sized('walnut', 34), xx, yy, rot=k * 47, shad=False); k += 1
        paste(fr, im, p['x'], p['y'], shad=True)
        if p.get('bread'):
            d = ImageDraw.Draw(fr); d.ellipse((p['x'] - 70, rim - 40, p['x'] + 10, rim + 5), fill=(205, 140, 60), outline=(150, 90, 40), width=3)
            d.ellipse((p['x'] + 5, rim - 30, p['x'] + 75, rim + 5), fill=(225, 165, 80), outline=(150, 90, 40), width=3)
    elif n == 'shelves':
        q = 1.0; f = f_('pop_in')
        if f: q = eob(clamp((lt - mt(f[1], s)) / f[2])) if lt > mt(f[1], s) else 0
        if q < 0.02: return
        g = Image.new('RGBA', (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
        d.rectangle((10, 0, 26, 300), fill=(140, 90, 50)); d.rectangle((274, 0, 290, 300), fill=(140, 90, 50))
        for r in range(3):
            yy = 80 + r * 95; d.rounded_rectangle((0, yy, 300, yy + 16), 5, fill=(170, 115, 60), outline=(110, 70, 35), width=2)
        for r in range(3):
            for c in range(5):
                nut = sized('walnut', 40); g.alpha_composite(nut, (40 + c * 46, 80 + r * 95 - nut.height + 4))
        if r == 2: d.rounded_rectangle((180, 228, 262, 270), 14, fill=(230, 120, 120), outline=(170, 70, 70), width=3)
        r_ = p['h'] / 300; paste(fr, g, p['x'], p['y'], r_ * q, r_ * q, shad=False)
    elif n == 'golden_nut_leaf':
        f = f_('leaf_grow'); sc = 1.0
        if f: m = mt(f[1], s); sc = eob((lt - m) / f[2]) if lt > m else 0
        if sc > 0.02:
            glow(fr, p['x'], p['y'], p['h'] * (0.9 + 0.1 * math.sin(lt * 3)) * sc, a=120)
            paste(fr, sized('golden_leaf', p['h']), p['x'], p['y'] + p['h'] * sc / 2, sc, sc, 8 * math.sin(lt * 1.5), shad=False)
            if sc > 0.3:
                b = ImageEnhance.Brightness(sized('walnut', int(p['h'] * 0.3 * sc))).enhance(1.3)
                paste(fr, b, p['x'], p['y'] + p['h'] * sc * 0.2, shad=False)
            sparkles(fr, lt, p['x'], p['y'], 18, p['h'] * 1.1 * sc, 7)
    elif n == 'machine':
        x, y = p['x'], p['y']; rot = 2 * math.sin(lt * 3); sc = 1.0
        f = f_('roll')
        if f:
            q = clamp((lt - mt(f[1], s)) / f[2]); x = lerp(f[3], f[4], eio(q))
            if 0 < q < 1: y -= abs(math.sin(lt * 12)) * 6; rot = 4 * math.sin(lt * 9)
        f = f_('pop_in')
        if f: sc = eob(clamp((lt - mt(f[1], s)) / f[2])) if lt > mt(f[1], s) else 0
        if sc < 0.02: return
        on = p.get('on', False); f = f_('on')
        if f: on = lt >= mt(f[1], s)
        f = f_('off')
        if f and lt >= mt(f[1], s): on = False; rot = 0
        im = sized('machine', p['h'])
        if f_('flip_lr'): im = ImageOps.mirror(im)
        paste(fr, im, x, y, sc, sc, rot)
        if on and int(lt * 3) % 2 == 0: glow(fr, x - im.width * 0.08, y - im.height * 0.97 * sc, p['h'] * 0.12, (255, 60, 60), 170)
        if p.get('box'):
            d = ImageDraw.Draw(fr); bx, by = x + im.width * 0.35, y - im.height * 0.42
            d.rectangle((bx - 50, by - 70, bx + 50, by), fill=(190, 140, 80), outline=(120, 80, 40), width=4); d.line((bx - 50, by - 35, bx + 50, by - 35), fill=(120, 80, 40), width=3)
        if p.get('open'):
            g = sized('gear', int(p['h'] * 0.28)); f = f_('fixgear'); ang = lt * 40
            flipq = clamp((lt - mt(f[1], s)) / f[2]) if f else 0
            gy = y - im.height * 0.5; gx = x + im.width * 0.05
            glow(fr, gx, gy, p['h'] * 0.2, (255, 220, 120), 90)
            paste(fr, g, gx, gy + g.height / 2, 1, abs(1 - 2 * flipq) + 0.05, ang if flipq >= 1 else -ang, shad=False)
    elif n == 'gear_big':
        g = sized('gear', p['h']); paste(fr, g, p['x'], p['y'], rot=lt * p.get('spin', 30), shad=False)
    elif n == 'notebook':
        x = p['x']; f = f_('tug')
        if f:
            q = clamp((lt - mt(f[1], s)) / f[2]); x = p['x'] + 120 * math.sin(math.pi * q) * (0.6 + 0.4 * math.sin(lt * 20))
        paste(fr, sized('notebook', p['h']), x, p['y'], rot=3 * math.sin(lt * 10) if f and lt > mt(f[1], s) else 0, shad=False)
    elif n == 'clutter':
        q = p.get('q', 1.0); f = f_('tidy')
        if f: q = lerp(f[3], f[4], eio(clamp((lt - mt(f[1], s)) / f[2])))
        d = ImageDraw.Draw(fr); cols = [(220, 60, 60), (60, 120, 210), (240, 190, 40), (60, 170, 90), (170, 90, 200)]
        for k in range(int(24 * q)):
            x = 120 + ((k * 0.618) % 1) * 1040; y = 600 + ((k * 0.37) % 1) * 100; c = cols[k % 5]
            if k % 3 == 0: d.rounded_rectangle((x - 30, y - 12, x + 30, y + 12), 4, fill=c, outline=(60, 40, 30), width=2)
            elif k % 3 == 1: d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=c, outline=(60, 40, 30), width=2)
            else: d.rounded_rectangle((x - 10, y - 30, x + 12, y + 10), 8, fill=c, outline=(60, 40, 30), width=2); d.rounded_rectangle((x - 10, y, x + 30, y + 14), 7, fill=c, outline=(60, 40, 30), width=2)
    elif n == 'cap_planted':
        d = ImageDraw.Draw(fr); x, y = p['x'], p['y']; r = p['h']
        for k in range(14):
            a = k / 14 * math.pi * 2; lx, ly = x + 1.6 * r * math.cos(a), y + 0.35 * r * math.sin(a)
            d.ellipse((lx - 26, ly - 14 - 30, lx + 26, ly + 14 - 30), fill=(70, 160, 70), outline=(40, 110, 40), width=2)
        sw = 4 * math.sin(lt * 2)
        d.pieslice((x - r, y - r - 20 + sw, x + r, y + r - 20 + sw), 180, 360, fill=(40, 160, 70), outline=(20, 100, 40), width=4)
        d.ellipse((x - 10, y - r - 30 + sw, x + 10, y - r - 10 + sw), fill=(30, 130, 60))
        d.rounded_rectangle((x - r * 0.2, y - 24 + sw, x + r * 1.5, y - 8 + sw), 6, fill=(30, 140, 60))
        sparkles(fr, lt, x, y - r, 6, r * 1.6, 9, (255, 255, 200))
    elif n == 'pencil_cup':
        d = ImageDraw.Draw(fr); x, y, h = p['x'], p['y'], p['h']
        for k in range(7):
            xx = x - h * 0.3 + k * h * 0.1; tilt = (k - 3) * 6
            d.line((xx, y - h * 0.4, xx + tilt, y - h * 1.15), fill=(40, 90, 210), width=14)
            d.polygon([(xx + tilt - 7, y - h * 1.15), (xx + tilt + 7, y - h * 1.15), (xx + tilt * 1.08, y - h * 1.3)], fill=(240, 210, 160))
    elif n == 'pencil_cup_front':
        d = ImageDraw.Draw(fr); x, y, h = p['x'], p['y'], p['h']
        d.rounded_rectangle((x - h * 0.4, y - h * 0.6, x + h * 0.4, y), 12, fill=(230, 120, 60), outline=(150, 70, 30), width=4)
        d.line((x - h * 0.4, y - h * 0.5, x + h * 0.4, y - h * 0.5), fill=(150, 70, 30), width=3)
    elif n == 'bread':
        d = ImageDraw.Draw(fr); x, y = p['x'], p['y']
        d.ellipse((x - 46, y - 30, x + 46, y + 12), fill=(215, 150, 70), outline=(150, 95, 40), width=3)
        for k in range(3): d.arc((x - 30 + k * 20, y - 26, x - 14 + k * 20, y - 2), 200, 340, fill=(240, 200, 140), width=3)
    elif n == 'kite':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        x, y, rot, air = kite_state(p, s, lt); h = p['h']
        im = sized(p['c'], h)
        anc = None
        for f in fx:
            if f[0] == 'anchor':
                a = actor_at(s, lt, f[1])
                if a: anc = (a[0] + (-1 if a[3] else 1) * a[2] * 0.22, a[1] - a[2] * 0.52)
        if anc and air:
            d = ImageDraw.Draw(fr); kx, ky = x, y - h * 0.3
            pts = [(lerp(anc[0], kx, u), lerp(anc[1], ky, u) + 40 * math.sin(math.pi * u)) for u in [i / 12 for i in range(13)]]
            d.line(pts, fill=(250, 250, 240), width=3)
        paste(fr, im, x, y, rot=rot, shad=not air)
    elif n == 'sky_kites':
        d = ImageDraw.Draw(fr); f = f_('rise'); g = 1.0
        if f: g = eio(clamp((lt - mt(f[1], s)) / f[2])) if lt > mt(f[1], s) else 0
        palettes = [[(230, 60, 60), (250, 200, 40)], [(60, 120, 220), (250, 250, 250)], [(80, 180, 90), (250, 140, 40)], [(170, 80, 200), (255, 210, 230)], [(250, 130, 40), (60, 180, 200)]]
        for k in range(p.get('q', 5)):
            bx = 180 + k * 230 + 30 * math.sin(lt * 0.7 + k); by = lerp(720, 110 + 60 * (k % 3), g) + 14 * math.sin(lt * 1.3 + k * 2)
            r = 34 - 4 * (k % 3)
            d.line([(bx, by + r), (bx - 160 - k * 20, 760)], fill=(240, 240, 230), width=2)
            for j in range(4): d.ellipse((bx - 5 + 8 * math.sin(lt * 3 + j + k), by + r + 14 + j * 16, bx + 5 + 8 * math.sin(lt * 3 + j + k), by + r + 22 + j * 16), fill=palettes[k % 5][0])
            kite_diamond(d, bx, by, r, palettes[k % 5])
    elif n == 'hay':
        sy = 1.0; f = f_('poof')
        if f:
            q = (lt - mt(f[1], s)) / 0.5
            if 0 <= q <= 1: sy = 1 - 0.25 * math.sin(math.pi * q)
        paste(fr, sized('hay', p['h']), p['x'], p['y'], 1 + (1 - sy) * 0.5, sy, shad=False)
        if f:
            q = (lt - mt(f[1], s)) / 1.2
            if 0 <= q <= 1:
                d = ImageDraw.Draw(fr)
                for k in range(26):
                    a = -math.pi * (k / 25); r = 260 * q
                    sx_, sy_ = p['x'] + r * math.cos(a) * 1.4, p['y'] - p['h'] * 0.6 + r * math.sin(a) + 300 * q * q
                    d.line((sx_, sy_, sx_ + 14 * math.cos(k), sy_ + 14 * math.sin(k)), fill=(225, 185, 90), width=3)
    elif n == 'golden_kite_leaf':
        f = f_('leaf_grow'); sc = 1.0
        if f: m = mt(f[1], s); sc = eob((lt - m) / f[2]) if lt > m else 0
        if sc > 0.02:
            glow(fr, p['x'], p['y'], p['h'] * (0.9 + 0.1 * math.sin(lt * 3)) * sc, a=120)
            paste(fr, sized('golden_leaf', p['h']), p['x'], p['y'] + p['h'] * sc / 2, sc, sc, 8 * math.sin(lt * 1.5), shad=False)
            if sc > 0.3:
                b = ImageEnhance.Brightness(sized('kite_pretty', int(p['h'] * 0.42 * sc))).enhance(1.2)
                paste(fr, b, p['x'], p['y'] + p['h'] * sc * 0.25, rot=6 * math.sin(lt * 2), shad=False)
            sparkles(fr, lt, p['x'], p['y'], 18, p['h'] * 1.1 * sc, 7)
    elif n == 'thermo':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        g = Image.new('RGBA', (40, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
        d.rounded_rectangle((12, 0, 28, 140), 8, fill=(250, 250, 255), outline=(120, 120, 140), width=3)
        lv = 60 + 40 * (0.5 + 0.5 * math.sin(lt * 3)); d.rectangle((17, 140 - lv, 23, 140), fill=(230, 40, 40))
        d.ellipse((4, 128, 36, 166), fill=(230, 40, 40), outline=(150, 20, 20), width=3)
        paste(fr, g, p['x'], p['y'], rot=p.get('rot', 60), shad=False)
    elif n == 'balloons':
        if 'from' in p and lt < mt(p['from'], s): return
        d = ImageDraw.Draw(fr); cols = [(230, 60, 60), (250, 200, 40), (60, 140, 230), (90, 190, 100), (200, 90, 210)]
        for k in range(p.get('q', 5)):
            bx = p['x'] + (k - 2) * 46 + 10 * math.sin(lt * 1.3 + k); by = p['y'] - 60 * (k % 2) - 20 * math.sin(lt * 1.7 + k * 2)
            d.line([(bx, by + 40), (p['x'], p['y'] + 230)], fill=(240, 240, 240), width=2)
            d.ellipse((bx - 32, by - 40, bx + 32, by + 40), fill=cols[k % 5], outline=tuple(int(c * 0.7) for c in cols[k % 5]), width=3)
            d.ellipse((bx - 18, by - 28, bx - 6, by - 12), fill=(255, 255, 255, 180))
    elif n == 'bunting':
        if 'from' in p and lt < mt(p['from'], s): return
        d = ImageDraw.Draw(fr); cols = [(230, 60, 60), (250, 200, 40), (60, 140, 230), (90, 190, 100), (240, 130, 40)]
        pts = [(x_, p['y'] + 60 * math.sin(math.pi * x_ / W)) for x_ in range(0, W + 1, 64)]
        d.line(pts, fill=(250, 245, 230), width=3)
        for k, (x_, y_) in enumerate(pts[:-1]):
            sw = 4 * math.sin(lt * 3 + k); d.polygon([(x_ + 6, y_), (x_ + 58, y_ + 2), (x_ + 32 + sw, y_ + 50)], fill=cols[k % 5])
    elif n == 'cake':
        if 'from' in p and lt < mt(p['from'], s): return
        d = ImageDraw.Draw(fr); x, y, w = p['x'], p['y'], p['h']
        d.rectangle((x - w * 0.12, y - w * 0.25, x + w * 0.12, y), fill=(150, 100, 60))
        d.ellipse((x - w * 0.6, y - w * 0.32, x + w * 0.6, y - w * 0.18), fill=(190, 130, 80), outline=(120, 80, 40), width=3)
        d.rectangle((x - w * 0.45, y - w * 0.75, x + w * 0.45, y - w * 0.27), fill=(250, 240, 245))
        d.ellipse((x - w * 0.45, y - w * 0.36, x + w * 0.45, y - w * 0.2), fill=(250, 240, 245))
        d.ellipse((x - w * 0.45, y - w * 0.84, x + w * 0.45, y - w * 0.66), fill=(255, 190, 210), outline=(220, 140, 170), width=3)
        for k in range(14):
            d.ellipse((x - w * 0.4 + k * w * 0.06, y - w * 0.78 + 6 * math.sin(k * 2.3), x - w * 0.4 + k * w * 0.06 + 8, y - w * 0.78 + 6 * math.sin(k * 2.3) + 8), fill=[(230, 60, 60), (60, 140, 230), (90, 190, 100), (250, 200, 40)][k % 4])
        for k in range(3):
            cx = x + (k - 1) * w * 0.2; d.rectangle((cx - 5, y - w * 1.0, cx + 5, y - w * 0.76), fill=(150, 200, 255))
            fl = 1 + 0.15 * math.sin(lt * 15 + k); d.ellipse((cx - 7 * fl, y - w * 1.0 - 24 * fl, cx + 7 * fl, y - w * 1.0 + 2), fill=(255, 200, 60))
    elif n == 'gift':
        if 'from' in p and lt < mt(p['from'], s): return
        paste(fr, sized('gift', p['h']), p['x'], p['y'], shad=True)
    elif n == 'confetti':
        m = mt(p.get('at', 0), s); q = lt - m
        if q < 0 or q > 4: return
        d = ImageDraw.Draw(fr); cols = [(230, 60, 60), (250, 200, 40), (60, 140, 230), (90, 190, 100), (200, 90, 210)]
        for k in range(90):
            x0 = (k * 97) % W; vx = ((k * 37) % 21 - 10) * 8
            xx = x0 + vx * q + 20 * math.sin(q * 4 + k); yy = -30 + (60 + (k * 53) % 140) * q + 20 * q * q
            d.rectangle((xx, yy, xx + 10, yy + 6), fill=cols[k % 5])
    elif n == 'bubble':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        d = ImageDraw.Draw(fr); x, y = p['x'], p['y']
        d.rounded_rectangle((x - 70, y - 50, x + 70, y + 20), 26, fill=(255, 255, 255), outline=(80, 80, 90), width=3)
        d.polygon([(x - 20, y + 18), (x + p.get('tail', -40), y + 55), (x + 10, y + 18)], fill=(255, 255, 255))
        text(fr, p.get('t', 'حفلة!'), x, y - 15, FT, 30, (200, 50, 50), 2, (255, 255, 255))
    elif n == 'golden_gift_leaf':
        f = f_('leaf_grow'); sc = 1.0
        if f: m = mt(f[1], s); sc = eob((lt - m) / f[2]) if lt > m else 0
        if sc > 0.02:
            glow(fr, p['x'], p['y'], p['h'] * (0.9 + 0.1 * math.sin(lt * 3)) * sc, a=120)
            paste(fr, sized('golden_leaf', p['h']), p['x'], p['y'] + p['h'] * sc / 2, sc, sc, 8 * math.sin(lt * 1.5), shad=False)
            if sc > 0.3:
                b = ImageEnhance.Brightness(sized('gift', int(p['h'] * 0.32 * sc))).enhance(1.2)
                paste(fr, b, p['x'], p['y'] + p['h'] * sc * 0.22, rot=6 * math.sin(lt * 2), shad=False)
            sparkles(fr, lt, p['x'], p['y'], 18, p['h'] * 1.1 * sc, 7)
    elif n == 'golden_gear_leaf':
        f = f_('leaf_grow'); sc = 1.0
        if f: m = mt(f[1], s); sc = eob((lt - m) / f[2]) if lt > m else 0
        if sc > 0.02:
            glow(fr, p['x'], p['y'], p['h'] * (0.9 + 0.1 * math.sin(lt * 3)) * sc, a=120)
            paste(fr, sized('golden_leaf', p['h']), p['x'], p['y'] + p['h'] * sc / 2, sc, sc, 8 * math.sin(lt * 1.5), shad=False)
            if sc > 0.3:
                b = ImageEnhance.Brightness(sized('gear', int(p['h'] * 0.3 * sc))).enhance(1.3)
                paste(fr, b, p['x'], p['y'] + p['h'] * sc * 0.2, rot=lt * 30, shad=False)
            sparkles(fr, lt, p['x'], p['y'], 18, p['h'] * 1.1 * sc, 7)
    elif n == 'windmill':
        # seq: [(mark, speed deg/s)], piecewise constant from each mark; lamp: mark it lights; flip: (mark, dur) gear turns over
        x, y, h = p['x'], p['y'], p['h']; d = ImageDraw.Draw(fr)
        seq = sorted([(mt(m_, s), v) for m_, v in p.get('seq', [(0, 0)])]); ang = 0.0
        for k, (t0, v) in enumerate(seq):
            t1 = seq[k + 1][0] if k + 1 < len(seq) else 1e9
            if lt > t0: ang += v * (min(lt, t1) - t0)
        spd = 0
        for t0, v in seq:
            if lt >= t0: spd = v
        wob = 2 * math.sin(lt * 14) if spd < 0 else 0
        # stand and body
        d.polygon([(x - 46, y), (x + 46, y), (x + 20, y - h * 0.62), (x - 20, y - h * 0.62)], fill=(150, 110, 70), outline=(90, 60, 35))
        d.rounded_rectangle((x - 60, y - h * 0.72, x + 60, y - h * 0.5), 14, fill=(80, 150, 200), outline=(30, 80, 120), width=4)
        hx, hy = x + wob, y - h * 0.82
        for b in range(4):
            a = math.radians(ang + b * 90 + wob * 3); ca, sa = math.cos(a), math.sin(a); L = h * 0.42; w = h * 0.075
            pts = [(hx + ca * 10 - sa * w * 0.4, hy + sa * 10 + ca * w * 0.4), (hx + ca * L - sa * w, hy + sa * L + ca * w),
                   (hx + ca * L + sa * w, hy + sa * L - ca * w), (hx + ca * 10 + sa * w * 0.4, hy + sa * 10 - ca * w * 0.4)]
            d.polygon(pts, fill=[(250, 210, 70), (240, 120, 70), (120, 200, 120), (250, 250, 240)][b], outline=(90, 60, 35))
        d.ellipse((hx - 16, hy - 16, hx + 16, hy + 16), fill=(200, 60, 60), outline=(90, 30, 30), width=3)
        # lamp on top of the body
        lx, ly = x + 70, y - h * 0.72; lit = 'lamp' in p and lt >= mt(p['lamp'], s)
        d.line((x + 40, y - h * 0.66, lx, ly - 30), fill=(60, 60, 60), width=4)
        if lit: glow(fr, lx, ly - 46, 70, (255, 230, 120), 170)
        d.ellipse((lx - 18, ly - 64, lx + 18, ly - 28), fill=(255, 235, 120) if lit else (200, 200, 190), outline=(90, 80, 50), width=3)
        if 'gear' in p:
            gq = 0; f = p.get('flip')
            if f: gq = clamp((lt - mt(f[0], s)) / f[1])
            g = sized('gear', int(h * 0.2)); gy = y - h * 0.5 + 4
            if gq < 1: g = ImageOps.flip(g) if gq < 0.5 else g
            paste(fr, g, x, gy + g.height * abs(1 - 2 * gq) * 0.5 + 8, 1, abs(1 - 2 * gq) + 0.05, ang * 0.5, shad=False)
    elif n == 'paper_storm':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        t0 = mt(p['from'], s) if 'from' in p else 0; d = ImageDraw.Draw(fr)
        for k in range(p.get('k', 26)):
            sp = 120 + (k * 37) % 140; ph = (k * 0.618) % 1
            u = ((lt - t0) * sp / 1300 + ph) % 1
            x = p['x'] + (u - 0.5) * 1400 * (1 if k % 2 else -1) * 0.6 + (k * 53) % 300 - 150
            y = 120 + ((k * 0.37) % 1) * 420 + 40 * math.sin(lt * 2 + k)
            a = lt * (90 + k * 7) + k * 30; ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); w, hh = 26, 34 * abs(math.cos(math.radians(a * 0.7))) + 6
            pts = [(x + ca * dx - sa * dy, y + sa * dx + ca * dy) for dx, dy in ((-w, -hh), (w, -hh), (w, hh), (-w, hh))]
            d.polygon(pts, fill=(255, 255, 245), outline=(130, 120, 100))
            d.line((pts[0][0] * 0.7 + pts[3][0] * 0.3, pts[0][1] * 0.7 + pts[3][1] * 0.3, pts[1][0] * 0.7 + pts[2][0] * 0.3, pts[1][1] * 0.7 + pts[2][1] * 0.3), fill=(110, 130, 190), width=2)
    elif n == 'paper_pile':
        if 'from' in p and lt < mt(p['from'], s): return
        a = actor_at(s, lt, p['on']) if 'on' in p else None
        x, y = (a[0] + p.get('dx', 70), a[1] - a[2] * p.get('hy', 0.35)) if a else (p['x'], p['y'])
        d = ImageDraw.Draw(fr)
        for k in range(p.get('k', 9)):
            o = 6 * math.sin(k * 2.1); yy = y - k * 9
            d.polygon([(x - 44 + o, yy - 8), (x + 44 + o, yy - 10), (x + 46 + o, yy + 2), (x - 42 + o, yy + 4)], fill=(255, 255, 245), outline=(130, 120, 100))
    elif n == 'golden_flower_leaf':
        f = f_('leaf_grow'); sc = 1.0
        if f: m = mt(f[1], s); sc = eob((lt - m) / f[2]) if lt > m else 0
        if sc > 0.02:
            glow(fr, p['x'], p['y'], p['h'] * (0.9 + 0.1 * math.sin(lt * 3)) * sc, a=120)
            paste(fr, sized('golden_leaf', p['h']), p['x'], p['y'] + p['h'] * sc / 2, sc, sc, 8 * math.sin(lt * 1.5), shad=False)
            if sc > 0.3:
                d = ImageDraw.Draw(fr); cx, cy = p['x'], p['y'] - p['h'] * sc * 0.05; r = p['h'] * 0.09 * sc
                for k in range(6):
                    a = math.radians(k * 60 + lt * 20); px, py = cx + math.cos(a) * r * 1.3, cy + math.sin(a) * r * 1.3
                    d.ellipse((px - r, py - r, px + r, py + r), fill=(255, 236, 150), outline=(200, 150, 40), width=2)
                d.ellipse((cx - r * 0.9, cy - r * 0.9, cx + r * 0.9, cy + r * 0.9), fill=(240, 160, 40), outline=(190, 110, 30), width=2)
            sparkles(fr, lt, p['x'], p['y'], 18, p['h'] * 1.1 * sc, 7)
    elif n == 'pots':
        d = ImageDraw.Draw(fr); h = p['h']
        for k, x in enumerate(p['xs']):
            y = p['y']; w = h * 0.55; c = [(196, 104, 60), (180, 92, 52), (206, 120, 70)][k % 3]
            f = f_('wobble')
            if f and k in f[3]:
                q = (lt - mt(f[1], s)) / f[2]
                if 0 <= q <= 1: x += 10 * math.sin(lt * 30) * (1 - q)
            d.polygon([(x - w, y - h), (x + w, y - h), (x + w * 0.72, y), (x - w * 0.72, y)], fill=c, outline=(110, 55, 30))
            d.rounded_rectangle((x - w * 1.1, y - h - 18, x + w * 1.1, y - h + 6), 8, fill=c, outline=(110, 55, 30), width=3)
            for j in range(5):
                lx = x - w * 0.8 + j * w * 0.4; d.ellipse((lx - 26, y - h - 70 + 12 * (j % 2), lx + 26, y - h - 10), fill=(70, 160, 70), outline=(40, 110, 40), width=2)
    elif n == 'pebbles':
        d = ImageDraw.Draw(fr); x, y = p['x'], p['y']; k = p.get('k', 7)
        picks = sorted(mt(m_, s) for m_ in p.get('picks', [])); gone = sum(1 for t in picks if lt >= t)
        for j in range(max(0, k - gone)):
            px = x - 80 + (j * 37) % 160; py = y - 6 + (j * 13) % 18; r = 11 + j % 3 * 2
            d.ellipse((px - r, py - r * 0.75, px + r, py + r * 0.75), fill=[(170, 160, 150), (200, 190, 170), (140, 130, 125)][j % 3], outline=(90, 85, 80), width=2)
        a = actor_at(s, lt, p['on']) if 'on' in p else None
        for m_ in p.get('toss', []):
            q = (lt - mt(m_, s)) / 1.1
            if 0 <= q <= 1 and a:
                hx = a[0] + (-1 if a[3] else 1) * a[2] * 0.25; hy = a[1] - a[2] * 0.5 - 200 * math.sin(math.pi * q)
                nut = p.get('nut') == m_
                if nut: paste(fr, sized('walnut', 34), hx, hy + 17, rot=lt * 300, shad=False)
                else: d.ellipse((hx - 12, hy - 9, hx + 12, hy + 9), fill=(200, 190, 170), outline=(90, 85, 80), width=2)
    elif n == 'dip_bowls':
        d = ImageDraw.Draw(fr); x, y = p['x'], p['y']
        for dx, col in ((-36, (210, 170, 40)), (36, (110, 140, 50))):
            d.ellipse((x + dx - 30, y - 22, x + dx + 30, y + 4), fill=(235, 230, 220), outline=(130, 110, 90), width=3)
            d.ellipse((x + dx - 22, y - 18, x + dx + 22, y - 6), fill=col)
    elif n == 'golden_hands_leaf':
        f = f_('leaf_grow'); sc = 1.0
        if f: m = mt(f[1], s); sc = eob((lt - m) / f[2]) if lt > m else 0
        if sc > 0.02:
            glow(fr, p['x'], p['y'], p['h'] * (0.9 + 0.1 * math.sin(lt * 3)) * sc, a=120)
            paste(fr, sized('golden_leaf', p['h']), p['x'], p['y'] + p['h'] * sc / 2, sc, sc, 8 * math.sin(lt * 1.5), shad=False)
            if sc > 0.3:
                d = ImageDraw.Draw(fr); cx, cy = p['x'], p['y'] - p['h'] * sc * 0.02; u = p['h'] * 0.15 * sc
                d.rounded_rectangle((cx - u * 2.2, cy - u * 0.6, cx + u * 0.3, cy + u * 0.6), int(u * 0.6), fill=(240, 190, 150), outline=(170, 110, 60), width=2)
                d.rounded_rectangle((cx - u * 0.3, cy - u * 0.5, cx + u * 2.2, cy + u * 0.7), int(u * 0.6), fill=(200, 140, 100), outline=(140, 90, 50), width=2)
                d.ellipse((cx - u * 0.7, cy - u * 0.9, cx + u * 0.5, cy + u * 0.2), fill=(240, 190, 150), outline=(170, 110, 60), width=2)
            sparkles(fr, lt, p['x'], p['y'], 18, p['h'] * 1.1 * sc, 7)
    elif n == 'mic':
        a = actor_at(s, lt, p.get('on', 'zaq'))
        if not a: return
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        x, y, h, fl = a; sd = p.get('side', 1) * (-1 if fl else 1)
        cx, cy = x + sd * h * p.get('dx', 0.55), y - h * p.get('dy', 0.55); r = p.get('r', 22)
        tilt = 6 * math.sin(lt * 2.2)
        d = ImageDraw.Draw(fr)
        d.line((cx, cy + r * 0.6, cx - sd * r * 0.9, cy + r * 2.6), fill=(110, 70, 35), width=7)
        d.ellipse((cx - r * 0.8, cy - r * 0.4 + tilt * 0.1, cx + r * 0.8, cy + r * 1.1), fill=(190, 120, 50), outline=(110, 65, 25), width=3)
        d.chord((cx - r, cy - r * 0.9, cx + r, cy + r * 0.3), 180, 360, fill=(120, 80, 40), outline=(80, 50, 20), width=3)
        d.line((cx, cy - r * 0.9, cx + sd * 4, cy - r * 1.4), fill=(80, 50, 20), width=4)
        for k in range(3): d.line((cx - r * 0.7 + k * r * 0.7, cy - r * 0.55, cx - r * 0.5 + k * r * 0.7, cy - r * 0.1), fill=(90, 60, 30), width=2)
        if p.get('waves', True):
            ph = (lt * 1.3) % 1
            for k in range(2):
                q = (ph + k * 0.5) % 1; rr = r * (1.4 + q * 1.4)
                d.arc((cx - rr, cy - rr, cx + rr, cy + rr), -40 if sd > 0 else 140, 40 if sd > 0 else 220, fill=(255, 230, 120), width=3)
    elif n == 'fish_drawing':
        a = actor_at(s, lt, p.get('on', 'rami'))
        if not a: return
        x, y, h, fl = a; f = f_('raise'); q = eio(clamp((lt - mt(f[1], s)) / f[2])) if f else 0
        w_, h_ = p.get('w', 170), p.get('ph', 120)
        cx = x + lerp(h * 0.35, 0, q) * (-1 if fl else 1); cy = lerp(y - h * 0.35, y - h - h_ * 0.55, q)
        im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w_ - 1, h_ - 1), 8, fill=(250, 246, 230), outline=(150, 130, 100), width=3)
        d.line((8, h_ * 0.78, w_ - 8, h_ * 0.78), fill=(90, 160, 230), width=4)
        for k, (fx_, fy_, fs) in enumerate(((0.28, 0.4, 1.0), (0.62, 0.32, 0.8), (0.5, 0.62, 0.9), (0.8, 0.6, 0.7))):
            ux, uy, u = w_ * fx_, h_ * fy_, 16 * fs
            col = [(240, 120, 40), (80, 150, 220), (240, 180, 40), (220, 80, 110)][k]
            d.ellipse((ux - u, uy - u * 0.6, ux + u, uy + u * 0.6), fill=col, outline=(60, 40, 30), width=2)
            d.polygon([(ux + u * 0.8, uy), (ux + u * 1.6, uy - u * 0.6), (ux + u * 1.6, uy + u * 0.6)], fill=col, outline=(60, 40, 30))
            d.ellipse((ux - u * 0.6, uy - u * 0.2, ux - u * 0.3, uy + u * 0.1), fill=(20, 20, 20))
        sc = p.get('grow', 1.0)
        if f and q > 0: sc = lerp(1.0, p.get('big', 1.6), q)
        if sc != 1.0: im = im.resize((int(w_ * sc), int(h_ * sc)))
        rot = 4 * math.sin(lt * 2.5) * q
        if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
        fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
    elif n == 'river':
        d = ImageDraw.Draw(fr); y0, y1 = p['y'] - p['h'], p['y']
        d.rectangle((0, y0, W, y1), fill=(80, 150, 210))
        for k in range(10):
            xx = (k * 150 + lt * 60) % (W + 100) - 50; yy = y0 + 12 + (k * 23) % max(10, int(p['h'] - 20))
            d.arc((xx - 30, yy - 6, xx + 30, yy + 6), 200, 340, fill=(200, 230, 250), width=3)
        if 'fish' in p and lt >= mt(p['fish'], s):
            for k in range(p.get('nf', 4)):
                ph = ((lt - mt(p['fish'], s)) * 0.7 + k * 0.29) % 1
                if ph > 0.6: continue
                q = ph / 0.6; fx0 = p.get('fx0', 200) + k * p.get('fdx', 260); hx = fx0 + 90 * q; hy = y0 + 10 - 110 * math.sin(math.pi * q)
                col = [(240, 120, 40), (80, 180, 230), (240, 180, 40), (220, 80, 110)][k % 4]
                ang = math.atan2(-110 * math.pi * math.cos(math.pi * q), 90)
                c_, s_ = math.cos(ang), math.sin(ang); u = 18
                pts = [(-u, 0), (0, -u * 0.6), (u, 0), (0, u * 0.6)]; tl = [(-u * 0.8, 0), (-u * 1.6, -u * 0.6), (-u * 1.6, u * 0.6)]
                rp = lambda P_: [(hx + a_ * c_ - b_ * s_, hy + a_ * s_ + b_ * c_) for a_, b_ in P_]
                d.polygon(rp(pts), fill=col, outline=(50, 40, 30)); d.polygon(rp(tl), fill=col, outline=(50, 40, 30))
    elif n == 'golden_feather_leaf':
        f = f_('leaf_grow'); sc = 1.0
        if f: m = mt(f[1], s); sc = eob((lt - m) / f[2]) if lt > m else 0
        if sc > 0.02:
            glow(fr, p['x'], p['y'], p['h'] * (0.9 + 0.1 * math.sin(lt * 3)) * sc, a=120)
            paste(fr, sized('golden_leaf', p['h']), p['x'], p['y'] + p['h'] * sc / 2, sc, sc, 8 * math.sin(lt * 1.5), shad=False)
            if sc > 0.3:
                d = ImageDraw.Draw(fr); cx, cy = p['x'], p['y']; u = p['h'] * 0.16 * sc
                vane = [(cx - u * 1.6, cy + u * 1.6), (cx - u * 1.2, cy + u * 0.4), (cx - u * 0.2, cy - u * 0.9), (cx + u * 1.2, cy - u * 1.9),
                        (cx + u * 0.6, cy - u * 0.4), (cx - u * 0.4, cy + u * 0.9)]
                d.polygon(vane, fill=(255, 245, 210), outline=(170, 120, 40))
                d.line((cx - u * 1.9, cy + u * 1.9, cx + u * 1.2, cy - u * 1.9), fill=(150, 100, 30), width=3)
            sparkles(fr, lt, p['x'], p['y'], 18, p['h'] * 1.1 * sc, 7)
    elif n == 'mill':
        x, y, h = p['x'], p['y'], p['h']; d = ImageDraw.Draw(fr); ang = lt * p.get('spd', 12)
        d.polygon([(x - h * 0.2, y), (x + h * 0.2, y), (x + h * 0.13, y - h * 0.62), (x - h * 0.13, y - h * 0.62)], fill=(200, 185, 160), outline=(120, 100, 80))
        for k in range(5):
            yy = y - h * 0.1 - k * h * 0.11
            for j in range(3): d.rectangle((x - h * 0.17 + j * h * 0.12 + (k % 2) * h * 0.05, yy - 6, x - h * 0.12 + j * h * 0.12 + (k % 2) * h * 0.05, yy + 6), outline=(170, 150, 125), width=2)
        d.polygon([(x - h * 0.17, y - h * 0.62), (x + h * 0.17, y - h * 0.62), (x, y - h * 0.8)], fill=(150, 80, 60), outline=(90, 45, 30))
        d.rounded_rectangle((x - h * 0.05, y - h * 0.16, x + h * 0.05, y), 10, fill=(110, 75, 45), outline=(70, 45, 25), width=3)
        if p.get('window'): glow(fr, x, y - h * 0.4, 40, (255, 210, 120), 140); d.ellipse((x - 14, y - h * 0.4 - 14, x + 14, y - h * 0.4 + 14), fill=(255, 220, 140), outline=(110, 80, 50), width=3)
        hx, hy = x, y - h * 0.66
        for b in range(4):
            a = math.radians(ang + b * 90); ca, sa = math.cos(a), math.sin(a); L = h * 0.5; w = h * 0.06
            d.line((hx, hy, hx + ca * L, hy + sa * L), fill=(110, 80, 50), width=6)
            q0, q1 = 0.25, 1.0; px = lambda t_, o_: (hx + ca * L * t_ - sa * o_, hy + sa * L * t_ + ca * o_)
            d.polygon([px(q0, 0), px(q1, 0), px(q1, w * 2), px(q0, w * 2)], fill=(235, 225, 200), outline=(110, 80, 50))
            for t_ in (0.45, 0.65, 0.85): d.line((*px(t_, 0), *px(t_, w * 2)), fill=(150, 120, 90), width=2)
        d.ellipse((hx - 14, hy - 14, hx + 14, hy + 14), fill=(120, 80, 50), outline=(70, 45, 25), width=3)
    elif n == 'night_sky':
        d = ImageDraw.Draw(fr); n_ = p.get('k', 60)
        for k in range(n_):
            sx_ = (k * 197 + 31) % W; sy_ = 20 + (k * 89) % p.get('hmax', 330); tw = 0.5 + 0.5 * math.sin(lt * 3 + k)
            r = 2 + (k % 3) + tw * 1.5
            d.polygon([(sx_, sy_ - r * 2), (sx_ + r * 0.6, sy_ - r * 0.6), (sx_ + r * 2, sy_), (sx_ + r * 0.6, sy_ + r * 0.6), (sx_, sy_ + r * 2), (sx_ - r * 0.6, sy_ + r * 0.6), (sx_ - r * 2, sy_), (sx_ - r * 0.6, sy_ - r * 0.6)], fill=(255, 250, 200))
        if p.get('moon', True): glow(fr, 1120, 110, 90, (255, 250, 210), 150); d.ellipse((1080, 70, 1160, 150), fill=(255, 250, 220))
    elif n == 'star_rain':
        if 'from' in p and lt < mt(p['from'], s): return
        t0 = mt(p['from'], s) if 'from' in p else 0; d = ImageDraw.Draw(fr)
        for k in range(p.get('k', 9)):
            ph = ((lt - t0) * 0.55 + k * 0.137) % 1
            sx_ = 150 + (k * 263) % (W - 200) + 260 * ph; sy_ = 40 + (k * 53) % 120 + 200 * ph; L = 90
            a_ = max(0.0, 1 - ph * 1.3)
            if a_ <= 0: continue
            for j in range(6):
                q = j / 6; c = int(255 * a_ * (1 - q))
                d.line((sx_ - L * q * 1.3, sy_ - L * q, sx_ - L * (q + 0.17) * 1.3, sy_ - L * (q + 0.17)), fill=(255, 240, 160 + int(80 * q)), width=max(1, int(5 * (1 - q) * a_)))
            glow(fr, sx_, sy_, 22, (255, 240, 170), int(160 * a_))
    elif n == 'flour_sack':
        x, y = p['x'], p['y']; d = ImageDraw.Draw(fr); f = f_('wobble'); dx = 0
        if f and 0 <= lt - mt(f[1], s) <= f[2]: dx = 8 * math.sin(lt * 25)
        x += dx
        if 'until' in p and lt >= mt(p['until'], s):
            d.ellipse((x - 90, y - 18, x + 90, y + 10), fill=(235, 230, 215))
            return
        d.polygon([(x - 80, y), (x + 80, y), (x + 70, y - 120), (x + 40, y - 150), (x - 40, y - 150), (x - 70, y - 120)], fill=(215, 195, 150), outline=(130, 110, 70))
        d.line((x - 45, y - 140, x + 45, y - 140), fill=(130, 110, 70), width=4)
        text(fr, 'طحين', x, y - 70, FB, 30, (150, 110, 60), 0, (0, 0, 0))
        d.ellipse((x - 60, y - 8, x + 60, y + 10), fill=(240, 235, 220))
        if p.get('zzz') and ('wake' not in p or lt < mt(p['wake'], s)):
            ph = (lt * 0.5) % 1; text(fr, 'z', x + 60 + 40 * ph, y - 160 - 60 * ph, FB, 30 + int(20 * ph), (230, 230, 255), 2, (60, 60, 120), alpha=1 - ph)
    elif n == 'telescope':
        x, y, h = p['x'], p['y'], p['h']; d = ImageDraw.Draw(fr)
        for sg in (-1, 0, 1): d.line((x, y - h * 0.5, x + sg * h * 0.3, y), fill=(110, 80, 50), width=6)
        c, s_ = math.cos(math.radians(-30)), math.sin(math.radians(-30)); L = h * 0.75; cx, cy = x, y - h * 0.55
        pts = [(cx - c * L * 0.4 - s_ * 14, cy - s_ * L * 0.4 + c * 14), (cx + c * L * 0.6 - s_ * 20, cy + s_ * L * 0.6 + c * 20), (cx + c * L * 0.6 + s_ * 20, cy + s_ * L * 0.6 - c * 20), (cx - c * L * 0.4 + s_ * 14, cy - s_ * L * 0.4 - c * 14)]
        d.polygon(pts, fill=(60, 90, 160), outline=(25, 40, 90)); d.ellipse((cx + c * L * 0.6 - 20, cy + s_ * L * 0.6 - 20, cx + c * L * 0.6 + 20, cy + s_ * L * 0.6 + 20), fill=(200, 220, 255), outline=(25, 40, 90), width=3)
    elif n == 'blanket':
        d = ImageDraw.Draw(fr); x, y = p['x'], p['y']; w_ = p.get('w', 260)
        d.polygon([(x - w_, y), (x + w_, y), (x + w_ * 0.8, y - 40), (x - w_ * 0.8, y - 40)], fill=(200, 70, 80), outline=(120, 30, 40))
        for k in range(1, 6): xx = x - w_ + k * w_ / 3; d.line((xx, y, xx * 0.9 + x * 0.1, y - 40), fill=(250, 210, 90), width=3)
    elif n == 'checklist':
        a = actor_at(s, lt, p.get('on', 'lulu'))
        if not a: return
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        x, y, h, fl = a; cx, cy = x + p.get('side', 1) * (-1 if fl else 1) * h * 0.78, y - h * 0.66
        items = p.get('items', ['تلسكوب', 'بطانية', 'فانوس', 'نخبر ماما والجدة'])
        ticks = [mt(m_, s) for m_ in p.get('ticks', [])]; hi = 'hi' in p and lt >= mt(p['hi'], s)
        W_, H_ = 290, 48 * len(items) + 30
        im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, W_ - 1, H_ - 1), 10, fill=(255, 250, 230), outline=(150, 120, 80), width=3)
        fr2 = im
        for k, it in enumerate(items):
            yy = 30 + k * 48; done = k < len(ticks) and lt >= ticks[k]
            if hi and k == len(items) - 1: d.rounded_rectangle((8, yy - 22, W_ - 8, yy + 22), 8, fill=(255, 220, 120))
            d.rectangle((W_ - 42, yy - 14, W_ - 14, yy + 14), outline=(90, 70, 50), width=3)
            if done: d.line((W_ - 40, yy, W_ - 30, yy + 12, W_ - 10, yy - 18), fill=(40, 150, 60), width=5)
            text(fr2, it, (W_ - 56) / 2, yy, FB, 26 if len(it) < 10 else 23, (70, 50, 40), 0, (0, 0, 0))
        fr.alpha_composite(im, (int(cx - W_ / 2), int(cy - H_ / 2)))
    elif n == 'lantern_hold':
        a = actor_at(s, lt, p.get('on', 'nanaa'))
        if not a: return
        x, y, h, fl = a; sd = p.get('side', 1) * (-1 if fl else 1); cx, cy = x + sd * h * p.get('dx', 0.3), y - h * p.get('dy', 0.45)
        sw = 5 * math.sin(lt * 2.5 + x); d = ImageDraw.Draw(fr)
        glow(fr, cx + sw, cy + 40, p.get('r', 70), (255, 200, 110), 170)
        d.line((cx, cy, cx + sw, cy + 18), fill=(70, 50, 30), width=3)
        d.rounded_rectangle((cx + sw - 16, cy + 18, cx + sw + 16, cy + 62), 8, fill=(255, 210, 110), outline=(120, 70, 30), width=3)
        d.rectangle((cx + sw - 18, cy + 14, cx + sw + 18, cy + 20), fill=(120, 70, 30))
    elif n == 'golden_mill_leaf':
        f = f_('leaf_grow'); sc = 1.0
        if f: m = mt(f[1], s); sc = eob((lt - m) / f[2]) if lt > m else 0
        if sc > 0.02:
            glow(fr, p['x'], p['y'], p['h'] * (0.9 + 0.1 * math.sin(lt * 3)) * sc, a=120)
            paste(fr, sized('golden_leaf', p['h']), p['x'], p['y'] + p['h'] * sc / 2, sc, sc, 8 * math.sin(lt * 1.5), shad=False)
            if sc > 0.3:
                d = ImageDraw.Draw(fr); cx, cy = p['x'], p['y']; u = p['h'] * 0.14 * sc
                d.polygon([(cx - u * 0.5, cy + u * 1.6), (cx + u * 0.5, cy + u * 1.6), (cx + u * 0.3, cy), (cx - u * 0.3, cy)], fill=(255, 245, 210), outline=(170, 120, 40))
                for b in range(4):
                    a_ = math.radians(lt * 40 + b * 90); d.line((cx, cy, cx + math.cos(a_) * u * 1.5, cy + math.sin(a_) * u * 1.5), fill=(170, 110, 30), width=max(2, int(u * 0.35)))
                d.ellipse((cx - u * 0.25, cy - u * 0.25, cx + u * 0.25, cy + u * 0.25), fill=(200, 60, 60))
            sparkles(fr, lt, p['x'], p['y'], 18, p['h'] * 1.1 * sc, 7)
    elif n == 'kite_small':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        PAL = [[(230, 60, 60), (250, 200, 40)], [(60, 120, 220), (250, 250, 250)], [(80, 180, 90), (250, 140, 40)], [(170, 80, 200), (255, 210, 230)]]
        r = p['h']; x, y = p['x'], p['y']; air = 0.0; f = f_('fly')
        if f:
            q = (lt - mt(f[1], s)) / f[2]
            if q > 0: air = eio(clamp(q)); x = lerp(p['x'], f[3], air); y = lerp(p['y'], f[4], air)
        if air > 0: x += 14 * math.sin(lt * 1.6 + p['x']) * air; y += 10 * math.sin(lt * 2.2 + p['x']) * air
        holder = actor_at(s, lt, p['on']) if 'on' in p else None
        im = Image.new('RGBA', (int(r * 2.4), int(r * 4.2)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx, cy = r * 1.2, r * 1.4
        pal = PAL[p.get('pal', 0) % 4]
        if p.get('crooked'): d.polygon([(cx - r * 0.1, cy - r * 1.2), (cx + r * 0.95, cy - r * 0.1), (cx + r * 0.1, cy + r), (cx - r * 0.8, cy - r * 0.35)], fill=pal[0], outline=pal[1], width=4)
        else: kite_diamond(d, cx, cy, r, pal)
        for j in range(4):
            tx = cx + 6 * math.sin(lt * 4 + j + p['x']); ty = cy + r + 10 + j * r * 0.45
            d.polygon([(tx - 7, ty - 5), (tx + 7, ty + 5), (tx + 7, ty - 5), (tx - 7, ty + 5)], fill=pal[j % 2])
        rot = p.get('rot', 0) + (8 * math.sin(lt * 1.9 + p['x']) * air)
        if p.get('upside'): rot = 180 + 20 * math.sin(lt * 1.3)
        if holder and air > 0:
            d2 = ImageDraw.Draw(fr); hx, hy = holder[0] + (-1 if holder[3] else 1) * holder[2] * 0.2, holder[1] - holder[2] * 0.5
            ky = y - r * 2.3
            pts = [(lerp(hx, x, u), lerp(hy, ky, u) + 30 * math.sin(math.pi * u)) for u in [i / 12 for i in range(13)]]
            d2.line(pts, fill=(250, 250, 240), width=2)
        paste(fr, im, x, y, rot=rot, shad=air < 0.1)
    elif n == 'paper_ball':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        d = ImageDraw.Draw(fr); x, y, r = p['x'], p['y'], p['h']; f = f_('toss')
        if f:
            q = (lt - mt(f[1], s)) / f[2]
            if 0 <= q: q = clamp(q); x = lerp(f[3], p['x'], q); y = lerp(f[4], p['y'], q) - 160 * math.sin(math.pi * q)
        pts = [(x + r * (0.85 + 0.18 * math.sin(k * 2.7)) * math.cos(k * math.pi / 6), y - r + r * (0.85 + 0.18 * math.cos(k * 3.1)) * math.sin(k * math.pi / 6)) for k in range(12)]
        d.polygon(pts, fill=(245, 245, 235), outline=(150, 150, 140))
        for k in range(5): a_ = k * 1.3; d.line((x + r * 0.5 * math.cos(a_), y - r + r * 0.5 * math.sin(a_), x - r * 0.2 * math.cos(a_ + 1), y - r - r * 0.3 * math.sin(a_ + 1)), fill=(170, 170, 160), width=2)
    elif n == 'paper_hold':
        a = actor_at(s, lt, p.get('on', 'filfoul'))
        if not a: return
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        x, y, h, fl = a; sd = p.get('side', 1) * (-1 if fl else 1); cx, cy = x + sd * h * p.get('dx', 0.32), y - h * p.get('dy', 0.42)
        st = 0
        for k, m_ in enumerate(p.get('folds', [])):
            if lt >= mt(m_, s): st = k + 1
        u = p.get('sz', 34); d = ImageDraw.Draw(fr); c = (250, 250, 245); o = (150, 150, 140)
        if st == 0: d.polygon([(cx - u, cy - u), (cx + u, cy - u), (cx + u, cy + u), (cx - u, cy + u)], fill=c, outline=o, width=2)
        elif st == 1: d.polygon([(cx - u, cy - u), (cx + u, cy - u), (cx + u, cy + u)], fill=c, outline=o, width=2); d.line((cx - u, cy - u, cx + u, cy + u), fill=o, width=2)
        else: kite_diamond(d, cx, cy, u * 0.9, [(250, 250, 245), (230, 230, 220)])
    elif n == 'scratch':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        d = ImageDraw.Draw(fr)
        for k, nm in enumerate(p['on']):
            a = actor_at(s, lt, nm)
            if not a: continue
            x, y, h, fl = a; hx = x + (h * 0.3 if not fl else -h * 0.3); hy = y - h * 0.92 + 6 * math.sin(lt * 16 + k)
            r_ = max(10, h * 0.07); col = {'zaq': (250, 170, 40), 'bunduq': (160, 100, 50)}.get(nm, (245, 195, 160))
            d.ellipse((hx - r_, hy - r_, hx + r_, hy + r_), fill=col, outline=(90, 60, 40), width=2)
            text(fr, '؟', x + 10 * math.sin(lt * 3 + k), y - h * 1.15 - 8 * abs(math.sin(lt * 4 + k)), FB, 46, (255, 230, 90), 4, (90, 60, 20))
    elif n == 'giant_kite':
        if 'from' in p and lt < mt(p['from'], s): return
        a = actor_at(s, lt, p.get('on', 'filfoul'))
        if not a: return
        x, y, h, fl = a; kx = x + p.get('ox', 300) + 30 * math.sin(lt * 1.3); ky = y - p.get('oy', 470) + 25 * math.sin(lt * 2.1)
        d = ImageDraw.Draw(fr); hx, hy = x + h * 0.22, y - h * 0.55
        for j in range(3):
            pts = [(lerp(hx, kx - 60 + j * 60, u) + 25 * math.sin(u * 9 + j + lt * 2), lerp(hy, ky + 60, u) + 40 * math.sin(math.pi * u + j)) for u in [i / 16 for i in range(17)]]
            d.line(pts, fill=(250, 250, 240), width=3)
        PAL = [[(230, 60, 60), (250, 200, 40)], [(60, 120, 220), (250, 250, 250)], [(80, 180, 90), (250, 140, 40)], [(170, 80, 200), (255, 210, 230)]]
        for j, (dx, dy, r_) in enumerate([(-70, 20, 70), (60, -10, 80), (-10, -70, 90), (30, 50, 60)]):
            kite_diamond(d, kx + dx + 6 * math.sin(lt * 3 + j), ky + dy, r_, PAL[j])
        for j in range(8):
            tx = kx + 40 * math.sin(lt * 3 + j); ty = ky + 120 + j * 22
            d.polygon([(tx - 9, ty - 6), (tx + 9, ty + 6), (tx + 9, ty - 6), (tx - 9, ty + 6)], fill=PAL[j % 4][0])
        if p.get('dust'):
            for j in range(6):
                q = ((lt * 2 + j / 6) % 1); dx_ = x - 80 - q * 140; d.ellipse((dx_ - 14 * q - 6, y - 10 - 30 * q, dx_ + 14 * q + 6, y + 4 - 30 * q), fill=(200, 220, 150))
    elif n == 'golden_hand_leaf':
        f = f_('leaf_grow'); sc = 1.0
        if f: m = mt(f[1], s); sc = eob((lt - m) / f[2]) if lt > m else 0
        if sc > 0.02:
            glow(fr, p['x'], p['y'], p['h'] * (0.9 + 0.1 * math.sin(lt * 3)) * sc, a=120)
            paste(fr, sized('golden_leaf', p['h']), p['x'], p['y'] + p['h'] * sc / 2, sc, sc, 8 * math.sin(lt * 1.5), shad=False)
            if sc > 0.3:
                d = ImageDraw.Draw(fr); cx, cy = p['x'], p['y'] + p['h'] * 0.05; u = p['h'] * 0.12 * sc; c = (255, 235, 200); o = (170, 120, 40)
                d.rounded_rectangle((cx - u, cy - u * 0.6, cx + u, cy + u * 1.1), int(u * 0.5), fill=c, outline=o, width=2)
                for b in range(4): fx_ = cx - u * 0.8 + b * u * 0.53; d.rounded_rectangle((fx_ - u * 0.2, cy - u * 1.6 + abs(b - 1.5) * u * 0.25, fx_ + u * 0.2, cy - u * 0.3), int(u * 0.2), fill=c, outline=o, width=2)
                d.rounded_rectangle((cx + u * 0.75, cy - u * 0.1, cx + u * 1.5, cy + u * 0.3), int(u * 0.2), fill=c, outline=o, width=2)
            sparkles(fr, lt, p['x'], p['y'], 18, p['h'] * 1.1 * sc, 7)
    elif n == 'fruit_tree':
        d = ImageDraw.Draw(fr); x, y, h = p['x'], p['y'], p['h']; sh = 0.0; f = f_('shake')
        if f:
            q = (lt - mt(f[1], s)) / f[2]
            if 0 <= q <= 1: sh = 10 * math.sin(lt * 30)
        d.rectangle((x - h * 0.06, y - h * 0.55, x + h * 0.06, y), fill=(120, 80, 45), outline=(80, 50, 25), width=3)
        cx, cy, R = x + sh, y - h * 0.68, h * 0.36
        for k, (dx, dy, rr) in enumerate([(0, 0, 1.0), (-0.6, 0.2, 0.7), (0.6, 0.2, 0.7), (-0.3, -0.45, 0.65), (0.35, -0.45, 0.65)]):
            d.ellipse((cx + dx * R - rr * R, cy + dy * R - rr * R * 0.85, cx + dx * R + rr * R, cy + dy * R + rr * R * 0.85), fill=(70 + k * 6, 150 + k * 4, 60), outline=(50, 110, 40), width=2)
        nut = p.get('fruit', 'pom') == 'nut'
        for k in range(p.get('q', 12)):
            a_ = k * 2.4; rr = R * (0.25 + 0.55 * ((k * 37) % 10) / 10)
            fx_, fy_ = cx + rr * math.cos(a_) * 1.2, cy + rr * math.sin(a_) * 0.8
            if nut: paste(fr, sized('walnut', 30), fx_, fy_ + 15, rot=k * 40, shad=False)
            else:
                d.ellipse((fx_ - 13, fy_ - 13, fx_ + 13, fy_ + 13), fill=(200, 40, 50), outline=(130, 20, 30), width=2)
                d.polygon([(fx_ - 5, fy_ - 12), (fx_, fy_ - 19), (fx_ + 5, fy_ - 12)], fill=(150, 30, 40))
    elif n == 'harvest_machine':
        if 'from' in p and lt < mt(p['from'], s): return
        d = ImageDraw.Draw(fr); x, y, h = p['x'], p['y'], p['h']; f = f_('run'); on = f and lt >= mt(f[1], s)
        jx = 5 * math.sin(lt * 40) if on else 0; jy = 3 * math.sin(lt * 33) if on else 0
        x += jx; y += jy
        for wx in (x - h * 0.35, x + h * 0.35):
            d.ellipse((wx - h * 0.14, y - h * 0.28, wx + h * 0.14, y), fill=(110, 70, 40), outline=(60, 35, 20), width=4)
            a_ = lt * 8 if on else 0; d.line((wx, y - h * 0.14, wx + h * 0.12 * math.cos(a_), y - h * 0.14 + h * 0.12 * math.sin(a_)), fill=(60, 35, 20), width=4)
        d.rounded_rectangle((x - h * 0.5, y - h * 0.62, x + h * 0.5, y - h * 0.2), 10, fill=(220, 160, 70), outline=(130, 80, 30), width=4)
        d.rectangle((x - h * 0.08, y - h * 1.05, x + h * 0.08, y - h * 0.62), fill=(180, 120, 50), outline=(110, 70, 30), width=3)
        d.ellipse((x - h * 0.22, y - h * 1.22, x + h * 0.22, y - h * 0.92), fill=(250, 210, 80), outline=(150, 100, 30), width=4)
        for k in range(6):
            a_ = (lt * (12 if on else 0.5)) + k * math.pi / 3; d.line((x, y - h * 1.07, x + h * 0.2 * math.cos(a_), y - h * 1.07 + h * 0.13 * math.sin(a_)), fill=(150, 100, 30), width=3)
        if on:
            for k in range(3): q = (lt * 1.5 + k / 3) % 1; d.ellipse((x + h * 0.55 + q * 40 - 8 - q * 10, y - h * 0.6 - q * 60 - 8 - q * 10, x + h * 0.55 + q * 40 + 8 + q * 10, y - h * 0.6 - q * 60 + 8 + q * 10), fill=(240, 240, 230))
    elif n == 'pom_fly':
        d = ImageDraw.Draw(fr)
        for (t0, du, x0, y0, x1, y1, pk) in p['throws']:
            t0 = mt(t0, s); q = (lt - t0) / du
            if q < 0 or q > 1: continue
            xx = lerp(x0, x1, q); yy = lerp(y0, y1, q) - pk * math.sin(math.pi * q); a_ = lt * 9
            d.ellipse((xx - 15, yy - 15, xx + 15, yy + 15), fill=(205, 40, 50), outline=(130, 20, 30), width=2)
            d.polygon([(xx + 14 * math.cos(a_) - 5, yy + 14 * math.sin(a_)), (xx + 21 * math.cos(a_), yy + 21 * math.sin(a_)), (xx + 14 * math.cos(a_) + 5, yy + 14 * math.sin(a_))], fill=(150, 30, 40))
    elif n == 'poms':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        d = ImageDraw.Draw(fr)
        for k, (dx, dy) in enumerate(p.get('pts', [(0, 0), (40, 6), (-36, 4), (12, -24)])):
            xx, yy = p['x'] + dx, p['y'] + dy
            d.ellipse((xx - 15, yy - 30, xx + 15, yy), fill=(205, 40, 50), outline=(130, 20, 30), width=2)
            d.polygon([(xx - 5, yy - 29), (xx, yy - 36), (xx + 5, yy - 29)], fill=(150, 30, 40))
    elif n == 'golden_wheat_leaf':
        f = f_('leaf_grow'); sc = 1.0
        if f: m = mt(f[1], s); sc = eob((lt - m) / f[2]) if lt > m else 0
        if sc > 0.02:
            glow(fr, p['x'], p['y'], p['h'] * (0.9 + 0.1 * math.sin(lt * 3)) * sc, a=120)
            paste(fr, sized('golden_leaf', p['h']), p['x'], p['y'] + p['h'] * sc / 2, sc, sc, 8 * math.sin(lt * 1.5), shad=False)
            if sc > 0.3:
                d = ImageDraw.Draw(fr); cx, cy = p['x'], p['y']; u = p['h'] * 0.12 * sc; c = (255, 235, 170); o = (170, 120, 40)
                d.line((cx, cy + u * 1.8, cx, cy - u * 1.6), fill=o, width=max(2, int(u * 0.25)))
                for k in range(5):
                    yy = cy - u * 1.4 + k * u * 0.6
                    for sg in (-1, 1): d.ellipse((cx + sg * u * 0.1 - u * 0.3 + sg * u * 0.25, yy - u * 0.22, cx + sg * u * 0.1 + u * 0.3 + sg * u * 0.25, yy + u * 0.22), fill=c, outline=o, width=2)
            sparkles(fr, lt, p['x'], p['y'], 18, p['h'] * 1.1 * sc, 7)
    elif n == 'wall':
        g = Image.new('RGBA', (420, 270), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
        for yy in range(270): c = int(196 - yy * 0.25); d.line((10, yy + 20, 410, yy + 20), fill=(c, int(c * 0.82), int(c * 0.8), 255))
        d.rounded_rectangle((0, 0, 419, 30), 8, fill=(150, 112, 92)); d.line((0, 30, 419, 30), fill=(110, 80, 66), width=4)
        for k in range(1, 4): d.line((k * 105, 40, k * 105 - 20, 270), fill=(170, 140, 130, 120), width=2)
        fr.alpha_composite(g, (725, 456))
    elif n == 'awning':
        im = stripes(380, 130); paste(fr, im, p['x'], p['y'] + 65, rot=2 * math.sin(lt * 2), shad=False)
    elif n == 'awning_stall':
        im = stripes(300, 110); paste(fr, im, p['x'], p['y'] - 260, shad=False)
    elif n == 'pies':
        if p.get('tray'):
            d = ImageDraw.Draw(fr); d.rounded_rectangle((p['x'] - 110, p['y'] + 30, p['x'] + 110, p['y'] + 46), 6, fill=(90, 90, 100))
            for k in range(5): fr.alpha_composite(pie_img(20), (int(p['x'] - 100 + k * 42), int(p['y'] - 8)))
        else:
            f = f_('pies_grow'); q = clamp((lt - mt(f[1], s)) / f[2]) if f else 1
            nn = int(47 * q)
            for k in range(nn):
                r, c = divmod(k, 12)
                fr.alpha_composite(pie_img(22, k % 3), (int(120 + c * 90 + (r % 2) * 40), int(560 + r * 34)))
    elif n == 'chalk_line':
        d = ImageDraw.Draw(fr)
        for k in range(14): d.line((700 + k * 42, 640, 724 + k * 42, 640), fill=(245, 245, 235), width=5)
    elif n == 'lanterns':
        d = ImageDraw.Draw(fr); d.line((0, 120, W, 160), fill=(70, 50, 40), width=3)
        for k in range(11):
            x = 60 + k * 118; y = 120 + 40 * x / W + 20
            glow(fr, x, y + 18, 34, (255, 190, 90), 120); d.rounded_rectangle((x - 14, y, x + 14, y + 38), 8, fill=((240, 120, 60), (250, 200, 80), (120, 200, 160))[k % 3])
    elif n == 'table':
        d = ImageDraw.Draw(fr); d.rounded_rectangle((60, 600, 1220, 640), 8, fill=(150, 95, 55)); d.rectangle((60, 640, 1220, 720), fill=(120, 75, 40))
        for k in range(22): fr.alpha_composite(pie_img(18, k % 3), (int(80 + k * 52), 568))
    elif n == 'window_dough':
        q = clamp(lt / 3); x0, y0, x1, y1 = 390, 90, 890, 600
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
        d.rectangle((x0, y0, x1, y1), fill=(150, 190, 215, 255))
        for k in range(6): d.line((x0 + 40 + k * 90, y0, x0 + k * 90 - 40, y1), fill=(200, 225, 240, 255), width=14)
        hb = int(380 + 520 * eio(q) + 12 * math.sin(lt * 3))
        ball = sized('dough_ball', hb); bx = int(W / 2 - ball.width * (1 + 0.1 * q) / 2)
        ball = ball.resize((int(ball.width * (1 + 0.1 * q)), int(ball.height * (1 - 0.06 * q))))
        g.alpha_composite(ball, (bx, int(H / 2 - ball.height / 2 + 30)))
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle((x0, y0, x1, y1), fill=255)
        g.putalpha(ImageChops.multiply(g.getchannel('A'), m))
        d = ImageDraw.Draw(g); wood = (120, 72, 40, 255)
        d.rectangle((x0 - 30, y0 - 30, x1 + 30, y1 + 30), outline=wood, width=34)
        d.line((W / 2, y0, W / 2, y1), fill=wood, width=18); d.line((x0, (y0 + y1) / 2, x1, (y0 + y1) / 2), fill=wood, width=18)
        d.rectangle((x0 - 60, y1 + 30, x1 + 60, y1 + 58), fill=(100, 60, 34, 255))
        for k in range(3): d.line((x0 + 30 + k * 160, y0 + 30, x0 + 110 + k * 160, y0 + 110), fill=(255, 255, 255, 120), width=6)
        fr.alpha_composite(g)
    elif n == 'flowers':
        d = ImageDraw.Draw(fr)
        for k in range(40):
            ph = (lt * 0.5 + k * 0.137) % 1; x = (k * 157) % W; y = -20 + (H + 40) * ph
            c = ((240, 90, 120), (255, 210, 60), (250, 250, 250), (180, 120, 230))[k % 4]
            d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=c + (230,)); d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(255, 230, 80))
    elif n == 'ticker':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        ty = p.get('ty', 620); d = ImageDraw.Draw(fr); d.rectangle((0, ty, W, ty + 70), fill=(200, 25, 35)); d.rectangle((0, ty, 200, ty + 70), fill=(255, 210, 40))
        text(fr, 'عاجل!', 100, ty + 35, FT, 44, (200, 25, 35), 3, (255, 255, 255))
        msg = p.get('msg', 'العجين يبتلع الساحة!   •   من الفرن إلى الحارة!   •   كبيييير!   •   ')
        im = text_img(msg, FB, 34, (255, 255, 255), 2, (90, 0, 0)); off = int(lt * 160) % im.width
        for k in range(-1, 3):
            xx = 210 + k * im.width + off
            if xx < W and xx + im.width > 200: fr.alpha_composite(im, (int(xx), ty + 15))
        d.rectangle((0, ty, 200, ty + 70), fill=(255, 210, 40)); text(fr, 'عاجل!', 100, ty + 35, FT, 44, (200, 25, 35), 3, (255, 255, 255))

    elif n == 'sunflower':
        draw_sunflower(fr, p, s, lt, f_)
    elif n == 'sunflower_row':
        f = f_('turn'); m = mt(f[1], s) if f else 1e9
        for k in range(p.get('q', 6)):
            x = p['x'] + k * p.get('dx', 150); q = clamp((lt - m - k * f[2]) / 0.6) if f else 0
            tgt = p.get('tx', 400)
            look = eio(q) * clamp((tgt - x) / 300, -1, 1)
            draw_flower_at(fr, x, p['y'], p['h'] + (k % 3) * 22, look, lt + k, face=q > 0.5)
    elif n == 'sprout':
        draw_sprout(fr, p, s, lt, f_)
    elif n == 'water_can':
        f = f_('pour'); tilt = 0
        if f:
            m = mt(f[1], s); q = clamp((lt - m) / f[2])
            if 0 < q < 1: tilt = -40 * eio(min(1, q * 4)) * (1 if q < 0.9 else (1 - q) * 10)
        g = Image.new('RGBA', (200, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
        d.rounded_rectangle((60, 50, 150, 135), 14, fill=(70, 150, 200), outline=(40, 90, 130), width=4)
        d.polygon([(64, 70), (10, 30), (18, 22), (70, 58)], fill=(70, 150, 200), outline=(40, 90, 130))
        d.arc((90, 20, 170, 90), 200, 340, fill=(40, 90, 130), width=8)
        paste(fr, ImageOps.mirror(g), p['x'], p['y'], rot=-tilt, shad=False)
        if tilt < -20:
            d = ImageDraw.Draw(fr)
            sx, sy = p['x'] + 105, p['y'] - 95
            for k in range(14):
                yy = sy + k * 9 + (lt * 300 % 9); d.ellipse((sx - 14 + 4 * math.sin(k + lt * 20), yy, sx - 4 + 4 * math.sin(k + lt * 20), yy + 10), fill=(120, 190, 240))
    elif n == 'puddle':
        f = f_('grow'); q = 1.0
        if f: m = mt(f[1], s); q = clamp((lt - m) / f[2])
        if q > 0.02:
            g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g); w = p['h'] * eio(q)
            d.ellipse((p['x'] - w, p['y'] - w * 0.16, p['x'] + w, p['y'] + w * 0.16), fill=(110, 170, 220, 200))
            for k in range(3):
                r = (w * 0.3 * (1 + k) + lt * 40) % w
                d.ellipse((p['x'] - r, p['y'] - r * 0.16, p['x'] + r, p['y'] + r * 0.16), outline=(200, 230, 255, 160), width=2)
            fr.alpha_composite(g)
    elif n == 'umbrella':
        if 'from' in p and lt < mt(p['from'], s): return
        d = ImageDraw.Draw(fr); x, y, w = p['x'], p['y'], p['h']
        d.line((x, y, x, y - w * 0.9), fill=(90, 60, 40), width=6)
        d.pieslice((x - w * 0.7, y - w * 1.25, x + w * 0.7, y - w * 0.55), 180, 360, fill=(230, 70, 90), outline=(150, 30, 50), width=3)
        for k in range(1, 4): d.line((x, y - w * 0.9, x - w * 0.7 + k * w * 0.35, y - w * 0.9), fill=(255, 200, 210), width=3)
    elif n == 'fan':
        if 'from' in p and lt < mt(p['from'], s): return
        d = ImageDraw.Draw(fr); x, y, r = p['x'], p['y'], p['h'] / 2
        d.rectangle((x - 6, y - r, x + 6, y + r * 0.2), fill=(120, 120, 130)); d.rounded_rectangle((x - 40, y + r * 0.2, x + 40, y + r * 0.35), 6, fill=(90, 90, 100))
        cy = y - r; d.ellipse((x - r, cy - r, x + r, cy + r), outline=(150, 150, 160), width=4)
        for k in range(3):
            a = lt * 14 + k * 2.09
            d.polygon([(x, cy), (x + r * 0.9 * math.cos(a - 0.35), cy + r * 0.9 * math.sin(a - 0.35)), (x + r * 0.9 * math.cos(a + 0.35), cy + r * 0.9 * math.sin(a + 0.35))], fill=(120, 200, 230))
        d.ellipse((x - 8, cy - 8, x + 8, cy + 8), fill=(80, 80, 90))
        for k in range(4):
            yy = cy - 30 + k * 22; ph = (lt * 2 + k * 0.3) % 1
            d.line((x - r - 10 - ph * 80, yy, x - r - 40 - ph * 80, yy), fill=(255, 255, 255), width=3)
    elif n == 'grabber':
        if 'from' in p and lt < mt(p['from'], s): return
        d = ImageDraw.Draw(fr); x, y = p['x'], p['y'] - 12 * abs(math.sin(lt * 6))
        d.line((x, y, x - 150, y + 70), fill=(240, 200, 60), width=8)
        d.ellipse((x - 22, y - 16, x + 22, y + 16), fill=(255, 255, 255), outline=(90, 90, 100), width=3)
        for k in range(3): d.ellipse((x - 20 + k * 13, y - 26, x - 8 + k * 13, y - 8), fill=(255, 255, 255), outline=(90, 90, 100), width=2)
    elif n == 'fence':
        d = ImageDraw.Draw(fr); y = p['y']; hh = p['h']
        d.rectangle((p['x'], y - hh * 0.7, p['x'] + p.get('w', 500), y - hh * 0.62), fill=(170, 120, 70))
        d.rectangle((p['x'], y - hh * 0.35, p['x'] + p.get('w', 500), y - hh * 0.27), fill=(170, 120, 70))
        for k in range(int(p.get('w', 500) / 50) + 1):
            xx = p['x'] + k * 50; d.polygon([(xx, y), (xx, y - hh), (xx + 16, y - hh - 18), (xx + 32, y - hh), (xx + 32, y)], fill=(200, 150, 90), outline=(130, 90, 50))
    elif n == 'ruler':
        if 'from' in p and lt < mt(p['from'], s): return
        d = ImageDraw.Draw(fr); x, y, hh = p['x'], p['y'], p['h']
        d.rectangle((x - 14, y - hh, x + 14, y), fill=(250, 210, 70), outline=(150, 110, 30), width=2)
        for k in range(int(hh / 20)): d.line((x - 14, y - k * 20, x - (2 if k % 5 else -6), y - k * 20), fill=(120, 80, 20), width=2)
    elif n == 'hat':
        if 'from' in p and lt < mt(p['from'], s): return
        q = 1.0
        if 'drop' in p: m = mt(p['drop'], s); q = eob(clamp((lt - m) / 0.6))
        x, y, w = p['x'], p['y'] - 140 * (1 - q), p['h']
        if p.get('glow'): glow(fr, x, y - w * 0.2, w * 0.8, a=90)
        d = ImageDraw.Draw(fr)
        d.ellipse((x - w * 0.6, y - w * 0.12, x + w * 0.6, y + w * 0.12), fill=(235, 195, 80), outline=(170, 130, 40), width=3)
        d.chord((x - w * 0.32, y - w * 0.5, x + w * 0.32, y + w * 0.1), 180, 360, fill=(240, 205, 95), outline=(170, 130, 40), width=3)
        d.rectangle((x - w * 0.32, y - w * 0.14, x + w * 0.32, y - w * 0.04), fill=(255, 190, 0))
        if p.get('glow'): sparkles(fr, lt, x, y - w * 0.2, 8, w, 3)
    elif n == 'chart':
        if 'from' in p and lt < mt(p['from'], s): return
        d = ImageDraw.Draw(fr); x, y = p['x'], p['y']
        d.rounded_rectangle((x - 150, y - 110, x + 150, y + 110), 18, fill=(255, 250, 235), outline=(20, 150, 140), width=5)
        rows = p.get('rows', ['١ — قليل من الماء', '٢ — شمس', '٣ — انتظار'])
        for k, r in enumerate(rows):
            q = clamp((lt - mt(p.get('step', 0), s) - k * 1.2) / 0.4)
            if q > 0: text(fr, r, x, y - 60 + k * 60, FB, 32, (20, 110, 100), 2, (255, 255, 255), alpha=q)
    elif n == 'zzz':
        for k in range(3):
            ph = (lt * 0.5 + k / 3) % 1
            text(fr, 'z', p['x'] + 30 * ph + k * 6, p['y'] - 90 * ph, FT, int(26 + 20 * ph), (120, 120, 200), 2, (255, 255, 255), alpha=1 - ph)
    elif n == 'golden_seed_leaf':
        f = f_('leaf_grow'); sc = 1.0
        if f: m = mt(f[1], s); sc = eob((lt - m) / f[2]) if lt > m else 0
        if sc > 0.02:
            glow(fr, p['x'], p['y'], p['h'] * (0.9 + 0.1 * math.sin(lt * 3)) * sc, a=120)
            paste(fr, sized('golden_leaf', p['h']), p['x'], p['y'] + p['h'] * sc / 2, sc, sc, 8 * math.sin(lt * 1.5), shad=False)
            if sc > 0.3:
                d = ImageDraw.Draw(fr); r = p['h'] * 0.11 * sc; cx, cy = p['x'], p['y'] + p['h'] * sc * 0.05
                d.ellipse((cx - r * 0.7, cy - r * 1.2, cx + r * 0.7, cy + r * 1.2), fill=(120, 80, 40), outline=(255, 230, 120), width=3)
                for k in range(3): d.line((cx - r * 0.3 + k * r * 0.3, cy - r * 0.9, cx - r * 0.3 + k * r * 0.3, cy + r * 0.9), fill=(240, 220, 180), width=2)
            sparkles(fr, lt, p['x'], p['y'], 18, p['h'] * 1.1 * sc, 7)
    elif n == 'foam':
        f = f_('rise'); lvl = p['y']
        if f:
            m = mt(f[1], s); q = eio(clamp((lt - m) / f[2])); lvl = lerp(f[3], f[4], q)
        f = f_('drain')
        if f:
            m = mt(f[1], s); q = eio(clamp((lt - m) / f[2])); lvl = lerp(lvl, H + 80, q)
        if lvl >= H + 40: return
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
        if lvl + 30 < H: d.rectangle((0, lvl + 30, W, H), fill=(246, 248, 252, 255))
        for k in range(46):
            x = k * 29 - 10; r = 40 + 18 * math.sin(k * 2.7)
            yy = lvl + 10 * math.sin(lt * 1.5 + k * 0.9)
            d.ellipse((x - r, yy - r * 0.8, x + r, yy + r * 0.8 + 40), fill=(250, 251, 255, 255), outline=(215, 225, 240, 255), width=2)
        for k in range(30):
            x = (k * 151) % W; yy = lvl + 60 + (k * 67) % 300
            d.ellipse((x - 9, yy - 9, x + 9, yy + 9), outline=(200, 215, 235, 255), width=2)
        g.putalpha(g.getchannel('A').point(lambda v: int(v * p.get('a', 0.93))))
        fr.alpha_composite(g)
    elif n == 'bubbles':
        d = ImageDraw.Draw(fr); q = p.get('q', 18)
        if 'from' in p and lt < mt(p['from'], s): return
        for k in range(q):
            ph = (lt * (0.12 + 0.05 * (k % 3)) + k * 0.173) % 1
            x = p['x'] + ((k * 97) % p.get('w', 600)) - p.get('w', 600) / 2 + 25 * math.sin(lt + k)
            y = p['y'] - ph * p.get('hh', 500); r = 8 + (k * 7) % 22
            d.ellipse((x - r, y - r, x + r, y + r), outline=(170, 200, 235), width=3)
            d.arc((x - r * 0.6, y - r * 0.6, x + r * 0.2, y + r * 0.2), 190, 260, fill=(255, 255, 255), width=3)
    elif n == 'big_bubble':
        a = actor_at(s, lt, p.get('on', 'bunduq'))
        if not a: return
        if 'until' in p and lt >= mt(p['until'], s): return
        x, y, h, _ = a; x += p.get('dx', 0); y -= p.get('dy', 0); r = h * p.get('r', 0.68); cy = y - h * 0.48
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
        d.ellipse((x - r, cy - r, x + r, cy + r), fill=(190, 220, 255, 50), outline=(150, 190, 240, 220), width=5)
        d.arc((x - r * 0.75, cy - r * 0.75, x + r * 0.3, cy + r * 0.3), 190, 250, fill=(255, 255, 255, 230), width=8)
        fr.alpha_composite(g)
    elif n == 'bucket':
        if 'until' in p and lt >= mt(p['until'], s): return
        d = ImageDraw.Draw(fr); x, y, w = p['x'], p['y'], p['h']
        d.polygon([(x - w * 0.5, y - w), (x + w * 0.5, y - w), (x + w * 0.38, y), (x - w * 0.38, y)], fill=(90, 150, 210), outline=(50, 90, 140))
        d.arc((x - w * 0.5, y - w * 1.5, x + w * 0.5, y - w * 0.5), 180, 360, fill=(80, 80, 90), width=4)
        d.ellipse((x - w * 0.5, y - w - 14, x + w * 0.5, y - w + 14), fill=(250, 250, 255), outline=(200, 210, 230))
    elif n == 'soap':
        d = ImageDraw.Draw(fr); x, y, w = p['x'], p['y'], p['h']
        d.rounded_rectangle((x - w * 0.25, y - w, x + w * 0.25, y), 10, fill=(240, 120, 170), outline=(170, 60, 110), width=3)
        d.rectangle((x - w * 0.08, y - w - 16, x + w * 0.08, y - w), fill=(250, 250, 250))
        d.ellipse((x - w * 0.13, y - w * 0.6, x + w * 0.13, y - w * 0.35), fill=(255, 255, 255))
    elif n == 'paper':
        if 'from' in p and lt < mt(p['from'], s): return
        a = actor_at(s, lt, p['on']) if 'on' in p else None
        x, y = (a[0] + p.get('dx', -60), a[1] - a[2] * 0.5) if a else (p['x'], p['y'])
        d = ImageDraw.Draw(fr); d.polygon([(x - 30, y - 40), (x + 30, y - 44), (x + 34, y + 36), (x - 28, y + 40)], fill=(255, 255, 245), outline=(120, 110, 90))
        for k in range(5): d.line((x - 20, y - 26 + k * 13, x + 22, y - 28 + k * 13), fill=(90, 110, 170), width=2)
    elif n == 'chalk':
        text(fr, p['t'], p['x'], p['y'], FB, p.get('sz', 40), (245, 245, 235), 0, (245, 245, 235))
    elif n == 'mop':
        a = actor_at(s, lt, p['on'])
        if not a: return
        x, y, h, _ = a; sw = 30 * math.sin(lt * 5); d = ImageDraw.Draw(fr)
        bx, by = x + p.get('dx', 60) + sw, y - 8
        d.line((x + p.get('dx', 60) * 0.5, y - h * 0.55, bx, by), fill=(150, 100, 60), width=7)
        if p.get('sponge'):
            d.rounded_rectangle((bx - 26, by - 30, bx + 26, by - 4), 6, fill=(250, 220, 60), outline=(180, 140, 20), width=2)
        else:
            for k in range(9): d.line((bx, by - 6, bx - 30 + k * 7.5, by + 6), fill=(230, 230, 220), width=5)
    elif n == 'golden_flask_leaf':
        f = f_('leaf_grow'); sc = 1.0
        if f: m = mt(f[1], s); sc = eob((lt - m) / f[2]) if lt > m else 0
        if sc > 0.02:
            glow(fr, p['x'], p['y'], p['h'] * (0.9 + 0.1 * math.sin(lt * 3)) * sc, a=120)
            paste(fr, sized('golden_leaf', p['h']), p['x'], p['y'] + p['h'] * sc / 2, sc, sc, 8 * math.sin(lt * 1.5), shad=False)
            if sc > 0.3:
                d = ImageDraw.Draw(fr); r = p['h'] * 0.12 * sc; cx, cy = p['x'], p['y'] + p['h'] * sc * 0.08
                d.ellipse((cx - r, cy - r * 0.6, cx + r, cy + r * 1.2), fill=(255, 215, 90), outline=(150, 100, 20), width=3)
                d.rectangle((cx - r * 0.3, cy - r * 1.5, cx + r * 0.3, cy - r * 0.4), fill=(255, 215, 90), outline=(150, 100, 20), width=3)
                for k in range(3):
                    bb = (lt * 0.8 + k / 3) % 1; yy = cy - r * 1.6 - bb * r * 2.5
                    d.ellipse((cx - 6 + 8 * math.sin(lt * 3 + k), yy - 6, cx + 6 + 8 * math.sin(lt * 3 + k), yy + 6), outline=(255, 255, 255), width=2)
            sparkles(fr, lt, p['x'], p['y'], 18, p['h'] * 1.1 * sc, 7)
    elif n == 'cap':
        x, y, rot = p['x'], p['y'], 0
        f = f_('fly')
        if f:
            m = mt(f[1], s); q = clamp((lt - m) / f[2])
            if lt < m: return
            x = lerp(f[3], f[5], q); y = lerp(f[4], f[6], q) - f[7] * math.sin(math.pi * q); rot = lt * 400 if q < 1 else 0
        if 'until' in p and lt >= mt(p['until'], s): return
        if 'from' in p and lt < mt(p['from'], s): return
        a = actor_at(s, lt, p['on']) if 'on' in p else None
        if a: x, y = a[0] + p.get('dx', 0), a[1] - a[2] * p.get('hy', 0.5)
        sc = p['h'] / 60
        g = Image.new('RGBA', (140, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
        d.chord((20, 10, 100, 80), 180, 360, fill=(40, 170, 60), outline=(20, 110, 40), width=3)
        d.rounded_rectangle((60, 40, 130, 54), 7, fill=(30, 140, 50), outline=(20, 110, 40), width=2)
        d.ellipse((54, 8, 66, 18), fill=(20, 120, 40))
        g = g.resize((int(140 * sc), int(90 * sc)))
        paste(fr, g, x, y + 20 * sc, rot=rot, shad=False)
    elif n == 'frogs':
        if 'from' in p and lt < mt(p['from'], s): return
        d = ImageDraw.Draw(fr); bpm = p.get('bpm', 1.2)
        for k, (x, y) in enumerate(p['at']):
            hop = max(0, math.sin(lt * math.pi * bpm + k * 1.3)) * 10
            d.ellipse((x - 46, y - 8, x + 46, y + 14), fill=(70, 150, 80))
            by = y - hop
            d.ellipse((x - 26, by - 34, x + 26, by + 4), fill=(110, 200, 90), outline=(50, 120, 50), width=2)
            for sg in (-1, 1):
                d.ellipse((x + sg * 13 - 10, by - 46, x + sg * 13 + 10, by - 26), fill=(110, 200, 90), outline=(50, 120, 50), width=2)
                d.ellipse((x + sg * 13 - 5, by - 41, x + sg * 13 + 5, by - 31), fill=(255, 255, 255)); d.ellipse((x + sg * 13 - 2, by - 38, x + sg * 13 + 3, by - 33), fill=(20, 20, 20))
            d.arc((x - 12, by - 22, x + 12, by - 8), 20, 160, fill=(40, 90, 40), width=2)
            ph = (lt * 0.6 + k * 0.37) % 1
            if p.get('notes', True): text(fr, '♪' if k % 2 else '♫', x + 20 + 30 * ph, by - 50 - 80 * ph, FB, 34, (255, 230, 90), 2, (90, 60, 20), alpha=1 - ph)
    elif n == 'heart':
        a = actor_at(s, lt, p.get('on', 'bunduq'))
        if not a: return
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        x, y, h, _ = a; b = 1 + 0.25 * max(0, math.sin(lt * 9)) ** 4
        cx, cy, r = x + h * 0.32, y - h * 1.05, 14 * b
        d = ImageDraw.Draw(fr)
        d.ellipse((cx - r, cy - r, cx, cy), fill=(235, 60, 80)); d.ellipse((cx, cy - r, cx + r, cy), fill=(235, 60, 80))
        d.polygon([(cx - r, cy - r * 0.4), (cx + r, cy - r * 0.4), (cx, cy + r)], fill=(235, 60, 80))
    elif n == 'loop_path':
        if 'from' in p and lt < mt(p['from'], s): return
        d = ImageDraw.Draw(fr); x, y, r = p['x'], p['y'], p['h']
        for k in range(18):
            a = k / 18 * 2 * math.pi
            d.ellipse((x + r * math.sin(a) - 4, y + r * 0.18 * math.cos(a) - 2, x + r * math.sin(a) + 4, y + r * 0.18 * math.cos(a) + 2), fill=(250, 250, 230))
    elif n == 'golden_bridge_leaf':
        f = f_('leaf_grow'); sc = 1.0
        if f: m = mt(f[1], s); sc = eob((lt - m) / f[2]) if lt > m else 0
        if sc > 0.02:
            glow(fr, p['x'], p['y'], p['h'] * (0.9 + 0.1 * math.sin(lt * 3)) * sc, a=120)
            paste(fr, sized('golden_leaf', p['h']), p['x'], p['y'] + p['h'] * sc / 2, sc, sc, 8 * math.sin(lt * 1.5), shad=False)
            if sc > 0.3:
                d = ImageDraw.Draw(fr); w = p['h'] * 0.3 * sc; cx, cy = p['x'], p['y'] + p['h'] * sc * 0.1
                d.arc((cx - w, cy - w * 0.5, cx + w, cy + w * 0.7), 200, 340, fill=(140, 90, 20), width=5)
                d.line((cx - w * 0.95, cy + w * 0.05, cx + w * 0.95, cy + w * 0.05), fill=(140, 90, 20), width=4)
                for k in range(5): xx = cx - w * 0.7 + k * w * 0.35; d.line((xx, cy + w * 0.05, xx, cy - w * 0.25 + abs(k - 2) * w * 0.08), fill=(140, 90, 20), width=3)
            sparkles(fr, lt, p['x'], p['y'], 18, p['h'] * 1.1 * sc, 7)
    elif n == 'map':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        x, y = p['x'], p['y']
        a = actor_at(s, lt, p['on']) if 'on' in p else None
        if a: x, y = a[0] + p.get('dx', 0), a[1] - a[2] * p.get('hy', 0.55)
        rot = 180 if p.get('up', True) else 0
        f = f_('turn')
        if f:
            m = mt(f[1], s)
            if lt >= m: rot = lerp(180, 0, eio((lt - m) / f[2]))
        f = f_('shake')
        if f and 0 <= lt - mt(f[1], s) <= f[2]: rot += 4 * math.sin(lt * 30)
        paste(fr, map_img(int(p['h'])), x, y + p['h'] * 0.36, rot=rot, shad=False)
    elif n == 'rock':
        x, y, h = p['x'], p['y'], p['h']; d = ImageDraw.Draw(fr)
        lau = 0.0; f = f_('laugh')
        if f:
            m = mt(f[1], s)
            if 0 <= lt - m <= f[2]: lau = abs(math.sin((lt - m) * 9))
        w = h * 1.35; top = y - h - lau * 6
        d.ellipse((x - w / 2 - 8, y - 18, x + w / 2 + 8, y + 12), fill=(60, 90, 50))
        d.rounded_rectangle((x - w / 2, top, x + w / 2, y), int(h * 0.45), fill=(150, 150, 160), outline=(90, 90, 100), width=4)
        d.ellipse((x - w * 0.3, top + h * 0.12, x - w * 0.05, top + h * 0.3), fill=(175, 175, 185))
        d.ellipse((x + w * 0.22, y - h * 0.35, x + w * 0.34, y - h * 0.24), fill=(110, 110, 120))  # the spot
        for sg in (-1, 1):
            ex = x + sg * w * 0.17; ey = top + h * 0.38
            if lau > 0.05: d.arc((ex - 12, ey - 8, ex + 12, ey + 10), 200, 340, fill=(40, 40, 50), width=5)
            else: d.ellipse((ex - 9, ey - 9, ex + 9, ey + 9), fill=(40, 40, 50)); d.ellipse((ex - 3, ey - 6, ex + 2, ey - 1), fill=(255, 255, 255))
        my = top + h * 0.58; mw = w * 0.26; mh = h * (0.16 + 0.12 * lau)
        d.chord((x - mw, my - mh * 0.6, x + mw, my + mh), 0, 180, fill=(110, 40, 50), outline=(40, 40, 50), width=3)
        lx, ly = x - w * 0.12, top + 4
        d.ellipse((lx - 26, ly - 12, lx + 22, ly + 8), fill=(250, 210, 50), outline=(180, 140, 20), width=2)
        d.line((lx - 24, ly, lx + 20, ly - 4), fill=(180, 140, 20), width=2)
        if lau > 0 and f:
            ph = ((lt - mt(f[1], s)) * 0.8) % 1
            text(fr, 'هههه', x - w * 0.55 - 30 * ph, top - 20 - 60 * ph, FB, 34, (255, 240, 120), 3, (90, 70, 20), alpha=1 - ph)
    elif n == 'oak':
        x, y, h = p['x'], p['y'], p['h']; d = ImageDraw.Draw(fr); tw = h * 0.16
        d.polygon([(x - tw, y), (x - tw * 0.55, y - h * 0.55), (x + tw * 0.55, y - h * 0.55), (x + tw, y)], fill=(110, 70, 40), outline=(70, 40, 20))
        for k in range(4): d.line((x - tw * 0.4 + k * tw * 0.28, y - 10, x - tw * 0.3 + k * tw * 0.22, y - h * 0.45), fill=(90, 55, 30), width=3)
        d.ellipse((x - tw * 0.25, y - h * 0.38, x + tw * 0.25, y - h * 0.26), fill=(60, 35, 20))
        for (ox, oy, r, c) in [(-0.32, -0.72, 0.3, (40, 110, 60)), (0.3, -0.74, 0.3, (40, 110, 60)), (0, -0.88, 0.33, (50, 130, 70)),
                               (-0.12, -0.62, 0.26, (60, 145, 75)), (0.18, -0.62, 0.24, (60, 145, 75))]:
            d.ellipse((x + ox * h - r * h, y + oy * h - r * h * 0.8, x + ox * h + r * h, y + oy * h + r * h * 0.8), fill=c)
        for k in range(7):
            ax = x + (k - 3) * h * 0.1; ay = y - h * 0.6 - (k % 3) * h * 0.08
            d.ellipse((ax - 7, ay - 9, ax + 7, ay + 9), fill=(170, 110, 40)); d.chord((ax - 8, ay - 12, ax + 8, ay), 180, 360, fill=(110, 70, 30))
    elif n == 'chest':
        x, y, h = p['x'], p['y'], p['h']; d = ImageDraw.Draw(fr); w = h * 1.5
        op = 0.0; f = f_('open')
        if f:
            m = mt(f[1], s); op = eob((lt - m) / f[2]) if lt > m else 0
        if op > 0.3: glow(fr, x, y - h, h * 1.2 * op, a=int(130 * op)); d = ImageDraw.Draw(fr)
        d.rounded_rectangle((x - w / 2, y - h * 0.7, x + w / 2, y), 8, fill=(150, 90, 40), outline=(80, 45, 20), width=4)
        for k in (0.33, 0.66): d.line((x - w / 2, y - h * 0.7 * k, x + w / 2, y - h * 0.7 * k), fill=(110, 65, 30), width=3)
        lh = h * 0.35 * (1 - 0.9 * op)
        d.rounded_rectangle((x - w / 2 - 4, y - h * 0.7 - max(8, lh) - op * h * 0.25, x + w / 2 + 4, y - h * 0.7 - op * h * 0.25), 10, fill=(170, 105, 45), outline=(80, 45, 20), width=4)
        d.rectangle((x - 10, y - h * 0.75, x + 10, y - h * 0.55), fill=(230, 190, 60), outline=(120, 90, 20))
    elif n == 'drawings':
        if 'from' in p and lt < mt(p['from'], s): return
        q = eob((lt - mt(p['from'], s)) / 1.2) if 'from' in p else 1
        who = ['lulu', 'filfoul', 'bunduq', 'zaq', 'fahman']
        for k, c in enumerate(who):
            ang = (k - 2) * 16 * q; px = p['x'] + (k - 2) * p['h'] * 0.62 * q; py = p['y'] - p['h'] * 0.5 * q - (2 - abs(k - 2)) * 14 * q
            card = Image.new('RGBA', (120, 150), (255, 250, 235, 255)); dc = ImageDraw.Draw(card)
            dc.rectangle((0, 0, 119, 149), outline=(200, 170, 120), width=4)
            ch = sized(c, 110 if c not in ('zaq',) else 80); card.alpha_composite(ch, ((120 - ch.width) // 2, 140 - ch.height))
            sc = p['h'] / 150; card = card.resize((int(120 * sc), int(150 * sc)))
            paste(fr, card, px, py + p['h'] / 2, rot=-ang, shad=False)
    elif n == 'picnic':
        if 'from' in p and lt < mt(p['from'], s): return
        x, y = p['x'], p['y']; d = ImageDraw.Draw(fr)
        d.ellipse((x - 150, y - 34, x + 150, y + 34), fill=(220, 60, 60))
        for k in range(-4, 5): d.line((x + k * 32, y - 30 + abs(k) * 2, x + k * 32, y + 30 - abs(k) * 2), fill=(250, 240, 230), width=5)
        for sx in (-50, 40):
            d.polygon([(x + sx - 26, y), (x + sx + 26, y), (x + sx, y - 34)], fill=(245, 215, 150), outline=(170, 120, 60))
            d.line((x + sx - 20, y - 6, x + sx + 20, y - 6), fill=(100, 180, 80), width=4)
    elif n == 'sniff':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        a = actor_at(s, lt, p.get('on', 'bunduq'))
        if not a: return
        x, y, h, _ = a; d = ImageDraw.Draw(fr); dirn = p.get('dir', -1)
        for k in range(3):
            ph = (lt * 0.7 + k / 3) % 1; bx = x + dirn * (h * 0.4 + 160 * (1 - ph)); by = y - h * 0.75 - k * 18
            pts = [(bx + dirn * j * 8, by + 8 * math.sin(j * 0.9 + lt * 4)) for j in range(9)]
            d.line(pts, fill=(200, 150, 90, int(255 * (1 - ph))), width=4)
    elif n == 'qmarks':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        for k, nm in enumerate(p['on']):
            a = actor_at(s, lt, nm)
            if a: text(fr, '؟', a[0] + 10 * math.sin(lt * 3 + k), a[1] - a[2] * 1.15 - 8 * abs(math.sin(lt * 4 + k)), FB, 52, (255, 230, 90), 4, (90, 60, 20))
    elif n == 'golden_compass_leaf':
        f = f_('leaf_grow'); sc = 1.0
        if f: m = mt(f[1], s); sc = eob((lt - m) / f[2]) if lt > m else 0
        if sc > 0.02:
            glow(fr, p['x'], p['y'], p['h'] * (0.9 + 0.1 * math.sin(lt * 3)) * sc, a=120)
            paste(fr, sized('golden_leaf', p['h']), p['x'], p['y'] + p['h'] * sc / 2, sc, sc, 8 * math.sin(lt * 1.5), shad=False)
            if sc > 0.3:
                d = ImageDraw.Draw(fr); r = p['h'] * 0.22 * sc; cx, cy = p['x'], p['y'] + p['h'] * sc * 0.08
                d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(140, 90, 20), width=5)
                a_ = math.radians(20 * math.sin(lt * 2))
                tip = (cx + r * 0.85 * math.sin(a_), cy - r * 0.85 * math.cos(a_)); tl = (cx - r * 0.85 * math.sin(a_), cy + r * 0.85 * math.cos(a_))
                side = (cx + r * 0.2 * math.cos(a_), cy + r * 0.2 * math.sin(a_)); side2 = (cx - r * 0.2 * math.cos(a_), cy - r * 0.2 * math.sin(a_))
                d.polygon([tip, side, tl, side2], fill=(190, 50, 40), outline=(140, 90, 20))
            sparkles(fr, lt, p['x'], p['y'], 18, p['h'] * 1.1 * sc, 7)
    elif n == 'pie':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        x, y, r = p['x'], p['y'], p['h']; d = ImageDraw.Draw(fr)
        a = actor_at(s, lt, p['on']) if 'on' in p else None
        if a: x, y = a[0] + p.get('dx', 0), a[1] - a[2] * p.get('hy', 0.5)
        d.ellipse((x - r * 1.1, y - r * 0.2, x + r * 1.1, y + r * 0.35), fill=(200, 200, 210), outline=(140, 140, 150), width=2)
        d.ellipse((x - r, y - r * 0.45, x + r, y + r * 0.25), fill=(225, 160, 70), outline=(160, 100, 40), width=3)
        d.ellipse((x - r * 0.75, y - r * 0.35, x + r * 0.75, y + r * 0.12), fill=(240, 185, 95))
        for k in range(14):
            sx_ = x + r * 0.62 * math.cos(k * 2.4) * ((k % 4) / 4 + 0.2); sy_ = y - r * 0.12 + r * 0.18 * math.sin(k * 2.4) * ((k % 4) / 4 + 0.2)
            d.ellipse((sx_ - 3, sy_ - 2, sx_ + 3, sy_ + 2), fill=(255, 245, 210))
        if p.get('steam'):
            for k in range(3):
                ph = (lt * 0.6 + k / 3) % 1; bx = x - r * 0.4 + k * r * 0.4
                d.line([(bx + 6 * math.sin(j * 0.8 + lt * 3), y - r * 0.5 - j * 8 - ph * 40) for j in range(6)], fill=(255, 255, 255, int(160 * (1 - ph))), width=3)
        if p.get('ribbon'):
            d.polygon([(x + r * 0.6, y - r * 0.2), (x + r * 0.5, y + r * 0.6), (x + r * 0.65, y + r * 0.5), (x + r * 0.8, y + r * 0.62), (x + r * 0.72, y - r * 0.2)], fill=(240, 190, 40), outline=(160, 110, 10))
            d.ellipse((x + r * 0.45, y - r * 0.45, x + r * 0.85, y - r * 0.05), fill=(250, 205, 50), outline=(160, 110, 10), width=2)
    elif n == 'shelf':
        d = ImageDraw.Draw(fr); x, y, w = p['x'], p['y'], p['h']
        d.rectangle((x - w / 2, y, x + w / 2, y + 14), fill=(130, 80, 40), outline=(80, 45, 20), width=2)
        for sg in (-1, 1): d.polygon([(x + sg * w * 0.35, y + 14), (x + sg * w * 0.35, y + 50), (x + sg * w * 0.35 - sg * 30, y + 14)], fill=(110, 65, 30))
    elif n == 'cat':
        if 'from' in p and lt < mt(p['from'], s): return
        x, y, h = p['x'], p['y'], p['h']; d = ImageDraw.Draw(fr); br = 1 + 0.04 * math.sin(lt * 2.2)
        org, dk = (240, 150, 60), (190, 100, 30)
        d.ellipse((x - h * 0.9, y - h * 0.62 * br, x + h * 0.6, y), fill=org, outline=dk, width=3)
        for k in range(3): d.arc((x - h * 0.6 + k * h * 0.35, y - h * 0.6 * br, x - h * 0.3 + k * h * 0.35, y - h * 0.2), 200, 340, fill=dk, width=4)
        tw = 12 * math.sin(lt * 1.5)
        d.line([(x + h * 0.5, y - h * 0.15), (x + h * 0.85, y - h * 0.05 + tw * 0.3), (x + h * 1.05, y - h * 0.3 + tw)], fill=org, width=int(h * 0.14), joint='curve')
        hx, hy = x - h * 0.85, y - h * 0.4; hr = h * 0.33
        d.polygon([(hx - hr * 0.9, hy - hr * 0.4), (hx - hr * 0.7, hy - hr * 1.3), (hx - hr * 0.2, hy - hr * 0.75)], fill=org, outline=dk)
        d.polygon([(hx + hr * 0.9, hy - hr * 0.4), (hx + hr * 0.7, hy - hr * 1.3), (hx + hr * 0.2, hy - hr * 0.75)], fill=org, outline=dk)
        d.ellipse((hx - hr, hy - hr * 0.9, hx + hr, hy + hr * 0.8), fill=org, outline=dk, width=3)
        for sg in (-1, 1): d.arc((hx + sg * hr * 0.4 - 9, hy - 8, hx + sg * hr * 0.4 + 9, hy + 6), 20, 160, fill=(60, 30, 10), width=3)
        d.ellipse((hx - 4, hy + 6, hx + 4, hy + 11), fill=(230, 110, 120))
        for sg in (-1, 1):
            for k in (-1, 1): d.line((hx + sg * hr * 0.3, hy + 12, hx + sg * hr * 1.2, hy + 12 + k * 7), fill=(90, 50, 20), width=1)
        if p.get('zzz', True):
            for k in range(3):
                ph = (lt * 0.45 + k / 3) % 1
                text(fr, 'z', hx - 20 - 30 * ph, hy - hr - 70 * ph, FT, int(22 + 18 * ph), (120, 120, 200), 2, (255, 255, 255), alpha=1 - ph)
    elif n == 'lens':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        x, y = p['x'], p['y']; a = actor_at(s, lt, p['on']) if 'on' in p else None
        if a: x, y = a[0] + p.get('dx', 0), a[1] - a[2] * p.get('hy', 0.6)
        r = p['h']; d = ImageDraw.Draw(fr); x += p.get('wob', 0) * math.sin(lt * 3); y += p.get('wob', 0) * 0.5 * math.cos(lt * 2.3)
        d.line((x + r * 0.7, y + r * 0.7, x + r * 1.8, y + r * 1.8), fill=(120, 70, 30), width=max(6, int(r * 0.28)))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(200, 235, 255, 90), outline=(90, 150, 90), width=max(4, int(r * 0.18)))
        d.arc((x - r * 0.6, y - r * 0.6, x + r * 0.2, y + r * 0.2), 190, 260, fill=(255, 255, 255), width=3)
    elif n == 'paws':
        if 'from' in p and lt < mt(p['from'], s): return
        d = ImageDraw.Draw(fr)
        for k, (x, y) in enumerate(p['at']):
            if 'from' in p and lt < mt(p['from'], s) + k * 0.15: break
            d.ellipse((x - 9, y - 6, x + 9, y + 7), fill=(110, 80, 60))
            for j in range(4): d.ellipse((x - 11 + j * 7, y - 14 - (j in (1, 2)) * 3, x - 6 + j * 7, y - 9 - (j in (1, 2)) * 3), fill=(110, 80, 60))
    elif n == 'cert':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        x, y = p['x'], p['y']; a = actor_at(s, lt, p['on']) if 'on' in p else None
        if a: x, y = a[0] + p.get('dx', 0), a[1] - a[2] * p.get('hy', 0.6)
        w = int(p['h']); h = int(w * 0.75); g = Image.new('RGBA', (w, h), (255, 250, 230, 255)); dg = ImageDraw.Draw(g)
        dg.rectangle((0, 0, w - 1, h - 1), outline=(200, 150, 40), width=max(3, w // 40)); dg.rectangle((w * 0.04, w * 0.04, w * 0.96 - 1, h - w * 0.04), outline=(230, 190, 80), width=2)
        tf = font(FT, max(12, w // 9)); tx = text_img('شهادة براءة', FT, max(12, w // 9), (170, 60, 40), 2, (255, 255, 255))
        g.alpha_composite(tx, ((w - tx.width) // 2, int(h * 0.06)))
        b = sized('bunduq', int(h * 0.55)); g.alpha_composite(b, ((w - b.width) // 2, h - b.height - int(h * 0.06)))
        dg.ellipse((w * 0.75, h * 0.62, w * 0.92, h * 0.86), fill=(230, 60, 60), outline=(150, 30, 30), width=2)
        sc = 1 + 0.05 * math.sin(lt * 2)
        paste(fr, g, x, y + h / 2, sc, sc, p.get('rot', 3 * math.sin(lt * 1.3)), shad=False)
    elif n == 'hide_basket':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        x, y = p['x'], p['y']; a = actor_at(s, lt, p['on']) if 'on' in p else None
        if a: x, y = a[0] + p.get('dx', 0), a[1] - a[2] * p.get('hy', 0.35)
        hh = p['h']; peek = 1.0; f = f_('peek')
        if f: peek = eob(clamp((lt - mt(f[1], s)) / f[2]))
        if peek > 0.02:
            fil = sized('filfoul', int(hh * 1.5)); top = fil.crop((0, 0, fil.width, int(fil.height * 0.36 * peek) + 1))
            paste(fr, top, x + 4 * math.sin(lt * 6), y - hh * 0.55, shad=False)
        im = sized('basket', hh); paste(fr, im, x, y + hh * 0.25, shad=False)
        d = ImageDraw.Draw(fr); rim = y + hh * 0.25 - im.height * 0.78
        for k in range(4): d.ellipse((x - im.width * 0.38 + k * im.width * 0.2, rim - 20, x - im.width * 0.38 + k * im.width * 0.2 + 54, rim + 10), fill=(215, 150, 70), outline=(150, 95, 40), width=2)
    elif n == 'fountain_dance':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        x0, y0 = p['x'], p['y']; d = ImageDraw.Draw(fr); grow = eob(clamp((lt - mt(p.get('from', 0), s)) / 0.6))
        for k in range(7):
            ang = (k - 3) * 0.34 + 0.18 * math.sin(lt * 2.4 + k)
            hgt = p['h'] * grow * (0.55 + 0.45 * abs(math.sin(lt * 3.1 + k * 0.9))); R = math.sin(ang) * hgt * 1.3
            pts = [(x0 + R * u, y0 - hgt * 4 * u * (1 - u)) for u in [j / 15 for j in range(16)]]
            d.line(pts, fill=(150, 205, 245), width=9); d.line(pts, fill=(235, 248, 255), width=3)
            ex, ey = pts[-1]
            for j in range(3): d.ellipse((ex - 5 + 9 * math.sin(lt * 7 + j * 2), ey - 8 - 10 * j, ex + 5 + 9 * math.sin(lt * 7 + j * 2), ey + 2 - 10 * j), fill=(200, 235, 255))
    elif n == 'spray':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        d = ImageDraw.Draw(fr); x0, x1 = p.get('x0', 80), p.get('x1', 1200)
        for k in range(70):
            ph = (lt * 1.4 + k * 0.137) % 1; xx = x0 + (x1 - x0) * ((k * 0.618) % 1) + 25 * math.sin(k + lt); yy = 80 + 600 * ph
            d.ellipse((xx - 4, yy - 8, xx + 4, yy + 8), fill=(160, 210, 250), outline=(230, 245, 255))
    elif n == 'notes':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        ons = p['on'] if isinstance(p['on'], (list, tuple)) else [p['on']]; d = ImageDraw.Draw(fr); N_ = p.get('count', 4)
        NC = {'filfoul': (230, 60, 60), 'lulu': (30, 170, 150), 'bunduq': (170, 110, 40), 'zaq': (50, 130, 235), 'nanaa': (150, 110, 200)}
        for j, nm in enumerate(ons):
            a = actor_at(s, lt, nm)
            if not a: continue
            col = p.get('col', NC.get(nm, (250, 200, 60)))
            for k in range(N_):
                ph = (lt * 0.55 + k / N_ + j * 0.13) % 1; sg = 1 if (k + j) % 2 else -1
                nx = a[0] + sg * (30 + 110 * ph) + 12 * math.sin(lt * 3 + k); ny = a[1] - a[2] * 0.95 - 170 * ph
                draw_note(d, nx, ny, p.get('h', 26) * (0.7 + 0.5 * ph), col, k % 2)
    elif n == 'songsheet':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        x, y = p['x'], p['y']; a = actor_at(s, lt, p['on']) if 'on' in p else None
        if a: x, y = a[0] + p.get('dx', 0), a[1] - a[2] * p.get('hy', 0.6)
        w = int(p['h']); h = int(w * 1.25); g = Image.new('RGBA', (w, h), (252, 248, 235, 255)); dg = ImageDraw.Draw(g)
        dg.rectangle((0, 0, w - 1, h - 1), outline=(160, 130, 90), width=3)
        tx = text_img('أغنية الربيع', FT, max(12, w // 7), (60, 120, 60), 2, (255, 255, 255)); g.alpha_composite(tx, ((w - tx.width) // 2, int(h * 0.04)))
        tz = text_img('زقزوق وحده!', FT, max(12, w // 7), (40, 100, 210), 2, (255, 255, 255)); g.alpha_composite(tz, ((w - tz.width) // 2, int(h * 0.3)))
        for k in range(4):
            yy = h * (0.58 + 0.1 * k); dg.line((w * 0.15, yy, w * 0.85, yy), fill=(190, 190, 190), width=2)
        draw_note(dg, w * 0.25, h * 0.62, w * 0.09, (40, 100, 210), 0); draw_note(dg, w * 0.62, h * 0.82, w * 0.09, (40, 100, 210), 1)
        paste(fr, g, x, y + h / 2, 1, 1, p.get('rot', 3 * math.sin(lt * 1.3)), shad=False)
    elif n == 'golden_note_leaf':
        f = f_('leaf_grow'); sc = 1.0
        if f: m = mt(f[1], s); sc = eob((lt - m) / f[2]) if lt > m else 0
        if sc > 0.02:
            glow(fr, p['x'], p['y'], p['h'] * (0.9 + 0.1 * math.sin(lt * 3)) * sc, a=120)
            paste(fr, sized('golden_leaf', p['h']), p['x'], p['y'] + p['h'] * sc / 2, sc, sc, 8 * math.sin(lt * 1.5), shad=False)
            if sc > 0.3: draw_note(ImageDraw.Draw(fr), p['x'] - p['h'] * 0.06, p['y'] + p['h'] * 0.08 * sc, p['h'] * 0.16 * sc, (140, 90, 20), 0)
            sparkles(fr, lt, p['x'], p['y'], 18, p['h'] * 1.1 * sc, 7)
    elif n == 'cloud':
        x, y, h = p['x'], p['y'], p['h']; sx = sy = 1.0; lean = 0.0; mouth = 'smile'; grey = p.get('grey', 0.0); itch = False
        f = f_('drift')
        if f: x = lerp(f[3], f[4], eio(clamp((lt - mt(f[1], s)) / f[2])))
        x += 8 * math.sin(lt * 0.7); y += 5 * math.sin(lt * 1.1)
        for f in fx:
            m = mt(f[1], s); q = (lt - m) / f[2] if f[2] else 1
            if f[0] == 'grey' and q >= 0: grey = max(grey, clamp(q))
            elif f[0] == 'clear' and q >= 0: grey *= 1 - clamp(q)
            elif f[0] == 'itch' and 0 <= q <= 1: itch = True
            elif f[0] == 'ahh' and 0 <= q <= 1: g = eio(clamp(q * 1.3)); sy *= 1 + 0.12 * g; lean = -40 * g; mouth = 'o'
            elif f[0] == 'sneeze' and 0 <= q <= 1:
                k = math.sin(math.pi * q); sx *= 1 + 0.14 * k; sy *= 1 - 0.1 * k; lean = 50 * k; mouth = 'sneeze'
        x += lean; d = ImageDraw.Draw(fr)
        col = tuple(int(lerp(a_, b_, grey)) for a_, b_ in zip((252, 252, 255), (175, 180, 196))); ol = tuple(int(v * 0.86) for v in col)
        B = [(-0.55, 0.1, 0.32), (-0.25, -0.15, 0.42), (0.15, -0.22, 0.45), (0.5, 0.0, 0.35), (0.0, 0.15, 0.42), (-0.3, 0.22, 0.32), (0.35, 0.22, 0.32)]
        for pad, c in ((6, ol), (0, col)):
            for bx, by, r in B:
                cx, cy, rr = x + bx * h * sx, y + by * h * sy, r * h * (sx + sy) / 2 + pad
                d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=c)
        ey = y - 0.06 * h; nx, ny = x - 0.02 * h, y + 0.06 * h
        for ex in (x - 0.2 * h, x + 0.14 * h):
            if mouth == 'sneeze': d.line((ex - 14, ey, ex + 14, ey - 4), fill=(60, 60, 80), width=5)
            else: d.ellipse((ex - 9, ey - 13, ex + 9, ey + 13), fill=(50, 50, 70)); d.ellipse((ex - 3, ey - 9, ex + 3, ey - 3), fill=(255, 255, 255))
        d.ellipse((nx - 16, ny - 11, nx + 16, ny + 11), fill=(250, 190, 200) if (itch or mouth != 'smile') else tuple(int(v * 0.95) for v in col), outline=ol, width=2)
        my = y + 0.2 * h
        if mouth == 'smile': d.arc((x - 40, my - 24, x + 30, my + 10), 20, 160, fill=(60, 60, 80), width=4)
        elif mouth == 'o': d.ellipse((x - 16, my - 14, x + 10, my + 16), fill=(90, 50, 60))
        else:
            d.ellipse((x - 34, my - 14, x + 26, my + 26), fill=(90, 50, 60))
            for k in range(14):
                a_ = math.radians(40 + k * 7); r_ = 60 + (lt * 300 + k * 37) % 220
                d.line((x + math.cos(a_) * r_ * 0.6, my + math.sin(a_) * r_, x + math.cos(a_) * (r_ + 22) * 0.6, my + math.sin(a_) * (r_ + 22)), fill=(170, 205, 245), width=3)
        if itch:
            hx = nx - 46 + 12 * math.sin(lt * 18); d.ellipse((hx - 22, ny - 16, hx + 22, ny + 16), fill=col, outline=ol, width=3)
    elif n == 'rain':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        d = ImageDraw.Draw(fr); N_ = p.get('count', 90)
        for k in range(N_):
            ph = (lt * 1.6 + k * 0.511) % 1; xx = (k * 137.5) % (W + 60) - 30 + 20 * math.sin(k); yy = -20 + 760 * ph
            d.line((xx, yy, xx - 6, yy + 18), fill=(175, 205, 240), width=2)
    elif n == 'dates_tray':
        x, y, w = p['x'], p['y'], p['h']; d = ImageDraw.Draw(fr); wet = 0.0
        for f in fx:
            if f[0] not in ('wet', 'dry'): continue
            m = mt(f[1], s); q = clamp((lt - m) / f[2]) if f[2] else (1.0 if lt >= m else 0.0)
            if f[0] == 'wet' and lt >= m: wet = max(wet, q)
            if f[0] == 'dry' and lt >= m: wet *= 1 - q
        d.ellipse((x - w / 2, y - w * 0.17, x + w / 2, y + w * 0.17), fill=(205, 165, 95), outline=(140, 100, 50), width=3)
        d.ellipse((x - w * 0.4, y - w * 0.12, x + w * 0.4, y + w * 0.12), outline=(170, 130, 70), width=2)
        c = tuple(int(lerp(a_, b_, wet)) for a_, b_ in zip((150, 78, 32), (85, 42, 24)))
        for k in range(16):
            dx = ((k * 0.37) % 1 - 0.5) * w * 0.75; dy = (((k * 0.61) % 1) - 0.5) * w * 0.2
            d.ellipse((x + dx - w * 0.04, y + dy - w * 0.022, x + dx + w * 0.04, y + dy + w * 0.022), fill=c, outline=(70, 35, 20))
            if wet > 0.3: d.ellipse((x + dx - 2, y + dy - w * 0.02, x + dx + 2, y + dy - w * 0.02 + 4), fill=(230, 240, 255))
        f = f_('cover')
        if f and lt >= mt(f[1], s) and not (len(f) > 3 and lt >= mt(f[3], s)):
            d.chord((x - w * 0.52, y - w * 0.35, x + w * 0.52, y + w * 0.2), 180, 360, fill=(70, 160, 170), outline=(40, 110, 120), width=3)
        if p.get('sun_from') and lt >= mt(p['sun_from'], s): sparkles(fr, lt, x, y - 20, 6, w * 0.5, 3)
    elif n == 'carry':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        a = actor_at(s, lt, p['on'])
        if not a: return
        x, y = a[0] + p.get('dx', 0), a[1] - a[2] * p.get('hy', 0.5); w = p['h']; d = ImageDraw.Draw(fr); kd = p['kind']
        if kd == 'umbrella':
            d.line((x, y, x, y - w * 0.9), fill=(90, 60, 40), width=6)
            d.pieslice((x - w * 0.7, y - w * 1.25, x + w * 0.7, y - w * 0.55), 180, 360, fill=p.get('col', (230, 70, 90)), outline=(120, 40, 50), width=3)
        elif kd == 'pot':
            d.rounded_rectangle((x - w / 2, y - w * 0.55, x + w / 2, y), 10, fill=(170, 175, 185), outline=(100, 100, 110), width=3)
            for sg in (-1, 1): d.ellipse((x + sg * w * 0.5 - 10, y - w * 0.45, x + sg * w * 0.5 + 10, y - w * 0.3), outline=(100, 100, 110), width=4)
        elif kd == 'pan':
            d.ellipse((x - w / 2, y - w * 0.18, x + w / 2, y + w * 0.18), fill=(50, 50, 55), outline=(20, 20, 20), width=3); d.line((x + w * 0.45, y, x + w * 1.0, y - w * 0.1), fill=(90, 60, 40), width=8)
        elif kd == 'tray':
            d.ellipse((x - w / 2, y - w * 0.15, x + w / 2, y + w * 0.15), fill=(205, 165, 95), outline=(140, 100, 50), width=3)
            for k in range(7): d.ellipse((x - w * 0.35 + k * w * 0.1, y - 6, x - w * 0.35 + k * w * 0.1 + w * 0.08, y + 4), fill=(140, 75, 32))
    elif n == 'tail_shield':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        a = actor_at(s, lt, p['on'])
        if not a: return
        d = ImageDraw.Draw(fr); cx, cy, r = a[0] + p.get('dx', 40), a[1] - a[2] * 1.02, a[2] * 0.5
        for k in range(12):
            ph = (lt * 1.8 + k / 12) % 1; ang = math.pi * (0.1 + 0.8 * ((k * 0.37) % 1))
            bx = cx - math.cos(ang) * r * (1 + 0.6 * ph); by = cy - math.sin(ang) * r * 0.5 - 60 * ph + 120 * ph * ph
            d.ellipse((bx - 5, by - 8, bx + 5, by + 6), fill=(175, 210, 245), outline=(230, 245, 255))
    elif n == 'gadget':
        if 'from' in p and lt < mt(p['from'], s): return
        x, y, h = p['x'], p['y'], p['h']; d = ImageDraw.Draw(fr); w = h * 0.9; sh = 0
        f = f_('buzz')
        if f and 0 <= lt - mt(f[1], s) <= f[2]: sh = 4 * math.sin(lt * 50)
        x += sh; col = p.get('col', (90, 160, 200))
        d.rounded_rectangle((x - w / 2, y - h, x + w / 2, y), 14, fill=col, outline=(50, 60, 80), width=4)
        for k in range(2):
            gx, gy, r = x - w * 0.2 + k * w * 0.4, y - h * 0.55, h * 0.16
            d.ellipse((gx - r, gy - r, gx + r, gy + r), fill=(230, 200, 90), outline=(120, 90, 30), width=3)
            a_ = lt * (3 if k else -3)
            for j in range(4): d.line((gx, gy, gx + r * math.cos(a_ + j * 1.57), gy + r * math.sin(a_ + j * 1.57)), fill=(120, 90, 30), width=3)
        d.line((x, y - h, x, y - h * 1.3), fill=(60, 60, 60), width=4)
        d.ellipse((x - 9, y - h * 1.3 - 9, x + 9, y - h * 1.3 + 9), fill=(230, 60, 60) if int(lt * 3) % 2 else (255, 200, 60))
        if p.get('label'): text(fr, p['label'], x, y - h * 0.18, FB, int(h * 0.15), (255, 255, 255), 3, (40, 40, 60))
    elif n == 'pie_rope':
        x0, y0, x1, y1 = p['x'], p['y'], p['x1'], p['y1']; d = ImageDraw.Draw(fr)
        tang = 0.0; f = f_('tangle')
        if f: tang = clamp((lt - mt(f[1], s)) / f[2])
        sag = 40 + 30 * tang
        pts = [(lerp(x0, x1, u), lerp(y0, y1, u) + sag * math.sin(math.pi * u)) for u in [i / 20 for i in range(21)]]
        d.line(pts, fill=(150, 110, 60), width=4)
        if tang > 0:
            pts2 = [(lerp(x1, x0, u), lerp(y0, y1, u) + sag * math.sin(math.pi * u) + 60 * math.sin(2 * math.pi * u) * tang) for u in [i / 20 for i in range(21)]]
            d.line(pts2, fill=(170, 130, 70), width=4)
            for k in range(3):
                cx = lerp(x0, x1, 0.35 + 0.15 * k); cy = lerp(y0, y1, 0.35 + 0.15 * k) + sag
                d.arc((cx - 30, cy - 25, cx + 30, cy + 25), lt * 200 + k * 60, lt * 200 + k * 60 + 260, fill=(150, 110, 60), width=4)
        for wx, wy in ((x0, y0), (x1, y1)):
            d.ellipse((wx - 18, wy - 18, wx + 18, wy + 18), fill=(120, 120, 130), outline=(60, 60, 70), width=4); d.ellipse((wx - 5, wy - 5, wx + 5, wy + 5), fill=(60, 60, 70))
        npie = p.get('pies', 3); f = f_('ride')
        for k in range(npie):
            if f and tang == 0: u = ((lt - mt(f[1], s)) * 0.12 + k / npie) % 1
            else: u = 0.3 + 0.2 * k
            px, py = lerp(x0, x1, u), lerp(y0, y1, u) + sag * math.sin(math.pi * u)
            sw = 8 * math.sin(lt * (6 if tang else 2) + k)
            d.line((px, py, px + sw * 0.3, py + 30), fill=(150, 110, 60), width=2)
            paste(fr, pie_img(24, 0), px + sw * 0.3, py + 56, rot=sw, shad=False)
    elif n == 'salt_fly':
        f = f_('fly')
        if not f: return
        d = ImageDraw.Draw(fr)
        for k in range(p.get('count', 3)):
            q = ((lt - mt(f[1], s)) / f[2] - k * 0.25)
            if q < 0 or q > 1: continue
            x = lerp(p['x'], p['x1'], q) + k * 30; y = lerp(p['y'], p['y1'], q) - 200 * math.sin(math.pi * q)
            d.rounded_rectangle((x - 12, y - 22, x + 12, y + 18), 6, fill=(245, 245, 250), outline=(90, 90, 110), width=2)
            d.rectangle((x - 12, y - 30, x + 12, y - 20), fill=(180, 180, 190))
            for j in range(3): d.ellipse((x - 8 + j * 6, y - 28, x - 5 + j * 6, y - 25), fill=(60, 60, 60))
    elif n == 'greet':
        f = f_('spam')
        if not f: return
        m = mt(f[1], s)
        if not (m <= lt <= m + f[2]): return
        k = int((lt - m) / 0.6); ph = ((lt - m) % 0.6) / 0.6
        tg = p['targets'][k % len(p['targets'])]
        bx = lerp(p['x'], tg[0], eio(min(1, ph * 2))); by = lerp(p['y'], tg[1], eio(min(1, ph * 2)))
        d = ImageDraw.Draw(fr)
        d.rounded_rectangle((bx - 95, by - 34, bx + 95, by + 30), 22, fill=(255, 255, 255), outline=(90, 90, 110), width=3)
        text(fr, 'صباح الخير!', bx, by - 4, FB, 28, (40, 90, 160), 0, (255, 255, 255))
        text(fr, ''.join('٠١٢٣٤٥٦٧٨٩'[int(c)] for c in str(k + 1)), bx + 110, by - 30, FT, 30, (230, 80, 60), 3, (255, 255, 255))
    elif n == 'trade_stack':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        a = actor_at(s, lt, p['on'])
        if not a: return
        x, y, h, fl = a; seq = p.get('seq', [])
        cur = None
        for m, it in seq:
            if lt >= mt(m, s): cur = it
        if p.get('wear') and cur:
            item20(fr, cur, x + p.get('dx', 0), y - h * p.get('hy', 0.92), p.get('u', 70)); return
        pile = [it for m, it in p.get('pile', []) if lt >= mt(m, s)]
        dr = p.get('drop'); dropped = dr is not None and lt >= mt(dr, s)
        if pile and not dropped:
            sw = p.get('sway', 6) * math.sin(lt * 2.3); cy = y - h * 0.95
            for k, it in enumerate(pile):
                u = {'chair': 150, 'rug': 140, 'umbrella': 130}.get(it, 110)
                cx = x + sw * (k + 1) * 0.9 + 0.6 * sw * k * k * 0.15
                item20(fr, it, cx, cy - u * 0.25, u, rot=-sw * 0.6 * (k + 1))
                cy -= u * (0.62 if it == 'chair' else 0.36)
        elif pile and dropped:
            q = eob(clamp((lt - mt(dr, s)) / 0.8))
            for k, it in enumerate(pile):
                gx = x + 120 + k * 95; u = {'chair': 130}.get(it, 100)
                item20(fr, it, lerp(x, gx, q), lerp(y - h * 1.5 - k * 60, 600 - (u * 0.2 if it == 'chair' else 0), q), u)
        elif cur:
            item20(fr, cur, x + (-1 if fl else 1) * p.get('dx', 70), y - h * p.get('hy', 0.4), p.get('u', 100))
    elif n == 'item20':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        item20(fr, p['it'], p['x'], p['y'], p['h'])
    elif n == 'golden_pie':
        if 'from' in p and lt < mt(p['from'], s): return
        x, y, r = p['x'], p['y'], p['h']; a = actor_at(s, lt, p['on']) if 'on' in p else None
        if a: x, y = a[0] + p.get('dx', 0), a[1] - a[2] * p.get('hy', 0.5)
        glow(fr, x, y - r * 0.2, r * 1.8, a=110); d = ImageDraw.Draw(fr)
        d.ellipse((x - r * 1.25, y - r * 0.15, x + r * 1.25, y + r * 0.4), fill=(200, 200, 210), outline=(140, 140, 150), width=2)
        f = f_('slice'); q = clamp((lt - mt(f[1], s)) / 0.8) if f else 0
        for k in range(5):
            a0 = -90 + k * 72; ox = 14 * q * math.cos(math.radians(a0 + 36)); oy = 7 * q * math.sin(math.radians(a0 + 36))
            d.pieslice((x - r + ox, y - r * 0.55 + oy, x + r + ox, y + r * 0.25 + oy), a0, a0 + 72, fill=(245, 190, 60), outline=(170, 110, 20), width=3)
        d.ellipse((x - r * 0.5, y - r * 0.35, x + r * 0.5, y + r * 0.02), outline=(255, 230, 140), width=3)
        sparkles(fr, lt, x, y - r * 0.2, 8, r * 1.4, 5)
    elif n == 'golden_scale_leaf':
        f = f_('leaf_grow'); sc = 1.0
        if f: m = mt(f[1], s); sc = eob((lt - m) / f[2]) if lt > m else 0
        if sc > 0.02:
            glow(fr, p['x'], p['y'], p['h'] * (0.9 + 0.1 * math.sin(lt * 3)) * sc, a=120)
            paste(fr, sized('golden_leaf', p['h']), p['x'], p['y'] + p['h'] * sc / 2, sc, sc, 8 * math.sin(lt * 1.5), shad=False)
            if sc > 0.3:
                d = ImageDraw.Draw(fr); r = p['h'] * 0.25 * sc; cx, cy = p['x'], p['y'] - r * 0.3; tl = 6 * math.sin(lt * 1.8)
                d.line((cx, cy - r * 0.7, cx, cy + r * 0.8), fill=(140, 90, 20), width=4)
                d.line((cx - r, cy - r * 0.4 + tl, cx + r, cy - r * 0.4 - tl), fill=(140, 90, 20), width=4)
                for sg in (-1, 1):
                    px, py = cx + sg * r, cy - r * 0.4 - sg * tl
                    d.line((px, py, px - r * 0.3, py + r * 0.5), fill=(140, 90, 20), width=2); d.line((px, py, px + r * 0.3, py + r * 0.5), fill=(140, 90, 20), width=2)
                    d.chord((px - r * 0.38, py + r * 0.3, px + r * 0.38, py + r * 0.7), 0, 180, fill=(250, 210, 80), outline=(140, 90, 20))
            sparkles(fr, lt, p['x'], p['y'], 18, p['h'] * 1.1 * sc, 7)
    elif n == 'vase_big':
        x, y, h = p['x'], p['y'], p['h']; d = ImageDraw.Draw(fr)
        for f in fx:
            m = mt(f[1], s); q = clamp((lt - m) / f[2]) if f[0] in ('lift', 'slide', 'wobble') else 0
            if f[0] == 'lift' and lt >= m: y = lerp(f[3], f[4], eio(q))
            elif f[0] == 'slide' and lt >= m: x = lerp(f[3], f[4], eio(q))
            elif f[0] == 'wobble' and 0 < q < 1: x += 10 * math.sin(lt * 25) * (1 - q)
        f = f_('rope')
        if f and lt >= mt(f[1], s) and ('rope_until' not in p or lt < mt(p['rope_until'], s)):
            d.line((x, y - h * 0.95, x + 10 * math.sin(lt * 3), 0), fill=(150, 110, 60), width=5)
        mw, bw, nw = h * 0.36, h * 0.8, h * 0.26
        f = f_('head'); hv = bool(f) and lt >= mt(f[1], s) and not ('head_until' in p and lt >= mt(p['head_until'], s))
        if hv:
            hb = sized('filfoul', int(h * 0.62), top=0.42)
            bob = 6 * math.sin(lt * 4) + 30 * (1 - eob(clamp((lt - mt(f[1], s)) / 0.5)))
            paste(fr, hb, x, y - h + 12 + bob, shad=False)
            d = ImageDraw.Draw(fr)
        body = []
        for k in range(25):
            u = k / 24; yy = y - h * u
            ww = (bw / 2) * math.sin(math.pi * min(1, u / 0.8)) ** 0.7 if u < 0.8 else nw / 2
            ww = max(ww, h * 0.2 if u < 0.05 else 0, nw / 2 if u > 0.6 else 0)
            body.append((x + ww, yy))
        body += [(2 * x - px, py) for px, py in reversed(body)]
        d.polygon(body, fill=(70, 130, 200), outline=(30, 70, 130))
        for k, yy in enumerate((0.25, 0.45, 0.62)):
            yy_ = y - h * yy; ww = (bw / 2) * math.sin(math.pi * min(1, yy / 0.8)) ** 0.7 * 0.95
            d.line((x - ww, yy_, x + ww, yy_), fill=(240, 200, 80), width=6)
            for j in range(-3, 4): d.ellipse((x + j * ww / 4 - 6, yy_ - 18, x + j * ww / 4 + 6, yy_ - 6), fill=(250, 240, 220))
        d.ellipse((x - mw / 2 - 8, y - h - 14, x + mw / 2 + 8, y - h + 14), fill=(60, 115, 185), outline=(30, 70, 130), width=4)
        if not hv: d.ellipse((x - mw / 2 + 4, y - h - 6, x + mw / 2 - 4, y - h + 8), fill=(25, 45, 80))
    elif n == 'gate_wall':
        x, y, h = p['x'], p['y'], p['h']; w = p.get('w', 560); dw = p.get('dw', 150); d = ImageDraw.Draw(fr)
        d.rectangle((x - w / 2, y - h, x + w / 2, y), fill=(225, 200, 160), outline=(150, 120, 80), width=4)
        for k in range(1, 6): d.line((x - w / 2, y - h * k / 6, x + w / 2, y - h * k / 6), fill=(205, 178, 135), width=2)
        dh = h * 0.78; dx = x + p.get('door_dx', 0)
        d.rectangle((dx - dw / 2, y - dh, dx + dw / 2, y), fill=(110, 70, 40), outline=(70, 40, 20), width=4)
        d.ellipse((dx + dw * 0.3 - 6, y - dh * 0.5 - 6, dx + dw * 0.3 + 6, y - dh * 0.5 + 6), fill=(230, 190, 60))
        wx, wy, ws = x + w * 0.3, y - h * 0.68, p.get('ws', 70)
        d.rectangle((wx - ws / 2, wy - ws / 2, wx + ws / 2, wy + ws / 2), fill=(120, 170, 210), outline=(110, 70, 40), width=6)
        d.line((wx, wy - ws / 2, wx, wy + ws / 2), fill=(110, 70, 40), width=4); d.line((wx - ws / 2, wy, wx + ws / 2, wy), fill=(110, 70, 40), width=4)
        d.polygon([(x - w / 2 - 20, y - h), (x + w / 2 + 20, y - h), (x + w / 2, y - h - 40), (x - w / 2, y - h - 40)], fill=(190, 90, 60), outline=(120, 50, 30))
    elif n == 'door_jambs':
        x, y, h = p['x'], p['y'], p['h']; dw = p.get('dw', 150); d = ImageDraw.Draw(fr)
        for sg in (-1, 1): d.rectangle((x + sg * dw / 2 - 16, y - h, x + sg * dw / 2 + 16, y), fill=(225, 200, 160), outline=(150, 120, 80), width=3)
        d.rectangle((x - dw / 2 - 16, y - h - 20, x + dw / 2 + 16, y - h), fill=(225, 200, 160), outline=(150, 120, 80), width=3)
    elif n == 'stall19':
        x, y, w = p['x'], p['y'], p['h']; d = ImageDraw.Draw(fr)
        for sg in (-1, 1): d.rectangle((x + sg * w / 2 - 5, y - 330, x + sg * w / 2 + 5, y), fill=(120, 90, 60))
        for k in range(8):
            c = (200, 60, 50) if k % 2 == 0 else (250, 240, 220)
            d.polygon([(x - w / 2 - 20 + k * (w + 40) / 8, y - 330), (x - w / 2 - 20 + (k + 1) * (w + 40) / 8, y - 330), (x - w / 2 - 20 + (k + 1) * (w + 40) / 8, y - 290), (x - w / 2 - 20 + k * (w + 40) / 8, y - 290)], fill=c, outline=(140, 40, 30))
        d.rectangle((x - w / 2, y - 100, x + w / 2, y - 80), fill=(150, 100, 55), outline=(90, 60, 30), width=3)
        d.rectangle((x - w / 2 + 10, y - 80, x + w / 2 - 10, y), fill=(130, 85, 45))
        for k, c in enumerate(((90, 70, 170), (230, 150, 40), (60, 150, 110), (200, 80, 110))):
            cx = x - w / 2 + 40 + k * 46; d.rounded_rectangle((cx - 18, y - 160, cx + 18, y - 100), 10, fill=c, outline=(60, 50, 40), width=2)
    elif n == 'treasures':
        x, y = p['x'], p['y']; d = ImageDraw.Draw(fr)
        f = f_('give'); q = clamp((lt - mt(f[1], s)) / f[2]) if f else 0
        for k in range(4):
            if k < 3 and q >= 1 and f: continue
            ix = x + k * 55; iy = y
            if k < 3 and q > 0: ix = lerp(ix, p['x1'], eio(q)); iy = y - 60 * math.sin(math.pi * q)
            if k == 0: d.ellipse((ix - 16, iy - 14, ix + 16, iy + 12), fill=(210, 60, 50), outline=(120, 30, 20), width=2)
            elif k == 1: d.ellipse((ix - 8, iy - 26, ix + 8, iy + 16), fill=(70, 140, 230), outline=(30, 70, 150), width=2); d.line((ix, iy - 26, ix, iy + 22), fill=(30, 70, 150), width=2)
            elif k == 2: d.pieslice((ix - 18, iy - 18, ix + 18, iy + 18), 180, 330, fill=(250, 220, 200), outline=(180, 130, 110), width=2)
            else:
                d.ellipse((ix - 14, iy - 12, ix + 14, iy + 12), fill=(200, 230, 250), outline=(90, 140, 190), width=2)
                if int(lt * 3) % 2: star(d, ix + 10, iy - 14, 8, (255, 250, 200))
    elif n == 'mint_bed':
        x, y, w = p['x'], p['y'], p['h']; d = ImageDraw.Draw(fr)
        d.ellipse((x - w / 2, y - 40, x + w / 2, y + 20), fill=(120, 85, 55), outline=(80, 55, 35), width=3)
        for k in range(14):
            lx = x - w / 2 + 20 + k * (w - 40) / 13; ly = y - 30 - 12 * ((k * 7) % 3)
            d.ellipse((lx - 12, ly - 16, lx + 12, ly + 6), fill=(70, 170, 90), outline=(30, 110, 50), width=2)
    elif n == 'gift_box':
        if 'from' in p and lt < mt(p['from'], s): return
        x, y, h = p['x'], p['y'], p['h']; a = actor_at(s, lt, p['on']) if 'on' in p else None
        if a: x, y = a[0] + p.get('dx', 0), a[1] - a[2] * p.get('hy', 0.4)
        d = ImageDraw.Draw(fr); f = f_('open'); op = f and lt >= mt(f[1], s)
        d.rectangle((x - h * 0.6, y - h * 0.5, x + h * 0.6, y + h * 0.3), fill=(190, 130, 70), outline=(110, 70, 30), width=3)
        d.line((x, y - h * 0.5, x, y + h * 0.3), fill=(220, 60, 70), width=5)
        if op:
            d.polygon([(x - h * 0.6, y - h * 0.5), (x + h * 0.6, y - h * 0.5), (x + h * 0.7, y - h * 1.0), (x - h * 0.5, y - h * 1.0)], fill=(205, 145, 80), outline=(110, 70, 30))
            glow(fr, x, y - h * 0.55, h * 0.6, a=110); d = ImageDraw.Draw(fr)
            d.ellipse((x - h * 0.22, y - h * 0.72, x + h * 0.22, y - h * 0.42), fill=(200, 230, 250), outline=(90, 140, 190), width=2)
            star(d, x + h * 0.15, y - h * 0.75, 9, (255, 250, 200))
            d.rectangle((x + h * 0.7, y - h * 0.4, x + h * 1.35, y + h * 0.1), fill=(255, 252, 240), outline=(140, 120, 90), width=2)
            heart(d, x + h * 1.02, y - h * 0.2, h * 0.14, (230, 70, 90))
        else: d.rectangle((x - h * 0.66, y - h * 0.62, x + h * 0.66, y - h * 0.46), fill=(205, 145, 80), outline=(110, 70, 30), width=3)
    elif n == 'golden_heart_leaf':
        f = f_('leaf_grow'); sc = 1.0
        if f: m = mt(f[1], s); sc = eob((lt - m) / f[2]) if lt > m else 0
        if sc > 0.02:
            glow(fr, p['x'], p['y'], p['h'] * (0.9 + 0.1 * math.sin(lt * 3)) * sc, a=120)
            paste(fr, sized('golden_leaf', p['h']), p['x'], p['y'] + p['h'] * sc / 2, sc, sc, 8 * math.sin(lt * 1.5), shad=False)
            if sc > 0.3: heart(ImageDraw.Draw(fr), p['x'], p['y'] - p['h'] * 0.08 * sc, p['h'] * 0.2 * sc * (1 + 0.06 * math.sin(lt * 6)), (220, 50, 70))
            sparkles(fr, lt, p['x'], p['y'], 18, p['h'] * 1.1 * sc, 7)
    elif n == 'umbrella_hi':
        x, y, h = p['x'], p['y'], p['h']; d = ImageDraw.Draw(fr); w = h * 0.75; top = y - h
        d.rectangle((x - 6, top, x + 6, y), fill=(120, 90, 60), outline=(70, 50, 30))
        d.ellipse((x - 40, y - 14, x + 40, y + 6), fill=(110, 110, 120), outline=(70, 70, 80), width=2)
        ch = h * 0.16; pts = [(x - w / 2, top + ch)]
        for k in range(9): pts.append((x - w / 2 + w * k / 8, top + ch + (10 if k % 2 else 0)))
        d.polygon([(x - w / 2, top + ch), (x, top - ch * 0.3), (x + w / 2, top + ch)], fill=(230, 80, 70), outline=(140, 40, 30))
        for k in range(1, 8, 2):
            d.polygon([(x - w / 2 + w * k / 8, top + ch), (x, top - ch * 0.3), (x - w / 2 + w * (k + 1) / 8, top + ch)], fill=(250, 240, 220), outline=(140, 40, 30))
        for k in range(8):
            sx_ = x - w / 2 + w * (k + 0.5) / 8; d.chord((sx_ - w / 16, top + ch - 10, sx_ + w / 16, top + ch + 14), 0, 180, fill=(230, 80, 70) if k % 2 == 0 else (250, 240, 220), outline=(140, 40, 30))
        d.ellipse((x - 8, top - ch * 0.3 - 14, x + 8, top - ch * 0.3 + 2), fill=(240, 200, 60))
        if not ('ball_until' in p and lt >= mt(p['ball_until'], s)):
            bx, by_ = x + w * 0.22, top + ch * 0.25 - 22 + 2 * math.sin(lt * 2)
            yarn(d, bx, by_, 24)
            d.line([(bx + 18, by_ + 12), (bx + 40, by_ + 30), (bx + 44, by_ + 60 + 6 * math.sin(lt * 2.5))], fill=(90, 140, 230), width=3)
    elif n == 'yarn_bag':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        a = actor_at(s, lt, p.get('on', 'zaq'))
        if not a: return
        d = ImageDraw.Draw(fr); bx, by_ = a[0], a[1] + 50
        t_ = actor_at(s, lt, p.get('to', 'lulu'))
        if t_: d.line([(bx, by_ - 30)] + [(lerp(bx, t_[0] + 40, u), lerp(by_ - 30, t_[1] - t_[2] * 0.55, u) + 30 * math.sin(math.pi * u)) for u in (0.25, 0.5, 0.75, 1.0)], fill=(250, 250, 250), width=2)
        d.line((bx, a[1] - 20, bx, by_ - 30), fill=(250, 250, 250), width=2)
        f = f_('full')
        if f and lt >= mt(f[1], s): yarn(d, bx, by_ - 30, 20)
        d.polygon([(bx - 26, by_ - 30), (bx + 26, by_ - 30), (bx + 32, by_ + 18), (bx - 32, by_ + 18)], fill=(235, 220, 180), outline=(150, 120, 70))
        d.line((bx - 26, by_ - 24, bx + 26, by_ - 24), fill=(150, 120, 70), width=2)
    elif n == 'disguise':
        a = actor_at(s, lt, p.get('on', 'zaq'))
        if not a: return
        x, y, h = a[0], a[1] - a[2] * 0.5, a[2]; d = ImageDraw.Draw(fr)
        for f in fx:
            if not (mt(f[1], s) <= lt < mt(f[2], s)): continue
            if f[0] == 'leaf':
                r = h * 0.62; wob = 6 * math.sin(lt * 3)
                d.polygon([(x - r * 0.15, y - r * 1.05), (x + r * 0.75, y - r * 0.2 + wob), (x + r * 0.1, y + r * 0.85), (x - r * 0.8, y + r * 0.1 - wob)], fill=(90, 170, 70), outline=(40, 100, 30))
                d.line((x - r * 0.1, y - r * 0.9, x + r * 0.05, y + r * 0.75), fill=(40, 100, 30), width=4)
                for k in (-1, 1):
                    for j in range(3): d.line((x - r * 0.05 + j * 0.05 * r, y - r * 0.5 + j * r * 0.4, x + k * r * 0.45, y - r * 0.75 + j * r * 0.4), fill=(40, 100, 30), width=2)
                bx = x + r * 0.7 * (-1 if a[3] else 1); d.polygon([(bx, y - 12), (bx + (-34 if a[3] else 34), y - 2), (bx, y + 8)], fill=(250, 200, 40), outline=(170, 120, 20))
            elif f[0] == 'pie':
                paste(fr, pie_img(int(h * 0.5), 0), x, y + h * 0.45, shad=False)
                bx = x + h * 0.5 * (-1 if a[3] else 1); d.polygon([(bx, y - 12), (bx + (-30 if a[3] else 30), y - 2), (bx, y + 8)], fill=(250, 200, 40), outline=(170, 120, 20))
    elif n == 'cat18':
        x, y, h = p['x'], p['y'], p['h']; d = ImageDraw.Draw(fr); org, dk = (240, 150, 60), (190, 100, 30)
        f = f_('wake'); awake = bool(f) and lt >= mt(f[1], s)
        f = f_('happy'); happy = bool(f) and lt >= mt(f[1], s)
        br = 1 + (0.05 if happy else 0.03) * math.sin(lt * (6 if happy else 2.2))
        d.ellipse((x - h * 0.9, y - h * 0.62 * br, x + h * 0.6, y), fill=org, outline=dk, width=3)
        for k in range(3): d.arc((x - h * 0.6 + k * h * 0.35, y - h * 0.6 * br, x - h * 0.3 + k * h * 0.35, y - h * 0.2), 200, 340, fill=dk, width=4)
        tw = (18 if happy else 6) * math.sin(lt * (3 if happy else 1.2))
        d.line([(x + h * 0.5, y - h * 0.15), (x + h * 0.85, y - h * 0.05 + tw * 0.3), (x + h * 1.05, y - h * 0.3 + tw)], fill=org, width=int(h * 0.14), joint='curve')
        hx, hy = x - h * 0.85, y - h * 0.4 - (h * 0.08 if awake else 0); hr = h * 0.33
        d.polygon([(hx - hr * 0.9, hy - hr * 0.4), (hx - hr * 0.7, hy - hr * 1.3), (hx - hr * 0.2, hy - hr * 0.75)], fill=org, outline=dk)
        d.polygon([(hx + hr * 0.9, hy - hr * 0.4), (hx + hr * 0.7, hy - hr * 1.3), (hx + hr * 0.2, hy - hr * 0.75)], fill=org, outline=dk)
        d.ellipse((hx - hr, hy - hr * 0.9, hx + hr, hy + hr * 0.8), fill=org, outline=dk, width=3)
        lx, ly = p.get('look', (0.4, -1.0))
        for sg in (-1, 1):
            ex, ey = hx + sg * hr * 0.4, hy - 2
            if awake and not happy:
                d.ellipse((ex - 9, ey - 10, ex + 9, ey + 8), fill=(250, 250, 220), outline=(60, 30, 10), width=2)
                d.ellipse((ex + 4 * lx - 4, ey + 5 * ly - 4, ex + 4 * lx + 4, ey + 5 * ly + 4), fill=(30, 30, 30))
                d.line((ex - 10, ey - 14 + sg * 3, ex + 10, ey - 14 - sg * 3), fill=(90, 50, 20), width=2)
            elif happy: d.arc((ex - 9, ey - 6, ex + 9, ey + 8), 200, 340, fill=(60, 30, 10), width=3)
            else: d.arc((ex - 9, ey - 8, ex + 9, ey + 6), 20, 160, fill=(60, 30, 10), width=3)
        d.ellipse((hx - 4, hy + 6, hx + 4, hy + 11), fill=(230, 110, 120))
        if happy: d.arc((hx - 10, hy + 6, hx + 10, hy + 20), 20, 160, fill=(90, 40, 20), width=2)
        else: d.arc((hx - 8, hy + 14, hx + 8, hy + 24), 200, 340, fill=(90, 40, 20), width=2)
        for sg in (-1, 1):
            for k in (-1, 1): d.line((hx + sg * hr * 0.3, hy + 12, hx + sg * hr * 1.2, hy + 12 + k * 7), fill=(90, 50, 20), width=1)
        if 'ball_from' in p and lt >= mt(p['ball_from'], s):
            yarn(d, hx - hr * 1.2, y - 22, 22)
        if not awake:
            for k in range(3):
                ph = (lt * 0.45 + k / 3) % 1
                text(fr, 'z', hx - 20 - 30 * ph, hy - hr - 70 * ph, FT, int(22 + 18 * ph), (120, 120, 200), 2, (255, 255, 255), alpha=1 - ph)
        if happy:
            for k in range(3):
                ph = (lt * 0.5 + k / 3) % 1; hx2 = hx + 30 + 50 * k * 0.6 + 10 * math.sin(lt * 3 + k); hy2 = hy - hr - 20 - 80 * ph
                heart(d, hx2, hy2, 10 + 6 * ph, (240, 90, 120))
            text(fr, 'خرر... خرر', x - h * 0.1 + 3 * math.sin(lt * 40), y - h * 0.95, FB, 26, (255, 255, 255), 3, (150, 80, 40))
    elif n == 'rumor_fly':
        f = f_('fly')
        if not f: return
        d = ImageDraw.Draw(fr)
        for k in range(p.get('count', 3)):
            q = (lt - mt(f[1], s)) / f[2] - k * 0.22
            if q < 0 or q > 1: continue
            bx = lerp(p['x'], p['x1'], q); by_ = lerp(p['y'], p['y1'], q) + 30 * math.sin(q * 9 + k) + k * 70
            fl = 14 * math.sin(lt * 18 + k)
            for sg in (-1, 1): d.polygon([(bx + sg * 80, by_ - 6), (bx + sg * 125, by_ - 30 - fl), (bx + sg * 112, by_ + 6)], fill=(255, 255, 255), outline=(120, 120, 140))
            d.rounded_rectangle((bx - 92, by_ - 30, bx + 92, by_ + 26), 22, fill=(255, 250, 235), outline=(200, 80, 60), width=3)
            text(fr, p.get('label', 'القطة تخطط!'), bx, by_ - 4, FB, 26, (190, 60, 50), 0, (255, 255, 255))
    elif n == 'nut_pile':
        x, y, h = p['x'], p['y'], p['h']; d = ImageDraw.Draw(fr)
        f = f_('out'); q = clamp((lt - mt(f[1], s)) / f[2]) if f else 0
        d.chord((x - h, y - h * 0.8, x + h, y + h * 0.5), 180, 360, fill=(150, 110, 70), outline=(100, 70, 40), width=3)
        for k in range(4): d.ellipse((x - h * 0.7 + k * h * 0.4, y - h * 0.5, x - h * 0.4 + k * h * 0.4, y - h * 0.3), fill=(90, 160, 70), outline=(50, 110, 40))
        for k in range(5):
            if q <= 0 and k > 0: break
            nx = x + (k - 2) * 30 * eob(q) if q > 0 else x + 10; ny = y - h * 0.4 - 90 * math.sin(math.pi * min(1, q * 1.2)) * (1 if q < 1 else 0) - (0 if q < 1 else -h * 0.4 - 4)
            if q <= 0: ny = y - h * 0.55; nx = x + h * 0.3
            d.ellipse((nx - 13, ny - 11, nx + 13, ny + 11), fill=(170, 120, 60), outline=(100, 60, 25), width=2); d.line((nx, ny - 10, nx, ny + 10), fill=(100, 60, 25), width=2)
    elif n == 'golden_yarn_leaf':
        f = f_('leaf_grow'); sc = 1.0
        if f: m = mt(f[1], s); sc = eob((lt - m) / f[2]) if lt > m else 0
        if sc > 0.02:
            glow(fr, p['x'], p['y'], p['h'] * (0.9 + 0.1 * math.sin(lt * 3)) * sc, a=120)
            paste(fr, sized('golden_leaf', p['h']), p['x'], p['y'] + p['h'] * sc / 2, sc, sc, 8 * math.sin(lt * 1.5), shad=False)
            if sc > 0.3: yarn(ImageDraw.Draw(fr), p['x'], p['y'] + p['h'] * 0.05 * sc, p['h'] * 0.2 * sc, (230, 170, 40), (140, 90, 20))
            sparkles(fr, lt, p['x'], p['y'], 18, p['h'] * 1.1 * sc, 7)
    elif n == 'cat_nap':
        x, y, h = p['x'], p['y'], p['h']; d = ImageDraw.Draw(fr); br = 1 + 0.04 * math.sin(lt * 2)
        d.ellipse((x - h * 0.8, y - h * 0.55 * br, x + h * 0.6, y), fill=(240, 160, 70), outline=(150, 90, 40), width=3)
        d.ellipse((x + h * 0.25, y - h * 0.65, x + h * 0.85, y - h * 0.1), fill=(240, 160, 70), outline=(150, 90, 40), width=3)
        for sg in (0, 1):
            ex = x + h * (0.35 + sg * 0.32); d.polygon([(ex - 10, y - h * 0.55), (ex + 10, y - h * 0.55), (ex, y - h * 0.8)], fill=(240, 160, 70), outline=(150, 90, 40))
            d.arc((ex - 9, y - h * 0.42, ex + 3, y - h * 0.34), 0, 180, fill=(80, 50, 30), width=3)
        d.arc((x - h * 1.1, y - h * 0.4, x - h * 0.5, y + h * 0.1), 90, 270, fill=(240, 160, 70), width=10)
        for k in range(3):
            ph = (lt * 0.5 + k / 3) % 1
            text(fr, 'z', x + h * 0.6 + 40 * ph, y - h - 50 * ph, FT, int(22 + 16 * ph), (255, 255, 255), 3, (60, 60, 120), alpha=1 - ph)
    elif n == 'whirl':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        a = actor_at(s, lt, p['on'])
        if not a: return
        x, y, h = a[0], a[1] - a[2] * 0.5, a[2]; d = ImageDraw.Draw(fr)
        for k in range(4):
            r = h * (0.45 + 0.1 * k); st = (lt * 600 + k * 90) % 360
            d.arc((x - r, y - r * 0.8, x + r, y + r * 0.8), st, st + 110, fill=(255, 255, 255), width=5)
        for k, col in enumerate(((240, 240, 255), (120, 200, 120), (250, 230, 120))):
            a_ = lt * 7 + k * 2.1; px = x + h * 0.6 * math.cos(a_); py = y + h * 0.35 * math.sin(a_)
            d.rounded_rectangle((px - 14, py - 9, px + 14, py + 9), 4, fill=col, outline=(90, 90, 90), width=2)
    elif n == 'notebook2':
        x, y, h = p['x'], p['y'], p['h']; d = ImageDraw.Draw(fr); w = h * 1.5
        d.polygon([(x - w / 2, y - h), (x, y - h * 0.9), (x, y), (x - w / 2, y - h * 0.1)], fill=(255, 252, 240), outline=(120, 110, 90))
        d.polygon([(x, y - h * 0.9), (x + w / 2, y - h), (x + w / 2, y - h * 0.1), (x, y)], fill=(255, 252, 240), outline=(120, 110, 90))
        for k in range(5):
            yy = y - h * 0.8 + k * h * 0.14
            d.line((x - w * 0.42, yy, x - w * 0.08, yy + h * 0.05), fill=(90, 110, 170), width=2); d.line((x + w * 0.08, yy + h * 0.05, x + w * 0.42, yy), fill=(90, 110, 170), width=2)
        f = f_('wet')
        if f and lt >= mt(f[1], s) and not (f_('dry') and lt >= mt(f_('dry')[1], s)):
            for dx, dy, r in ((-0.25, 0.5, 0.18), (0.15, 0.35, 0.14), (0.28, 0.62, 0.12)):
                d.ellipse((x + dx * w - r * h, y - dy * h - r * h * 0.6, x + dx * w + r * h, y - dy * h + r * h * 0.6), fill=(120, 170, 230))
        f = f_('done')
        if f and lt >= mt(f[1], s):
            text(fr, '✓', x, y - h * 0.5, FB, int(h * 0.8), (40, 170, 70), 4, (255, 255, 255))
    elif n == 'plant_pot':
        x, y, h = p['x'], p['y'], p['h']; d = ImageDraw.Draw(fr)
        d.polygon([(x - h * 0.3, y - h * 0.4), (x + h * 0.3, y - h * 0.4), (x + h * 0.22, y), (x - h * 0.22, y)], fill=(200, 110, 60), outline=(130, 70, 35))
        happy = 0.0; f = f_('water')
        if f: happy = clamp((lt - mt(f[1], s)) / 1.0)
        dr = 0.25 * (1 - happy)
        for k, a_ in enumerate((-0.5, 0.0, 0.5)):
            tx = x + a_ * h * 0.5 + dr * h * 0.4; ty = y - h * (1.0 - dr * 0.4 - abs(a_) * 0.2)
            d.line((x, y - h * 0.4, tx, ty), fill=(60, 140, 60), width=5)
            d.ellipse((tx - h * 0.13, ty - h * 0.08, tx + h * 0.13, ty + h * 0.08), fill=(90, 180, 80), outline=(50, 120, 50))
        f = f_('bread')
        if f and lt >= mt(f[1], s) and not (f_('nobread') and lt >= mt(f_('nobread')[1], s)):
            cx, cy = x + h * 0.05, y - h * 0.45
            d.ellipse((cx - h * 0.22, cy - h * 0.1, cx + h * 0.22, cy + h * 0.06), fill=(215, 150, 70), outline=(150, 95, 40), width=2)
    elif n == 'veg_basket':
        x, y, h = p['x'], p['y'], p['h']; im = sized('basket', int(h)); rim = y - im.height * 0.78; w = im.width * 0.6
        d = ImageDraw.Draw(fr)
        for k in range(5):
            cx = x - w / 2 + k * w / 4.5
            d.rounded_rectangle((cx - 12, rim - 32, cx + 12, rim + 6), 10, fill=(70, 150, 60), outline=(40, 100, 40), width=2)
        f = f_('socks')
        if f and lt >= mt(f[1], s) and not (f_('nosocks') and lt >= mt(f_('nosocks')[1], s)):
            for k, col in enumerate(((230, 80, 80), (80, 120, 220))):
                cx = x - 20 + k * 40
                d.rectangle((cx - 10, rim - 60, cx + 10, rim - 14), fill=col, outline=(60, 40, 40)); d.rectangle((cx - 10, rim - 26, cx + 24, rim - 10), fill=col, outline=(60, 40, 40))
        paste(fr, im, x, y, shad=True)
    elif n == 'kite_scrib':
        if 'from' in p and lt < mt(p['from'], s): return
        x, y, h = p['x'], p['y'], p['h']; rot = 0
        f = f_('fly')
        if f:
            q = clamp((lt - mt(f[1], s)) / f[2]); y = lerp(f[3], f[4], eio(q)); x += 30 * math.sin(lt * 1.5) * q; rot = 8 * math.sin(lt * 2) * q
        im = sized('kite_pretty', int(h)); paste(fr, im, x, y, rot=rot, shad=False)
        f = f_('scrib')
        if f and lt >= mt(f[1], s) and not (f_('clean') and lt >= mt(f_('clean')[1], s)):
            d = ImageDraw.Draw(fr); cy = y - h * 0.6
            pts = [(x - h * 0.25 + k * h * 0.05, cy + (12 if k % 2 else -12)) for k in range(11)]
            d.line(pts, fill=(30, 30, 120), width=4)
    elif n == 'chest2':
        x, y, h = p['x'], p['y'], p['h']; d = ImageDraw.Draw(fr); w = h * 1.4
        op = 0.0; f = f_('gulp')
        if f:
            q = (lt - mt(f[1], s)) / f[2]
            if 0 <= q <= 1: op = math.sin(math.pi * q)
        d.rectangle((x - w / 2, y - h * 0.6, x + w / 2, y), fill=(150, 90, 40), outline=(90, 55, 25), width=4)
        d.rectangle((x - w / 2, y - h * 0.35, x + w / 2, y - h * 0.27), fill=(220, 180, 60))
        ly = y - h * 0.6 - op * h * 0.35
        d.rounded_rectangle((x - w / 2, ly - h * 0.3, x + w / 2, ly), 20, fill=(170, 105, 50), outline=(90, 55, 25), width=4)
        d.rectangle((x - 12, y - h * 0.5, x + 12, y - h * 0.3), fill=(240, 200, 70))
        if f:
            q = (lt - mt(f[1], s)) / f[2]
            if 0 <= q <= 0.6:
                py = lerp(y - h * 1.4, y - h * 0.6, q / 0.6)
                d.polygon([(x - 26, py - 34), (x + 26, py - 36), (x + 28, py + 30), (x - 24, py + 32)], fill=(255, 255, 245), outline=(120, 110, 90))
    elif n == 'list3':
        if 'from' in p and lt < mt(p['from'], s): return
        x, y = p['x'], p['y']; cnt = 0
        for m_, c_ in p.get('steps', []):
            if lt >= mt(m_, s): cnt = c_
        d = ImageDraw.Draw(fr)
        d.rounded_rectangle((x - 170, y - 130, x + 170, y + 130), 18, fill=(255, 250, 230), outline=(150, 110, 60), width=5)
        text(fr, 'قائمة الثلاثة', x, y - 98, FT, 38, (190, 70, 40), 3, (255, 255, 255))
        for k, t_ in enumerate(('١. الواجب', '٢. الجوارب والنباتات', '٣. الطائرة الورقية')):
            yy = y - 40 + k * 58
            text(fr, t_, x + 20, yy, FB, 30, (60, 60, 60) if k >= cnt else (150, 150, 150), 0, (255, 255, 255))
            bx = x - 140; d.rectangle((bx - 15, yy - 15, bx + 15, yy + 15), outline=(120, 100, 80), width=3)
            if k < cnt: d.line([(bx - 10, yy), (bx - 2, yy + 10), (bx + 14, yy - 14)], fill=(40, 170, 70), width=6)
    elif n == 'bread_basket':
        if 'from' in p and lt < mt(p['from'], s): return
        if 'until' in p and lt >= mt(p['until'], s): return
        x, y, h = p['x'], p['y'], p['h']
        if p.get('on'):
            a = actor_at(s, lt, p['on'])
            if a: x = a[0] + p.get('dx', 0) * (-1 if a[3] else 1); y = a[1] - a[2] * p.get('hy', 0.3)
        cnt = p.get('count', 10)
        for m_, c_ in p.get('steps', []):
            if lt >= mt(m_, s): cnt = c_
        im = sized('basket', int(h)); rim = y - im.height * 0.78; w = im.width * 0.62
        d = ImageDraw.Draw(fr)
        pos = [(-0.36, 0), (-0.12, 0), (0.12, 0), (0.36, 0), (-0.24, 1), (0.0, 1), (0.24, 1), (-0.12, 2), (0.12, 2), (0.0, 3)]
        lw = w * 0.15
        for k in range(min(cnt, 10)):
            px, row = pos[k]; cx = x + px * w * 1.15; cy = rim + 6 - row * lw * 0.62
            d.ellipse((cx - lw, cy - lw * 0.55, cx + lw, cy + lw * 0.4), fill=(215, 150, 70), outline=(140, 85, 35), width=2)
            d.arc((cx - lw * 0.55, cy - lw * 0.45, cx + lw * 0.1, cy), 200, 340, fill=(245, 205, 145), width=2)
        paste(fr, im, x, y, shad=not p.get('on'))
    elif n == 'bread_count':
        if 'from' in p and lt < mt(p['from'], s): return
        x, y = p['x'], p['y']
        if p.get('on'):
            a = actor_at(s, lt, p['on'])
            if a: x = a[0]; y = a[1] - a[2] - 70
        cnt = p.get('count', 10); m0 = -9
        for m_, c_ in p.get('steps', []):
            if lt >= mt(m_, s): cnt = c_; m0 = mt(m_, s)
        q = clamp((lt - m0) / 0.35); sc = 1 + 0.35 * math.sin(math.pi * q)
        d = ImageDraw.Draw(fr); r = 46 * sc
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 245, 215), outline=(150, 90, 40), width=4)
        d.polygon([(x - 10, y + r - 4), (x + 10, y + r - 4), (x, y + r + 16)], fill=(255, 245, 215))
        AR = '٠١٢٣٤٥٦٧٨٩'; txt = ''.join(AR[int(c)] for c in str(cnt))
        col = (40, 140, 60) if cnt >= 10 else (200, 50, 40)
        text(fr, txt, x, y - 4, FT, int(48 * sc), col, 3, (255, 255, 255))
    elif n == 'cart':
        x, y, h = p['x'], p['y'], p['h']; rot = 0.0
        f = f_('move')
        if f:
            q = clamp((lt - mt(f[1], s)) / f[2]); x = lerp(f[3], f[4], q)
            if 0 < q < 1: y -= 3 * abs(math.sin(lt * 4)); rot = 1.5 * math.sin(lt * 3)
        d = ImageDraw.Draw(fr); w = h * 1.6
        d.rectangle((x - w / 2, y - h * 0.95, x + w / 2, y - h * 0.35), fill=(170, 115, 60), outline=(110, 70, 35), width=4)
        for k in range(1, 4): d.line((x - w / 2 + 4, y - h * 0.95 + k * h * 0.15, x + w / 2 - 4, y - h * 0.95 + k * h * 0.15), fill=(140, 92, 48), width=3)
        d.line((x + w / 2, y - h * 0.8, x + w / 2 + h * 0.55, y - h * 1.05), fill=(110, 70, 35), width=8)
        spin = (x - p['x']) / (h * 0.28)
        for wx in (x - w * 0.32, x + w * 0.32):
            r = h * 0.28; cy = y - r
            d.ellipse((wx - r, cy - r, wx + r, cy + r), fill=(90, 60, 30), outline=(60, 40, 20), width=4)
            for k in range(3):
                a_ = spin + k * math.pi / 3; d.line((wx - r * 0.85 * math.cos(a_), cy - r * 0.85 * math.sin(a_), wx + r * 0.85 * math.cos(a_), cy + r * 0.85 * math.sin(a_)), fill=(160, 110, 60), width=4)
        shadow(fr, x, y, w * 0.6)
    elif n == 'butterfly':
        f = f_('fly'); x, y = p['x'], p['y']
        if f:
            q = (lt - mt(f[1], s)) / f[2]
            if q < 0: return
            q = clamp(q); x = lerp(f[3], f[4], q); y = f[5] + 30 * math.sin(lt * 3)
        fl = abs(math.sin(lt * 14)); d = ImageDraw.Draw(fr); r = p['h']
        for sg in (-1, 1):
            cx = x + sg * r * 0.45 * (0.3 + fl); hw = r * 0.5 * (0.3 + fl)
            d.ellipse((cx - hw, y - r * 0.7, cx + hw, y + r * 0.1), fill=(255, 160, 40), outline=(120, 60, 20), width=2)
        d.ellipse((x - 5, y - r * 0.6, x + 5, y + r * 0.2), fill=(60, 40, 30))
    elif n == 'trough':
        x, y, h = p['x'], p['y'], p['h']; d = ImageDraw.Draw(fr); w = h * 2.2; k_ = 0.0
        f = f_('knead')
        if f and 0 <= lt - mt(f[1], s) <= f[2]: k_ = abs(math.sin(lt * 6))
        dw = w * 0.38 * (1 + 0.18 * k_); dh = h * 0.42 * (1 - 0.25 * k_)
        d.ellipse((x - dw, y - h * 0.55 - dh, x + dw, y - h * 0.55 + dh * 0.6), fill=(245, 228, 190), outline=(200, 170, 120), width=3)
        d.polygon([(x - w / 2, y - h * 0.6), (x + w / 2, y - h * 0.6), (x + w * 0.4, y), (x - w * 0.4, y)], fill=(160, 105, 55), outline=(100, 65, 30))
        d.line((x - w * 0.45, y - h * 0.3, x + w * 0.45, y - h * 0.3), fill=(130, 85, 45), width=3)
    elif n == 'cloud_bell':
        if 'from' in p and lt < mt(p['from'], s): return
        x, y, h = p['x'], p['y'], p['h']; d = ImageDraw.Draw(fr); sw = 0.0
        f = f_('ring')
        if f:
            q = (lt - mt(f[1], s)) / f[2]
            if 0 <= q <= 1: sw = 18 * math.sin(lt * 14) * (1 - q)
        d.line((x - h * 0.8, y - h * 1.6, x + h * 0.4, y - h * 1.6), fill=(120, 80, 40), width=8); d.line((x, y - h * 1.6, x, y - h * 1.6 + 20), fill=(120, 80, 40), width=8)
        bx = x + math.sin(math.radians(sw)) * h * 0.9; top = y - h * 1.6 + 20
        d.line((x, top, bx, top + h * 0.5), fill=(150, 120, 80), width=3)
        by = top + h * 0.5; d.chord((bx - h * 0.35, by, bx + h * 0.35, by + h * 0.75), 180, 360, fill=(240, 190, 60), outline=(170, 120, 30), width=3)
        d.rectangle((bx - h * 0.35, by + h * 0.37, bx + h * 0.35, by + h * 0.47), fill=(240, 190, 60), outline=(170, 120, 30), width=3)
        d.ellipse((bx - 8, by + h * 0.45, bx + 8, by + h * 0.45 + 16), fill=(170, 120, 30))
        if abs(sw) > 3:
            text(fr, 'رنّ!', bx + h * 0.9, by - 10, FT, 40, (255, 230, 90), 4, (120, 70, 20))
            for k in range(3): d.arc((bx - h * (0.6 + 0.25 * k), by - h * 0.2, bx + h * (0.6 + 0.25 * k), by + h * 0.9), 200, 340, fill=(255, 255, 255), width=3)
    elif n == 'hopscotch':
        d = ImageDraw.Draw(fr); x, y, sc = p['x'], p['y'], p['h'] / 100.0; rows = [[1], [2, 3], [4], [5, 6], [7], [8]]; k_ = 1; yy = y
        for r_, row in enumerate(rows):
            w_ = 90 * sc * (0.86 ** r_); hh = 52 * sc * (0.86 ** r_)
            for j, num in enumerate(row):
                cx = x + (j - (len(row) - 1) / 2) * w_
                d.polygon([(cx - w_ / 2, yy), (cx + w_ / 2, yy), (cx + w_ / 2 * 0.93, yy - hh), (cx - w_ / 2 * 0.93, yy - hh)], outline=(250, 250, 245), width=4)
                text(fr, str(num), cx, yy - hh / 2, FB, int(26 * sc * (0.86 ** r_)), (250, 250, 245), 0, (250, 250, 245), alpha=0.85)
            yy -= hh
    elif n == 'golden_drop_leaf':
        f = f_('leaf_grow'); sc = 1.0
        if f: m = mt(f[1], s); sc = eob((lt - m) / f[2]) if lt > m else 0
        if sc > 0.02:
            glow(fr, p['x'], p['y'], p['h'] * (0.9 + 0.1 * math.sin(lt * 3)) * sc, a=120)
            paste(fr, sized('golden_leaf', p['h']), p['x'], p['y'] + p['h'] * sc / 2, sc, sc, 8 * math.sin(lt * 1.5), shad=False)
            if sc > 0.3:
                d = ImageDraw.Draw(fr); r = p['h'] * 0.13 * sc; cx, cy = p['x'] - r * 0.2, p['y'] + r * 0.4
                d.polygon([(cx, cy - r * 2.0), (cx - r * 0.85, cy - r * 0.2), (cx + r * 0.85, cy - r * 0.2)], fill=(90, 170, 230), outline=(140, 90, 20))
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(90, 170, 230), outline=(140, 90, 20), width=3)
                d.ellipse((cx - r * 0.5, cy - r * 0.6, cx - r * 0.1, cy - r * 0.1), fill=(230, 245, 255))
            sparkles(fr, lt, p['x'], p['y'], 18, p['h'] * 1.1 * sc, 7)
    elif n == 'golden_lens_leaf':
        f = f_('leaf_grow'); sc = 1.0
        if f: m = mt(f[1], s); sc = eob((lt - m) / f[2]) if lt > m else 0
        if sc > 0.02:
            glow(fr, p['x'], p['y'], p['h'] * (0.9 + 0.1 * math.sin(lt * 3)) * sc, a=120)
            paste(fr, sized('golden_leaf', p['h']), p['x'], p['y'] + p['h'] * sc / 2, sc, sc, 8 * math.sin(lt * 1.5), shad=False)
            if sc > 0.3:
                d = ImageDraw.Draw(fr); r = p['h'] * 0.16 * sc; cx, cy = p['x'] - r * 0.3, p['y'] - r * 0.1
                d.line((cx + r * 0.7, cy + r * 0.7, cx + r * 1.7, cy + r * 1.7), fill=(140, 90, 20), width=6)
                d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(140, 90, 20), width=5)
            sparkles(fr, lt, p['x'], p['y'], 18, p['h'] * 1.1 * sc, 7)
# ---------- cards ----------
def title_card(lt):
    fr = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(fr)
    for y in range(H):
        c = int(40 + 50 * y / H); d.line((0, y, W, y), fill=(c + 60, c // 2 + 20, c + 90))
    b = bg('tree').filter(ImageFilter.GaussianBlur(6)).convert('RGBA'); b.putalpha(110); fr.alpha_composite(b)
    sparkles(fr, lt, W / 2, 250, 30, 520, 2)
    names = [('lulu', 360, 300), ('filfoul', 560, 320), ('bunduq', 740, 240), ('zaq', 900, 150)]
    for k, (n, x, h) in enumerate(names):
        q = clamp((lt - 1.0 - k * 0.5) / 0.6)
        if q > 0: paste(fr, sized(n, h), x, 700 + 200 * (1 - eob(q)), 1, 1 + 0.02 * math.sin(lt * 3 + k))
    q = clamp((lt - 0.2) / 0.9)
    text(fr, 'فلفول والعالم العجيب', W / 2, 150, FT, 108, (255, 214, 60), 9, (120, 30, 20), scale=eob(q))
    q = clamp((lt - 9.0) / 0.8)
    if q > 0:
        d.rounded_rectangle((W / 2 - 480, 240, W / 2 + 480, 316), 38, fill=(255, 255, 255, int(230 * q)))
        text(fr, 'الحلقة ٢٥ — «يوم الحصاد»', W / 2, 278, FT, 50, (190, 40, 40), 3, (255, 255, 255), alpha=q)
    return fr

def end_card(lt):
    fr = Image.new('RGBA', (W, H), (40, 20, 50, 255))
    b = bg('tree').filter(ImageFilter.GaussianBlur(8)).convert('RGBA'); b.putalpha(120); fr.alpha_composite(b)
    sparkles(fr, lt, W / 2, 360, 24, 480, 5)
    text(fr, '— نهاية الحلقة ٢٥ —', W / 2, 230, FT, 80, (255, 214, 60), 7, (110, 30, 20), scale=eob(lt / 0.8))
    text(fr, 'كل مغامرة تعلّمنا شيئاً... وكل خطأ وراءه حكاية!', W / 2, 360, FB, 40, (255, 255, 255), 4, (60, 20, 50), alpha=clamp((lt - 0.8) / 0.8))
    text(fr, 'قريباً: الحلقة ٢٦ — ختام الموسم', W / 2, 470, FT, 46, (150, 230, 160), 4, (20, 60, 30), alpha=clamp((lt - 2.0) / 0.8))
    text(fr, E.NOTE, W / 2, 660, FB, 24, (230, 220, 230), 2, (40, 20, 40), alpha=clamp((lt - 2.5) / 0.8))
    return fr

# ---------- subtitles ----------
def wrap(s, f, maxw):
    words = s.split(); rows = []; cur = ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if f.getlength(t, direction='rtl', language='ar') > maxw and cur: rows.append(cur); cur = w_
        else: cur = t
    rows.append(cur); return rows

@functools.lru_cache(128)
def sub_img(i):
    ln = E.LINES[i]; who = E.VO[i]['char'] if i not in E.CHORUS else 'all'
    label = 'الجميع' if i in E.CHORUS else E.NAMES[who]
    f = font(FB, 34); rows = wrap(ln['txt'], f, 1000)
    im = Image.new('RGBA', (W, 62 + 48 * len(rows)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = E.COLORS.get(who, (200, 120, 20))
    lab = text_img(label, FT, 28, (255, 255, 255), 3, col)
    d.rounded_rectangle((W / 2 - lab.width / 2 - 14, 2, W / 2 + lab.width / 2 + 14, 44), 20, fill=col + (255,))
    im.alpha_composite(lab, (int(W / 2 - lab.width / 2), 4))
    for r, s in enumerate(rows):
        t = text_img(s, FB, 34, (255, 255, 255), 4, (25, 15, 30)); im.alpha_composite(t, (int(W / 2 - t.width / 2), 50 + r * 48))
    return im

def subtitles(fr, s, lt):
    for a0, a1, who, i in s['spk']:
        if a0 - 0.05 <= lt <= a1 + 0.25:
            im = sub_img(i); al = clamp((lt - a0 + 0.05) / 0.15) * clamp((a1 + 0.25 - lt) / 0.2)
            if al < 1: im = im.copy(); im.putalpha(Image.eval(im.getchannel('A'), lambda a: int(a * al)))
            fr.alpha_composite(im, (0, H - im.height - 14)); return

def song(fr, s, lt):
    m = s['marks'].get('song')
    if m is None or lt < m: return
    k = int((lt - m) / 3.2)
    if k < len(E.SONG):
        q = clamp((lt - m - k * 3.2) / 0.3)
        d = ImageDraw.Draw(fr); d.rounded_rectangle((W / 2 - 360, 40, W / 2 + 360, 118), 36, fill=(255, 250, 235, 220))
        text(fr, E.SONG[k], W / 2, 79, FT, 48, (190, 60, 40), 2, (255, 255, 255), scale=0.7 + 0.3 * eob(q))

# ---------- camera & grading ----------
def camera(img, s, lt):
    z0, z1 = s.get('zoom', (1.0, 1.04)); p = eio(lt / max(0.1, s['dur']))
    z = lerp(z0, z1, p); px, py = s.get('pan', (0, 0)); c0 = s.get('center', (W / 2, H / 2)); cx = c0[0] + px * p; cy = c0[1] + py * p
    # gentle push toward whoever is speaking
    for a0, a1, who, i in s['spk']:
        if a0 - 0.3 <= lt <= a1 + 0.3 and len(s['actors']) > 1:
            for a in s['actors']:
                if a['n'] == who:
                    q = clamp((lt - a0 + 0.3) / 0.6) * clamp((a1 + 0.3 - lt) / 0.6)
                    cx += (a['x'] - cx) * 0.18 * eio(q); z *= 1 + 0.05 * eio(q)
    w, h = W / z, H / z
    cx = clamp(cx, w / 2, W - w / 2); cy = clamp(cy, h / 2, H - h / 2)
    return img.resize((W, H), Image.BILINEAR, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))

def grade(img, tint):
    if tint == 'soft': img = ImageEnhance.Color(img).enhance(0.65); img = Image.blend(img, Image.new('RGB', img.size, (90, 110, 160)), 0.12)
    elif tint == 'dusk': img = Image.blend(img, Image.new('RGB', img.size, (255, 140, 60)), 0.18); img = ImageEnhance.Brightness(img).enhance(0.88)
    elif tint == 'night': img = Image.blend(img, Image.new('RGB', img.size, (30, 40, 110)), 0.38); img = ImageEnhance.Brightness(img).enhance(0.8)
    elif tint == 'sunset': img = Image.blend(img, Image.new('RGB', img.size, (255, 120, 140)), 0.16)
    return img

def shot_at(t):
    for s in SH:
        if s['t0'] <= t < s['t0'] + s['dur']: return s
    return SH[-1]

def frame(t):
    s = shot_at(t); lt = t - s['t0']
    if s['bg'] == 'title': fr = title_card(lt).convert('RGB')
    elif s['bg'] == 'end': fr = end_card(lt).convert('RGB')
    else:
        fr = bg(s['bg']).convert('RGBA')
        for p in s['props']: draw_prop(fr, p, s, lt, False)
        for a in sorted(s['actors'], key=lambda a: a['y']): draw_actor(fr, a, s, lt)
        for p in s['props']: draw_prop(fr, p, s, lt, True)
        fr = camera(fr.convert('RGB'), s, lt); fr = grade(fr, s.get('tint'))
        fr = fr.convert('RGBA'); subtitles(fr, s, lt); song(fr, s, lt); fr = fr.convert('RGB')
    # dip to black between scenes
    prev = SH[s['k'] - 1] if s['k'] else None; nxt = SH[s['k'] + 1] if s['k'] + 1 < len(SH) else None
    fade = 1.0
    if prev is None or prev['sc'] != s['sc']: fade = min(fade, clamp(lt / 0.35))
    if nxt is None or nxt['sc'] != s['sc']: fade = min(fade, clamp((s['dur'] - lt) / 0.35))
    if fade < 1: fr = ImageEnhance.Brightness(fr).enhance(fade)
    return fr

def render_range(args):
    a, b = args
    return b''.join(frame(i / FPS).tobytes() for i in range(a, b))

if __name__ == '__main__':
    out = sys.argv[1]
    if out.endswith('.png'):
        ts = [float(x) for x in sys.argv[2:]]; ims = [frame(t).resize((640, 360)) for t in ts]
        cols = 3; rows = (len(ims) + cols - 1) // cols
        sheet = Image.new('RGB', (640 * cols, 360 * rows), (0, 0, 0))
        for k, im in enumerate(ims): sheet.paste(im, ((k % cols) * 640, (k // cols) * 360))
        sheet.save(out); print(out); sys.exit()
    n = int(TOTAL * FPS); step = 48
    chunks = [(i, min(n, i + step)) for i in range(0, n, step)]
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for k, buf in enumerate(pool.imap(render_range, chunks)):
            ff.stdin.write(buf)
            if k % 25 == 0: print(f'{chunks[k][1] / FPS:7.1f}/{TOTAL:.1f}s', flush=True)
    ff.stdin.close(); ff.wait(); print('done', out)
