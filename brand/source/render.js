const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [svgPath, outPath, w, h, bg] = process.argv.slice(2);
  const svg = fs.readFileSync(svgPath, 'utf8');
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +w, height: +h } });
  await p.setContent(`<html><body style="margin:0;background:${bg||'transparent'}"><div style="width:${w}px;height:${h}px">${svg.replace(/width="[^"]*" height="[^"]*"/, `width="${w}" height="${h}"`)}</div></body></html>`);
  await p.screenshot({ path: outPath, omitBackground: !bg });
  await b.close();
})();
