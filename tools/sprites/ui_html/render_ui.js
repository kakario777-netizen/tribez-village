// 원작풍 UI 조각을 투명 PNG 로 뽑음: node render_ui.js <출력폴더> [배율]
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const out = process.argv[2]; const scale = Number(process.argv[3] || 1);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 400, height: 300 }, deviceScaleFactor: scale });
  await page.goto('file://' + path.join(__dirname, 'ui.html'));
  await page.waitForFunction('window.ready===true');
  for (const id of await page.evaluate('window.ids()')) {
    const [w, h] = await page.evaluate(i => window.show(i), id);
    await page.screenshot({ path: path.join(out, id + '.png'), omitBackground: true, clip: { x: 0, y: 0, width: w, height: h } });
  }
  await browser.close();
  console.log('ui done');
})();
