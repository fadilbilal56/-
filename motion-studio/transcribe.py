"""Whisper step: audio -> word-level timestamps.

Usage: python3 transcribe.py AUDIO [LANG] [SCRIPT_TXT] [OUT_JSON]
If SCRIPT_TXT exists, captions use the script's correct words, aligned to Whisper's timing.
"""
import difflib
import json
import os
import re
import subprocess
import sys

import numpy as np
from faster_whisper import WhisperModel

here = os.path.dirname(os.path.abspath(__file__))
audio = sys.argv[1] if len(sys.argv) > 1 else "input/voice.wav"
lang = sys.argv[2] if len(sys.argv) > 2 else "ar"
script_path = sys.argv[3] if len(sys.argv) > 3 else os.path.join(here, "input/script.txt")
out = sys.argv[4] if len(sys.argv) > 4 else os.path.join(here, "build/words.json")

model = WhisperModel(os.path.join(here, "models/whisper-small"), device="cpu", compute_type="int8")
# Decode with FFmpeg -> 16 kHz mono float32 (avoids PyAV version issues)
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", audio, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                     check=True, capture_output=True).stdout
samples = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0
segments, info = model.transcribe(samples, language=lang, word_timestamps=True, vad_filter=True)

words, lines = [], []
for seg in segments:
    lines.append({"start": round(seg.start, 2), "end": round(seg.end, 2), "text": seg.text.strip()})
    for w in seg.words:
        words.append({"start": round(w.start, 2), "end": round(w.end, 2), "word": w.word.strip()})


def norm(s):
    s = re.sub(r"[ً-ْـ]", "", s)          # diacritics, tatweel
    s = re.sub(r"[^\w]", "", s)
    return re.sub("[أإآ]", "ا", s.lower()).replace("ة", "ه").replace("ى", "ي")


def align(script_words, ww, duration):
    """Keep the script's words; take timing from the Whisper words they match."""
    times = [None] * len(script_words)
    sm = difflib.SequenceMatcher(None, [norm(x) for x in script_words], [norm(w["word"]) for w in ww], autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                times[i1 + k] = (ww[j1 + k]["start"], ww[j1 + k]["end"])
        elif tag == "replace":   # misheard words: spread over the Whisper span
            for k in range(i1, i2):
                a = j1 + (k - i1) * (j2 - j1) // (i2 - i1)
                b = j1 + ((k - i1 + 1) * (j2 - j1) - 1) // (i2 - i1)
                times[k] = (ww[a]["start"], ww[max(a, b)]["end"])
    i = 0
    while i < len(times):        # words Whisper missed: interpolate between neighbours
        if times[i] is None:
            j = i
            while j < len(times) and times[j] is None:
                j += 1
            t0 = times[i - 1][1] if i > 0 else 0.0
            t1 = times[j][0] if j < len(times) else duration
            step = (t1 - t0) / (j - i)
            for k in range(i, j):
                times[k] = (t0 + (k - i) * step, t0 + (k - i + 1) * step)
            i = j
        i += 1
    return [{"start": round(a, 2), "end": round(b, 2), "word": w} for w, (a, b) in zip(script_words, times)]


if os.path.exists(script_path) and words:
    script_words = open(script_path, encoding="utf-8").read().split()
    print(f"captions from script ({len(script_words)} words), timing from Whisper ({len(words)} words)")
    words = align(script_words, words, info.duration)

os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
with open(out, "w", encoding="utf-8") as f:
    json.dump({"duration": round(info.duration, 2), "lines": lines, "words": words}, f, ensure_ascii=False, indent=1)
print(f"{len(words)} words -> {out}")
