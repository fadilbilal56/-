// node render.js [preview]  -> frames + mp4 (1080x1920, 30fps)
const { chromium } = require('playwright');
const path = require('path'); const fs = require('fs'); const { execSync } = require('child_process');
const FPS = 30, preview = process.argv[2] === 'preview';
const out = path.join(__dirname, preview ? 'preview' : '.frames');
(async () => {
  fs.rmSync(out, { recursive: true, force: true }); fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(__dirname, 'ad.html?capture'));
  await page.evaluate(() => document.fonts.ready);
  await page.evaluate(() => Promise.all([...document.images].map(i => i.decode().catch(() => {}))));
  const D = await page.evaluate(() => window.DURATION);
  const times = preview ? [1, 2.6, 3.4, 5.4, 7.8, 10.6, 12.6, 14.6, 16.8, 19, 21.3, 23.3, 26.5]
                        : [...Array(Math.round(D * FPS)).keys()].map(i => i / FPS);
  for (let i = 0; i < times.length; i++) {
    await page.evaluate(t => window.render(t), times[i]);
    const name = preview ? `t${times[i]}.jpg` : `f${String(i).padStart(5, '0')}.jpg`;
    await page.screenshot({ path: path.join(out, name), type: 'jpeg', quality: 92 });
    if (!preview && i % 150 === 0) console.log('frame', i, '/', times.length);
  }
  await browser.close();
  if (preview) return;
  execSync(`ffmpeg -y -framerate ${FPS} -i "${out}/f%05d.jpg" -i "${__dirname}/${process.env.AUDIO || "music.wav"}" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "${__dirname}/hajer-alhaj-sandal-ad.mp4"`, { stdio: 'inherit' });
  fs.rmSync(out, { recursive: true, force: true });
})();
