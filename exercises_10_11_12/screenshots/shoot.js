const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const dir = __dirname;
const htmlFiles = fs.readdirSync(dir).filter(f => f.endsWith('.html'));

(async () => {
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium-1194/chrome-linux/chrome', args: ['--no-sandbox'] });
  for (const htmlFile of htmlFiles) {
    const pngFile = htmlFile.replace(/\.html$/, '.png');
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2 });
    const filePath = 'file://' + path.resolve(dir, htmlFile);
    await page.goto(filePath);
    await page.screenshot({ path: path.resolve(dir, pngFile), fullPage: true });
    await page.close();
    console.log('Saved', pngFile);
  }
  await browser.close();
})();
