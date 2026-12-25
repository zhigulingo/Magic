/**
 * Visitor counter: one request per page open to the team's own server (tools/visits/server.py), which answers with
 * today's visitors and the total for the card. No cookies and nothing stored in the browser; only the name of the
 * site the visitor came from and the page language are sent. Runs only on the live site, and only once the card
 * exists (tools/visits.py creates its data when the counter first answers).
 */
import { pageLang } from './config.js';

const API = 'https://comments.zgo.design/visits/hit';
const SITE = 'girisimciler.zgo.design';
let now = null;

function short(value) {
  const lang = pageLang();
  if (value < 10000) return new Intl.NumberFormat(lang === 'tr' ? 'tr-TR' : 'en', { useGrouping: 'always' }).format(value);
  const k = (value / 1000).toFixed(1).replace(/\.0$/, '');
  return `${lang === 'tr' ? k.replace('.', ',') : k}K`;
}

// Also called by live.js on a freshly fetched grid, so that swapping the cards keeps the live numbers.
export function applyVisits(root = document) {
  if (!now) return;
  const today = root.querySelector('[data-visits="today"]');
  const total = root.querySelector('[data-visits="total"]');
  if (!today || !total) return;
  today.textContent = short(now.today);
  today.classList.remove('is-empty');
  total.textContent = short(Math.max(now.total, Number(total.dataset.value) || 0));
}

function referrer() {
  try {
    const host = new URL(document.referrer).hostname;
    return host === SITE ? '' : host;
  } catch {
    return '';
  }
}

export async function initVisits() {
  if (location.hostname !== SITE || !document.querySelector('[data-visits]')) return;
  try {
    const res = await fetch(API, {
      method: 'POST',
      credentials: 'omit',
      keepalive: true,
      body: JSON.stringify({ ref: referrer(), lang: pageLang() }),
    });
    const got = res.ok ? await res.json() : null;
    if (!Number.isInteger(got?.today) || !Number.isInteger(got?.total)) return;
    now = got;
    applyVisits();
  } catch {
    /* the counter is down: the card keeps the archived numbers */
  }
}
