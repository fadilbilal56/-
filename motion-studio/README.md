# استوديو الموشن — كلود + Playwright + GSAP + Whisper + FFmpeg

فيديو موشن احترافي من تسجيل صوتك، بأمر واحد. كل الأدوات مجانية.

| الأداة | دورها | الملف |
|---|---|---|
| **Whisper** | يستخرج توقيت كل كلمة من صوتك | `transcribe.py` |
| **GSAP** | يحرّك العناصر (كل الفيديو تايملاين واحد) | `scene.html` |
| **Playwright** | يصوّر الإطارات واحداً واحداً (30 إطاراً في الثانية) | `render.js` |
| **FFmpeg** | يركّب الإطارات مع الصوت في ملف MP4 | `render.js` |

## الاستخدام

1. ضع تسجيلك الصوتي في `input/voice.wav` (أو mp3 / m4a).
2. ضع نص التسجيل في `input/script.txt`. الكابشن سيأخذ الكلمات الصحيحة من النص، والتوقيت من Whisper.
3. شغّل:

```bash
./make.sh input/voice.wav ar
```

الناتج: `build/video.mp4` (عمودي 1080×1920 للتيك توك والريلز).

## تعديل المشاهد

في `scene.html` يبدأ كل مشهد عند كلمة يقولها الصوت:

```js
.to(ef, { v: 62, ... }, cue('الطبيعي'))   // يبدأ لحظة نطق كلمة «الطبيعي»
```

غيّر الكلمة داخل `cue('...')` لتغيّر التوقيت، بلا أي ضبط يدوي للثواني.

## التثبيت أول مرة (في جلسة جديدة)

```bash
npm install                     # GSAP
pip install faster-whisper piper-tts
mkdir -p models/whisper-small && cd models/whisper-small
for f in config.json model.bin tokenizer.json vocabulary.txt; do
  curl -fL -o $f https://huggingface.co/Systran/faster-whisper-small/resolve/main/$f; done
```

FFmpeg وPlaywright مثبّتان مسبقاً في البيئة.

صوت تجريبي (اختياري، Piper TTS عربي):
`models/piper/ar_JO-kareem-medium.onnx` من `rhasspy/piper-voices`.
