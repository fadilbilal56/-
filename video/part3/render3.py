"""Part 3 (00:25-00:42, 17 s): double-exposure walking silhouette -> pieces assemble into one bright
newspaper page -> smooth tracking shot across the page."""
import subprocess, wave, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
DUR = 17.0
N = int(FPS * DUR)
P2 = "../part2/"
KUFI = "../fonts/ReemKufi-Bold.ttf"
AMIRI = "../fonts/Amiri-Bold.ttf"
TEAL = (29, 115, 120); SKY = (74, 163, 214); INK = (28, 34, 38)
rng = np.random.default_rng(23)

def clamp01(x): return min(max(x, 0.0), 1.0)
def smooth(x): x = clamp01(x); return x * x * (3 - 2 * x)
def ease_out(x): x = clamp01(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp01(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2

PHOTOS = {k: Image.open(f"{P2}{k}.png").convert("RGB") for k in
          ["aerial", "people", "cotton", "canal", "sky", "street", "keys"]}

BODY = [
    "في قلب الجزيرة، حيث تمتد الحقول الخضراء على مدّ البصر، تنطلق مبادرة نَهْض الجزيرة لتعيد الأمل "
    "إلى الأرض والإنسان. مشروع يجمع أبناء الجزيرة حول رؤية واحدة: تنمية مستدامة، وخدمات تصل إلى كل "
    "قرية، وفرص تفتح أبواب المستقبل أمام الشباب.",
    "من الترع التي تسقي القطن إلى الأسواق التي تنبض بالحياة، يعمل المشروع على ربط المجتمعات المحلية "
    "بالمعرفة والتقنية، ودعم المزارعين والحرفيين، وبناء شبكة تعاون تمتد من ود مدني إلى أصغر قرى الولاية.",
    "شبكة أبناء الجزيرة للتنمية والخدمات تضع حجر الأساس لمرحلة جديدة عنوانها العمل والعطاء، "
    "خطوة أولى نحو مشروع يشق عنان السماء.",
]

# ======================================================================= page (page units = 1920x1080,
# rendered at 2x for sharp close-ups during the tracking shot)
S2 = 2
def font(path, px): return ImageFont.truetype(path, int(px * S2))

def wrap(text, f, width):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        cand = (cur + " " + w_).strip()
        if f.getlength(cand, direction="rtl", language="ar") <= width * S2 or not cur:
            cur = cand
        else:
            lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

def text_block(text, w, h, px, color=INK, lead=1.55, path=AMIRI):
    im = Image.new("RGBA", (w * S2, h * S2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); f = font(path, px)
    y = 0
    for ln in wrap(text, f, w):
        d.text((w * S2, y), ln, font=f, fill=color, anchor="ra", direction="rtl", language="ar")
        y += int(px * lead * S2)
    return im

def photo_block(name, w, h, focus=(0.5, 0.5)):
    src = PHOTOS[name]; sw, sh = src.size
    r = w / h
    if sw / sh > r: cw, ch = sh * r, sh
    else: cw, ch = sw, sw / r
    x0 = (sw - cw) * focus[0]; y0 = (sh - ch) * focus[1]
    im = src.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w * S2, h * S2), Image.LANCZOS)
    im = im.convert("RGBA")
    ImageDraw.Draw(im).rectangle([0, 0, im.width - 1, im.height - 1], outline=(255, 255, 255, 255), width=3)
    return im

def masthead_block(w, h):
    im = Image.new("RGBA", (w * S2, h * S2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    logo = Image.open("../logo.png").convert("RGBA")
    lh = int(150 * S2); lw = int(logo.width * lh / logo.height)
    im.alpha_composite(logo.resize((lw, lh), Image.LANCZOS), (w * S2 - lw, 0))
    d.text((w * S2 - lw - 30 * S2, 8 * S2), "نَهْض الجزيرة", font=font(KUFI, 112), fill=TEAL,
           anchor="ra", direction="rtl", language="ar")
    d.text((w * S2 - lw - 34 * S2, 128 * S2), "شبكة أبناء الجزيرة للتنمية والخدمات", font=font(AMIRI, 26),
           fill=(70, 80, 85), anchor="ra", direction="rtl", language="ar")
    d.text((0, 30 * S2), "AjN-SD", font=font(KUFI, 44), fill=SKY, anchor="la")
    d.text((0, 100 * S2), "العدد الأول", font=font(AMIRI, 30), fill=(70, 80, 85), anchor="la",
           direction="rtl", language="ar")
    # double rule
    d.rectangle([0, 168 * S2, w * S2, 174 * S2], fill=TEAL)
    d.rectangle([0, 180 * S2, w * S2, 182 * S2], fill=SKY)
    return im

def headline_block(w, h):
    txt = "رندا الطيب عبد المحمود تؤسس لمشروع يشق عنان السماء"
    px = 80
    f = font(KUFI, px)
    while f.getlength(txt, direction="rtl", language="ar") > w * S2 and px > 30:
        px -= 2; f = font(KUFI, px)
    im = Image.new("RGBA", (w * S2, h * S2), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((w * S2, h * S2 // 2), txt, font=f, fill=INK, anchor="rm",
                             direction="rtl", language="ar")
    return im

# page components: (name, image, x, y, w, h) in page units; order = flight order
M = 60
COMPONENTS = []
def add(name, im, x, y, w, h): COMPONENTS.append((name, im, x, y, w, h))
def build_page():
    add("photo_aerial", photo_block("aerial", 880, 480), 1920 - M - 880, 420, 880, 480)
    add("photo_people", photo_block("people", 440, 290, (0.5, 0.3)), 500, 420, 440, 290)
    add("photo_cotton", photo_block("cotton", 420, 290), M, 420, 420, 290)
    add("caption", text_block("امتداد مشروع الجزيرة… أرض الخير وأهل العطاء", 880, 40, 26, TEAL),
        1920 - M - 880, 912, 880, 40)
    add("col3", text_block(BODY[2], 880, 100, 24), 1920 - M - 880, 955, 880, 100)
    add("col1", text_block(BODY[0], 430, 320, 23), 510, 728, 430, 320)
    add("col2", text_block(BODY[1], 420, 320, 23), M, 728, 420, 320)
    add("headline", headline_block(1920 - 2 * M, 150), M, 245, 1920 - 2 * M, 150)
    add("masthead", masthead_block(1920 - 2 * M, 190), M, 40, 1920 - 2 * M, 190)

def make_paper():
    base = np.full((1080 * S2 // 2, 1920 * S2 // 2, 3), [250, 247, 240], np.float32)
    n = rng.normal(0, 1, (270, 480)).astype(np.float32)
    n = np.array(Image.fromarray(n).resize((base.shape[1], base.shape[0]), Image.BICUBIC))
    base += n[..., None] * 3
    p = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).resize((1920 * S2, 1080 * S2), Image.BICUBIC)
    return p.convert("RGBA")

# ======================================================================= background & silhouette
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def make_bg_layers():
    grad = 1 - 0.10 * (((xx - W * 0.45) / W) ** 2 + ((yy - H * 0.4) / H) ** 2)
    bg = np.stack([0.975 * grad, 0.955 * grad, 0.915 * grad], 2).astype(np.float32)
    # far parallax layer: giant faint newsprint (wider than frame, scrolls)
    far = Image.new("L", (W * 3, H), 0); d = ImageDraw.Draw(far)
    f = ImageFont.truetype(AMIRI, 46)
    y = 40
    k = 0
    while y < H:
        d.text((W * 3 - 40, y), (" ".join(BODY) + " ") * 2, font=f, fill=255, anchor="ra",
               direction="rtl", language="ar")
        y += 78; k += 1
    far = far.filter(ImageFilter.GaussianBlur(3))
    far = np.asarray(far).astype(np.float32) / 255
    # near bokeh dots (fast parallax)
    dots = [(rng.uniform(0, W * 2), rng.uniform(0, H), rng.uniform(20, 70), rng.uniform(0.15, 0.4))
            for _ in range(26)]
    return bg, far, dots

def load_silhouette():
    im = Image.open("silhouette.png").convert("L")
    a = 1 - np.asarray(im).astype(np.float32) / 255
    a = np.clip((a - 0.35) / 0.3, 0, 1)
    m = Image.fromarray((a * 255).astype(np.uint8))
    m = m.crop(m.getbbox())
    sh = 1000; sw = int(m.width * sh / m.height)
    return m.resize((sw, sh), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2))

def crop_zoom(img, z, cx, cy):
    cw, ch = W / z, H / z
    x0 = min(max(cx * img.width - cw / 2, 0), img.width - cw)
    y0 = min(max(cy * img.height - ch / 2, 0), img.height - ch)
    return img.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)

# inner double-exposure content timeline (seconds): (t0, t1, photo, z0, z1, c0, c1)
INNER = [(0.0, 2.6, "aerial", 1.25, 1.05, (.4, .5), (.6, .5)),
         (2.0, 4.6, "people", 1.20, 1.05, (.55, .4), (.45, .4)),
         (4.0, 6.6, "cotton", 1.25, 1.08, (.6, .5), (.4, .5)),
         (6.0, 9.0, "canal", 1.20, 1.05, (.5, .6), (.5, .45))]
PHOTOS_FULL = {k: v.resize((W, H), Image.LANCZOS) for k, v in PHOTOS.items()}

def inner_content(t, text_scroll):
    acc = np.zeros((H, W, 3), np.float32); wsum = np.zeros((H, W, 1), np.float32)
    for t0, t1, name, z0, z1, c0, c1 in INNER:
        if t0 - 0.0 <= t <= t1:
            u = (t - t0) / (t1 - t0)
            wgt = smooth((t - t0) / 0.6) * smooth((t1 - t) / 0.6) if t0 > 0 else smooth((t1 - t) / 0.6)
            z = z0 + (z1 - z0) * u
            cx = c0[0] + (c1[0] - c0[0]) * u; cy = c0[1] + (c1[1] - c0[1]) * u
            im = np.asarray(crop_zoom(PHOTOS_FULL[name], z, cx, cy)).astype(np.float32) / 255
            acc += im * wgt; wsum += wgt
    c = acc / np.maximum(wsum, 1e-3)
    # scrolling bright newsprint inside the figure (screen blend)
    c = 1 - (1 - c) * (1 - text_scroll[..., None] * 0.55)
    # pulsing light leaks
    for (px, py, col, ph) in [(0.3, 0.3, (1.0, 0.62, 0.25), 0.0), (0.7, 0.7, (0.25, 0.7, 0.85), 1.7),
                              (0.5, 0.2, (1.0, 0.85, 0.5), 3.1)]:
        cx = W * (px + 0.15 * math.sin(t * 0.8 + ph)); cy = H * (py + 0.12 * math.cos(t * 0.6 + ph))
        r = 380 + 80 * math.sin(t * 2.1 + ph)
        g = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)))
        pulse = 0.55 + 0.45 * math.sin(t * 3.0 + ph) ** 2
        c = 1 - (1 - c) * (1 - (g * pulse * 0.6)[..., None] * np.array(col, np.float32))
    return np.clip(c, 0, 1)

def make_text_scroll_layer():
    im = Image.new("L", (W, H * 3), 0); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(AMIRI, 40)
    fk = ImageFont.truetype(KUFI, 90)
    y = 0; i = 0
    while y < H * 3:
        if i % 6 == 0:
            d.text((W - 80, y), "نَهْض الجزيرة", font=fk, fill=255, anchor="ra", direction="rtl", language="ar"); y += 140
        for ln in wrap(BODY[i % 3], ImageFont.truetype(AMIRI, 80), 820)[:3]:
            d.text((W - 80, y), ln, font=f, fill=200, anchor="ra", direction="rtl", language="ar"); y += 62
        y += 30; i += 1
    return im

# ======================================================================= camera (page units)
CAM = [(7.5, 0.80, 960, 540), (10.9, 0.92, 960, 540), (12.1, 1.55, 1330, 175),
       (13.4, 1.55, 640, 300), (14.7, 1.40, 1380, 640), (16.0, 1.00, 960, 540), (17.0, 1.00, 960, 540)]
def camera(t):
    if t <= CAM[0][0]: return CAM[0][1:]
    if t >= CAM[-1][0]: return CAM[-1][1:]
    for i in range(len(CAM) - 1):
        if CAM[i][0] <= t <= CAM[i + 1][0]:
            break
    p0 = CAM[max(i - 1, 0)]; p1 = CAM[i]; p2 = CAM[i + 1]; p3 = CAM[min(i + 2, len(CAM) - 1)]
    u = (t - p1[0]) / (p2[0] - p1[0])
    u = ease_io(u) * 0.35 + u * 0.65            # gentle, continuous glide
    out = []
    for k in (1, 2, 3):   # Catmull-Rom
        a, b, c, d = p0[k], p1[k], p2[k], p3[k]
        out.append(0.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3))
    return out

