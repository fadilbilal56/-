#!/usr/bin/env bash
# Build one Quick Echo Lesson episode (language from lesson.json "lang", default en).
# Usage: ./build.sh lessons/02-aortic-stenosis
# Put your own recording in the lesson folder as voice.wav / voice.mp3 / voice.m4a.
# Without one, a test voice is generated from the script (Piper TTS).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$HERE/../.."
LESSON="$(cd "$1" && pwd)"
B="$LESSON/build"; mkdir -p "$B"

node -e "process.stdout.write(require('$LESSON/lesson.json').script)" > "$B/script.txt"
LANG_CODE="$(node -e "process.stdout.write(require('$LESSON/lesson.json').lang || 'en')")"
case "$LANG_CODE" in
  ar) VOICE_MODEL="ar_JO-kareem-medium" ;;
  *)  VOICE_MODEL="en_US-lessac-medium" ;;
esac

AUDIO=""
for f in voice.wav voice.mp3 voice.m4a; do [ -f "$LESSON/$f" ] && AUDIO="$LESSON/$f" && break; done
if [ -z "$AUDIO" ]; then
  echo "no voice file -> generating test voice (Piper)"
  python3 -m piper -m "$ROOT/models/piper/$VOICE_MODEL.onnx" --length-scale 1.05 --sentence-silence 0.35 \
    -f "$B/tts.wav" < "$B/script.txt"
  AUDIO="$B/tts.wav"
fi

python3 "$ROOT/transcribe.py" "$AUDIO" "$LANG_CODE" "$B/script.txt" "$B/words.json"
node "$ROOT/render.js" "$AUDIO" "$LESSON/video.mp4" 30 "$HERE/engine.html" "$B/words.json" "$LESSON/lesson.json"
