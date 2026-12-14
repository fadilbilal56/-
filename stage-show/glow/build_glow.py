#!/usr/bin/env python3
"""Glow Shorts render of echopro-demo.mp4: phone mockup, 3D drift, glow captions, light SFX (no music)."""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SRC = ROOT / "echopro-demo.mp4"
OUT = ROOT / "echopro-demo-glow.mp4"
FONTS = ROOT / "fonts"
DUR = 17.0

# ---------- phone frame (canvas 900x1450, phone 746x1292, screen 702x1248) ----------
CW, CH = 900, 1450
PX, PY, PW, PH, PR = 77, 79, 746, 1292, 84
SX, SY, SW, SH, SR = 99, 101, 702, 1248, 62

def rr(draw, box, r, fill):
    draw.rounded_rectangle(box, radius=r, fill=fill)

shadow = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
rr(ImageDraw.Draw(shadow), (PX + 10, PY + 34, PX + PW - 10, PY + PH + 24), PR, (0, 0, 0, 170))
shadow = shadow.filter(ImageFilter.GaussianBlur(32))
shadow.save(HERE / "shadow.png")

bezel = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
d = ImageDraw.Draw(bezel)
rr(d, (PX, PY, PX + PW, PY + PH), PR, (55, 65, 81, 255))            # edge highlight
rr(d, (PX + 3, PY + 3, PX + PW - 3, PY + PH - 3), PR - 3, (17, 24, 39, 255))
hole = Image.new("L", (CW, CH), 0)
rr(ImageDraw.Draw(hole), (SX, SY, SX + SW, SY + SH), SR, 255)
bezel.putalpha(Image.composite(Image.new("L", (CW, CH), 0), bezel.getchannel("A"), hole))
d = ImageDraw.Draw(bezel)
rr(d, (CW // 2 - 90, SY + 14, CW // 2 + 90, SY + 46), 16, (10, 12, 20, 255))  # notch
bezel.save(HERE / "bezel.png")

# ---------- captions (no speech: words spread evenly over each line window) ----------
lines = [
    (2.3, 4.1, "قائمة فحوصات اليوم"),
    (4.4, 6.4, "الأرقام تتحدّث تلقائياً"),
    (6.6, 8.7, "كل فحص في مكانه"),
    (9.0, 10.6, "ضغطة واحدة فقط"),
    (10.7, 12.6, "وكل التقارير معتمدة"),
    (13.6, 15.0, "إيكو برو"),
    (15.1, 16.95, "جرّبه مجاناً"),
]
words = []
for s, e, text in lines:
    ws = text.split()
    step = (e - s) / len(ws)
    for i, w in enumerate(ws):
        words.append({"w": w, "start": round(s + i * step, 3), "end": round(s + (i + 1) * step, 3), "line": text})
(HERE / "words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1))

def ts(t):
    h, m = int(t // 3600), int(t % 3600 // 60)
    return f"{h}:{m:02d}:{t % 60:05.2f}"

ACTIVE = r"{\c&HEED322&\3c&HEED322&\3a&H90&\bord6\blur10\fscx100\fscy100\t(0,80,\fscx112\fscy112)\t(80,160,\fscx106\fscy106)}"
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "",
       "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: Cap,Tajawal ExtraBold,72,&H00FFFFFF,&H00FFFFFF,&H003A1F0B,&H00000000,1,0,0,0,100,100,0,0,1,4,0,2,60,60,350,1",
       "Style: Tag,Tajawal Bold,32,&H30FFFFFF,&H00FFFFFF,&H003A1F0B,&H00000000,1,0,0,0,100,100,0,0,1,2,0,8,40,40,48,1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for s, e, text in lines:
    ws = [w for w in words if w["line"] == text]
    for k, cur in enumerate(ws):
        parts = [(ACTIVE + w["w"] + r"{\r}") if j == k else w["w"] for j, w in enumerate(ws)]
        ass.append(f"Dialogue: 0,{ts(cur['start'])},{ts(cur['end'])},Cap,,0,0,0,,{' '.join(parts)}")
ass.append(f"Dialogue: 0,{ts(DUR - 2)},{ts(DUR)},Tag,,0,0,0,,{{\\fad(300,0)}}Cardiology Simplified with Dr. Elfadil")
(HERE / "captions.ass").write_text("\n".join(ass) + "\n", encoding="utf-8")

# ---------- SFX (generated, no music) ----------
whoosh = "anoisesrc=d=0.45:c=pink:a=0.6,highpass=f=300,lowpass=f=3500,afade=t=in:d=0.18,afade=t=out:st=0.22:d=0.23,volume=0.35"
pop = "sine=f=880:d=0.07,afade=t=out:st=0.02:d=0.05,volume=0.25"
sfx = [("w", 0.0), ("w", 2.0), ("p", 4.4), ("p", 10.15), ("w", 13.1), ("p", 13.7)]

# ---------- filter graph ----------
persp = "perspective=x0=0:y0='25*sin(2*PI*on/180)':x1=W:y1='-25*sin(2*PI*on/180)':x2=0:y2='H-25*sin(2*PI*on/180)':x3=W:y3='H+25*sin(2*PI*on/180)':interpolation=linear:eval=frame"
zoom = ("zoompan=z='if(lt(on,18),1+0.0576*on/18,1.04+0.03*sin(2*PI*on/180))'"
        ":x='iw/2-(iw/zoom/2)+20*sin(2*PI*on/240)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30")
v = [
    "[0:v]fps=30,split=2[va][vb]",
    "[va]scale=1080:1920,boxblur=40:4,eq=brightness=-0.3:saturation=0.6[blur]",
    f"color=c=0x0B1F3A@0.7:s=1080x1920:r=30:d={DUR},format=rgba[navy]",
    "[blur][navy]overlay=shortest=1,vignette=PI/4[bg]",
    f"[vb]scale={SW}:{SH},setsar=1[vid]",
    "[1:v][vid]overlay=99:101:shortest=1[s1]",
    "[s1][2:v]overlay=0:0,format=yuva444p," + persp +
    ",rotate=a='0.05*sin(2*PI*t/5)':c=none:ow=rotw(0.06):oh=roth(0.06)[phone]",
    "[bg][phone]overlay=x=(W-w)/2:y=71-(h-1450)/2:shortest=1,format=yuv420p," + zoom +
    f",ass='{HERE / 'captions.ass'}':fontsdir='{FONTS}':shaping=complex[vout]",
]
a, labels = [], []
for i, (kind, t) in enumerate(sfx):
    ms = int(t * 1000)
    a.append(f"{whoosh if kind == 'w' else pop},adelay={ms}|{ms}[s{i}]")
    labels.append(f"[s{i}]")
a.append(f"anullsrc=r=48000:cl=stereo:d={DUR}[base]")
a.append(f"[base]{''.join(labels)}amix=inputs={len(sfx) + 1}:normalize=0:duration=first,atrim=0:{DUR},volume=18dB,alimiter=limit=0.5[aout]")

cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
       "-i", str(SRC), "-loop", "1", "-i", str(HERE / "shadow.png"), "-loop", "1", "-i", str(HERE / "bezel.png"),
       "-filter_complex", ";".join(v + a), "-map", "[vout]", "-map", "[aout]", "-t", str(DUR),
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(OUT)]
sys.exit(subprocess.run(cmd).returncode)
