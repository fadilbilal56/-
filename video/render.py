"""Render 11s clip: newspaper close-up -> glowing letters blink open -> snap zoom to surprised face."""
import subprocess, wave, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1920, 1080, 30, 11.0
N = int(FPS * DUR)
TEXT = "نَهْض الجزيرة"
FONT_MAIN = "fonts/Amiri-Bold.ttf"
rng = np.random.default_rng(7)

def smooth(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

def ease_out(x):
    x = np.clip(x, 0, 1); return 1 - (1 - x) ** 3

# ---------------- newspaper page (larger than frame for push-in) ----------------
PW, PH = int(W * 1.3), int(H * 1.3)
def make_page():
    base = np.full((PH, PW, 3), [214, 206, 192], np.float32)
    # paper fibre noise at several scales
    for s, a in [(1, 6), (4, 5), (16, 4)]:
        n = rng.normal(0, 1, (PH // s + 1, PW // s + 1)).astype(np.float32)
        n = np.array(Image.fromarray(n).resize((PW, PH), Image.BICUBIC))
        base += n[..., None] * a
    page = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(page)
    small = ImageFont.truetype(FONT_MAIN, 30)
    filler = "في هذا العدد تقارير وأخبار من الجزيرة والسودان عن الزراعة والتعليم والصحة والمجتمع والاقتصاد"
    cols = 5; cw = PW // cols
    for c in range(cols):
        x1 = PW - c * cw - 40
        d.line([(x1 - cw + 60, 60), (x1 - cw + 60, PH - 60)], fill=(170, 165, 158), width=2)
        y = 80
        while y < PH - 80:
            d.text((x1, y), filler, font=small, fill=(150, 143, 132), anchor="ra", direction="rtl")
            y += 46
    # top masthead rule
    d.rectangle([40, 30, PW - 40, 36], fill=(60, 58, 55))
    # very close camera -> shallow focus: blur the newsprint
    page = page.filter(ImageFilter.GaussianBlur(4))
    return np.asarray(page).astype(np.float32) / 255.0

# ---------------- glowing text layer ----------------
def make_text_layers():
    big = ImageFont.truetype(FONT_MAIN, 200)
    tmp = Image.new("L", (W * 2, H * 2), 0)
    ImageDraw.Draw(tmp).text((W // 2, H // 2), TEXT, font=big, fill=255,
                              direction="rtl", language="ar")
    bx = tmp.getbbox()
    ink = tmp.crop(bx)
    m = Image.new("L", (W, H), 0)
    m.paste(ink, ((W - ink.width) // 2, TEXT_CY - ink.height // 2))
    core = np.asarray(m).astype(np.float32) / 255
    g1 = np.asarray(m.filter(ImageFilter.GaussianBlur(12))).astype(np.float32) / 255
    g2 = np.asarray(m.filter(ImageFilter.GaussianBlur(45))).astype(np.float32) / 255
    g3 = np.asarray(m.resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(20))
                    .resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    return core, g1, g2, g3

# ---------------- logo emblem layer ----------------
TEXT_CY = 800
def make_emblem():
    logo = Image.open("logo.png").convert("RGBA")
    emb = logo.crop((0, 0, logo.width, 707))          # emblem only, without the logo's text
    eh = 500; ew = int(emb.width * eh / emb.height)
    emb = emb.resize((ew, eh), Image.LANCZOS)
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.paste(emb, ((W - ew) // 2, 70), emb)
    arr = np.asarray(canvas).astype(np.float32) / 255
    col, a = arr[..., :3], arr[..., 3]
    prem = Image.fromarray((col * a[..., None] * 255).astype(np.uint8))
    bloom1 = np.asarray(prem.filter(ImageFilter.GaussianBlur(14))).astype(np.float32) / 255
    bloom2 = np.asarray(prem.resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(12))
                        .resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    return col, a, bloom1, bloom2

def make_logo_card(size=270):
    logo = Image.open("logo.png").convert("RGBA")
    pad = 22
    lw = size - 2 * pad; lh = int(logo.height * lw / logo.width)
    logo = logo.resize((lw, lh), Image.LANCZOS)
    card = Image.new("RGBA", (size, lh + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle([0, 0, card.width - 1, card.height - 1], 26,
                                           fill=(250, 248, 243, 235))
    card.alpha_composite(logo, (pad, pad))
    return card

# eyelid-shaped mask: ellipse with vertical opening o (0..1)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def lid_mask(o):
    if o <= 0: return np.zeros((H, W), np.float32)
    a = W * 0.62; b = max(1.0, H * 0.55 * o)
    r = ((xx - W / 2) / a) ** 2 + ((yy - H / 2) / b) ** 2
    return np.clip((1.0 - r) * 6, 0, 1)

def eye_open(t):
    """Blink timeline (seconds): sudden open, quick blink, open, hold."""
    keys = [(0.0, 0), (1.0, 0), (1.15, 1.0), (1.55, 1.0), (1.63, 0.05), (1.75, 0.05),
            (1.90, 1.0), (11, 1.0)]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            return v0 + (v1 - v0) * smooth((t - t0) / max(t1 - t0, 1e-6))
    return 1.0

def resample(img, scale, cx, cy):
    """Crop around (cx,cy) of img with zoom scale and resize to W,H."""
    h, w = img.shape[:2]
    cw, ch = W / scale, H / scale
    x0, y0 = cx - cw / 2, cy - ch / 2
    pil = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    return np.asarray(pil.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch),
                                    Image.BICUBIC)).astype(np.float32) / 255

def main():
    page = make_page()
    core, g1, g2, g3 = make_text_layers()
    e_col, e_a, e_b1, e_b2 = make_emblem()
    card = make_logo_card()
    face = Image.open("face.png").convert("RGB").resize((W, H), Image.LANCZOS)
    face = np.asarray(face).astype(np.float32) / 255
    eye_cx, eye_cy = 982, 345
    glow_col = np.array([0.29, 0.64, 0.84], np.float32)   # brand sky-blue light (logo tree)
    teal_col = np.array([0.11, 0.45, 0.47], np.float32)   # brand teal
    core_col = np.array([0.88, 0.98, 1.0], np.float32)
    face_glow = np.array([1.0, 0.75, 0.40], np.float32)   # warm page light on the face

    T_SNAP = 6.5          # start of snap zoom into the letters
    T_CUT = 6.8           # cut to face

    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "audio.wav",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                           "nahd_aljazeera_intro.mp4"], stdin=subprocess.PIPE)
    prev = None
    for i in range(N):
        t = i / FPS
        if t < T_CUT:
            # --- page scene ---
            push = 1.0 + 0.04 * t / T_CUT
            snap = 0.0
            if t >= T_SNAP:
                snap = ease_out((t - T_SNAP) / (T_CUT - T_SNAP))
            frame = resample(page, push, PW / 2 + 8 * math.sin(t * 0.7), PH / 2)
            o = eye_open(t)
            lid = lid_mask(o)
            flick = 1 + 0.06 * math.sin(t * 23) * math.sin(t * 7.3)
            pulse = 0.85 + 0.15 * math.sin(max(0, t - 1.9) * 2.4)
            inten = (1.0 if o > 0 else 0) * flick * pulse
            # flash spike when the eye first opens / reopens
            inten *= 1 + 1.2 * math.exp(-((t - 1.15) / 0.06) ** 2) + 0.8 * math.exp(-((t - 1.9) / 0.06) ** 2)
            tz = 1 + 2.2 * snap
            c, a1, a2, a3 = core, g1, g2, g3
            light = (a3 * 0.9 + a2 * 1.1) * inten * lid
            # darken page slightly where text sits so light reads (ink burn) then add emissive glow
            frame = frame * (1 - 0.35 * min(1, o * 1.5))  # page dims as the light takes over
            frame = frame * (1 - 0.6 * (a2 * lid)[..., None] * min(1, inten))
            frame = frame * (1 - 0.5 * (e_b2.mean(2) * 3 * lid)[..., None].clip(0, 1) * min(1, inten))
            frame = 1 - (1 - frame) * (1 - np.clip((a1 * 1.3 * inten * lid)[..., None] * glow_col, 0, 1))
            # emblem: its own brand colours lit from within, plus coloured bloom
            ea = (e_a * lid * min(1.0, inten))[..., None]
            frame = frame * (1 - ea) + np.clip(e_col * 1.1 + 0.03, 0, 1) * ea
            frame = frame + (e_b1 * 0.35 + e_b2 * 1.1) * (lid * inten)[..., None]
            frame = frame + (c * lid * min(1.2, inten))[..., None] * core_col * 0.9
            frame = frame + light[..., None] * (glow_col * 0.45 + teal_col * 0.25)
            # vignette
            vig = 1 - 0.28 * (((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)
            frame = frame * vig[..., None]
            if tz > 1.001:   # snap zoom into the words
                frame = resample(frame, tz, W / 2, TEXT_CY)
            if t < 0.5:
                frame *= smooth(t / 0.5)
            if t > T_CUT - 0.07:  # white flash into the cut
                frame = frame + (t - (T_CUT - 0.07)) / 0.07
        else:
            # --- face scene: snap zoom (fast punch-in with tiny overshoot), then slow push ---
            u = t - T_CUT
            k = ease_out(u / 0.16)
            over = 0.05 * math.sin(min(u / 0.35, 1) * math.pi) * (u < 0.35)
            scale = 1.0 + 0.32 * k + over + 0.015 * u
            cx = W / 2 + (eye_cx - W / 2) * k
            cy = H / 2 + (eye_cy + 90 - H / 2) * k
            frame = resample(face, scale, cx, cy)
            # flickering page glow from below
            glow = np.clip((yy - H * 0.35) / (H * 0.65), 0, 1) ** 1.5
            fl = 0.10 + 0.05 * math.sin(u * 19) * math.sin(u * 5.1)
            frame = frame + (glow * fl)[..., None] * face_glow
            # white flash decaying after cut
            frame = frame + max(0, 1 - u / 0.12)
            # tiny camera shake on impact
            if u < 0.3:
                sh = int(6 * (1 - u / 0.3) * math.sin(u * 90))
                frame = np.roll(frame, sh, axis=1)
            T_LOGO = 8.4
            if t >= T_LOGO:
                k2 = ease_out((t - T_LOGO) / 0.45)
                cw_ = int(card.width * (0.85 + 0.15 * k2)); ch_ = int(card.height * (0.85 + 0.15 * k2))
                cimg = np.asarray(card.resize((cw_, ch_), Image.LANCZOS)).astype(np.float32) / 255
                x0 = W - 50 - cw_; y0 = H - 50 - ch_ + int(20 * (1 - k2))
                ca = cimg[..., 3:4] * k2
                frame[y0:y0 + ch_, x0:x0 + cw_] = frame[y0:y0 + ch_, x0:x0 + cw_] * (1 - ca) + cimg[..., :3] * ca
            if t > DUR - 0.5:
                frame *= smooth((DUR - t) / 0.5)
        # motion blur during the snaps: blend with previous frame
        if prev is not None and (T_SNAP <= t < T_CUT + 0.07):
            frame = 0.6 * frame + 0.4 * prev
        prev = frame
        # film grain
        frame = frame + rng.normal(0, 0.012, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1).astype(np.float32)
        ff.stdin.write((np.clip(frame, 0, 1) * 255).astype(np.uint8).tobytes())
        if i % 30 == 0:
            print(f"frame {i}/{N}", file=sys.stderr, flush=True)
    ff.stdin.close(); ff.wait()

# ---------------- audio ----------------
def make_audio():
    sr = 48000; n = int(sr * DUR); t = np.arange(n) / sr
    out = np.zeros(n, np.float32)
    # room tone + soft paper rustle
    noise = rng.normal(0, 1, n).astype(np.float32)
    lp = np.convolve(noise, np.ones(200) / 200, "same")
    out += lp * 0.05
    def env(t0, a, d):
        x = t - t0
        return np.where(x < 0, 0, np.where(x < a, x / a, np.exp(-(x - a) / d))).astype(np.float32)
    # magical shimmer when letters blink open (bell partials)
    for t0, g in [(1.0, 0.35), (1.85, 0.28)]:
        for f, amp in [(880, 1), (1320, .6), (1760, .4), (2640, .25), (3520, .15)]:
            out += g * amp * np.sin(2 * np.pi * f * t) * env(t0, 0.01, 0.9) * 0.25
    # low hum while the page glows
    hum = np.sin(2 * np.pi * 110 * t) * 0.5 + np.sin(2 * np.pi * 165 * t) * 0.3
    out += hum * smooth((t - 1.0) / 1.5) * (1 - smooth((t - 6.4) / 0.4)) * 0.05
    # whoosh (rising band noise) into snap zoom
    s0, s1 = 6.3, 6.85
    w = np.zeros(n, np.float32)
    idx = (t >= s0) & (t <= s1)
    seg = noise[idx]
    for k in (3, 9, 25):
        seg = seg - np.convolve(seg, np.ones(k) / k, "same") * 0.5
    shape = np.sin(np.pi * (t[idx] - s0) / (s1 - s0)) ** 2
    w[idx] = seg * shape
    out += w * 0.35
    # attention "turn" cue at the cut: soft tick + short rising tone
    tc = 6.8
    x = t - tc
    tick = np.where(x >= 0, np.exp(-x / 0.008), 0) * noise * 0.6
    tone = np.where(x >= 0, np.sin(2 * np.pi * (600 * x + 900 * x * x) ) * np.exp(-x / 0.12), 0)
    out += (tick + tone * 0.35).astype(np.float32)
    # gentle low thump for impact
    out += np.where(x >= 0, np.sin(2 * np.pi * 70 * x) * np.exp(-x / 0.1), 0) * 0.4
    # soft chime as the logo card appears
    for f, amp in [(1046, 1), (1568, .5), (2093, .3)]:
        out += 0.12 * amp * np.sin(2 * np.pi * f * t) * env(8.4, 0.01, 0.7)
    # fade out
    out *= 1 - smooth((t - (DUR - 0.6)) / 0.6)
    out = out / np.max(np.abs(out)) * 0.85
    st = np.stack([out, out], 1)
    with wave.open("audio.wav", "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes((st * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    make_audio()
    main()
