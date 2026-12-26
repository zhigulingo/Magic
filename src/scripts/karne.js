/** The total card opens the founders' report card: the week and the achievements (tools/karne.py). */
export function initKarne() {
  const open = document.querySelector('[data-karne]');
  const dialog = document.querySelector('dialog.karne-dialog');
  if (!open || typeof dialog?.showModal !== 'function') return;
  open.addEventListener('click', () => dialog.showModal());
  dialog.addEventListener('click', (e) => {
    if (e.target === dialog || e.target.closest('[data-karne-close]')) dialog.close();
  });
  dialog.addEventListener('close', () => open.focus({ preventScroll: true }));
}
