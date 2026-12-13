/**
 * Animated favicon: the ✨ from the headline as 16×16 pixel art that twinkles.
 * Frames are drawn on a canvas and swapped into <link rel="icon"> as data URLs;
 * the static PNG in the HTML stays as the fallback. Respects reduced motion.
 */

const SPARKLE = [
  '................',
  '.......YY.......',
  '.......YY.......',
  '......YWWY......',
  '......YWWY......',
  '.....YYWWYY.....',
  '..YYYYWWWWYYYY..',
  'YYWWWWWWWWWWWWYY',
  'YYWWWWWWWWWWWWYY',
  '..YYYYWWWWYYYY..',
  '.....YYWWYY.....',
  '......YWWY......',
  '......YWWY......',
  '.......YY.......',
  '.......YY.......',
  '................',
];

// Each frame: palette for the sparkle, and where the small red spark sits.
const FRAMES = [
  { Y: '#ffc428', W: '#fff0aa', spark: [13, 11] },
  { Y: '#ffd650', W: '#fffbe6', spark: [13, 11], glint: true },
  { Y: '#ffc428', W: '#fff0aa', spark: [2, 3] },
  { Y: '#e8a818', W: '#ffe08a', spark: null },
];
// A five-pixel cross: the little red spark next to the sparkle.
const SPARK_CROSS = [
  [0, -1],
  [-1, 0],
  [0, 0],
  [1, 0],
  [0, 1],
];
const FRAME_MS = 450;
const SIZE = 32;

function drawFrame(ctx, frame) {
  const px = SIZE / 16;
  ctx.fillStyle = '#0a0908';
  ctx.fillRect(0, 0, SIZE, SIZE);
  SPARKLE.forEach((row, y) => {
    [...row].forEach((cell, x) => {
      const color = frame[cell];
      if (!color) return;
      ctx.fillStyle = color;
      ctx.fillRect(x * px, y * px, px, px);
    });
  });
  if (frame.glint) {
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(7 * px, 7 * px, 2 * px, 2 * px);
  }
  if (frame.spark) {
    const [sx, sy] = frame.spark;
    ctx.fillStyle = '#e30a17';
    for (const [dx, dy] of SPARK_CROSS) ctx.fillRect((sx + dx) * px, (sy + dy) * px, px, px);
  }
}

export function initFavicon() {
  const link = document.querySelector('link[rel="icon"]');
  if (!link || matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = SIZE;
  const ctx = canvas.getContext('2d');
  if (!ctx) return;

  const urls = FRAMES.map((frame) => {
    drawFrame(ctx, frame);
    return canvas.toDataURL('image/png');
  });

  let i = 0;
  setInterval(() => {
    i = (i + 1) % urls.length;
    link.href = urls[i];
  }, FRAME_MS);
}
