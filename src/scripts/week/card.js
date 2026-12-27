/**
 * The weekly share card, drawn on a canvas in the site's pixel look: the wordmark, the office with the week's dates on the
 * clock, and the numbers from tools/week.py. Two sizes: story (1080x1920) and post (1080x1350).
 */
const GOLD = '#ffc46b';
const INK = '#fff4e6';
const DIR = { up: '#7fd08a', down: '#ff6b73', flat: '#b9b3c9' };

const LAYOUT = {
  story: { name: 150, sub: 340, scene: [410, 584], total: [1046, 256], tiles: 1340, tile: 150, win: 1700, foot: 1845 },
  post: { name: 28, sub: 0, scene: [0, 520], total: [556, 210], tiles: 792, tile: 142, win: 1130, foot: 1300 },
};

export function drawCard(canvas, format, data, img) {
  const c = canvas.getContext('2d');
  const l = LAYOUT[format];
  const { width: W, height: H } = canvas;
  const font = (size) => `700 ${size}px "Karne Pixel", monospace`;
  const box = (x, y, w, h, line, shadow, fill = '#121011') => {
    c.fillStyle = shadow;
    c.fillRect(x + 8, y + 8, w, h);
    c.fillStyle = line;
    c.fillRect(x, y, w, h);
    c.fillStyle = fill;
    c.fillRect(x + 4, y + 4, w - 8, h - 8);
  };
  /** one line; shrinks to `max` and, at the smallest size, ends with an ellipsis */
  const text = (s, x, y, size, color, max = W, align = 'left') => {
    let line = String(s);
    let px = size;
    c.font = font(px);
    while (c.measureText(line).width > max && px > size * 0.62) c.font = font((px -= 1));
    while (c.measureText(line).width > max && line.length > 2) line = `${line.replace(/…$/, '').slice(0, -1)}…`;
    c.textAlign = align;
    c.fillStyle = color;
    c.fillText(line, x, y);
    return c.measureText(line).width;
  };

  c.imageSmoothingEnabled = false;
  c.fillStyle = '#0a0908';
  c.fillRect(0, 0, W, H);
  let seed = 7;
  for (let i = 0; i < 70; i++) {
    seed = (seed * 16807) % 2147483647;
    const x = seed % W;
    seed = (seed * 16807) % 2147483647;
    c.fillStyle = i % 5 ? '#4b4560' : GOLD;
    c.fillRect(x, seed % H, 4, 4);
  }

  // the office at its own pixel size: Gleb, the clock and Sude
  const [top, tall] = l.scene;
  c.drawImage(img.office, 300, format === 'post' ? 285 : 240, W, tall, 0, top, W, tall);
  c.fillStyle = '#e30a17';
  if (format === 'story') c.fillRect(0, top - 6, W, 6);
  c.fillRect(0, top + tall, W, 6);
  // the dates stand on the clock's dark panel
  const clock = top + (format === 'post' ? 312 : 357);
  const [days, ...rest] = data.range.split(/ (?=\p{L}+$)/u);
  text(days, W / 2 - 40, clock, 54, INK, 300, 'center');
  text(rest.join(' ').toLocaleUpperCase(data.lang), W / 2 - 40, clock + 52, 38, GOLD, 300, 'center');

  const name = format === 'post' ? 0.82 : 1;
  c.drawImage(img.name, (W - img.name.width * name) / 2, l.name, img.name.width * name, img.name.height * name);
  if (l.sub) text(data.title.toLocaleUpperCase(data.lang), W / 2, l.sub + 26, 38, GOLD, W - 120, 'center');

  const pad = 60;
  const [ty, th] = l.total;
  box(pad, ty, W - pad * 2, th, GOLD, '#7a3a0c');
  text(data.total.label.toLocaleUpperCase(data.lang), pad + 36, ty + 58, 32, GOLD, 860);
  const w = text(data.total.value, pad + 36, ty + th - 58, format === 'post' ? 96 : 116, INK, 560);
  text(
    `${data.total.diff} ${data.week}`,
    pad + 36 + w + 34,
    ty + th - 62,
    42,
    DIR[data.total.dir],
    W - pad * 2 - w - 110,
  );
  text(data.total.sub, pad + 36, ty + th - 20, 24, '#8f8a9e', 860);

  const gap = 24;
  const tw = (W - pad * 2 - gap) / 2;
  data.tiles.forEach((tile, i) => {
    const x = pad + (i % 2) * (tw + gap);
    const y = l.tiles + Math.floor(i / 2) * (l.tile + gap);
    box(x, y, tw, l.tile, '#51434a', '#000');
    text(
      tile.brand ? tile.label.toUpperCase() : tile.label.toLocaleUpperCase(data.lang),
      x + 28,
      y + 44,
      26,
      GOLD,
      tw - 56,
    );
    const n = text(tile.value, x + 28, y + l.tile - 34, 60, INK, tile.diff ? 230 : 170);
    if (tile.diff) text(tile.diff, x + tw - 28, y + l.tile - 36, 40, DIR[tile.dir], tw - n - 80, 'right');
    else text(tile.unit, x + 28 + n + 18, y + l.tile - 36, 30, '#b9b3c9', tw - n - 74);
  });

  if (data.win) {
    text(`★ ${data.win.label.toLocaleUpperCase(data.lang)}`, pad, l.win + 8, 26, GOLD, 900);
    text(`${data.win.who}: ${data.win.text}`, pad, l.win + 56, 36, INK, W - pad * 2);
  }
  text(data.url, W / 2, l.foot, 34, '#d8d3e6', W - 120, 'center');
}