def page_to_frame(px, py, cam):
    z, cx, cy = cam; f = z * (W / 1920)
    return (px - cx) * f + W / 2, (py - cy) * f + H / 2, f

def draw_layer(frame, im2x, cx_f, cy_f, wpx, hpx, rot=0.0, alpha=1.0):
    if wpx < 2 or hpx < 2 or alpha <= 0.01: return
    im = im2x.resize((max(1, int(wpx)), max(1, int(hpx))), Image.BILINEAR)
    if abs(rot) > 0.05: im = im.rotate(rot, Image.BILINEAR, expand=True)
    if alpha < 1:
        a = im.getchannel("A").point(lambda v: int(v * alpha)); im.putalpha(a)
    x0 = int(cx_f - im.width / 2); y0 = int(cy_f - im.height / 2)
    # clip to frame
    sx0, sy0 = max(0, -x0), max(0, -y0)
    ex, ey = min(im.width, W - x0), min(im.height, H - y0)
    if ex <= sx0 or ey <= sy0: return
    frame.alpha_composite(im.crop((sx0, sy0, ex, ey)), (x0 + sx0, y0 + sy0))

# ======================================================================= render
T_ASM = 7.5          # pieces start flying
T_DONE = 11.0        # page complete

def render():
    build_page()
    paper = make_paper()
    full_page = paper.copy()
    for name, im, x, y, w, h in COMPONENTS:
        full_page.alpha_composite(im, (int(x * S2), int(y * S2)))
    full_page.convert("RGB").save("page_final.png")
    bg, far, dots = make_bg_layers()
    sil = load_silhouette()
    scroll = make_text_scroll_layer()
    # flight plan for each component
    flights = []
    for k, c in enumerate(COMPONENTS):
        sx = rng.uniform(0.45, 0.7) * W; sy = rng.uniform(0.25, 0.8) * H
        flights.append(dict(t0=T_ASM + 0.18 * k, dur=1.5, sx=sx, sy=sy, rot=rng.uniform(-30, 30),
                            s0=rng.uniform(0.18, 0.32)))
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "audio3.wav",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                           "nahd_part3_double_exposure.mp4"], stdin=subprocess.PIPE)
    for i in range(N):
        t = i / FPS
        # ---------- background with tracking parallax (camera moves left with the walker)
        shift_far = int((t * 70) % (W * 2))
        farv = np.roll(far, shift_far, axis=1)[:, W:2 * W]
        frame = bg * (1 - 0.06 * farv[..., None])
        bk = Image.new("L", (W, H), 0); db = ImageDraw.Draw(bk)
        for (dx, dy, r, a) in dots:
            x = (dx + t * 260) % (W * 2) - W * 0.5
            db.ellipse([x - r, dy - r, x + r, dy + r], fill=int(255 * a))
        bk = np.asarray(bk.filter(ImageFilter.GaussianBlur(10))).astype(np.float32) / 255
        frame = frame + bk[..., None] * np.array([1.0, 0.85, 0.6], np.float32) * 0.25
        # ---------- silhouette double exposure
        sil_alpha = 1.0 - smooth((t - 8.3) / 1.6)
        if sil_alpha > 0.01:
            bob = 12 * abs(math.sin(math.pi * 1.8 * t))           # footsteps
            sway = 4 * math.sin(math.pi * 0.9 * t)
            grow = 1.0 + 0.08 * smooth((t - 8.0) / 2.0)
            sx = int(W * 0.56 - 120 * smooth(t / 9.0) + sway)      # walker drifts gently left in frame
            sw, shh = int(sil.width * grow), int(sil.height * grow)
            m = sil.resize((sw, shh), Image.BILINEAR) if grow > 1.001 else sil
            mask = Image.new("L", (W, H), 0)
            mask.paste(m, (sx - sw // 2, int(H - shh + 40 + bob)))
            S = np.asarray(mask).astype(np.float32)[..., None] / 255 * sil_alpha
            off = int((t * 55) % (H * 2))
            ts = np.asarray(scroll.crop((0, off, W, off + H)) if off + H <= scroll.height else
                            scroll.crop((0, 0, W, H))).astype(np.float32) / 255
            C = inner_content(t, ts)
            # rim light on the silhouette edge
            edge = np.asarray(mask.filter(ImageFilter.GaussianBlur(14))).astype(np.float32)[..., None] / 255
            rim = np.clip(edge - S / max(sil_alpha, 1e-3), 0, 1) * sil_alpha
            frame = frame * (1 - S) + C * S + rim * np.array([1.0, 0.8, 0.5], np.float32) * 0.5
        frame_img = Image.fromarray((np.clip(frame, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
        cam = camera(t)
        # ---------- page assembly / tracking
        if t >= T_ASM:
            pa = smooth((t - 8.6) / 1.8)
            if t < T_DONE:
                if pa > 0.01:
                    x0, y0, f = page_to_frame(960, 540, cam)
                    draw_layer(frame_img, paper, x0, y0, 1920 * f, 1080 * f, alpha=pa)
                for (name, im, x, y, w, h), fl in zip(COMPONENTS, flights):
                    u = (t - fl["t0"]) / fl["dur"]
                    if u <= 0: continue
                    k = ease_io(u)
                    ex, ey, f = page_to_frame(x + w / 2, y + h / 2, cam)
                    cx_f = fl["sx"] + (ex - fl["sx"]) * k
                    cy_f = fl["sy"] + (ey - fl["sy"]) * k - 120 * math.sin(math.pi * k)   # arc
                    sc = fl["s0"] + (1 - fl["s0"]) * k
                    rot = fl["rot"] * (1 - k)
                    draw_layer(frame_img, im, cx_f, cy_f, w * f * sc, h * f * sc, rot, min(1, u * 3))
            else:
                x0, y0, f = page_to_frame(960, 540, cam)
                # crop the 2x page directly for maximum sharpness
                z = cam[0]
                cw, ch = 1920 / z, 1080 / z
                left = cam[1] - cw / 2; top = cam[2] - ch / 2
                pg = full_page.transform((W, H), Image.EXTENT,
                                         (left * S2, top * S2, (left + cw) * S2, (top + ch) * S2),
                                         Image.BICUBIC, fillcolor=(0, 0, 0, 0))
                frame_img.alpha_composite(pg)
        out = np.asarray(frame_img.convert("RGB")).astype(np.float32) / 255
        # completion flash + final light sweep across the page
        out = out + 0.35 * math.exp(-((t - T_DONE) / 0.12) ** 2)
        if 15.9 <= t <= 16.9:
            u = (t - 15.9) / 1.0
            pos = -0.3 + 1.6 * u
            band = np.exp(-(((xx / W) * 0.8 + (yy / H) * 0.45 - pos) / 0.05) ** 2)
            out = out + band[..., None] * 0.28
        out = out + rng.normal(0, 0.006, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1).astype(np.float32)
        if t < 0.25: out = out * (t / 0.25) + (1 - t / 0.25) * 0.0
        if t > DUR - 0.3: out = out * ((DUR - t) / 0.3)
        ff.stdin.write((np.clip(out, 0, 1) * 255).astype(np.uint8).tobytes())
        if i % 60 == 0: print(f"frame {i}/{N}", file=sys.stderr, flush=True)
    ff.stdin.close(); ff.wait()

# ======================================================================= music
def make_music():
    sr = 48000; n = int(sr * DUR); t = np.arange(n) / sr
    out = np.zeros(n, np.float32)
    def place(sig, t0, g=1.0):
        i0 = int(t0 * sr)
        if i0 >= n: return
        L = min(len(sig), n - i0); out[i0:i0 + L] += sig[:L] * g
    def tone(f, dur, dec, harm=((1, 1), (2, .4), (3, .2))):
        tt = np.arange(int(dur * sr)) / sr
        s = sum(a * np.sin(2 * np.pi * f * h * tt) for h, a in harm)
        return (s * np.exp(-tt / dec) * np.minimum(1, tt / 0.005)).astype(np.float32)
    def kick():
        tt = np.arange(int(0.3 * sr)) / sr
        f = 48 + 90 * np.exp(-tt / 0.03)
        return (np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt / 0.11)).astype(np.float32)
    def whoosh(dur):
        L = int(dur * sr); s = rng.normal(0, 1, L).astype(np.float32)
        s = np.convolve(s, np.ones(8) / 8, "same")
        return s * np.sin(np.linspace(0, np.pi, L)) ** 2
    BEAT = 0.5
    A = 220.0
    prog = [[0, 3, 7], [-4, 0, 3], [-9, -5, -2], [-2, 2, 5]]   # Am F C(low) G -> uplifting
    for bar in range(int(DUR / 2) + 1):
        ch = prog[bar % 4]
        tb = bar * 2.0
        # warm pad (slow attack) for each bar
        tt = np.arange(int(2.2 * sr)) / sr
        pad = sum(np.sin(2 * np.pi * A / 2 * 2 ** (c / 12) * tt * d) for c in ch for d in (1, 1.004))
        pad = pad * np.minimum(1, tt / 0.6) * np.exp(-np.maximum(0, tt - 1.6) / 0.3) / 6
        place(pad.astype(np.float32), tb, 0.35)
        # pluck arpeggio 8ths
        for s in range(4 * 2):
            c = ch[s % 3] + (12 if (s // 3) % 2 else 0)
            place(tone(A * 2 ** (c / 12), 0.4, 0.12), tb + s * BEAT / 2, 0.10)
    for bt in range(int(DUR / BEAT)):
        tb = bt * BEAT
        if tb >= 3.5:
            place(kick(), tb, 0.55 if tb < T_DONE else 0.75)
        if tb >= 7.5:
            hh = rng.normal(0, 1, 2400).astype(np.float32); hh = hh - np.convolve(hh, np.ones(3) / 3, "same")
            place(hh * np.exp(-np.arange(2400) / 300), tb + BEAT / 2, 0.15)
    # whooshes for each flying piece
    for k in range(9):
        place(whoosh(0.9), T_ASM + 0.18 * k, 0.12)
    # completion impact + chime at page complete
    place(tone(55, 1.2, 0.35, ((1, 1),)), T_DONE, 0.6)
    for f, a in [(880, 1), (1320, .6), (1760, .4), (2640, .2)]:
        place(tone(f, 2.0, 0.8, ((1, 1),)), T_DONE, 0.12 * a)
    # shimmer with the light sweep
    for k, f in enumerate([1568, 2093, 2637, 3136]):
        place(tone(f, 1.0, 0.5, ((1, 1),)), 15.9 + k * 0.08, 0.06)
    out *= np.clip((DUR - t) / 0.5, 0, 1).astype(np.float32)
    out *= np.clip(t / 0.3, 0, 1).astype(np.float32)
    out = np.tanh(out / np.max(np.abs(out)) * 1.4) * 0.88
    st = np.stack([out, out], 1)
    with wave.open("audio3.wav", "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes((st * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    make_music()
    render()
