"""Part 4 (00:42-00:52, 10 s): low-angle hero shot -> tilt up into the light -> clean bright frame, a ring of
light pre-draws the emblem circle; the beat cuts out abruptly before the last second.
Part 5 (00:52-01:00, 8 s): the Nahd Al-Jazeera logo settles and holds on a clean background; short silence,
then one clean closing tone."""
import subprocess, wave, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

W, H, FPS = 1920, 1080, 30
rng = np.random.default_rng(42)
SR = 48000

def clamp01(x): return min(max(x, 0.0), 1.0)
def smooth(x): x = clamp01(x); return x * x * (3 - 2 * x)
def ease_out(x): x = clamp01(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp01(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
BG = np.array([0.985, 0.982, 0.972], np.float32)            # clean warm white
def clean_bg():
    r = ((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2
    return (BG[None, None, :] * (1 - 0.05 * r[..., None])).astype(np.float32)

# ---------------------------------------------------------------- logo (saturated, final placement)
LOGO_H = 820
def load_logo():
    lg = Image.open("../logo.png").convert("RGBA")
    rgb = ImageEnhance.Color(lg.convert("RGB")).enhance(1.25)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.06)
    out = rgb.convert("RGBA")
    # drop faint alpha noise left over from the baked-in checkerboard (would show as a grey halo)
    out.putalpha(lg.getchannel("A").point(lambda v: 0 if v < 70 else min(255, int((v - 70) * 255 / 150))))
    lw = int(out.width * LOGO_H / out.height)
    return out.resize((lw, LOGO_H), Image.LANCZOS)
LOGO = load_logo()
LX, LY = (W - LOGO.width) // 2, (H - LOGO.height) // 2
# emblem circle in logo.png pixel coords (measured from the source artwork): centre & radius
_s = LOGO_H / 891.0
RING_C = (LX + 395 * _s, LY + 344 * _s); RING_R = 356 * _s

def crop_zoom(img, z, cx, cy):
    cw, ch = img.width / z, img.height / z
    x0 = min(max(cx * img.width - cw / 2, 0), img.width - cw)
    y0 = min(max(cy * img.height - ch / 2, 0), img.height - ch)
    return np.asarray(img.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC)
                      ).astype(np.float32) / 255

def ffmpeg_writer(out, audio):
    return subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", audio,
                             "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
                             "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out],
                            stdin=subprocess.PIPE)

def grain(f, amt=0.006):
    return f + rng.normal(0, amt, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1).astype(np.float32)

# ================================================================= PART 4
D4 = 10.0
T_STOP = 9.0          # beat cuts out here (one second before the end)
def render4():
    hero = Image.open("lowangle.png").convert("RGB").resize((W, H), Image.LANCZOS)
    sky = Image.open("../part2/sky.png").convert("RGB").resize((W, H), Image.LANCZOS)
    ff = ffmpeg_writer("nahd_part4_low_angle.mp4", "audio4.wav")
    for i in range(int(D4 * FPS)):
        t = i / FPS
        if t < 5.0:
            # slow majestic push + tilt up from the figures toward the sky
            u = t / 5.0
            k = ease_io(u) * 0.6 + u * 0.4
            f = crop_zoom(hero, 1.32 - 0.12 * k, 0.44, 0.64 - 0.30 * k)
        else:
            f = None
        if t >= 4.2:
            # continue the tilt on the tree/sky shot toward the sun; cross-dissolve in
            u = (t - 4.2) / 4.0
            s = crop_zoom(sky, 1.15 + 0.9 * ease_io(u), 0.55, 0.42 - 0.30 * ease_io(u))
            mix = smooth((t - 4.2) / 0.8)
            f = s if f is None else f * (1 - mix) + s * mix
        # sun bloom builds and washes the frame to a clean bright white
        wash = smooth((t - 6.2) / 2.0)
        if wash > 0:
            g = np.exp(-(((xx - W * 0.55) ** 2 + (yy - H * 0.35) ** 2) / (2 * (300 + 900 * wash) ** 2)))
            f = f + g[..., None] * wash * 1.2
            f = f * (1 - wash) + clean_bg() * wash
        # light rays during the hero section
        if t < 6.5:
            ang = np.arctan2(yy - (-200), xx - W * 0.6)
            rays = (0.5 + 0.5 * np.sin(ang * 26 + t * 0.6)) ** 6
            fall = np.clip(1 - yy / (H * 1.1), 0, 1)
            f = f + (rays * fall * 0.10 * (1 - smooth((t - 5.5) / 1.0)))[..., None] * np.array([1, .9, .7], np.float32)
        # clean frame: a soft ring of light pre-draws the emblem circle where the logo will land
        if t >= 7.6:
            u = (t - 7.6) / 1.6
            sweep = ease_io(u) * 2 * math.pi
            ang = (np.arctan2(yy - RING_C[1], xx - RING_C[0]) + math.pi / 2) % (2 * math.pi)  # 0 at top
            ang = (2 * math.pi - ang) % (2 * math.pi)        # draw counter-clockwise (RTL feel)
            d = np.abs(np.sqrt((xx - RING_C[0]) ** 2 + (yy - RING_C[1]) ** 2) - RING_R)
            ring = np.exp(-(d / 3.0) ** 2) * (ang <= sweep)
            halo = np.exp(-(d / 30.0) ** 2) * (ang <= sweep) * 0.35
            col = np.array([0.11, 0.45, 0.47], np.float32)
            a = np.clip(ring + halo, 0, 1)[..., None] * smooth((t - 7.6) / 0.3)
            f = f * (1 - a * 0.9) + col * a * 0.9
            # soft centre glow
            cg = np.exp(-(((xx - RING_C[0]) ** 2 + (yy - RING_C[1]) ** 2) / (2 * 260 ** 2)))
            f = f + (cg * 0.05 * smooth((t - 8.0) / 1.0))[..., None] * np.array([0.3, 0.65, 0.85], np.float32)
        if t < 0.25: f = f * (t / 0.25)
        ff.stdin.write((np.clip(grain(f, 0.008 * (1 - wash) + 0.003), 0, 1) * 255).astype(np.uint8).tobytes())
        if i % 60 == 0: print(f"p4 frame {i}", file=sys.stderr, flush=True)
    ff.stdin.close(); ff.wait()

def music4():
    n = int(D4 * SR); t = np.arange(n) / SR; out = np.zeros(n, np.float32)
    def place(sig, t0, g=1.0):
        i0 = int(t0 * SR)
        if i0 >= n: return
        L = min(len(sig), n - i0); out[i0:i0 + L] += sig[:L] * g
    def kick(big=False):
        tt = np.arange(int(0.5 * SR)) / SR
        f = 42 + 100 * np.exp(-tt / 0.035)
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / (0.22 if big else 0.12))).astype(np.float32)
    def tom(f0):
        tt = np.arange(int(0.6 * SR)) / SR
        f = f0 * (1 + 0.5 * np.exp(-tt / 0.05))
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.25)).astype(np.float32)
    BEAT = 0.5
    # epic half-time drums + toms, building
    for bt in range(int(T_STOP / BEAT)):
        tb = bt * BEAT
        place(kick(big=(bt % 4 == 0)), tb, 0.8)
        if bt % 2 == 1:
            s = rng.normal(0, 1, int(0.3 * SR)).astype(np.float32)
            s = s - np.convolve(s, np.ones(5) / 5, "same")
            place(s * np.exp(-np.arange(len(s)) / (0.08 * SR)), tb, 0.35)
        if tb >= 5.0:
            place(tom(110 if bt % 2 else 82), tb + BEAT / 2, 0.35)
        hh = rng.normal(0, 1, 2400).astype(np.float32); hh -= np.convolve(hh, np.ones(3) / 3, "same")
        for q in range(4 if tb >= 6 else 2):
            place(hh * np.exp(-np.arange(2400) / 280), tb + q * BEAT / (4 if tb >= 6 else 2), 0.10)
    # rising string-like pad (detuned saws, opening filter) A minor -> F -> C -> G
    prog = [(0, 3, 7), (-4, 0, 3), (3, 7, 10), (-2, 2, 5), (0, 4, 7)]
    for k, ch in enumerate(prog):
        t0 = k * 2.0
        L = int(2.1 * SR); tt = np.arange(L) / SR
        s = sum(((tt * 220 * 2 ** (c / 12) * d) % 1.0) * 2 - 1 for c in ch for d in (1, 1.005, 0.995))
        win = max(3, int(40 - 30 * (k / 4)))
        s = np.convolve(s, np.ones(win) / win, "same")
        env = np.minimum(1, tt / 0.3) * np.minimum(1, (2.1 - tt) / 0.15)
        place((s * env / 9).astype(np.float32), t0, 0.25 + 0.06 * k)
    # riser
    idx = (t > 6.0) & (t < T_STOP)
    x = (t[idx] - 6.0) / (T_STOP - 6.0)
    nz = rng.normal(0, 1, idx.sum()).astype(np.float32)
    out[idx] += (nz - np.convolve(nz, np.ones(3) / 3, "same")) * x ** 2 * 0.22
    # HARD STOP: total silence from T_STOP (one second before the end)
    out[t >= T_STOP] = 0
    out *= np.clip(t / 0.2, 0, 1).astype(np.float32)
    peak = np.max(np.abs(out)); out = np.tanh(out / peak * 1.5) * 0.88
    out[t >= T_STOP] = 0
    write_wav("audio4.wav", out)

