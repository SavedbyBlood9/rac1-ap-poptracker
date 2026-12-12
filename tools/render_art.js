// Render the SVG art to PNGs with Chromium (Playwright):
//   art/items/*.svg   -> images/items/*.png    (128x128)
//   art/icons/*.svg   -> images/items/*.png    (128x128, the vector icon set)
//   art/planets/*.svg -> images/planets/*.png  (128x128)
//   art/maps/*.svg    -> images/maps/*.png     (at the SVG's own size)
// Usage: node tools/render_art.js
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const root = path.resolve(__dirname, '..');
const DIRS = { items: 'items', icons: 'items', planets: 'planets', maps: 'maps' };
const jobs = [];
for (const [sub, dest] of Object.entries(DIRS)) {
  const dir = path.join(root, 'art', sub);
  if (!fs.existsSync(dir)) continue;
  for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.svg')).sort()) {
    jobs.push([path.join(dir, f), path.join(root, 'images', dest, f.replace(/\.svg$/, '.png')), sub === 'maps']);
  }
}

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ deviceScaleFactor: 1, javaScriptEnabled: false });
  for (const [src, dst, natural] of jobs) {
    const svg = fs.readFileSync(src, 'utf8');
    let w = 128, h = 128;
    if (natural) {
      w = +svg.match(/width="(\d+)"/)[1];
      h = +svg.match(/height="(\d+)"/)[1];
    }
    await page.setViewportSize({ width: w, height: h });
    const data = Buffer.from(svg).toString('base64');
    await page.setContent(`<html><body style="margin:0;background:transparent">` +
      `<img src="data:image/svg+xml;base64,${data}" style="width:${w}px;height:${h}px;display:block"></body></html>`);
    await page.waitForLoadState('load');
    fs.mkdirSync(path.dirname(dst), { recursive: true });
    await page.screenshot({ path: dst, omitBackground: true, clip: { x: 0, y: 0, width: w, height: h } });
  }
  await browser.close();
  console.log(`rendered ${jobs.length} images`);
})();
