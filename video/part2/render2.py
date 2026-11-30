"""Part 2 (00:11-00:25, 14 s): beat-synced jump-cut montage + sharp kinetic Arabic titles + synth beat."""
import subprocess, wave, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
DUR = 14.0
N = int(FPS * DUR)
BPM = 120.0
BEAT = 60.0 / BPM            # 0.5 s
FONT = "../fonts/ReemKufi-Bold.ttf"
TEAL = (29, 115, 120)
SKY = (74, 163, 214)
rng = np.random.default_rng(11)

def smooth(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def ease_out(x):
    x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3

# ---------------------------------------------------------------- shots
IMG = {k: Image.open(f"{k}.png").convert("RGB").resize((W, H), Image.LANCZOS)
       for k in ["keys", "street", "people", "canal", "aerial", "cotton", "sky"]}

# Edit decision list, in beats: (start_beat, length_beats, kind, payload)
#  kind "shot": payload = (image, zoom0, zoom1, (cx0,cy0), (cx1,cy1))  normalized centres
#  kind "card": payload = (lines, style)
EDL = [
    (0.0, 0.5, "shot", ("keys",   1.10, 1.22, (0.33, 0.50), (0.35, 0.50))),
    (0.5, 0.5, "shot", ("keys",   1.45, 1.55, (0.29, 0.55), (0.31, 0.55))),   # jump cut tighter
    (1.0, 0.5, "shot", ("street", 1.08, 1.18, (.40, .50), (.55, .50))),
    (1.5, 0.5, "shot", ("street", 1.35, 1.45, (.62, .52), (.70, .52))),   # jump cut
    (2.0, 1.5, "card", (["رندا الطيب", "عبد المحمود"], "black")),
    (3.5, 0.5, "shot", ("people", 1.06, 1.16, (.50, .45), (.50, .42))),
    (4.0, 0.5, "shot", ("people", 1.40, 1.48, (.42, .40), (.46, .40))),
    (4.5, 0.5, "shot", ("keys",   1.70, 1.80, (0.33, 0.53), (0.36, 0.53))),
    (5.0, 1.0, "card", (["تؤسس"], "teal")),
    (6.0, 0.5, "shot", ("canal",  1.08, 1.20, (.50, .55), (.50, .50))),
    (6.5, 0.5, "shot", ("cotton", 1.10, 1.22, (.55, .50), (.48, .50))),
    (7.0, 1.0, "card", (["لمشروع"], "black")),
    (8.0, 0.5, "shot", ("aerial", 1.05, 1.15, (.50, .50), (.50, .46))),
    (8.5, 0.25, "shot", ("aerial", 1.45, 1.50, (.45, .45), (.46, .44))),
    (8.75, 0.25, "shot", ("street", 1.60, 1.65, (.55, .50), (.57, .50))),
    (9.0, 0.5, "shot", ("people", 1.75, 1.85, (.50, .38), (.52, .38))),
    (9.5, 0.5, "shot", ("canal",  1.45, 1.55, (.50, .60), (.50, .55))),
    (10.0, 1.5, "card", (["يشق", "عنان السماء"], "sky")),
    (11.5, 0.5, "shot", ("cotton", 1.50, 1.60, (.45, .55), (.43, .55))),
    (12.0, 0.5, "shot", ("aerial", 1.20, 1.30, (.55, .50), (.50, .48))),
    (12.5, 0.5, "shot", ("keys",   1.30, 1.40, (0.38, 0.50), (0.35, 0.50))),
    (13.0, 0.5, "shot", ("street", 1.15, 1.25, (.45, .50), (.55, .50))),
    (13.5, 0.5, "shot", ("people", 1.20, 1.30, (.60, .42), (.58, .42))),
    (14.0, 0.5, "shot", ("canal",  1.15, 1.30, (.50, .58), (.50, .52))),
    (14.5, 0.25, "shot", ("cotton", 1.25, 1.30, (.50, .50), (.52, .50))),
    (14.75, 0.25, "shot", ("cotton", 1.70, 1.75, (.55, .50), (.56, .50))),
    (15.0, 0.5, "shot", ("aerial", 1.35, 1.45, (.48, .52), (.52, .50))),
    (15.5, 0.5, "shot", ("people", 1.55, 1.65, (.35, .40), (.38, .40))),
    (16.0, 0.5, "shot", ("street", 1.85, 1.95, (.50, .52), (.52, .52))),
    (16.5, 0.5, "shot", ("keys",   2.00, 2.10, (0.31, 0.53), (0.33, 0.53))),
    (17.0, 0.5, "shot", ("canal",  1.80, 1.90, (.50, .62), (.50, .58))),
    (17.5, 0.25, "shot", ("aerial", 1.70, 1.75, (.50, .50), (.50, .49))),
    (17.75, 0.25, "shot", ("aerial", 2.10, 2.15, (.50, .50), (.50, .49))),
    (18.0, 1.0, "shot", ("sky",    1.45, 1.20, (.50, .75), (.50, .55))),
    (19.0, 1.0, "shot", ("aerial", 1.30, 1.15, (.50, .55), (.50, .50))),
    # finale: rise up to the sky with the full phrase on screen
    (20.0, 8.0, "final", None),
]
FINAL_T = 20.0 * BEAT   # 10.0 s
# finale runs from beat 20 (10 s) to the end; FINAL_SHOTS are timed relative to it.
FINAL_SHOTS = [  # (start_s rel. to finale, img, zoom0, zoom1, c0, c1)
    (0.0, "sky",    1.30, 1.12, (.50, .70), (.50, .50)),
    (1.0, "aerial", 1.25, 1.10, (.50, .55), (.50, .50)),
    (2.0, "sky",    1.20, 1.05, (.50, .62), (.50, .45)),
    (3.0, "aerial", 1.15, 1.02, (.50, .50), (.50, .50)),
]

def crop_zoom(img, z, cx, cy):
    cw, ch = W / z, H / z
    x0 = min(max(cx * W - cw / 2, 0), W - cw); y0 = min(max(cy * H - ch / 2, 0), H - ch)
    return img.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)

