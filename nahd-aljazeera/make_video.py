# Renders the Nahd Al-Jazeera promo: moving mirror -> paper emerges -> hold on masthead
# -> full front page with flashing slogan.  Usage: python3 make_video.py <score.wav> <out.mp4> [preview]
import numpy as np, cv2, json, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, DUR = 1920, 1080, 30, 26.0
NF = int(FPS * DUR)
rng = np.random.default_rng(3)

page = cv2.cvtColor(cv2.imread(os.path.join(HERE, 'page-source.png')), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
PH, PW = page.shape[:2]
mb = json.load(open(os.path.join(HERE, 'masthead.json')))
sc = 1.0  # masthead.json is in page-source.png pixels
m_x0, m_y0, m_w, m_h = mb['x'] * sc, mb['y'] * sc, mb['w'] * sc, mb['h'] * sc

def ease(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def seg(t, a, b):
    return np.clip((t - a) / (b - a), 0, 1)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

# ---------- camera: page->screen affine (scale s, offsets) ----------
FRAME = 70  # mirror border inset
s_start = (W - 2 * FRAME - 60) / m_w
s_end = 940 / PH
cx_m, cy_m = m_x0 + m_w / 2, m_y0 + m_h / 2
def camera(t):
    # 4-13 s: masthead framed, very slow push-in; 13-18 s: pull back to full page
    push = 1.0 + 0.06 * ease(seg(t, 3.5, 13.0))
    z = ease(seg(t, 13.0, 18.0))
    s = np.exp(np.log(s_start * push) * (1 - z) + np.log(s_end) * z)
    cx = cx_m * (1 - z) + (PW / 2) * z
    cy = cy_m * (1 - z) + (PH / 2) * z
    sy = H / 2 - 14 * z  # leave room for the floor reflection
    return s, W / 2 - cx * s, sy - cy * s

# ---------- moving mirror surface ----------
def mirror(t):
    u = xx / W; v = yy / H
    base = 0.55 + 0.25 * (1 - v) + 0.08 * np.sin(u * 3 + t * 0.4)
    # liquid ripples
    r = (np.sin(u * 14 + t * 1.3 + np.sin(v * 9 + t) * 1.5) +
         np.sin(v * 17 - t * 1.1 + np.sin(u * 7 - t * 0.7) * 1.8) +
         0.6 * np.sin((u + v) * 25 + t * 2.0)) / 2.6
    base += 0.07 * r
    # sweeping specular bands
    d = (u * 0.8 + v * 0.45) - ((t * 0.22) % 1.8) + 0.4
    band = np.exp(-(d / 0.05) ** 2) * 0.55 + np.exp(-((d + 0.12) / 0.015) ** 2) * 0.35
    img = np.stack([base * 0.92, base * 0.96, base * 1.02], -1) + band[..., None] * np.array([1, 0.97, 0.88])
    return np.clip(img, 0, 1), r

# ---------- background for the final scene ----------
def backdrop(t):
    u = (xx - W / 2) / W; v = (yy - H / 2) / H
    g = np.exp(-(u ** 2 * 2.2 + v ** 2 * 3.0))
    img = np.stack([0.02 + 0.06 * g, 0.08 + 0.18 * g, 0.10 + 0.22 * g], -1)  # deep teal like the paper
    return img
bokeh_pts = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(15, 60), rng.uniform(0, 6.28), rng.uniform(0.2, 0.6)) for _ in range(28)]
def add_bokeh(img, t, amt):
    if amt <= 0: return img
    over = np.zeros((H, W), np.float32)
    for x, y, rad, ph, sp in bokeh_pts:
        cx = x + 30 * np.sin(t * sp + ph); cy = y - (t * 12 * sp) % H
        cv2.circle(over, (int(cx), int(cy) % H), int(rad), 0.06 + 0.05 * np.sin(t * 2 + ph), -1, cv2.LINE_AA)
    over = cv2.GaussianBlur(over, (0, 0), 6)
    return img + over[..., None] * np.array([1.0, 0.85, 0.45]) * amt

# ---------- gold frame of the mirror ----------
def frame_mask():
    m = np.zeros((H, W), np.float32)
    cv2.rectangle(m, (0, 0), (W, H), 1, -1)
    cv2.rectangle(m, (FRAME, FRAME), (W - FRAME, H - FRAME), 0, -1)
    return m
FM = frame_mask()
def gold_frame(t):
    u = xx / W; v = yy / H
    shine = 0.5 + 0.5 * np.sin((u * 6 + v * 3) - t * 1.5)
    g = np.stack([0.55 + 0.4 * shine, 0.40 + 0.33 * shine, 0.12 + 0.15 * shine], -1)
    inner = np.zeros((H, W), np.float32)
    cv2.rectangle(inner, (FRAME - 10, FRAME - 10), (W - FRAME + 10, H - FRAME + 10), 1, 3, cv2.LINE_AA)
    cv2.rectangle(inner, (22, 22), (W - 22, H - 22), 1, 2, cv2.LINE_AA)
    g = g * (0.75 + 0.25 * (1 - inner[..., None])) + inner[..., None] * 0.35
    return g

