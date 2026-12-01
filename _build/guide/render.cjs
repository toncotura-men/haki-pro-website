// make_guide.py から呼ぶ：HTML を PDF にし、チェック欄・記入欄の位置（px）を JSON で返す
const { chromium } = require('playwright');
(async () => {
  const [html, pdf] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 960, height: 540 } });
  await p.goto('file://' + html, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  const boxes = await p.evaluate(() => [...document.querySelectorAll('[data-cb],[data-tf]')].map(e => {
    const pgEl = e.closest('.pg'); const r = e.getBoundingClientRect(); const pr = pgEl.getBoundingClientRect();
    return { k: e.dataset.cb ? 'cb' : 'tf', name: e.dataset.cb || e.dataset.tf, pg: [...document.querySelectorAll('.pg')].indexOf(pgEl),
      x: r.left - pr.left, y: r.top - pr.top, w: r.width, h: r.height };
  }));
  await p.pdf({ path: pdf, width: '960px', height: '540px', printBackground: true });
  await b.close();
  process.stdout.write(JSON.stringify(boxes));
})();