def grade(im, punch=1.0):
    a = np.asarray(im).astype(np.float32) / 255
    a = np.clip((a - 0.5) * (1.12 * punch) + 0.5, 0, 1)          # contrast
    lum = a.mean(2, keepdims=True)
    a = np.clip(lum + (a - lum) * 1.15, 0, 1)                      # saturation
    a[..., 2] = np.clip(a[..., 2] * 1.03, 0, 1); a[..., 0] *= 0.99 # slight teal bias
    return a

def shot_frame(name, z0, z1, c0, c1, u, shake=1.0):
    k = ease_out(u)
    z = z0 + (z1 - z0) * k
    cx = c0[0] + (c1[0] - c0[0]) * k; cy = c0[1] + (c1[1] - c0[1]) * k
    # handheld micro shake
    cx += shake * 0.004 * math.sin(u * 37 + z * 9); cy += shake * 0.004 * math.cos(u * 29 + z * 5)
    return grade(crop_zoom(IMG[name], z, cx, cy))

# ---------------------------------------------------------------- typography
def text_img(txt, size, color=(255, 255, 255)):
    f = ImageFont.truetype(FONT, size)
    tmp = Image.new("L", (W * 2, 900), 0)
    ImageDraw.Draw(tmp).text((50, 100), txt, font=f, fill=255, direction="rtl", language="ar")
    m = tmp.crop(tmp.getbbox())
    return m