# ---------- text sprites ----------
FONT = os.path.join(HERE, 'Amiri-Bold.ttf')
def text_sprite(txt, size):
    f = ImageFont.truetype(FONT, size)
    bb = f.getbbox(txt, direction='rtl', language='ar')
    w, h = bb[2] - bb[0] + 80, bb[3] - bb[1] + 80
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).text((40 - bb[0], 40 - bb[1]), txt, font=f, fill=255, direction='rtl', language='ar')
    a = np.asarray(mask, np.float32) / 255
    grad = np.linspace(0, 1, h)[:, None]
    col = np.stack([0.98 - 0.1 * grad, 0.84 - 0.25 * grad, 0.45 - 0.25 * grad], -1) * np.ones((h, w, 1))
    glow = np.asarray(mask.filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
    return col, a, glow
SLOGAN = [  # (text, size, center x, center y, appear time)
    ('نَهْض الجزيرة', 104, 1600, 400, 18.4),
    ('منبراً', 96, 1600, 600, 19.4),
    ('يليق بعراقتها', 84, 320, 400, 20.4),
    ('وطموح أهلها', 84, 320, 600, 21.4),
]
sprites = [text_sprite(s[0], s[1]) for s in SLOGAN]
FLASHES = [s[4] for s in SLOGAN] + [22.4, 23.2, 23.9, 24.6]

def blit_text(img, k, t):
    col, a, glow = sprites[k]
    _, size, cx, cy, t0 = SLOGAN[k]
    p = seg(t, t0, t0 + 0.7)
    if p <= 0: return img
    scale = 1.25 - 0.25 * ease(p)
    h, w = a.shape
    nw, nh = int(w * scale), int(h * scale)
    a2 = cv2.resize(a, (nw, nh)); g2 = cv2.resize(glow, (nw, nh)); c2 = cv2.resize(col, (nw, nh))
    x0, y0 = int(cx - nw / 2), int(cy - nh / 2)
    x1, y1 = max(0, x0), max(0, y0); x2, y2 = min(W, x0 + nw), min(H, y0 + nh)
    sa = a2[y1 - y0:y2 - y0, x1 - x0:x2 - x0][..., None] * ease(p)
    sg = g2[y1 - y0:y2 - y0, x1 - x0:x2 - x0][..., None]
    sc_ = c2[y1 - y0:y2 - y0, x1 - x0:x2 - x0]
    pulse = 0.35 + 0.25 * np.sin(t * 3 + k) + 1.2 * np.exp(-((t - t0) / 0.25) ** 2)
    region = img[y1:y2, x1:x2]
    region += sg * np.array([1.0, 0.75, 0.3]) * pulse * ease(p)
    # shine sweeping through the letters
    sweep = np.exp(-(((np.arange(x2 - x1)[None, :] / max(1, x2 - x1)) - ((t - t0) * 0.6 % 2.2 - 0.6)) / 0.08) ** 2)[..., None]
    region[:] = region * (1 - sa) + (sc_ + sweep * 0.6) * sa
    return img

def star(img, x, y, size, inten):
    if inten <= 0.01: return img
    r = int(size * 3)
    x0, y0 = int(x) - r, int(y) - r
    if x0 < 0 or y0 < 0 or x0 + 2 * r >= W or y0 + 2 * r >= H: return img
    ly, lx = np.mgrid[-r:r, -r:r].astype(np.float32)
    d = np.sqrt(lx ** 2 + ly ** 2) + 1e-3
    s = (np.exp(-np.abs(ly) / (size * 0.06)) * np.exp(-np.abs(lx) / size) +
         np.exp(-np.abs(lx) / (size * 0.06)) * np.exp(-np.abs(ly) / size) +
         np.exp(-d / (size * 0.18)))
    img[y0:y0 + 2 * r, x0:x0 + 2 * r] += s[..., None] * np.array([1.0, 0.93, 0.75]) * inten
    return img

sparkles = [(rng.uniform(0, NF / FPS), rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(14, 34)) for _ in range(260)]

def render(fi):
    t = fi / FPS
    s, ox, oy = camera(t)
    M = np.array([[s, 0, ox], [0, s, oy]], np.float32)
    emerge = ease(seg(t, 3.5, 10.0))
    # ripple displacement for the emergence
    mir, rip = mirror(t)
    amp = 22 * (1 - emerge)
    Minv = cv2.invertAffineTransform(M)
    mapx = (Minv[0, 0] * xx + Minv[0, 2] + amp / s * np.sin(yy / 37 + t * 2.3) * rip).astype(np.float32)
    mapy = (Minv[1, 1] * yy + Minv[1, 2] + amp / s * np.cos(xx / 45 - t * 1.9) * rip).astype(np.float32)
    src = page if s > 0.5 else cv2.resize(page, (int(PW * s * 1.5), int(PH * s * 1.5)), interpolation=cv2.INTER_AREA)
    k = src.shape[1] / PW
    view = cv2.remap(src, mapx * k, mapy * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(-1, -1, -1))
    inside = (view[..., 0] >= 0).astype(np.float32)
    view = np.clip(view, 0, 1)

    z = ease(seg(t, 13.0, 18.0))
    # page tinted like a reflection while emerging
    silver = view.mean(-1, keepdims=True) * np.array([0.85, 0.9, 1.0])
    tint = 1 - ease(seg(t, 6.0, 11.0))
    view = view * (1 - tint * 0.7) + silver * tint * 0.7
    # surface outside page: mirror early, dark backdrop late
    bg = mir * (1 - z) + add_bokeh(backdrop(t), t, z) * z
    a = inside[..., None]
    pageA = emerge
    img = bg * (1 - a * pageA) + view * a * pageA
    # mirror sheen stays on top of the paper (fading)
    sheen = np.clip(mir - 0.6, 0, 1) * (1 - z) * (0.8 - 0.55 * emerge)
    img += sheen

    # floor reflection of the page in the final scene
    if z > 0.05:
        bottom = int(oy + PH * s)
        hgt = H - bottom
        if hgt > 4:
            left = int(ox); wpx = int(PW * s)
            ref = cv2.flip(cv2.resize(page[PH - int(hgt / s):], (wpx, hgt)), 0)
            fade = np.linspace(0.32, 0, hgt)[:, None, None] * z
            x1, x2 = max(0, left), min(W, left + wpx)
            img[bottom:H, x1:x2] = img[bottom:H, x1:x2] * (1 - fade) + ref[:, x1 - left:x2 - left] * fade

    # shine sweep across the masthead during the hold
    if 10.0 < t < 13.5:
        p = (t - 10.0) / 2.2
        d = (xx / W - (1.3 - p * 1.6)) + (yy / H) * 0.25
        img += (np.exp(-(d / 0.04) ** 2) * 0.35)[..., None] * a * np.array([1, 0.95, 0.8])

    # gold mirror frame (fades out during the pull-back)
    fa = (FM * (1 - z))[..., None] * ease(seg(t, 0.0, 1.5))
    img = img * (1 - fa) + gold_frame(t) * fa

    # opening fade from black and closing fade
    img *= ease(seg(t, 0, 1.2)) * (1 - ease(seg(t, DUR - 1.0, DUR)))

    # finale: flashes + slogan
    if t > 17.5:
        for x0 in FLASHES:
            ft = t - x0
            if -0.05 < ft < 0.6:
                img += (np.exp(-ft * 9) * 0.35) * np.array([1, 0.92, 0.75])
        # sparkles around (not over) the page
        px1, px2 = ox, ox + PW * s
        for (st0, ux, uy, sz) in sparkles:
            st0 = 17.5 + (st0 % 8.0)
            life = t - st0
            if 0 < life < 0.7:
                x = ux * W; y = uy * (H - 80) + 40
                if px1 - 30 < x < px2 + 30: continue
                star(img, x, y, sz, np.sin(np.pi * life / 0.7) * 0.9)
        for kk in range(len(SLOGAN)):
            img = blit_text(img, kk, t)
            col, a_, _ = sprites[kk]
            _, size, cx, cy, t0 = SLOGAN[kk]
            if t0 - 0.05 < t < t0 + 0.6:
                star(img, cx + a_.shape[1] * 0.45, cy - 40, 60, np.sin(np.pi * (t - t0 + 0.05) / 0.65) * 1.5)
        # sparkles on the page edges
        for j in range(4):
            ph = (t * 0.5 + j / 4) % 1
            ex = px1 + (px2 - px1) * ph if j % 2 == 0 else (px2 if j == 1 else px1)
            ey = (oy if j == 0 else oy + PH * s) if j % 2 == 0 else oy + PH * s * ph
            star(img, ex, ey, 26, 0.7)

    # vignette
    v = 1 - 0.35 * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 2
    img *= v[..., None]
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)

if __name__ == '__main__':
    score, out = sys.argv[1], sys.argv[2]
    if len(sys.argv) > 3 and sys.argv[3] == 'preview':
        for tt in [1.5, 5, 8, 11, 15, 18.5, 21, 24]:
            cv2.imwrite(out.replace('.mp4', f'_{tt}.jpg'), cv2.cvtColor(render(int(tt * FPS)), cv2.COLOR_RGB2BGR))
        sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-i', score, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out],
                          stdin=subprocess.PIPE)
    for fi in range(NF):
        ff.stdin.write(render(fi).tobytes())
        if fi % 60 == 0: print('frame', fi, '/', NF, flush=True)
    ff.stdin.close(); ff.wait()
    print('done', out)
