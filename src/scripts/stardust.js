/**
 * Shining stars that rise around the countdown clock like embers of a quiet fire: each appears by
 * the clock's side or top edge, floats up with a light sway, flares, shrinks and goes out. They
 * pass behind the clock, so the digits stay clear. Drawn on a small canvas in half art pixels, so
 * the stars sit on the same kind of grid as the scene. Nothing runs with reduced motion, off
 * screen or in a hidden tab.
 */
const STEP = 1000 / 24;
const COUNT = 62;
const SWELL = 7000; // the fire breathes: more stars, then fewer
const COLORS = { core: '#fffdf0', arm: '#ffe27a', tip: '#ff9a3c', glow: 'rgba(255, 196, 90, 0.22)' };

const between = (a, b) => a + Math.random() * (b - a);

export function initStardust() {
  const canvas = document.querySelector('canvas.stardust');
  const ctx = canvas?.getContext('2d');
  if (!ctx || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const [left, top, w, h] = canvas.dataset.clock.split(',').map(Number); // the clock, in art pixels

  /** One ember: where it starts, how far it floats and how it sways. */
  const ember = (now, i) => {
    const side = i % 3; // left, right, top edge
    const x = side === 2 ? between(2, w - 2) : between(1.5, 8);
    return {
      born: now + between(0, 600),
      life: between(1500, 2700),
      x: left + (side === 0 ? -x : side === 1 ? w + x : x),
      y: top + (side === 2 ? between(-3, 1) : between(h * 0.35, h + 5)),
      lean: side === 0 ? between(0, 2.5) : side === 1 ? -between(0, 2.5) : between(-1.5, 1.5),
      rise: side === 2 ? between(16, 25) : between(14, 30),
      sway: between(0.5, 1.3),
      phase: between(0, 6.28),
      size: i % 7 === 0 ? 7 : i % 2 ? 4 : 5,
    };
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
  let last = 0;
  let frame = 0;
  const draw = (now) => {
    frame = requestAnimationFrame(draw);
    if (now - last < STEP) return;
    if (!stars.length || now - last > 1000) {
      // the first frame, or back from a pause: start mid-flight instead of in one burst
      stars = Array.from({ length: COUNT }, (_, i) => ember(now - between(0, 2400), i));
    }
    last = now;
    const swell = 0.7 + 0.3 * Math.sin((now / SWELL) * Math.PI * 2);
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    stars.forEach((s, i) => {
      const t = (now - s.born) / s.life;
      if (t >= 1) stars[i] = ember(now, i);
      if (t <= 0 || t >= 1 || i > COUNT * swell) return;
      const x = s.x + s.lean * t + Math.sin(t * 5 + s.phase) * s.sway;
      const y = s.y - s.rise * t;
      const edge = Math.min(1, t * 6, (1 - t) * 2.2); // lights up quickly, burns out slowly
      const pulse = 0.65 + 0.35 * Math.cos(t * Math.PI * 4 + s.phase);
      star(Math.round(x * 2), Math.round(y * 2), Math.round(s.size * edge * pulse));
    });
    ctx.clearRect(left * 2, top * 2, w * 2, h * 2); // behind the clock
  };
  const run = (on) => {
    cancelAnimationFrame(frame);
    if (on) frame = requestAnimationFrame(draw);
  };
  new IntersectionObserver(([e]) => run(e.isIntersecting)).observe(canvas);
}
