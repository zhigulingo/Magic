/**
 * A stream of shining stars that now and then flies around the countdown clock in the office.
 * Every star keeps shrinking, growing and shrinking again on its way. Drawn on a small canvas in
 * half art pixels, so the stars sit on the same kind of grid as the scene. Nothing runs with
 * reduced motion, off screen or in a hidden tab.
 */
const STEP = 1000 / 24;
const COUNT = 60;
const LAP = 3600; // one star's flight around the clock
const SPREAD = 2600; // the last star leaves this long after the first
const REST = 3200; // quiet time between two streams
const CYCLE = LAP + SPREAD + REST;
const COLORS = { core: '#fffdf0', arm: '#ffe27a', tip: '#ff9a3c', glow: 'rgba(255, 196, 90, 0.22)' };

const between = (a, b) => a + Math.random() * (b - a);

const newStar = (i) => ({
  delay: (i / COUNT) * SPREAD + between(-60, 60),
  out: between(1, 7), // how far outside the clock's edge, in art pixels
  sway: between(0.8, 2.4),
  phase: between(0, 6.28),
  size: i % 5 === 0 ? 7 : i % 2 ? 4 : 5,
});

export function initStardust() {
  const canvas = document.querySelector('canvas.stardust');
  const ctx = canvas?.getContext('2d');
  if (!ctx || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const pad = Number(canvas.dataset.pad);
  const w = canvas.width / 2 - pad * 2;
  const h = canvas.height / 2 - pad * 2;

  /** A point on the clock's outline (0..1, clockwise from the lower left corner), pushed outwards. */
  const place = (f, out) => {
    const W = w + out * 2;
    const H = h + out * 2;
    let d = f * 2 * (W + H);
    const at = (x, y) => [(pad - out + x) * 2, (pad - out + y) * 2];
    if (d < H) return at(0, H - d);
    if ((d -= H) < W) return at(d, 0);
    if ((d -= W) < H) return at(W, d);
    return at(W - (d - H), H);
  };

  const star = (x, y, r) => {
    const dot = (color, dx, dy, cw, ch) => {
      ctx.fillStyle = color;
      ctx.fillRect(x + dx, y + dy, cw, ch);
    };
    if (r >= 4) {
      const g = r - 2; // a soft square-cornered glow
      dot(COLORS.glow, -g, -g + 1, g * 2 + 1, g * 2 - 1);
      dot(COLORS.glow, -g + 1, -g, g * 2 - 1, g * 2 + 1);
    }
    if (r >= 2) {
      dot(COLORS.tip, -r, 0, r * 2 + 1, 1);
      dot(COLORS.tip, 0, -r, 1, r * 2 + 1);
      dot(COLORS.arm, 1 - r, 0, r * 2 - 1, 1);
      dot(COLORS.arm, 0, 1 - r, 1, r * 2 - 1);
    }
    if (r >= 3) dot(COLORS.arm, -1, -1, 3, 3);
    if (r === 1) {
      dot(COLORS.arm, -1, 0, 3, 1);
      dot(COLORS.arm, 0, -1, 1, 3);
    }
    if (r >= 5) {
      dot(COLORS.core, 3 - r, 0, r * 2 - 5, 1);
      dot(COLORS.core, 0, 3 - r, 1, r * 2 - 5);
    }
    dot(COLORS.core, 0, 0, 1, 1);
  };

  let stars = [];
  let start = 0;
  let last = 0;
  let frame = 0;
  const draw = (now) => {
    frame = requestAnimationFrame(draw);
    if (now - last < STEP) return;
    last = now;
    if (!stars.length || now - start > CYCLE) {
      stars = Array.from({ length: COUNT }, (_, i) => newStar(i));
      start = now;
    }
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    for (const s of stars) {
      const t = (now - start - s.delay) / LAP;
      if (t <= 0 || t >= 1) continue;
      const [x, y] = place(t, s.out + Math.sin(t * 12 + s.phase) * s.sway);
      const edge = Math.min(1, t * 9, (1 - t) * 5); // born and gone as a speck
      const pulse = 0.5 + 0.5 * Math.cos(t * Math.PI * 6 + s.phase);
      star(Math.round(x), Math.round(y), Math.round(s.size * edge * pulse));
    }
  };
  const run = (on) => {
    cancelAnimationFrame(frame);
    if (on) frame = requestAnimationFrame(draw);
  };
  new IntersectionObserver(([e]) => run(e.isIntersecting)).observe(canvas);
}
