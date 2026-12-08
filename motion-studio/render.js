// Playwright step: open a GSAP page, seek its timeline frame by frame, screenshot each frame.
// FFmpeg step: pipe the frames straight into ffmpeg and mux the voice track -> MP4.
// Usage: node render.js [audio] [out.mp4] [fps] [page.html] [words.json] [lesson.json]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const [audio = 'input/voice.wav', out = 'build/video.mp4', fpsArg = '30',
  pageFile = path.join(__dirname, 'scene.html'),
  wordsFile = path.join(__dirname, 'build/words.json'),
  lessonFile] = process.argv.slice(2);
const fps = Number(fpsArg);
const data = JSON.parse(fs.readFileSync(wordsFile, 'utf8'));
const lesson = lessonFile ? JSON.parse(fs.readFileSync(lessonFile, 'utf8')) : null;
const frames = Math.ceil(data.duration * fps);

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('console', (m) => { if (m.type() === 'warning' || m.type() === 'error') console.log('[page]', m.text()); });
  page.on('pageerror', (e) => { console.error('[page error]', e.message); process.exitCode = 1; });
  await page.addInitScript(([d, l]) => { window.DATA = d; window.LESSON = l; }, [data, lesson]);
  await page.goto('file://' + path.resolve(pageFile));
  await page.evaluate(() => document.fonts.ready);
  if (!(await page.evaluate(() => typeof window.renderAt === 'function'))) throw new Error('page did not define renderAt');

  const ff = spawn('ffmpeg', ['-y', '-v', 'error',
    '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-i', audio,
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '18',
    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });

  for (let f = 0; f < frames; f++) {
    await page.evaluate((t) => window.renderAt(t), f / fps);
    const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    if (f % (fps * 5) === 0) console.log(`frame ${f}/${frames}`);
  }
  ff.stdin.end();
  await browser.close();
  const code = await new Promise((r) => ff.on('close', r));
  if (code !== 0) throw new Error('ffmpeg failed with code ' + code);
  console.log(`done -> ${out}`);
})().catch((e) => { console.error(e); process.exit(1); });
