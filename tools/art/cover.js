// Link cover (1200x630) and the /telegram/ files (PNG, 6 s MP4 and GIF, ZIP; needs ffmpeg and zip) from the office scene, the wordmark (tools/art/wordmark.py) and the site's pixel font: node tools/art/cover.js
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const os = require('os');
const { execFileSync } = require('child_process');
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
  // /telegram/: the same cover with the headline's twinkling stars (24 frames, two turns in 6 s, so it loops)
  const media = path.join(root, 'src/telegram/media');
  await page.screenshot({ path: path.join(media, 'karne.png') });
  await page.evaluate(
    (src) => {
      [
        [318, 30, 88, 0, 0],
        [842, 150, 72, 9, 1],
        [868, 40, 56, 16, 0],
        [560, 14, 48, 5, 1],
        [30, 40, 64, 12, 0],
        [648, 180, 48, 20, 1],
      ].forEach(([x, y, w, phase, row]) => {
        const e = document.createElement('i');
        e.style.cssText = `position:absolute;left:${x - w / 2}px;top:${y}px;width:${w}px;height:${w}px;image-rendering:pixelated;background:url(${src}) 0 ${-row * w}px/${24 * w}px ${2 * w}px`;
        Object.assign(e.dataset, { phase, w });
        document.body.append(e);
      });
    },
    data('src/images/sparkle.png', 'image/png'),
  );
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'karne-'));
  for (let f = 0; f < 24; f++) {
    await page.evaluate(
      (n) =>
        document
          .querySelectorAll('i')
          .forEach((e) => (e.style.backgroundPositionX = `${-((n + +e.dataset.phase) % 24) * e.dataset.w}px`)),
      f,
    );
    await page.screenshot({ path: path.join(tmp, `${String(f).padStart(2, '0')}.png`) });
  }
  const ff = (...a) =>
    execFileSync('ffmpeg', [
      '-y',
      '-loglevel',
      'error',
      '-stream_loop',
      '1',
      '-framerate',
      '8',
      '-i',
      path.join(tmp, '%02d.png'),
      ...a,
    ]);
  ff(
    '-r',
    '30',
    '-c:v',
    'libx264',
    '-crf',
    '20',
    '-pix_fmt',
    'yuv420p',
    '-movflags',
    '+faststart',
    path.join(media, 'karne.mp4'),
  );
  ff(
    '-vf',
    'scale=720:378:flags=lanczos,split[a][b];[a]palettegen=stats_mode=full[p];[b][p]paletteuse=dither=none',
    '-loop',
    '0',
    path.join(media, 'karne.gif'),
  );
  fs.rmSync(tmp, { recursive: true });
  fs.rmSync(path.join(media, 'Karne.zip'), { force: true });
  execFileSync('zip', [
    '-qjX',
    path.join(media, 'Karne.zip'),
    ...['karne.png', 'karne.mp4', 'karne.gif', 'social-en.html'].map((f) => path.join(media, f)),
  ]);
  await browser.close();
})();
