/**
 * Animated favicon: the same 8-bit ✨ sprite as the headline (src/images/sparkle.png,
 * 24 frames × 24 px, 100 ms each), so the tab icon flares in step with the page.
 * The sprite URL is read from the headline's computed style, so it always matches the
 * hashed file the build produced. The static PNG in the HTML stays as the fallback.
 */

const FRAMES = 24;
const GRID = 24;
const FRAME_MS = 100;
const SIZE = 48; // 2× the pixel grid, drawn without smoothing

function spriteUrl() {
  const el = document.querySelector('.sparkle');
  const match = el && getComputedStyle(el).backgroundImage.match(/url\(["']?(.*?)["']?\)/);
  return match ? match[1] : null;
}

export function initFavicon() {
  const link = document.querySelector('link[rel="icon"]');
  const url = spriteUrl();
  if (!link || !url || matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  const sheet = new Image();
  sheet.addEventListener('load', () => {
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = SIZE;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    ctx.imageSmoothingEnabled = false;

    const frames = Array.from({ length: FRAMES }, (_, i) => {
      ctx.clearRect(0, 0, SIZE, SIZE);
      ctx.drawImage(sheet, i * GRID, 0, GRID, GRID, 0, 0, SIZE, SIZE);
      return canvas.toDataURL('image/png');
    });

    let i = 0;
    setInterval(() => {
      i = (i + 1) % FRAMES;
      link.href = frames[i];
    }, FRAME_MS);
  });
  sheet.src = url;
}
