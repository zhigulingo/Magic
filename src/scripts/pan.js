/**
 * Phones see a window onto the office: the room pans sideways inside the scene
 * (snap points at Gleb, the clock and Sude) and the page itself never scrolls sideways.
 * Starts on the clock; the edge buttons step one snap point towards Gleb or Sude.
 */
export function initPan() {
  const scene = document.querySelector('[data-scene-pan]');
  if (!scene) return;
  const wrap = scene.parentElement;
  const snaps = [...scene.querySelectorAll('.scene-snap')];
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const max = () => scene.scrollWidth - scene.clientWidth;
  const points = () => snaps.map((s) => Math.min(s.offsetLeft, max()));

  const update = () => {
    const pannable = max() > 1;
    wrap.dataset.pan = !pannable
      ? 'off'
      : scene.scrollLeft < 2
        ? 'start'
        : scene.scrollLeft > max() - 2
          ? 'end'
          : 'mid';
  };
  const centre = () => {
    if (max() > 1) scene.scrollLeft = points()[1];
    update();
  };

  wrap.querySelectorAll('[data-pan]').forEach((button) => {
    button.addEventListener('click', () => {
      const dir = Number(button.dataset.pan);
      const now = scene.scrollLeft;
      const list = points();
      const target = dir < 0 ? [...list].reverse().find((x) => x < now - 2) : list.find((x) => x > now + 2);
      if (target !== undefined) scene.scrollTo({ left: target, behavior: reduced.matches ? 'auto' : 'smooth' });
    });
  });
  scene.addEventListener('scroll', update, { passive: true });
  addEventListener('resize', centre);
  centre();
}
