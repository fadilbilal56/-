"""Clean leftover studio floor from cutouts: drop light grey pixels near the
feet, and give the dough ball a circular mask."""
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from cutout import cut

def floor_clean(path, frac=0.16):
    im = Image.open(path); a = np.asarray(im).copy()
    h = a.shape[0]; y0 = int(h * (1 - frac))
    rgb = a[y0:, :, :3].astype(int)
    grey = ((rgb.max(2) - rgb.min(2)) < 24) & (rgb.min(2) > 150)
    a[y0:, :, 3][grey] = 0
    out = Image.fromarray(a); out = out.crop(out.getbbox()); out.save(path)

def ball(src, dst):
    cut(src, dst, 8)
    im = Image.open(dst); a = np.asarray(im)
    w, h = im.size; top = a[: int(h * 0.55), :, 3] > 128
    cols = np.where(top.any(0))[0]; rows = np.where(a[:, :, 3].any(1))[0]
    r = (cols[-1] - cols[0]) / 2 * 1.02; cx = (cols[0] + cols[-1]) / 2; cy = rows[0] + r
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(1.5))
    al = np.minimum(np.asarray(m), a[:, :, 3]); b = a.copy(); b[:, :, 3] = al
    out = Image.fromarray(b); out.crop(out.getbbox()).save(dst)

if __name__ == '__main__':
    R = __file__.rsplit('/', 2)[0]
    ball(f'{R}/assets/props/dough_ball.jpg', f'{R}/assets/cut/dough_ball.png')
    cut(f'{R}/../concept_art/supporting/CA_Kaka_Front_r02a.jpg', f'{R}/assets/cut/kaka.png', 12)
    for n in ['kaka', 'bunduq', 'filfoul', 'lulu', 'nanaa', 'saeed', 'yeast_jar', 'dough_bowl']:
        floor_clean(f'{R}/assets/cut/{n}.png', 0.2 if n in ('yeast_jar', 'dough_bowl') else 0.14)
    print('ok')
