"""Procedural rooftop background for EP14 (1280x720): sky, distant flat roofs, a high parapet wall, tiled roof floor."""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter
W, H = 1280, 720; R = random.Random(14)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
for y in range(H):  # sky
    t = y / 460; c = (int(120 + 110 * t), int(185 + 50 * t), int(240 - 20 * t)); d.line((0, y, W, y), fill=c)
x = -40  # distant houses
while x < W + 40:
    w = R.randint(110, 200); h = R.randint(80, 190); top = 470 - h
    col = R.choice([(238, 214, 186), (232, 196, 170), (244, 226, 200), (226, 204, 182), (236, 188, 160)])
    d.rectangle((x, top, x + w, 480), fill=col)
    d.rectangle((x - 4, top - 10, x + w + 4, top), fill=tuple(max(0, v - 30) for v in col))
    for wx in range(x + 18, x + w - 24, 42):
        for wy in range(top + 22, 440, 52): d.rounded_rectangle((wx, wy, wx + 18, wy + 26), 8, fill=(120, 150, 170))
    if R.random() < 0.35: d.rectangle((x + w * 0.6, top - 44, x + w * 0.6 + 34, top - 10), fill=(250, 250, 250), outline=(180, 180, 180))  # water tank
    if R.random() < 0.25: d.line((x + 20, top - 10, x + 20, top - 60), fill=(120, 110, 100), width=3); d.line((x + 20, top - 50, x + 70, top - 50), fill=(200, 80, 80), width=2)
    x += w + R.randint(6, 30)
d.ellipse((980, 320, 1100, 440), fill=(250, 238, 210)); d.rectangle((980, 380, 1100, 470), fill=(244, 226, 200))  # dome house
im = im.filter(ImageFilter.GaussianBlur(1.6)); d = ImageDraw.Draw(im)
d.rectangle((0, 470, W, H), fill=(200, 120, 80))  # roof floor
for k in range(0, 14):
    y = 470 + k * k * 1.6 + k * 4
    d.line((0, y, W, y), fill=(175, 100, 65), width=2)
for k in range(-20, 21):
    d.line((W / 2 + k * 40, 470, W / 2 + k * 160, H), fill=(180, 104, 68), width=2)
# high parapet wall behind the roof floor, with side walls
d.rectangle((0, 380, W, 486), fill=(236, 222, 200)); d.rectangle((0, 372, W, 388), fill=(214, 196, 170))
for bx in range(0, W, 64): d.line((bx, 388, bx, 486), fill=(222, 206, 182), width=2)
d.line((0, 437, W, 437), fill=(222, 206, 182), width=2)
d.polygon([(0, 372), (90, 372), (40, H), (0, H)], fill=(226, 210, 186)); d.polygon([(W, 372), (W - 90, 372), (W - 40, H), (W, H)], fill=(226, 210, 186))
d.line((90, 372, 40, H), fill=(200, 182, 158), width=4); d.line((W - 90, 372, W - 40, H), fill=(200, 182, 158), width=4)
for px, c in ((170, (90, 150, 70)), (1110, (90, 150, 70))):  # potted plants in corners
    d.polygon([(px - 34, 520), (px + 34, 520), (px + 24, 580), (px - 24, 580)], fill=(190, 100, 60))
    for k in range(7): a = -math.pi / 2 + (k - 3) * 0.35; d.ellipse((px + 50 * math.cos(a) - 16, 500 + 50 * math.sin(a) - 12, px + 50 * math.cos(a) + 16, 500 + 50 * math.sin(a) + 12), fill=c)
d.line((150, 300, 1130, 330), fill=(120, 100, 90), width=2)  # washing line
for k, c in enumerate([(240, 90, 90), (90, 160, 230), (250, 210, 80), (120, 200, 140)]):
    x0 = 260 + k * 200; y0 = 303 + k * 7; d.rectangle((x0, y0, x0 + 70, y0 + 60), fill=c)
import numpy as np
a = np.asarray(im).astype(np.float32); yy = np.arange(H)[:, None, None]
a *= np.where(yy > 470, 1.08 - 0.22 * (yy - 470) / 250, 1.0)  # floor darkens toward the camera
a *= np.where((yy > 486) & (yy < 520), 0.82 + 0.18 * (yy - 486) / 34, 1.0)  # contact shadow under the parapet
a += np.random.default_rng(3).normal(0, 4.5, a.shape)  # fine grain
xx = np.arange(W)[None, :, None]; a *= 1 - 0.18 * ((xx - W / 2) / (W / 2)) ** 2  # vignette
a += np.where(yy < 470, 18 * np.exp(-((xx - 300) ** 2 + (yy - 90) ** 2) / 60000.0), 0)  # sun glow
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
im.save(f'{ROOT}/assets/env/roof.png'); print('ok')
