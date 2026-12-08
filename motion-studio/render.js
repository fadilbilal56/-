// Playwright step: open scene.html, seek the GSAP timeline frame by frame, screenshot each frame,
// FFmpeg step: pipe the frames straight into ffmpeg and mux the voice track -> MP4.
// Usage: node render.js [audio] [out.mp4] [fps]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const audio = process.argv[2] || 'input/voice.wav';
const out = process.argv[3] || 'build/video.mp4';
const fps = Number(process.argv[4] || 30);
const data = JSON.parse(fs.readFileSync(path.join(__dirname, 'build/words.json'), 'utf8'));
const frames = Math.ceil(data.duration * fps);

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.addInitScript((d) => { window.DATA = d; }, data);
  await page.goto('file://' + path.join(__dirname, 'scene.html'));
  await page.evaluate(() => document.fonts.ready);

  const ff = spawn('ffmpeg', ['-y', '-v', 'error',
    '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-i', audio,
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '18',
    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });

  for (let f = 0; f < frames; f++) {
    await page.evaluate((t) => window.renderAt(t), f / fps);
    const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    if (f % fps === 0) process.stdout.write(`\rframe ${f}/${frames}`);
  }
  ff.stdin.end();
  await browser.close();
  await new Promise((r) => ff.on('close', r));
  console.log(`\ndone -> ${out}`);
})();
