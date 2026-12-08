#!/usr/bin/env bash
# One command: voice -> Whisper timing -> GSAP scene -> Playwright frames -> FFmpeg MP4
# Usage: ./make.sh [input/voice.wav] [lang]
set -e
cd "$(dirname "$0")"
AUDIO="${1:-input/voice.wav}"
LANG_CODE="${2:-ar}"
python3 transcribe.py "$AUDIO" "$LANG_CODE"
node render.js "$AUDIO" build/video.mp4 30
