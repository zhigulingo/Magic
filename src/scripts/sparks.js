/**
 * Hover layer for the small trend lines on the metric cards (dashboard.spark): the point nearest
 * the pointer gets a dot and a tooltip with its date and value. The whole card is the hit area,
 * so the thin line is easy to read. Values are drawn with textContent only.
 */
let tip = null;

// Call again with the new container after the cards were swapped in (live.js).
export function initSparks(root = document) {
  const sparks = [...root.querySelectorAll('svg.dash-spark[data-dates]')];
  if (!sparks.length || !matchMedia('(hover: hover)').matches) return;
  const lang = document.documentElement.lang === 'tr' ? 'tr' : 'en';
  const num = new Intl.NumberFormat(lang === 'tr' ? 'tr-TR' : 'en');
  if (!tip) {
    tip = document.createElement('div');
    tip.className = 'spark-tip';
    tip.hidden = true;
    tip.setAttribute('aria-hidden', 'true');
    document.body.append(tip);
    addEventListener('scroll', () => (tip.hidden = true), { passive: true });
  }
  const NS = 'http://www.w3.org/2000/svg';

  for (const svg of sparks) {
    const dates = svg.dataset.dates.split(',');
    const values = svg.dataset.values.split(',').map(Number);
    if (dates.length < 2 || dates.length !== values.length) continue;
    const [, , w, h] = svg.getAttribute('viewBox').split(' ').map(Number);
    const lo = Math.min(...values);
    const span = Math.max(...values) - lo || 1;
    const dot = document.createElementNS(NS, 'line');
    dot.setAttribute('class', 'dash-spark-hover');
    svg.append(dot);
    const card = svg.closest('.dash-tile') || svg;

    const show = (e) => {
      const box = svg.getBoundingClientRect();
      const f = Math.min(1, Math.max(0, (e.clientX - box.left) / box.width));
      const i = Math.round(f * (values.length - 1));
      const x = (i * w) / (values.length - 1);
      const y = h - 2 - ((values[i] - lo) / span) * (h - 4);
      for (const [k, v] of [
        ['x1', x],
        ['x2', x],
        ['y1', y],
        ['y2', y],
      ])
        dot.setAttribute(k, v.toFixed(1));
      svg.classList.add('is-hover');
      const d = dates[i];
      tip.textContent = `${d.slice(8, 10)}.${d.slice(5, 7)} · ${num.format(values[i])}`;
      tip.hidden = false;
      const px = box.left + (x / w) * box.width;
      tip.style.left = `${Math.round(px)}px`;
      tip.style.top = `${Math.round(box.top - 6)}px`;
    };
    const hide = () => {
      svg.classList.remove('is-hover');
      tip.hidden = true;
    };
    card.addEventListener('pointermove', show);
    card.addEventListener('pointerleave', hide);
  }
}
