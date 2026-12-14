/**
 * The agent robots walking about Gleb's side of the office. Each [data-walker] carries its
 * walkway in scene pixels (--x0, --x1; its feet stand on --y, set in the markup): it strolls
 * there and back, turns at the ends and now and then stops for a moment. Only agents whose
 * walk cycle Graphic Magic delivered are in the markup. With reduced motion they stand still.
 */
const W = 24; // sprite width in scene units (of 320)
const REST_MS = [1200, 3200];

export function initWalkers() {
  const walkers = [...document.querySelectorAll('[data-walker]')];
  if (!walkers.length || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const rand = (a, b) => a + Math.random() * (b - a);

  const bots = walkers.map((el) => {
    const x0 = Number(el.dataset.x0);
    const x1 = Number(el.dataset.x1) - W;
    return {
      el,
      x0,
      x1,
      x: rand(x0, x1),
      dir: Math.random() < 0.5 ? -1 : 1,
      speed: rand(4, 7),
      restUntil: 0,
      nextRest: rand(4000, 9000),
    };
  });

  let last = performance.now();
  const tick = (now) => {
    const dt = Math.min(now - last, 100);
    last = now;
    for (const b of bots) {
      const resting = now < b.restUntil;
      b.el.classList.toggle('rest', resting);
      if (resting) continue;
      b.nextRest -= dt;
      if (b.nextRest <= 0) {
        b.restUntil = now + rand(...REST_MS);
        b.nextRest = rand(5000, 11000);
        continue;
      }
      b.x += (b.dir * b.speed * dt) / 1000;
      if (b.x <= b.x0 || b.x >= b.x1) {
        b.x = Math.min(Math.max(b.x, b.x0), b.x1);
        b.dir = -b.dir;
      }
      b.el.style.setProperty('--x', b.x.toFixed(2));
      b.el.classList.toggle('flip', b.dir < 0);
    }
    if (!document.hidden) requestAnimationFrame(tick);
  };
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) {
      last = performance.now();
      requestAnimationFrame(tick);
    }
  });
  requestAnimationFrame(tick);
}
