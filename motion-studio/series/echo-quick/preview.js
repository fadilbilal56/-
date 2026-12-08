// Quick preview: render single frames of a lesson as PNG without building the video.
// Needs build/words.json from a previous ./build.sh run.
// Usage: node preview.js lessons/02-aortic-stenosis 5 12.5 30   -> lessons/.../build/preview-<t>.png
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const [dir, ...times] = process.argv.slice(2);
const lesson = JSON.parse(fs.readFileSync(path.join(dir, 'lesson.json'), 'utf8'));
const data = JSON.parse(fs.readFileSync(path.join(dir, 'build/words.json'), 'utf8'));

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('console', (m) => console.log('[page]', m.text()));
  page.on('pageerror', (e) => { console.error('[page error]', e.message); process.exitCode = 1; });
  await page.addInitScript(([d, l]) => { window.DATA = d; window.LESSON = l; }, [data, lesson]);
  await page.goto('file://' + path.join(__dirname, 'engine.html'));
  await page.evaluate(() => document.fonts.ready);
  for (const t of times.length ? times : ['0']) {
    // seek forward from 0 so every tween on the way has run, as in the real render
    for (let s = 0; s <= Number(t); s += 0.5) await page.evaluate((x) => window.renderAt(x), Math.min(s, Number(t)));
    await page.evaluate((x) => window.renderAt(x), Number(t));
    const out = path.join(dir, 'build', `preview-${t}.png`);
    await page.screenshot({ path: out });
    console.log(out);
  }
  await browser.close();
})();
