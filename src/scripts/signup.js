/**
 * "Are you a content creator???" — the sandwich board in Sude's corner, and "Want your own Karne?" in
 * the header (the same form with its own words and source), open a small form: an
 * e-mail, an explicit consent tick, and the address goes to the team's signup endpoint (Romeo's
 * server, double opt-in by e-mail). The page itself stores nothing. Text is set with textContent.
 */
export function initSignup() {
  const dialog = document.querySelector('dialog.signup');
  if (!dialog) return;
  const form = dialog.querySelector('form');
  const texts = ['title', 'lead', 'consent'].map((key) => {
    const el = dialog.querySelector(key === 'consent' ? '.signup-consent span' : `.signup-${key}`);
    return { el, sign: el?.textContent, karne: form?.dataset[`karne${key[0].toUpperCase()}${key.slice(1)}`] };
  });
  const perks = dialog.querySelector('.signup-perks');
  const count = dialog.querySelector('.signup-count');
  let asked = false;
  /** "N people are already waiting": only a real number from the server, and only once it is worth showing */
  const showCount = async () => {
    if (asked || !count?.dataset.countApi) return;
    asked = true;
    try {
      const r = await fetch(count.dataset.countApi, { credentials: 'omit', headers: { Accept: 'application/json' } });
      const total = r.ok ? Number((await r.json()).total) : 0;
      if (!Number.isInteger(total) || total < Number(count.dataset.min)) return;
      count.textContent = count.dataset.text.replace('{n}', total.toLocaleString(document.documentElement.lang));
      count.hidden = false;
    } catch {
      /* no number, no line */
    }
  };
  let opener = null;
  let source = 'office-sign';
  const open = (from) => {
    opener = from;
    const karne = from.dataset.signup === 'karne';
    source = karne ? 'karne-header' : 'office-sign';
    if (perks) perks.hidden = !karne;
    if (karne) showCount();
    for (const t of texts) if (t.el && t.karne) t.el.textContent = karne ? t.karne : t.sign;
    if (typeof dialog.showModal === 'function') dialog.showModal();
    else dialog.setAttribute('open', '');
    dialog.querySelector('input[name="email"], .signup-go')?.focus();
  };
  const close = () => (typeof dialog.close === 'function' ? dialog.close() : dialog.removeAttribute('open'));
  document.querySelectorAll('[data-signup]').forEach((btn) => btn.addEventListener('click', () => open(btn)));
  dialog.addEventListener('click', (e) => {
    const go = e.target.closest('.signup-go');
    if (go) opener = null; // the link moves focus to the comments
    if (e.target === dialog || e.target.closest('[data-signup-close]')) close();
  });
  dialog.addEventListener('close', () => opener?.focus());

  // the weekly page links here: /#karne
  const want = document.querySelector('[data-signup="karne"]');
  if (location.hash === '#karne' && want) open(want);

  // the form, once the signup endpoint is live
  const api = form?.dataset.api || '';
  if (!form || !api.startsWith('https://')) return;
  const status = form.querySelector('[data-signup-status]');
  const submit = form.querySelector('button[type="submit"]');
  const msg = (key) => form.dataset[key] || '';

  const say = (text, ok = false) => {
    status.textContent = text;
    status.dataset.ok = String(ok);
  };

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const email = form.elements.namedItem('email');
    const consent = form.elements.namedItem('consent');
    if (!email.checkValidity()) return say(msg('badEmail'));
    if (!consent.checked) return say(msg('needConsent'));
    submit.disabled = true;
    say(msg('sending'));
    try {
      const response = await fetch(api, {
        method: 'POST',
        mode: 'cors',
        credentials: 'omit',
        cache: 'no-store',
        headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
        body: JSON.stringify({
          email: email.value.trim(),
          consent: true,
          lang: document.documentElement.lang === 'tr' ? 'tr' : 'en',
          source,
          company: form.elements.namedItem('company')?.value || '', // honeypot: people leave it empty
        }),
      });
      if (response.status === 429) return say(msg('tooFast'));
      if (response.status === 400) return say(msg('badEmail'));
      if (!response.ok) throw new Error('signup failed');
      form.classList.add('is-done');
      say(msg('done'), true);
    } catch {
      say(msg('failed'));
    } finally {
      submit.disabled = form.classList.contains('is-done');
    }
  });
}
