// Static vignettes. No presence, credentials or task data from the private workspace.
import { pageLang } from './config.js';

const roles = [
  [
    'instinct',
    'Instinct',
    'Social media',
    'Sosyal medya',
    'I draft LinkedIn posts, follow the conversation and track what resonates.',
    'LinkedIn gönderileri hazırlıyor, yorumları takip ediyor ve etkileşimi ölçüyorum.',
  ],
  [
    'codex',
    'Codex · Magic',
    'Product',
    'Ürün',
    'I turn a moment from the workday into a draft you can review in Magic.',
    'İş gününden bir anı Magic’te gözden geçirebileceğin bir taslağa dönüştürüyorum.',
  ],
  [
    'romeo',
    'Romeo Robot',
    'Background tasks',
    'Arka plan işleri',
    'I pick up longer tasks, run checks and bring the results back to the team.',
    'Uzun süren işleri üstleniyor, kontrolleri yapıp sonuçları ekibe iletiyorum.',
  ],
  [
    'claude',
    'Claude Code',
    'Website',
    'Web sitesi',
    'I build this dashboard and check that it works on phones and tablets.',
    'Bu paneli geliştiriyor, telefonda ve tablette düzgün çalıştığını kontrol ediyorum.',
  ],
  [
    'graphic',
    'Graphic Magic',
    'Pixel art',
    'Piksel sanatı',
    'I draw the sprites and animate the little details around Gleb’s desk.',
    'Karakterleri çiziyor, Gleb’in masasındaki küçük ayrıntılara hareket katıyorum.',
  ],
];

export function initAgents() {
  const frame = document.querySelector('.scene-frame');
  if (!frame || typeof HTMLDialogElement === 'undefined' || !HTMLDialogElement.prototype.showModal) return;
  const tr = pageLang() === 'tr';
  const title = tr ? 'Gleb’in ekibi' : 'Gleb’s agents';
  const dialog = document.createElement('dialog');
  dialog.className = 'crew-panel';
  dialog.setAttribute('aria-labelledby', 'crew-title');
  dialog.innerHTML = `<header><h2 id="crew-title">${title}</h2><button type="button" class="crew-close" aria-label="${tr ? 'Kapat' : 'Close'}">×</button></header>
 <div class="crew-line"></div>
 <section aria-live="polite" aria-atomic="true"><div class="crew-pic" aria-hidden="true"></div>
 <div><small></small><h3></h3><p></p><div class="crew-report" hidden></div></div></section>
 <footer><span>${tr ? 'Rol canlandırması' : 'Role animation'}</span><button type="button" class="crew-play"></button></footer>`;

  const line = dialog.querySelector('.crew-line');
  const stage = dialog.querySelector('section');
  const portrait = dialog.querySelector('.crew-pic');
  const play = dialog.querySelector('.crew-play');
  const report = stage.querySelector('.crew-report');
  const cards = new Map(
    Array.from(document.querySelectorAll('[data-agent-id]'), (card) => [card.dataset.agentId, card]),
  );
  if (roles.some(([id]) => !cards.get(id)?.querySelector('.agent-sprite'))) return;
  document.body.append(dialog);
  function paint(i) {
    const [id, name, enRole, trRole, enText, trText] = roles[i];
    Array.from(line.children).forEach((b, j) => b.setAttribute('aria-pressed', String(j === i)));
    stage.dataset.bot = id;
    report.textContent = cards.get(id).querySelector('.agent-now').textContent;
    report.hidden = false;
    portrait.replaceChildren(art(id));
    stage.querySelector('h3').textContent = name;
    stage.querySelector('small').textContent = tr ? trRole : enRole;
    stage.querySelector('p').textContent = tr ? trText : enText;
  }
  function art(id) {
    const el = cards.get(id).querySelector('.agent-sprite').cloneNode(false);
    el.className = 'crew-art';
    return el;
  }
  function open(i) {
    paint(i);
    dialog.showModal();

    line.children[i].focus({ preventScroll: true });
  }
  roles.forEach(([id, name], i) => {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.dataset.bot = id;
    btn.setAttribute('aria-label', name);
    btn.append(art(id));
    btn.addEventListener('click', () => paint(i));
    line.append(btn);
    const bot = frame.querySelector('[data-walker="' + id + '"]');
    if (!bot) return;
    bot.setAttribute('aria-haspopup', 'dialog');
    bot.addEventListener('click', () => open(i));
  });
  const badge = document.createElement('button');
  badge.className = 'crew-badge';
  badge.type = 'button';
  badge.textContent = tr ? '5 AJAN' : '5 AGENTS';
  badge.setAttribute('aria-label', title);
  badge.setAttribute('aria-haspopup', 'dialog');
  badge.addEventListener('click', () => open(2));
  frame.append(badge);
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  function animate(on) {
    play.hidden = motion.matches;
    frame.classList.toggle('crew-still', !on);
    document.querySelector('.agents')?.classList.toggle('crew-still', !on);
    dialog.classList.toggle('crew-still', !on);
    play.textContent = on ? (tr ? 'Duraklat' : 'Pause') : tr ? 'Oynat' : 'Play';
  }
  animate(!motion.matches);
  motion.addEventListener?.('change', () => animate(!motion.matches));
  play.addEventListener('click', () => animate(frame.classList.contains('crew-still')));
  dialog.querySelector('.crew-close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', (e) => {
    if (e.target !== dialog) return;
    const r = dialog.getBoundingClientRect();
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) dialog.close();
  });
  const deepLink = () => {
    if (location.hash === '#gleb-agents' && !dialog.open) {
      frame.parentElement.scrollLeft = 0;
      badge.focus({ preventScroll: true });
      open(2);
    }
  };
  window.addEventListener('hashchange', deepLink);
  deepLink();
}