def card_frame(lines, style, u, dur_s):
    """Hard-cut kinetic title card. u = seconds since card start."""
    if style == "black":
        bg = np.zeros((H, W, 3), np.float32) + 0.02
    elif style == "teal":
        bg = np.zeros((H, W, 3), np.float32) + np.array(TEAL, np.float32) / 255 * 0.9
    else:  # sky: text over the sky image, darkened
        bg = shot_frame("sky", 1.15, 1.25, (.5, .6), (.5, .5), u / dur_s) * 0.55
    frame = Image.fromarray((np.clip(bg, 0, 1) * 255).astype(np.uint8))
    size = 230 if len(lines) == 1 else 200
    masks = [text_img(l, size) for l in lines]
    gap = 40
    total_h = sum(m.height for m in masks) + gap * (len(masks) - 1)
    y = (H - total_h) // 2
    d = ImageDraw.Draw(frame)
    for li, m in enumerate(masks):
        # each line slams in 2 frames apart: scale 1.25 -> 1.0 in 4 frames
        lu = u - li * 0.12
        if lu < 0:
            y += m.height + gap; continue
        s = 1.0 + 0.25 * (1 - ease_out(lu / 0.13))
        mm = m.resize((int(m.width * s), int(m.height * s)), Image.BILINEAR)
        x = (W - mm.width) // 2; yy = y + (m.height - mm.height) // 2
        # sharp accent bar (brand sky-blue) on the right edge of first line, RTL reading start
        if li == 0:
            bw = int(min(1, lu / 0.15) * (m.width + 120))
            d.rectangle([W // 2 + m.width // 2 + 60 - bw, y + m.height + 18,
                         W // 2 + m.width // 2 + 60, y + m.height + 30], fill=SKY)
        # chromatic split on impact
        off = int(14 * max(0, 1 - lu / 0.1))
        if off:
            frame.paste((255, 40, 60), (x - off, yy), mm)
            frame.paste((40, 220, 255), (x + off, yy), mm)
        frame.paste((255, 255, 255), (x, yy), mm)
        y += m.height + gap
    a = np.asarray(frame).astype(np.float32) / 255
    return a

FINAL_LINES = ["رندا الطيب عبد المحمود", "تؤسس لمشروع يشق عنان السماء"]
FINAL_MASKS = None

def final_frame(u):
    """Finale: fast jump cuts between sky and the scheme, full phrase locked on screen."""
    global FINAL_MASKS
    if FINAL_MASKS is None:
        FINAL_MASKS = [text_img(FINAL_LINES[0], 120), text_img(FINAL_LINES[1], 112)]
    cur = FINAL_SHOTS[0]
    for s in FINAL_SHOTS:
        if u >= s[0]: cur = s
    idx = FINAL_SHOTS.index(cur)
    end = FINAL_SHOTS[idx + 1][0] if idx + 1 < len(FINAL_SHOTS) else (DUR - FINAL_T)
    lu = (u - cur[0]) / (end - cur[0])
    base = shot_frame(cur[1], cur[2], cur[3], cur[4], cur[5], lu, shake=0.6)
    # dark gradient at bottom for title legibility
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    base = base * (1 - 0.65 * np.clip((g - 0.45) / 0.55, 0, 1))
    frame = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(frame)
    m1, m2 = FINAL_MASKS
    y1 = H - 330
    # line 1 slams in at u=0, line 2 at u=0.5 (on the beat)
    for li, (m, y, t0) in enumerate([(m1, y1, 0.0), (m2, y1 + m1.height + 40, 0.5)]):
        lu2 = u - t0
        if lu2 < 0: continue
        s = 1.0 + 0.2 * (1 - ease_out(lu2 / 0.13))
        mm = m.resize((int(m.width * s), int(m.height * s)), Image.BILINEAR)
        x = (W - mm.width) // 2; yy = y + (m.height - mm.height) // 2
        off = int(10 * max(0, 1 - lu2 / 0.1))
        if off:
            frame.paste((255, 40, 60), (x - off, yy), mm); frame.paste((40, 220, 255), (x + off, yy), mm)
        frame.paste((255, 255, 255), (x, yy), mm)
        if li == 0:
            bw = int(min(1, lu2 / 0.2) * (m1.width + 80))
            cx = W // 2 + m1.width // 2 + 40
            d.rectangle([cx - bw, y1 + m1.height + 12, cx, y1 + m1.height + 20], fill=SKY)
    a = np.asarray(frame).astype(np.float32) / 255
    if u > (DUR - FINAL_T) - 0.35:   # end on a quick fade to black (hands over to part 3)
        a *= smooth(((DUR - FINAL_T) - u) / 0.35)
    return a

# ---------------------------------------------------------------- render
def render():
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "audio2.wav",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                           "nahd_part2_jumpcut.mp4"], stdin=subprocess.PIPE)
    for i in range(N):
        t = i / FPS
        b = t / BEAT
        ev = EDL[0]
        for e in EDL:
            if b >= e[0]: ev = e
        start_s = ev[0] * BEAT; len_s = ev[1] * BEAT
        u = t - start_s
        if ev[2] == "shot":
            name, z0, z1, c0, c1 = ev[3]
            f = shot_frame(name, z0, z1, c0, c1, u / len_s)
        elif ev[2] == "card":
            f = card_frame(ev[3][0], ev[3][1], u, len_s)
        else:
            f = final_frame(u)
        # beat flash: brief exposure kick on every cut
        since_cut = u
        if since_cut < 2 / FPS and ev[2] != "card":
            f = np.clip(f * 1.25 + 0.06, 0, 1)
        # every beat: tiny zoom-pulse shake (kick drum)
        ph = (b % 1.0)
        if ph < 0.12 and ev[2] != "card":
            sh = int(8 * (1 - ph / 0.12))
            f = np.roll(f, sh if int(b) % 2 else -sh, axis=0)
        # vignette + grain
        f = f + rng.normal(0, 0.01, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1).astype(np.float32)
        if t < 0.08:
            f = f * (t / 0.08)
        ff.stdin.write((np.clip(f, 0, 1) * 255).astype(np.uint8).tobytes())
        if i % 60 == 0:
            print(f"frame {i}/{N}", file=sys.stderr, flush=True)
    ff.stdin.close(); ff.wait()

