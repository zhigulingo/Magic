/** The co-founders badge on the scene: CSS shows its tooltip on hover and keyboard focus; a tap or click pins it. */
export function initCofounders() {
  const box = document.querySelector('.cof');
  const badge = box?.querySelector('.cof-badge');
  if (!badge) return;
  const pin = (on) => box.classList.toggle('is-open', on);
  badge.addEventListener('click', () => pin(!box.classList.contains('is-open')));
  document.addEventListener('click', (e) => {
    if (!box.contains(e.target)) pin(false);
  });
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return;
    pin(false);
    if (document.activeElement === badge) badge.blur();
  });
}
