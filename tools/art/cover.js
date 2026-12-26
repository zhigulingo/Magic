// Link cover (1200x630) from the office scene and the site's own fonts: node tools/art/cover.js
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const root = path.resolve(__dirname, '../..');
const data = (f, type) => `data:${type};base64,${fs.readFileSync(path.join(root, f)).toString('base64')}`;
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
  await page.setContent(`<style>
    @font-face{font-family:P;src:url(${data('src/fonts/poppins-800.woff2', 'font/woff2')})}
    @font-face{font-family:X;src:url(${data('src/fonts/pixelify-700.woff2', 'font/woff2')})}
    body{margin:0;width:1200px;height:630px;overflow:hidden;position:relative;background:#0a0908}
    img{position:absolute;left:-285px;top:-235px;width:1600px;image-rendering:pixelated}
    div{position:absolute;left:515px;top:290px;transform:translateX(-50%);padding:20px 28px 22px;background:#0a0908;border:5px solid #fff;box-shadow:10px 10px 0 #e30a17;text-align:center;white-space:nowrap}
    b{display:block;font:100px/.95 P;letter-spacing:-.02em;color:#e30a17}
    span{display:block;margin-top:10px;font:700 24px/1 X;letter-spacing:.08em;color:#ffc46b}</style>
    <img src="${data('src/images/office.webp', 'image/webp')}"><div><b>Karne</b><span>FOUNDER DASHBOARD</span></div>`);
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  await page.screenshot({ path: path.join(root, 'src/images/share/karne.jpg'), type: 'jpeg', quality: 88 });
  await browser.close();
})();