# ================================================================= PART 5
D5 = 8.0
T_TONE = 0.7
def render5():
    ff = ffmpeg_writer("nahd_part5_logo.mp4", "audio5.wav")
    base = clean_bg()
    # soft contact shadow under the logo for depth
    sh = Image.new("L", (W, H), 0)
    sh.paste(LOGO.getchannel("A").point(lambda v: int(v * 0.22)), (LX + 8, LY + 14))
    sh = np.asarray(sh.filter(ImageFilter.GaussianBlur(18))).astype(np.float32)[..., None] / 255
    for i in range(int(D5 * FPS)):
        t = i / FPS
        k = ease_out(t / 0.7)                    # settle in, then completely still
        sc = 0.965 + 0.035 * k
        blur = 6 * (1 - k)
        lg = LOGO
        if sc < 0.9999:
            lg = lg.resize((int(LOGO.width * sc), int(LOGO.height * sc)), Image.LANCZOS)
        if blur > 0.2:
            lg = lg.filter(ImageFilter.GaussianBlur(blur))
        frame = Image.fromarray((np.clip(base * (1 - sh * k), 0, 1) * 255).astype(np.uint8)).convert("RGBA")
        a = lg.getchannel("A").point(lambda v: int(v * k)); lg = lg.copy(); lg.putalpha(a)
        frame.alpha_composite(lg, (int(RING_C[0] - (RING_C[0] - LX) * sc),
                                   int(RING_C[1] - (RING_C[1] - LY) * sc)))
        f = np.asarray(frame.convert("RGB")).astype(np.float32) / 255
        # the light ring from part 4 fades into the emblem
        ring_a = 1 - smooth(t / 0.6)
        if ring_a > 0:
            d = np.abs(np.sqrt((xx - RING_C[0]) ** 2 + (yy - RING_C[1]) ** 2) - RING_R)
            a2 = (np.exp(-(d / 3.0) ** 2) + 0.35 * np.exp(-(d / 30.0) ** 2))[..., None] * ring_a
            f = f * (1 - a2 * 0.9) + np.array([0.11, 0.45, 0.47], np.float32) * a2 * 0.9
        # one gentle glint across the logo with the closing tone
        if T_TONE <= t <= T_TONE + 1.0:
            u = (t - T_TONE) / 1.0
            pos = -0.2 + 1.4 * u
            band = np.exp(-(((xx / W) * 0.7 + (yy / H) * 0.4 - pos) / 0.035) ** 2)
            f = f + (band * 0.18)[..., None]
        ff.stdin.write((np.clip(f, 0, 1) * 255).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait()

def music5():
    n = int(D5 * SR); t = np.arange(n) / SR; out = np.zeros(n, np.float32)
    # short rhythmic silence, then one clean closing tone (A major bell chord + soft sub)
    x = t - T_TONE
    on = x >= 0
    env = np.where(on, np.minimum(1, x / 0.004) * np.exp(-x / 1.6), 0)
    for f, a in [(440, 1.0), (554.37, 0.55), (659.25, 0.5), (880, 0.35), (1318.5, 0.12)]:
        out += (a * np.sin(2 * np.pi * f * x) * env).astype(np.float32)
    out += (0.5 * np.sin(2 * np.pi * 110 * x) * np.where(on, np.minimum(1, x / 0.02) * np.exp(-x / 1.2), 0)).astype(np.float32)
    out *= np.clip((D5 - t) / 0.5, 0, 1).astype(np.float32)
    out = out / np.max(np.abs(out)) * 0.8
    out[t < T_TONE] = 0
    write_wav("audio5.wav", out)

def write_wav(path, mono):
    st = np.stack([mono, mono], 1)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    which = sys.argv[1:] or ["4", "5"]
    if "4" in which: music4(); render4()
    if "5" in which: music5(); render5()
