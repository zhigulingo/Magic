/**
 * The entry gate: a playful "co-founder check" in RU/EN/TR before the page opens.
 * A joke, not a check: every answer lets you in (the boat is the official one);
 * nothing is stored or sent. `sky` is the landscape canvas, reused as the backdrop.
 */
import { getLang, setLang } from './i18n.js';

export function initGate(sky) {
  const gate = document.getElementById('gate');
  if (!gate) return;
  const panel = gate.querySelector('.panel');
  const go = gate.querySelector('#verify'),
    picks = [...gate.querySelectorAll('.pick')],
    langs = [...gate.querySelectorAll('[data-locale]')];
  const languages = {
    ru: {
      tag: 'Проверка кофаундера',
      q: 'Кто в команде ни разу не просил правки?',
      names: ['Глеб', 'Кораблик', 'Суде'],
      hint: 'Выбери одну картинку.',
      check: 'Проверить',
      letIn: 'Ладно, так и быть, проходи.',
      answers: [
        'Глеб? У него даже «финал» начинается с версии 12.',
        'Верно! Два гудка — и макет одобрен.',
        'Суде уже оставила комментарий к этой капче.',
      ],
      reveal: 'К макету',
    },
    en: {
      tag: 'Co-founder check',
      q: 'Who on the team has never asked for revisions?',
      names: ['Gleb', 'Boat', 'Sude'],
      hint: 'Pick one picture.',
      check: 'Verify',
      letIn: 'Fine, close enough. Come in.',
      answers: [
        'Gleb? His first “final” is usually version 12.',
        'Correct! Two toots and the design is approved.',
        'Sude already left a comment on this CAPTCHA.',
      ],
      reveal: 'View project',
    },
    tr: {
      tag: 'Kurucu ortak testi',
      q: 'Ekipte kim hiç revizyon istemedi?',
      names: ['Gleb', 'Tekne', 'Sude'],
      hint: 'Bir görsel seç.',
      check: 'Doğrula',
      letIn: 'Neyse, buyur içeri.',
      answers: [
        'Gleb mi? İlk “final” dosyası bile 12. sürüm.',
        'Doğru! İki düdükle tasarımı onayladı.',
        'Sude bu CAPTCHA’ya bile yorum bıraktı.',
      ],
      reveal: 'Projeyi aç',
    },
  };
  let lang = getLang(); // shared with the page behind the gate
  let answer = -1,
    mode = 'pick',
    timer;
  function render() {
    const t = languages[lang];
    gate.lang = lang;
    for (const button of langs) button.setAttribute('aria-pressed', button.dataset.locale === lang);
    gate.querySelector('.tag').textContent = t.tag;
    gate.querySelector('h1').textContent = t.q;
    panel.className = mode === 'pick' ? 'panel' : 'panel ' + mode;
    picks.forEach((p, i) => {
      p.setAttribute('aria-pressed', answer === i);
      p.querySelector('strong').textContent = t.names[i];
      p.disabled = mode === 'won';
    });
    const reply = answer === 1 ? t.answers[answer] : t.answers[answer] + ' ' + t.letIn;
    gate.querySelector('.reply').textContent = mode === 'pick' ? t.hint : reply;
    go.disabled = answer === -1;
    go.textContent = mode === 'won' ? t.reveal : t.check;
  }
  for (const b of langs)
    b.onclick = () => {
      lang = b.dataset.locale;
      setLang(lang);
      render();
    };
  picks.forEach(
    (p, i) =>
      (p.onclick = () => {
        if (mode === 'won') return;
        answer = i;
        mode = 'pick';
        render();
      }),
  );
  function open() {
    clearTimeout(timer);
    document.documentElement.classList.remove('pending-gate');
    gate.remove();
    document.dispatchEvent(new Event('gate:open')); // the page is visible now (see cta.js)
    const main = document.querySelector('main');
    main.tabIndex = -1;
    main.focus({ preventScroll: true });
    window.scrollTo({ top: 0, behavior: 'instant' });
  }
  go.onclick = () => {
    if (mode === 'won') {
      open();
      return;
    }
    if (answer < 0) return;
    mode = 'won';
    render();
    if (mode === 'won') {
      if (!matchMedia('(prefers-reduced-motion: reduce)').matches)
        for (let i = 0; i < 30; i++) {
          const a = i * 2.39996,
            d = 95 + Math.random() * 190,
            el = document.createElement('span');
          el.className = 'spark';
          el.style.setProperty('--dx', Math.cos(a) * d + 'px');
          el.style.setProperty('--dy', Math.sin(a) * d + 'px');
          el.style.background = ['#ffe472', '#fc7993', '#45d7b0', '#4594ff'][i % 4];
          panel.append(el);
        }
      timer = setTimeout(open, 2100);
    }
  };
  render();
  const ctx = gate.querySelector('.vista').getContext('2d');
  ctx.drawImage(sky, 0, 0);
  for (const i of [0, 2]) {
    const c = picks[i].querySelector('canvas').getContext('2d');
    c.imageSmoothingEnabled = false;
    if (i === 0) c.drawImage(sky, 0, 78, 100, 100, 0, 0, 100, 100);
    if (i === 2) c.drawImage(sky, 180, 15, 100, 100, 0, 0, 100, 100);
  }
}
