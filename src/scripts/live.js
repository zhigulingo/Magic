/**
 * The metric cards stay current while the page is open: every few minutes the page reads its own
 * latest published version and, if the cards there differ, swaps them in without a reload; a
 * number that changed flashes once. The numbers come from data/metrics.json at build time, so
 * a new snapshot shows up here within minutes of being published. Only the card grid is taken
 * over, and only when it has the same structure as the page's.
 */
import { initSparks } from './sparks.js';
import { applyVisits } from './visits.js';

const EVERY_MS = 3 * 60 * 1000;

export function initLive() {
  const grid = document.querySelector('.acct-grid');
  if (!grid || typeof DOMParser === 'undefined') return;
  const values = (root) => [...root.querySelectorAll(':scope > li .dash-value')].map((v) => v.textContent);

  const check = async () => {
    if (document.hidden) return;
    try {
      const res = await fetch(location.pathname, { cache: 'no-store', credentials: 'omit' });
      if (!res.ok) return;
      const doc = new DOMParser().parseFromString(await res.text(), 'text/html');
      const fresh = doc.querySelector('.acct-grid');
      const current = document.querySelector('.acct-grid');
      if (fresh) applyVisits(fresh);
      if (!fresh || !current || fresh.innerHTML === current.innerHTML) return;
      const before = values(current);
      const node = document.importNode(fresh, true);
      current.replaceWith(node);
      values(node).forEach((v, i) => {
        if (before[i] !== undefined && before[i] !== v) {
          node.children[i]?.classList.add('is-new');
        }
      });
      initSparks(node);
    } catch {
      /* offline or between deploys: try again next time */
    }
  };
  setInterval(check, EVERY_MS);
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) check();
  });
}
