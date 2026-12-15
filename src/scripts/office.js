/**
 * Live layer over the office scene.
 *
 * Starts from the office state inlined at build time, then polls
 * data/office.json: zone counters and the feed stay current, every new event
 * pops a card over its zone, Gleb and Sude say what they are doing, and the
 * comic captions show the local time in Dahab and Istanbul.
 * All text goes through textContent; nothing from the data file is parsed as HTML.
 */
import { pageLang } from './config.js';

const POLL_MS = 30_000;
const TYPE_MS = 70; // ~14 characters a second
const CARD_HOLD_MS = 4200;

const ZONE = {
  task_added: 'plan',
  task_moved: 'plan',
  doc_added: 'archive',
  milestone_added: 'roadmap',
  milestone_done: 'roadmap',
  funding: 'funding',
  award: 'funding',
  status: 'status',
};
// Bottom-left corner of the event card, in scene pixels: over the glass, clear of the faces.
const ANCHOR = {
  plan: [176, 42],
  archive: [176, 42],
  roadmap: [176, 46],
  funding: [176, 42],
  status: [176, 42],
  note: [60, 40],
};

// above the timer (clock box 126..192 x 108..142 in the 320x200 scene): centre x, card bottom y
const CENTER = [159, 106];

const COPY = {
  tr: {
    who: {
      gleb: 'Gleb',
      sude: 'Sude',
      agent: 'Ajan',
      team: 'Ekip',
      romeo: 'Romeo',
      codex: 'Codex',
      instinct: 'Instinct',
      claude: 'Claude',
      graphic: 'Graphic Magic',
    },
    post: 'gönderi →',
    reply: 'yanıtla →',
    status: { todo: 'yapılacak', doing: 'sürüyor', done: 'bitti' },
    line: {
      task_added: 'plana görev ekledi: ',
      task_moved: 'görevi taşıdı ({s}): ',
      doc_added: 'arşive belge ekledi: ',
      milestone_added: 'yol haritasına ekledi: ',
      milestone_done: 'kilometre taşını tamamladı: ',
      funding: 'yatırım aldı: ',
      award: '· ',
      status: '· ',
      note: '',
    },
    head: {
      task_added: 'PLAN · YENİ GÖREV',
      task_moved: 'PLAN · GÖREV TAŞINDI',
      doc_added: 'ARŞİV · YENİ BELGE',
      milestone_added: 'YOL HARİTASI · YENİ HEDEF',
      milestone_done: 'YOL HARİTASI · TAMAMLANDI',
      funding: 'FONLAMA · İLK YATIRIM',
      award: 'ÖDÜL · HACKATHON',
      status: 'DURUM',
      note: 'NOT',
    },
    lines: {
      gleb: [
        'Merhaba kanka!',
        'Sağol kanka, çok sağol!',
        'Kafa dengi çıktık valla!',
        'ERRRKEEEK!',
        'Kanka, bu iş tamam!',
        'Kafa dengi ekip, kanka.',
        'Sağol kanka, çay söylüyorum.',
        'Ooo kanka, hoş geldin!',
      ],
      sude: [
        'Önce MVP, sonra gerisi.',
        'Pivot mu? Hazırım.',
        'Traction geliyor!',
        'Runway uzun, kahve bol.',
        'Ship it!',
        'Product-market fit arıyoruz.',
        'Growth için önce hikâye.',
        'Bugün deploy, yarın büyüme!',
      ],
    },
  },
  en: {
    who: {
      gleb: 'Gleb',
      sude: 'Sude',
      agent: 'Agent',
      team: 'Team',
      romeo: 'Romeo',
      codex: 'Codex',
      instinct: 'Instinct',
      claude: 'Claude',
      graphic: 'Graphic Magic',
    },
    post: 'post →',
    reply: 'reply →',
    status: { todo: 'to do', doing: 'in progress', done: 'done' },
    line: {
      task_added: 'added a task to the plan: ',
      task_moved: 'moved a task ({s}): ',
      doc_added: 'added a doc to the archive: ',
      milestone_added: 'added to the roadmap: ',
      milestone_done: 'completed a milestone: ',
      funding: 'raised funds: ',
      award: '· ',
      status: '· ',
      note: '',
    },
    head: {
      task_added: 'PLAN · NEW TASK',
      task_moved: 'PLAN · TASK MOVED',
      doc_added: 'DOCS · NEW DOC',
      milestone_added: 'ROADMAP · NEW GOAL',
      milestone_done: 'ROADMAP · DONE',
      funding: 'FUNDRAISING · FIRST INVESTMENT',
      award: 'PRIZE · HACKATHON',
      status: 'STATUS',
      note: 'NOTE',
    },
    lines: {
      gleb: [
        'Hello kanka!',
        'Thanks kanka, thanks a lot!',
        'We are kafa dengi, for real!',
        'ERRRKEEEK!',
        'Kanka, this one is done!',
        'Kafa dengi team, kanka.',
        'Sağol kanka, ordering us a tea.',
        'Ooo kanka, welcome!',
      ],
      sude: [
        'MVP first, the rest later.',
        'Pivot? I am ready.',
        'Traction is coming!',
        'Long runway, plenty of coffee.',
        'Ship it!',
        'We are hunting product-market fit.',
        'For growth, story first.',
        'Deploy today, growth tomorrow!',
      ],
    },
  },
};

