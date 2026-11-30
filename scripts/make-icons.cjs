// Renders the SVG app icons to PNG with the pre-installed Playwright/Chromium.
// Run once after changing src/pwa/*.svg:  node scripts/make-icons.cjs
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '..');
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  const out = path.join(root, 'src/pwa/icons');
  fs.mkdirSync(out, { recursive: true });
  const jobs = [['icon.svg', 'icon-192.png', 192], ['icon.svg', 'icon-512.png', 512], ['icon-maskable.svg', 'icon-maskable-512.png', 512], ['icon.svg', 'apple-touch-icon.png', 180], ['icon.svg', 'favicon-32.png', 32]];
  for (const [src, name, size] of jobs) {
    const svg = fs.readFileSync(path.join(root, 'src/pwa', src), 'utf8');
    await page.setViewportSize({ width: size, height: size });
    await page.setContent(`<html><body style="margin:0;background:transparent">${svg.replace('<svg ', `<svg width="${size}" height="${size}" `)}</body></html>`);
    await page.screenshot({ path: path.join(out, name), omitBackground: true, clip: { x: 0, y: 0, width: size, height: size } });
  }
  await browser.close();
  console.log('Icons written to src/pwa/icons');
})();
