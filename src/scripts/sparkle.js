/**
 * The 8-bit ✨: headline sprite and animated favicon, kept in step.
 *
 * src/images/sparkle.png has two variants, one per row, each 24 frames × 24 px at 100 ms:
 * row 0 "flare" (the reference-reel flare) and row 1 "twinkle" (the classic red-spark star).
 * CSS plays the frames; this module picks a variant at random for every 2.4 s cycle and
 * mirrors the current frame into <link rel="icon">, reading it from the CSS animation itself.
 * With reduced motion CSS stops the animation and nothing here runs.
 */

const VARIANTS = ['flare', 'twinkle'];
const FRAMES = 24;
const GRID = 24;
const FRAME_MS = 100;
const ICON_SIZE = 48; // 2× the pixel grid, drawn without smoothing

const pick = () => VARIANTS[Math.floor(Math.random() * VARIANTS.length)];

function spriteUrl(el) {
  const match = getComputedStyle(el).backgroundImage.match(/url\(["']?(.*?)["']?\)/);
  return match ? match[1] : null;
}

/** Pre-render every frame of both rows as PNG data URLs for the tab icon. */
function iconFrames(sheet) {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = ICON_SIZE;
  const ctx = canvas.getContext('2d');
  if (!ctx) return null;
  ctx.imageSmoothingEnabled = false;
  const frames = {};
  VARIANTS.forEach((variant, row) => {
    frames[variant] = Array.from({ length: FRAMES }, (_, i) => {
      ctx.clearRect(0, 0, ICON_SIZE, ICON_SIZE);
      ctx.drawImage(sheet, i * GRID, row * GRID, GRID, GRID, 0, 0, ICON_SIZE, ICON_SIZE);
      return canvas.toDataURL('image/png');
    });
  });
  return frames;
}

export function initSparkle() {
  const el = document.querySelector('.sparkle');
  if (!el || matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  el.dataset.variant = pick();
  el.addEventListener('animationiteration', () => {
    el.dataset.variant = pick();
  });

  const link = document.querySelector('link[rel="icon"]');
  const url = spriteUrl(el);
  if (!link || !url || typeof el.getAnimations !== 'function') return;

  const sheet = new Image();
  sheet.addEventListener('load', () => {
    const frames = iconFrames(sheet);
    const animation = el.getAnimations()[0];
    if (!frames || !animation) return;
    let last = '';
    setInterval(() => {
      const t = Number(animation.currentTime) || 0;
      const frame = Math.floor((t % (FRAMES * FRAME_MS)) / FRAME_MS);
      const href = frames[el.dataset.variant]?.[frame];
      if (href && href !== last) {
        link.href = href;
        last = href;
      }
    }, FRAME_MS / 2);
  });
  sheet.src = url;
}