/** Keep only well-formed office data; anything else falls back to empty lists. */
function sanitize(d) {
  const list = (v) => (Array.isArray(v) ? v.filter((x) => x && typeof x === 'object') : []);
  return {
    tasks: list(d?.tasks),
    docs: list(d?.docs),
    milestones: list(d?.milestones),
    events: list(d?.events).filter((e) => typeof e.id === 'string' && typeof e.at === 'string'),
    presence: d?.presence && typeof d.presence === 'object' ? d.presence : {},
  };
}

const localized = (text, lang) => (text && typeof text === 'object' ? String(text[lang] ?? text.tr ?? '') : '');

export function initOffice({ office, base }) {
  const root = document.querySelector('.scene');
  if (!root) return;

  const lang = pageLang();
  const t = COPY[lang];
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  let data = sanitize(office);

  const titleOf = (ev) => {
    for (const key of ['tasks', 'docs', 'milestones']) {
      const item = data[key].find((i) => i.id === ev.ref);
      if (item) return localized(item.title, lang);
    }
    return localized(ev.text, lang);
  };

  /* typewriter */
  const timers = new WeakMap();
  const type = (el, text, done) => {
    clearInterval(timers.get(el));
    if (reducedMotion.matches) {
      el.textContent = text;
      done?.();
      return;
    }
    let i = 0;
    el.textContent = '';
    timers.set(
      el,
      setInterval(() => {
        el.textContent = text.slice(0, ++i);
        if (i >= text.length) {
          clearInterval(timers.get(el));
          done?.();
        }
      }, TYPE_MS),
    );
  };

  /* zone counters */
  const renderCounts = () => {
    const done = data.milestones.filter((m) => m.done).length;
    const values = { plan: data.tasks.length, archive: data.docs.length, roadmap: `${done}/${data.milestones.length}` };
    root.querySelectorAll('[data-count]').forEach((el) => {
      el.textContent = `· ${values[el.dataset.count]}`;
    });
  };

  /* event cards, one at a time */
  const card = root.querySelector('.scene-card');
  const frame = root.querySelector('.scene-frame');
  const queue = [];
  let busy = false;
  let anchorX = 0;
  // On phones the room pans inside the scene: keep the card inside the visible window
  // (its widest is 44% of the room, see .scene-card max-width), however far it is panned.
  const placeCard = () => {
    const unit = frame ? frame.offsetWidth / 320 : 0; // CSS px per scene px
    if (!unit) return;
    const left = root.scrollLeft / unit;
    const right = (root.scrollLeft + root.clientWidth) / unit;
    if (card.classList.contains('is-center')) {
      // centred on the timer; on a panned phone it stays inside the visible part
      const half = 0.18 * 320; // half the widest centred card (max-width: 36cqw)
      const x = Math.max(left + 3 + half, Math.min(anchorX, right - 3 - half));
      card.style.setProperty('--x', x.toFixed(1));
      return;
    }
    const x = Math.max(left + 3, Math.min(anchorX, right - 0.44 * 320 - 3));
    card.style.setProperty('--x', x.toFixed(1));
  };
  root.addEventListener('scroll', () => card && !card.hidden && placeCard(), { passive: true });
  const nextCard = () => {
    const ev = queue.shift();
    if (!ev || !card) {
      busy = false;
      return;
    }
    busy = true;
    const zone = ZONE[ev.type] || 'note';
    // news about both founders lands in the middle, above the timer, not in one of the offices
    const both = ev.who === 'team';
    const [x, y] = both ? CENTER : ANCHOR[zone];
    anchorX = x;
    card.classList.toggle('is-center', both);
    card.style.setProperty('--y', y);
    card.dataset.zone = zone;
    card.querySelector('[data-card-head]').textContent = t.head[ev.type] || t.head.note;
    card.hidden = false;
    placeCard();
    requestAnimationFrame(() => card.classList.add('on'));
    type(card.querySelector('[data-card-body]'), titleOf(ev), () => {
      setTimeout(() => {
        card.classList.remove('on');
        setTimeout(() => {
          card.hidden = true;
          nextCard();
        }, 400);
      }, CARD_HOLD_MS);
    });
  };
  const showCard = (ev) => {
    queue.push(ev);
    if (!busy) nextCard();
  };

  /* Gleb and Sude take turns: lines from the first site, sometimes what they are doing */
  let turn = 0;
  const lastLine = { gleb: -1, sude: -1 };
  const chatter = () => {
    const who = turn++ % 2 ? 'sude' : 'gleb';
    const doing = data.presence[who]?.doing;
    let text;
    if (doing && Math.random() < 0.3) {
      text = localized(doing, lang);
    } else {
      const lines = t.lines[who];
      let i;
      do i = Math.floor(Math.random() * lines.length);
      while (i === lastLine[who] && lines.length > 1);
      lastLine[who] = i;
      text = lines[i];
    }
    const bubble = root.querySelector(`[data-bubble="${who}"]`);
    if (bubble) {
      bubble.hidden = false;
      type(bubble.querySelector('span'), text, () =>
        setTimeout(() => {
          bubble.hidden = true;
        }, 3500),
      );
    }
    setTimeout(chatter, 8000 + Math.random() * 5000);
  };

  /* feed under the scene */
  const relative =
    typeof Intl.RelativeTimeFormat === 'function' ? new Intl.RelativeTimeFormat(lang, { numeric: 'auto' }) : null;
  const ago = (iso) => {
    const seconds = (Date.parse(iso) - Date.now()) / 1000;
    if (!relative || Number.isNaN(seconds)) return iso.slice(0, 16).replace('T', ' ');
    for (const [unit, size] of [
      ['day', 86400],
      ['hour', 3600],
      ['minute', 60],
    ]) {
      if (Math.abs(seconds) >= size) return relative.format(Math.round(seconds / size), unit);
    }
    return relative.format(0, 'minute');
  };
  // the latest comments from the comment section (comments.js) run in the feed too
  let comments = [];
  const commentRow = (c) => {
    const li = document.createElement('li');
    li.dataset.kind = 'comment';
    const who = document.createElement('b');
    who.textContent = c.login;
    const text = c.body.replace(/\s+/g, ' ').trim();
    const a = document.createElement('a');
    a.href = '#talk-h';
    a.textContent = t.reply;
    const time = document.createElement('time');
    time.dateTime = c.at;
    time.textContent = ago(c.at);
    li.append(who, ` «${text.length > 90 ? `${text.slice(0, 89)}…` : text}» `, a, ' ', time);
    return li;
  };
  // beside the comments on wide screens the log has room for more lines
  const wide = matchMedia('(min-width: 1080px)');
  const renderFeed = () => {
    const list = document.querySelector('[data-feed]');
    if (!list) return;
    const count = wide.matches ? 10 : 5;
    const rows = [
      ...data.events.slice(-(count - 1)).map((ev) => ({ at: ev.at, ev })),
      ...comments.map((c) => ({ at: c.at, c })),
    ]
      .sort((x, y) => (Date.parse(y.at) || 0) - (Date.parse(x.at) || 0))
      .slice(0, count);
    const items = rows.map(({ ev, c }) => {
      if (c) return commentRow(c);
      const li = document.createElement('li');
      li.dataset.kind = ZONE[ev.type] || 'note';
      const who = document.createElement('b');
      const time = document.createElement('time');
      who.textContent = t.who[ev.who] || String(ev.who ?? '');
      time.dateTime = ev.at;
      time.textContent = ago(ev.at);
      const verb = (t.line[ev.type] || '').replace('{s}', t.status[ev.to] || '');
      li.append(who, ` ${verb}${titleOf(ev)} `);
      if (typeof ev.url === 'string' && ev.url.startsWith('https://')) {
        const a = document.createElement('a');
        a.href = ev.url;
        a.target = '_blank';
        a.rel = 'noopener noreferrer';
        a.textContent = t.post;
        li.append(a, ' ');
      }
      li.append(time);
      return li;
    });
    list.replaceChildren(...items);
  };
  wide.addEventListener?.('change', () => renderFeed());
  document.addEventListener('girco:comments', (e) => {
    comments = Array.isArray(e.detail) ? e.detail.filter((c) => c && typeof c.at === 'string') : [];
    renderFeed();
  });

  /* polling the data file */
  const ingest = (next) => {
    const known = new Set(data.events.map((e) => e.id));
    data = sanitize(next);
    renderCounts();
    renderFeed();
    data.events.filter((e) => !known.has(e.id)).forEach(showCard);
  };
  const poll = async () => {
    if (document.hidden) return;
    try {
      const res = await fetch(`${base}data/office.json`, { cache: 'no-store', credentials: 'omit' });
      if (res.ok) ingest(await res.json());
    } catch {
      /* offline: keep the last state */
    }
  };

  /* comic captions: local time in each city */
  const renderClocks = () => {
    root.querySelectorAll('.scene-cap').forEach((cap) => {
      try {
        cap.querySelector('time').textContent = new Intl.DateTimeFormat(lang, {
          hour: '2-digit',
          minute: '2-digit',
          hour12: false,
          timeZone: cap.dataset.tz,
        }).format(new Date());
      } catch {
        /* browser without time zones: keep the dashes */
      }
    });
  };

  renderClocks();
  setInterval(renderClocks, 20_000);
  renderCounts();
  renderFeed();
  const newest = data.events[data.events.length - 1];
  if (newest) setTimeout(() => showCard(newest), 1500); // replay the newest event once
  setTimeout(chatter, 5000);
  poll();
  setInterval(poll, POLL_MS);
  setInterval(renderFeed, 60_000);
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) poll();
  });
}
