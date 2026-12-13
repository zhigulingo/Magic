/**
 * "Ask us" dialog. No assistant is connected yet: the dialog explains that,
 * in Turkish, English or Russian. Text is only ever set with textContent.
 */

export function initChat({ chat }) {
  const dialog = document.querySelector('dialog.chat');
  const opener = document.querySelector('[data-open-chat]');
  if (!dialog || !opener) return;

  const native = typeof dialog.showModal === 'function';
  if (!native) dialog.hidden = true;

  const setLang = (code) => {
    const t = chat[code];
    if (!t) return;
    dialog.querySelectorAll('[data-chat]').forEach((el) => {
      const value = t[el.dataset.chat];
      if (typeof value === 'string') el.textContent = value;
    });
    const input = dialog.querySelector('[data-chat-ph]');
    if (input && typeof t.input === 'string') {
      input.placeholder = t.input;
      input.setAttribute('aria-label', t.input);
    }
    dialog.querySelectorAll('[data-chat-lang]').forEach((btn) => {
      btn.setAttribute('aria-pressed', String(btn.dataset.chatLang === code));
    });
    dialog.lang = code;
  };

  const open = () => {
    if (native) dialog.showModal();
    else {
      dialog.hidden = false;
      dialog.setAttribute('open', '');
    }
  };

  const close = () => {
    if (native && dialog.open) dialog.close();
    else {
      dialog.removeAttribute('open');
      dialog.hidden = true;
    }
  };

  opener.addEventListener('click', open);
  dialog.addEventListener('click', (event) => {
    const target = event.target;
    if (target === dialog) close();
    const langButton = target.closest?.('[data-chat-lang]');
    if (langButton) setLang(langButton.dataset.chatLang);
    if (target.closest?.('[data-close-chat]')) close();
  });
  dialog.addEventListener('close', () => opener.focus());
}
