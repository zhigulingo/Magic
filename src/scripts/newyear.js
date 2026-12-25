/** The New Year tree in Sude's room opens a preview of her post (tools/newyear.py). */
export function initNewYear() {
  const tree = document.querySelector('[data-newyear]');
  const dialog = document.querySelector('dialog.ny-post');
  if (!tree || typeof dialog?.showModal !== 'function') return;
  tree.addEventListener('click', () => {
    dialog.showModal();
    dialog.querySelector('.signup-go').focus();
  });
  dialog.addEventListener('click', (e) => {
    if (e.target === dialog || e.target.closest('[data-ny-close], .signup-go')) dialog.close();
  });
  dialog.addEventListener('close', () => tree.focus({ preventScroll: true }));
}