# ---------------------------------------------------------------- music (120 BPM, A minor)
def make_music():
    sr = 48000; n = int(sr * DUR); t = np.arange(n) / sr
    out = np.zeros(n, np.float32)
    noise = rng.normal(0, 1, n).astype(np.float32)
    def place(sig, t0, gain=1.0):
        i0 = int(t0 * sr)
        if i0 >= n: return
        L = min(len(sig), n - i0); out[i0:i0 + L] += sig[:L] * gain
    def kick():
        tt = np.arange(int(0.35 * sr)) / sr
        f = 50 + 110 * np.exp(-tt / 0.03)
        return (np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt / 0.12)).astype(np.float32)
    def clap():
        tt = np.arange(int(0.25 * sr)) / sr
        s = rng.normal(0, 1, len(tt)).astype(np.float32)
        s = s - np.convolve(s, np.ones(6) / 6, "same")
        e = np.exp(-tt / 0.06) * (1 + 0.6 * np.exp(-((tt - 0.012) / 0.003) ** 2))
        return (s * e).astype(np.float32)
    def hat(open_=False):
        tt = np.arange(int((0.18 if open_ else 0.05) * sr)) / sr
        s = rng.normal(0, 1, len(tt)).astype(np.float32)
        for k in (2, 3):
            s = s - np.convolve(s, np.ones(k) / k, "same")
        return (s * np.exp(-tt / (0.06 if open_ else 0.012))).astype(np.float32)
    def saw(freq, dur, decay=0.25):
        tt = np.arange(int(dur * sr)) / sr
        ph = (tt * freq) % 1.0
        s = (2 * ph - 1) + 0.5 * (2 * ((tt * freq * 1.006) % 1.0) - 1)
        s = np.convolve(s, np.ones(18) / 18, "same")     # soften
        return (s * np.exp(-tt / decay) * np.minimum(1, tt / 0.004)).astype(np.float32)
    A2 = 110.0
    bass_notes = [0, 0, 0, 0, 3, 3, 5, 5, -2, -2, -2, -2, 3, 3, 7, 5]   # semitones from A
    chords = [[0, 3, 7], [-4, 0, 3], [-2, 2, 5], [-5, -2, 2]]            # Am F G Em(ish)
    beats = int(DUR / BEAT)
    for bt in range(beats + 1):
        tb = bt * BEAT
        place(kick(), tb, 0.9)
        if 8.5 <= tb < 10.0:   # kick roll into the drop
            place(kick(), tb + BEAT / 2, 0.6)
        if bt % 2 == 1: place(clap(), tb, 0.45)
        for s in range(4):  # 16th hats
            place(hat(open_=(s == 2)), tb + s * BEAT / 4, 0.12 if s % 2 else 0.18)
        for s in range(2):  # 8th-note pulsing bass
            semi = bass_notes[(bt * 2 + s) % len(bass_notes)]
            place(saw(A2 / 2 * 2 ** (semi / 12), BEAT / 2, 0.12), tb + s * BEAT / 2, 0.28)
        # chord stabs on the off-beat
        ch = chords[(bt // 4) % 4]
        stab = sum(saw(A2 * 2 * 2 ** (c / 12), 0.2, 0.08) for c in ch) / 3
        place(stab, tb + BEAT / 2, 0.22)
        # bright arpeggio in second half
        if tb >= 6.0:
            for s in range(4):
                c = ch[s % 3] + (12 if s == 3 else 0)
                place(saw(A2 * 4 * 2 ** (c / 12), 0.1, 0.05), tb + s * BEAT / 4, 0.07)
    # title slams + noise riser into the finale drop at 10 s
    # extra snare roll + noise riser before each title slam
    for t_hit in (1.0, 2.5, 3.5, 5.0, 10.0):
        place(clap(), t_hit, 0.35)
    r0, r1 = 8.5, 10.0
    idx = (t >= r0) & (t < r1)
    x = (t[idx] - r0) / (r1 - r0)
    rs = noise[idx] - np.convolve(noise[idx], np.ones(4) / 4, "same")
    out[idx] += rs * x ** 2 * 0.25
    # impact boom at title slams
    for t_hit in (1.0, 2.5, 3.5, 5.0, 10.0):
        tt = np.arange(int(0.6 * sr)) / sr
        place((np.sin(2 * np.pi * 45 * tt) * np.exp(-tt / 0.25)).astype(np.float32), t_hit, 0.5)
    # sidechain-ish pump
    pump = 0.55 + 0.45 * np.minimum(1, ((t % BEAT) / 0.12))
    out *= pump.astype(np.float32)
    # end tail fade
    out *= np.clip((DUR - t) / 0.4, 0, 1).astype(np.float32)
    out = np.tanh(out / np.max(np.abs(out)) * 1.6) * 0.89
    st = np.stack([out, out], 1)
    with wave.open("audio2.wav", "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes((st * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    make_music()
    render()
