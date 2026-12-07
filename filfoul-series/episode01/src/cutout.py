"""Cut a subject out of a plain studio background: flood-fill from the image
border over pixels close to the border's median colour, keep the largest blob."""
import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

def cut(src, dst, tol=34):
    im = np.asarray(Image.open(src).convert('RGB')).astype(int)
    edge = np.concatenate([im[0], im[-1], im[:, 0], im[:, -1]])
    ref = np.median(edge, 0)
    near = np.abs(im - ref).max(2) < tol
    lab, _ = ndimage.label(near)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    fg = ~np.isin(lab, list(border))
    fg = ndimage.binary_opening(fg, iterations=2)
    lab2, n2 = ndimage.label(fg)
    sizes = ndimage.sum(fg, lab2, range(1, n2 + 1))
    fg = ndimage.binary_fill_holes(lab2 == (np.argmax(sizes) + 1))
    a = Image.fromarray((fg * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    out = Image.fromarray(im.astype(np.uint8)).convert('RGBA'); out.putalpha(a)
    out = out.crop(out.getbbox()); out.save(dst); return out.size

if __name__ == '__main__':
    print(cut(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 34))
