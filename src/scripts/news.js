/**
 * The news column of the build-in-public panel: rendered at build time, then refreshed
 * from data/news.json, which a scheduled GitHub Action rewrites without a rebuild.
 * Text goes in through textContent; only https links are used.
 */
const https = (u) => typeof u === 'string' && u.startsWith('https://');

function item(n, labels) {
  const li = document.createElement('li');
  const a = document.createElement('a');
  a.href = n.url;
  a.target = '_blank';
  a.rel = 'noopener noreferrer';
  a.textContent = n.title;
  const meta = document.createElement('span');
  meta.className = 'dash-meta';
  const thread = document.createElement('a');
  thread.href = `https://news.ycombinator.com/item?id=${encodeURIComponent(n.id)}`;
  thread.target = '_blank';
  thread.rel = 'noopener noreferrer';
  thread.textContent = `${Number(n.comments) || 0} ${labels.comments}`;
  meta.append(`${Number(n.points) || 0} ${labels.points} · `, thread);
  li.append(a, ' ', meta);
  return li;
}

export async function initNews({ base }) {
  const box = document.querySelector('[data-news]');
  const list = box?.querySelector('[data-news-list]');
  if (!list) return;
  try {
    const res = await fetch(`${base}data/news.json`, { cache: 'no-store', credentials: 'omit' });
    if (!res.ok) return;
    const items = ((await res.json()).items || []).filter((n) => n && https(n.url) && typeof n.title === 'string');
    if (items.length) list.replaceChildren(...items.map((n) => item(n, box.dataset)));
  } catch {
    /* offline: keep the list from the build */
  }
}
