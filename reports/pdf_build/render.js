const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const dir = __dirname;
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + path.join(dir, 'cover.html'), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: path.join(dir, 'cover.pdf'), format: 'A4', printBackground: true, preferCSSPageSize: true });
  await p.goto('file://' + path.join(dir, 'body.html'), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({
    path: path.join(dir, 'body.pdf'), format: 'A4', printBackground: true, preferCSSPageSize: true,
    displayHeaderFooter: true, headerTemplate: '<div></div>',
    footerTemplate: '<div style="width:100%;font:7pt Inter,sans-serif;color:#8a8174;padding:0 17mm;display:flex;justify-content:space-between"><span>Étude de marché · le Grand Tour · sculptures, toiles, linge de table</span><span><span class="pageNumber"></span></span></div>',
  });
  await b.close();
})();
