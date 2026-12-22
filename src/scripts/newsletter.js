/** Explicit opt-in to the Creator Team launch/update list. */
const API = 'https://comments.zgo.design/newsletter/subscribe';

const COPY = {
  tr: {
    invalid: 'E-posta adresini kontrol et ve izin kutusunu işaretle.',
    sending: 'Kaydediliyor…',
    success: 'Tamam — ilk güncellemeyi Creator Team hazır olduğunda göndereceğiz.',
    error: 'Şu anda kaydedemedik. Biraz sonra tekrar dene.',
  },
  en: {
    invalid: 'Check your email address and tick the consent box.',
    sending: 'Saving…',
    success: 'You’re on the list. We’ll email you when Creator Team is ready.',
    error: 'We couldn’t save that right now. Please try again shortly.',
  },
};

export function initNewsletter() {
  const form = document.querySelector('[data-newsletter-form]');
  const status = form?.querySelector('[data-newsletter-status]');
  if (!form || !status) return;

  const copy = COPY[document.documentElement.lang === 'tr' ? 'tr' : 'en'];
  const button = form.querySelector('button[type="submit"]');
  const buttonLabel = button?.textContent || '';
  const email = form.elements.namedItem('email');
  const consent = form.elements.namedItem('consent');
  const honeypot = form.elements.namedItem('website');
  if (!button || !email || !consent) return;

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    status.textContent = '';
    if (!form.reportValidity() || !email || !consent?.checked) {
      status.textContent = copy.invalid;
      return;
    }

    button.disabled = true;
    button.textContent = copy.sending;
    try {
      const response = await fetch(API, {
        method: 'POST',
        mode: 'cors',
        credentials: 'omit',
        cache: 'no-store',
        referrerPolicy: 'no-referrer',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email: email.value,
          consent: consent.checked,
          website: honeypot?.value || '',
          language: document.documentElement.lang === 'tr' ? 'tr' : 'en',
        }),
      });
      const result = await response.json().catch(() => ({}));
      if (!response.ok || result.ok !== true) throw new Error('subscribe failed');
      status.textContent = copy.success;
      form.reset();
    } catch {
      status.textContent = copy.error;
    } finally {
      button.disabled = false;
      button.textContent = buttonLabel;
    }
  });
}
