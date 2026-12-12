/* Yaratıcı Ekip: live layer over the office scene v1.
   Reads window.__YE.office (inlined at build) and data/office.json (polled),
   keeps zone counters and the feed current, pops a card for each new event
   and lets Gleb and Sude say what they are doing. */
(() => {
  'use strict';
  const Y = window.__YE || {};
  const root = document.querySelector('.v1');
  if (!root) return;
  const lang = document.documentElement.lang === 'tr' ? 'tr' : 'en';
  const base = Y.base || '';
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const POLL_MS = 30000;
  let data = Y.office || { tasks: [], docs: [], milestones: [], events: [], presence: {} };

  const T = {
    tr: {
      who: { gleb: 'Gleb', sude: 'Sude', agent: 'Ajan' },
      status: { todo: 'yapılacak', doing: 'sürüyor', done: 'bitti' },
      line: { task_added: 'plana görev ekledi: ', task_moved: 'görevi taşıdı ({s}): ', doc_added: 'arşive belge ekledi: ',
        milestone_added: 'yol haritasına ekledi: ', milestone_done: 'kilometre taşını tamamladı: ', note: '' },
      head: { task_added: 'PLAN · YENİ GÖREV', task_moved: 'PLAN · GÖREV TAŞINDI', doc_added: 'ARŞİV · YENİ BELGE',
        milestone_added: 'YOL HARİTASI · YENİ HEDEF', milestone_done: 'YOL HARİTASI · TAMAMLANDI', note: 'NOT' },
    },
    en: {
      who: { gleb: 'Gleb', sude: 'Sude', agent: 'Agent' },
      status: { todo: 'to do', doing: 'in progress', done: 'done' },
      line: { task_added: 'added a task to the plan: ', task_moved: 'moved a task ({s}): ', doc_added: 'added a doc to the archive: ',
        milestone_added: 'added to the roadmap: ', milestone_done: 'completed a milestone: ', note: '' },
      head: { task_added: 'PLAN · NEW TASK', task_moved: 'PLAN · TASK MOVED', doc_added: 'DOCS · NEW DOC',
        milestone_added: 'ROADMAP · NEW GOAL', milestone_done: 'ROADMAP · DONE', note: 'NOTE' },
    },
  }[lang];

  const titleOf = ev => {
    for (const k of ['tasks', 'docs', 'milestones']) {
      const it = (data[k] || []).find(i => i.id === ev.ref);
      if (it) return it.title[lang] || it.title.tr;
    }
    return ev.text ? (ev.text[lang] || ev.text.tr) : '';
  };

  /* typewriter: ~14 characters a second, as in the reference */
  function type(el, text, done) {
    clearInterval(el._tw);
    if (reduce.matches) { el.textContent = text; if (done) done(); return; }
    let i = 0; el.textContent = '';
    el._tw = setInterval(() => {
      el.textContent = text.slice(0, ++i);
      if (i >= text.length) { clearInterval(el._tw); if (done) done(); }
    }, 70);
  }

  /* zone counters */
  function counts() {
    const ms = data.milestones || [];
    const v = { plan: (data.tasks || []).length, archive: (data.docs || []).length,
      roadmap: ms.filter(m => m.done).length + '/' + ms.length };
    root.querySelectorAll('[data-count]').forEach(n => { n.textContent = '· ' + v[n.dataset.count]; });
  }

  /* event card over the zone the event belongs to */
  const card = root.querySelector('.v1-card');
  // bottom-left corner of the card, in art pixels: over the glass, clear of the faces
  const ANCHOR = { plan: [176, 42], archive: [176, 42], roadmap: [176, 46], note: [60, 40] };
  const ZONE = { task_added: 'plan', task_moved: 'plan', doc_added: 'archive', milestone_added: 'roadmap', milestone_done: 'roadmap' };
  const queue = [];
  let busy = false;
  function showCard(ev) {
    queue.push(ev);
    if (!busy) next();
  }
  function next() {
    const ev = queue.shift();
    if (!ev || !card) { busy = false; return; }
    busy = true;
    const [x, y] = ANCHOR[ZONE[ev.type]] || ANCHOR.note;
    card.style.setProperty('--x', x);
    card.style.setProperty('--y', y);
    card.dataset.zone = ZONE[ev.type] || 'note';
    card.querySelector('[data-card-head]').textContent = T.head[ev.type] || T.head.note;
    card.hidden = false;
    requestAnimationFrame(() => card.classList.add('on'));
    type(card.querySelector('[data-card-body]'), titleOf(ev), () => {
      setTimeout(() => {
        card.classList.remove('on');
        setTimeout(() => { card.hidden = true; next(); }, 400);
      }, 4200);
    });
  }

  /* Gleb and Sude talk, one at a time: their lines from the first site, sometimes what they are doing */
  const LINES = {
    tr: {
      gleb: ['Merhaba kanka!', 'Sağol kanka, çok sağol!', 'Kafa dengi çıktık valla!', 'ERRRKEEEK!', 'Kanka, bu iş tamam!', 'Kafa dengi ekip, kanka.', 'Sağol kanka, çay söylüyorum.', 'Ooo kanka, hoş geldin!'],
      sude: ['Önce MVP, sonra gerisi.', 'Pivot mu? Hazırım.', 'Traction geliyor!', 'Runway uzun, kahve bol.', 'Ship it!', 'Product-market fit arıyoruz.', 'Growth için önce hikâye.', 'Bugün deploy, yarın büyüme!'],
    },
    en: {
      gleb: ['Hello kanka!', 'Thanks kanka, thanks a lot!', 'We are kafa dengi, for real!', 'ERRRKEEEK!', 'Kanka, this one is done!', 'Kafa dengi team, kanka.', 'Sağol kanka, ordering us a tea.', 'Ooo kanka, welcome!'],
      sude: ['MVP first, the rest later.', 'Pivot? I am ready.', 'Traction is coming!', 'Long runway, plenty of coffee.', 'Ship it!', 'We are hunting product-market fit.', 'For growth, story first.', 'Deploy today, growth tomorrow!'],
    },
  }[lang];
  let turn = 0;
  const said = { gleb: -1, sude: -1 };
  function chatter() {
    const who = ['gleb', 'sude'][turn++ % 2];
    const doing = data.presence && data.presence[who] && data.presence[who].doing;
    let text;
    if (doing && Math.random() < .3) text = doing[lang] || doing.tr;
    else {
      let i;
      do { i = Math.floor(Math.random() * LINES[who].length); } while (i === said[who] && LINES[who].length > 1);
      said[who] = i; text = LINES[who][i];
    }
    const b = root.querySelector(`[data-bubble="${who}"]`);
    if (b) {
      b.hidden = false;
      type(b.querySelector('span'), text, () => setTimeout(() => { b.hidden = true; }, 3500));
    }
    setTimeout(chatter, 8000 + Math.random() * 5000);
  }

  /* feed under the scene */
  const rtf = window.Intl && Intl.RelativeTimeFormat ? new Intl.RelativeTimeFormat(lang, { numeric: 'auto' }) : null;
  function ago(iso) {
    const s = (Date.parse(iso) - Date.now()) / 1000;
    if (!rtf || isNaN(s)) return iso.slice(0, 16).replace('T', ' ');
    for (const [u, n] of [['day', 86400], ['hour', 3600], ['minute', 60]]) if (Math.abs(s) >= n) return rtf.format(Math.round(s / n), u);
    return rtf.format(0, 'minute');
  }
  function feed() {
    const ol = document.querySelector('[data-feed]');
    if (!ol) return;
    ol.textContent = '';
    for (const ev of (data.events || []).slice(-4).reverse()) {
      const li = document.createElement('li'), b = document.createElement('b'), tm = document.createElement('time');
      b.textContent = T.who[ev.who] || ev.who;
      tm.dateTime = ev.at; tm.textContent = ago(ev.at);
      li.append(b, ' ' + (T.line[ev.type] || '').replace('{s}', T.status[ev.to] || '') + titleOf(ev) + ' ', tm);
      ol.appendChild(li);
    }
  }

  /* polling the data file */
  function ingest(nd) {
    if (!nd || !Array.isArray(nd.events)) return;
    const known = new Set((data.events || []).map(e => e.id));
    const fresh = nd.events.filter(e => !known.has(e.id));
    data = nd;
    counts(); feed();
    fresh.forEach(showCard);
  }
  async function poll() {
    if (document.hidden) return;
    try {
      const r = await fetch(base + 'data/office.json', { cache: 'no-store' });
      if (r.ok) ingest(await r.json());
    } catch (e) { /* offline: keep the last state */ }
  }

  /* comic captions: local time in Dahab and Istanbul */
  function clocks() {
    root.querySelectorAll('.v1-cap').forEach(c => {
      try {
        c.querySelector('time').textContent = new Intl.DateTimeFormat(lang, { hour: '2-digit', minute: '2-digit', hour12: false, timeZone: c.dataset.tz }).format(new Date());
      } catch (e) { /* old browser without time zones: keep the dashes */ }
    });
  }
  clocks(); setInterval(clocks, 20000);

  counts(); feed();
  const last = (data.events || [])[data.events.length - 1];
  if (last) setTimeout(() => showCard(last), 1500);   // replay the newest event once
  setTimeout(chatter, 5000);
  poll(); setInterval(poll, POLL_MS);
  setInterval(feed, 60000);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) poll(); });
})();
