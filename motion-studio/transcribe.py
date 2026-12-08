"""Whisper step: audio -> word-level timestamps (build/words.json).

Usage: python3 transcribe.py input/voice.wav [lang]
"""
import json
import os
import subprocess
import sys

import numpy as np

from faster_whisper import WhisperModel

audio = sys.argv[1] if len(sys.argv) > 1 else "input/voice.wav"
lang = sys.argv[2] if len(sys.argv) > 2 else "ar"
here = os.path.dirname(os.path.abspath(__file__))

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

# If the original script exists, keep Whisper's TIMING but show the script's correct WORDS.
script_path = os.path.join(here, "input/script.txt")
if os.path.exists(script_path) and words:
    script_words = open(script_path, encoding="utf-8").read().split()
    n, m = len(words), len(script_words)
    mapped = []
    for i, sw in enumerate(script_words):
        a = words[min(n - 1, i * n // m)]
        b = words[min(n - 1, max(i * n // m, (i + 1) * n // m - 1))]
        mapped.append({"start": a["start"], "end": b["end"], "word": sw})
    words = mapped
    print(f"captions taken from script.txt ({m} words), timing from Whisper ({n} words)")

os.makedirs(os.path.join(here, "build"), exist_ok=True)
out = os.path.join(here, "build/words.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump({"duration": round(info.duration, 2), "lines": lines, "words": words}, f, ensure_ascii=False, indent=1)
print(f"{len(words)} words, {len(lines)} lines -> {out}")
for l in lines:
    print(f"  [{l['start']:6.2f} - {l['end']:6.2f}] {l['text']}")
