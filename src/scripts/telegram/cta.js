/**
 * The way out of the review page: 30 s after the entry gate opens, Gleb or Sude (picked at
 * random, the site's own chibis) pops up in the corner with a speech bubble that leads to the
 * CEO dashboard, the main page of the site. It can be hidden; nothing is stored.
 */
const DELAY_MS = 30_000;

export function initCta() {
  const cta = document.querySelector('[data-cta]');
  if (!cta) return;
  const img = cta.querySelector('img');
  const who = Math.random() < 0.5 ? 'gleb' : 'sude';
  img.src = img.dataset[who];
  cta.dataset.who = who;

  const show = () => {
    cta.hidden = false;
    requestAnimationFrame(() => requestAnimationFrame(() => cta.classList.add('on')));
  };
  const start = () => setTimeout(show, DELAY_MS);
  // the countdown starts once the page is visible, i.e. after the gate (if it is still there)
  if (document.getElementById('gate')) document.addEventListener('gate:open', start, { once: true });
  else start();

  cta.querySelector('[data-cta-close]').addEventListener('click', () => {
    cta.classList.remove('on');
    setTimeout(() => {
      cta.hidden = true;
    }, 500);
  });
}
