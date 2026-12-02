# -*- coding: utf-8 -*-
"""Vertical 1080x1920 cut (TikTok / Reels / Shorts) built on render.py's scenes.
Page shots and the logo are laid out natively for 9:16; other shots are reframed
around their subject. Usage: python3 vertical.py [--stills t1 t2 ...]"""
import sys, os, subprocess
from multiprocessing import Pool
from PIL import Image, ImageFilter, ImageDraw
import render as R

VW, VH = 1080, 1920

def lerp_keys(t, keys):
    if t <= keys[0][0]: return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if a <= t <= b: return R.lerp(x, y, R.ease((t - a) / (b - a)))
    return keys[-1][1]

def reframe(img, cx):
    """crop a full-height 9:16 window from a 1920x1080 frame, centred on cx."""
    w = int(R.OH * VW / VH)            # 607
    x0 = int(min(max(cx - w / 2, 0), R.OW - w))
    out = img.crop((x0, 0, x0 + w, R.OH)).resize((VW, VH), Image.LANCZOS)
    return out.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))

def fit(img, x0, x1):
    """put a wide region on a blurred, darkened copy of itself."""
    bg = reframe(img, (x0 + x1) / 2).filter(ImageFilter.GaussianBlur(40))
    bg = R.grade(bg, bright=0.55)
    reg = img.crop((int(x0), 0, int(x1), R.OH))
    h = int(VW * reg.height / reg.width)
    reg = reg.resize((VW, h), Image.LANCZOS)
    bg.paste(reg, (0, (VH - h) // 2))
    return bg

VPC = None; VPC_OFF = (1700, 1700)
def build_vcanvas():
    cw, ch = 5300, 6000
    bg = R.radial(cw, ch, R.TEAL_L, R.TEAL_D, 1.2).convert('RGBA')
    P = R.PAGE; ox, oy = VPC_OFF
    sh = Image.new('RGBA', (P.width + 300, P.height + 300), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([150, 175, P.width + 150, P.height + 175], fill=(0, 0, 0, 150))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(45)), (ox - 150, oy - 150))
    bg = bg.convert('RGB'); bg.paste(P, (ox, oy))
    return bg

def page_v(t, t0, t1, box_from, box_to):
    """native 9:16 camera over the newspaper page; box = (x0, y0, x1) in page coords."""
    q = R.ease_io3(R.prog(t, t0, t1))
    x0, y0, x1 = [R.lerp(a, b, q) for a, b in zip(box_from, box_to)]
    w = x1 - x0; h = w * VH / VW
    ox, oy = VPC_OFF
    im = VPC.crop((int(x0 + ox), int(y0 + oy), int(x1 + ox), int(y0 + oy + h))).resize((VW, VH), Image.BICUBIC)
    return R.grade(im, sat=1.08, contrast=1.04)

V_FULL = (-230, -760, 2130)          # whole page in a tall frame
V_HEAD = (300, 900, 1660)            # gate + headline
V_QL = (20, 1360, 1000)              # left voices
V_QR = (900, 1360, 1880)             # right voices
V_GATE = (380, 250, 1250)

def logo_v(t):
    base = R.scene5_aerial(t, logo=False)
    img = reframe(base, R.OW / 2).convert('RGBA')
    la = R.ease(R.prog(t, 52.6, 54.2))
    if la > 0:
        cy = VH * 0.45
        sc = R.lerp(1.0, 0.9, R.ease_io3(R.prog(t, 52.6, 56))) * 980 / R.LOGO_MASK.width
        glow = Image.new('RGBA', R.LOGO_GLOW.size, (255, 200, 90, 0)); glow.putalpha(R.LOGO_GLOW.point(lambda v: int(v * 0.8 * la)))
        R.paste_c(img, glow, VW / 2, cy, 1.0, sc)
        R.paste_c(img, R.gold_text(R.LOGO_MASK, R.prog(t, 53.4, 55.4)), VW / 2, cy, la, sc)
        rl = R.ease_io3(R.prog(t, 54.0, 55.0))
        d = ImageDraw.Draw(img)
        for yy in (cy - 130, cy + 120):
            d.rectangle([VW / 2 - 440 * rl, yy - 2, VW / 2 + 440 * rl, yy + 2], fill=(232, 190, 90, 220))
        ta = R.ease(R.prog(t, 55.0, 56.0))
        R.paste_c(img, R.text_img('نُعيدُ للحقيقةِ استقامتَها', 62, (255, 255, 255, 255), 600), VW / 2, cy + 230, ta)
        R.paste_c(img, R.text_img('العدد الأول  •  ديسمبر 2026', 34, (232, 190, 90, 255), 600), VW / 2, cy + 320, ta * 0.9)
    out = img.convert('RGB')
    if t > 59.3: out = Image.blend(out, Image.new('RGB', out.size), R.prog(t, 59.3, 60.0) * 0.9)
    return out

def vframe(i):
    t = i / R.FPS
    # native vertical page shots
    if 36.0 <= t < 38.6: out = page_v(t, 36.0, 38.6, V_FULL, V_HEAD)
    elif 40.6 <= t < 42.6: out = page_v(t, 40.6, 42.6, V_QL, V_QR)
    elif 48.0 <= t < 50.4:
        out = page_v(t, 48.0, 50.4, V_GATE, V_FULL)
        if t >= 49.8: out = Image.blend(out, reframe(R.scene5_aerial(t, logo=False), R.OW / 2), R.ease(R.prog(t, 49.8, 50.4)))
    elif t >= 52.0: out = logo_v(t)
    else:
        f = Image.frombytes('RGB', (R.OW, R.OH), R.frame(i))
        if 42.6 <= t < 44.0: out = fit(f, 0, R.OW)                    # gate + sliding headline
        elif 45.6 <= t < 48.0: out = fit(f, 560, 1400)                # map with labels
        else:
            cx = lerp_keys(t, [(0, 880), (4, 880), (10, 960), (22, 960), (22.01, 900), (28.0, 900),
                               (28.6, 1010), (34, 1010), (34.01, 1000), (45.6, 1010), (50, 960)])
            out = reframe(f, cx)
        if 34.0 <= t < 48:   # keep the white flash cuts
            for c in R.CUTS:
                k = R.clamp(1 - abs(t - c) / 0.07)
                if k > 0: out = Image.blend(out, Image.new('RGB', out.size, (255, 255, 255)), k * 0.6)
    return out.tobytes()

if __name__ == '__main__':
    R.init_assets()
    VPC = build_vcanvas()
    os.makedirs(os.path.join(R.HERE, 'out'), exist_ok=True)
    if '--stills' in sys.argv:
        for s in [float(x) for x in sys.argv[1:] if x != '--stills']:
            Image.frombytes('RGB', (VW, VH), vframe(int(s * R.FPS))).save(os.path.join(R.HERE, 'out', 'v_%05.1f.jpg' % s), quality=85)
        sys.exit()
    out = os.path.join(R.HERE, 'out', 'vertical_silent.mp4')
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{VW}x{VH}',
                           '-r', str(R.FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out],
                          stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for n, buf in enumerate(pool.imap(vframe, range(R.DUR * R.FPS), chunksize=4)):
            ff.stdin.write(buf)
            if n % 60 == 0: print('frame', n, flush=True)
    ff.stdin.close(); ff.wait()
    print('done', out)
