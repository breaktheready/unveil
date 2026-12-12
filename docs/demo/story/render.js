const puppeteer = require('puppeteer-core');
const path = require('path');
(async () => {
  const [mode, ...rest] = process.argv.slice(2);
  const browser = await puppeteer.launch({
    executablePath: process.env.HOME + '/.cache/rod/browser/chromium-1321438/chrome',
    args: ['--no-sandbox', '--disable-gpu', '--font-render-hinting=none', '--hide-scrollbars'],
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 1920, height: 1080, deviceScaleFactor: 1 });
  await page.goto('file://' + path.resolve('story.html') + (process.env.STORY_LANG === 'en' ? '?lang=en' : ''));
  await page.evaluateHandle('document.fonts.ready');
  if (mode === 'stills') {
    for (const t of rest) {
      await page.evaluate(x => window.render(x), Number(t));
      await page.screenshot({ path: `still_${process.env.STORY_LANG||'ko'}_${t}.png` });
    }
  } else {
    const fps = 30, dur = Number(rest[0] || 37.5);
    const n = Math.round(fps * dur);
    for (let i = 0; i < n; i++) {
      await page.evaluate(x => window.render(x), i / fps);
      await page.screenshot({ path: `frames/${String(i).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 92 });
    }
  }
  await browser.close();
})();
