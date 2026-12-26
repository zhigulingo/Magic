// Link cover (1200x630) from the office scene, the wordmark (tools/art/wordmark.py) and the site's pixel font: node tools/art/cover.js
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const root = path.resolve(__dirname, '../..');
const data = (f, type) => `data:${type};base64,${fs.readFileSync(path.join(root, f)).toString('base64')}`;
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
  await page.setContent(`<style>
    @font-face{font-family:X;src:url(${data('src/fonts/pixelify-700.woff2', 'font/woff2')})}
    body{margin:0;width:1200px;height:630px;overflow:hidden;position:relative;background:#0a0908}
    img{position:absolute;left:-285px;top:-235px;width:1600px;image-rendering:pixelated}
    .name{left:595px;top:36px;width:auto;transform:translateX(-50%)}
    div{position:absolute;left:515px;top:362px;transform:translate(-50%,-50%);font:700 31px/1.25 X;letter-spacing:.08em;color:#ffc46b;text-align:center;white-space:nowrap}</style>
    <img src="${data('src/images/office.webp', 'image/webp')}"><img class="name" src="${data('src/images/identity/wordmark-xl.png', 'image/png')}"><div>FOUNDERS<br>DASHBOARD</div>`);
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  await page.screenshot({ path: path.join(root, 'src/images/share/karne.jpg'), type: 'jpeg', quality: 88 });
  await browser.close();
})();
