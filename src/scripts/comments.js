/** GirCo public comments plugin for the Yaratıcı Ekip launch page. */
const API = 'https://comments.zgo.design';
const PAGE = 'office';
const EMOJIS = ['👍', '❤️', '🚀'];

const COPY = {
  tr: {
    loading: 'Yorumlar yükleniyor…',
    loadError: 'Yorumlar şu anda yüklenemiyor. Bağlantını kontrol edip tekrar dene.',
    refresh: 'Yenile',
    signIn: 'GitHub ile giriş yap',
    signInHint: 'Sohbete katılmak, yorum yazmak ve tepki vermek için GitHub hesabınla giriş yap.',
    signedIn: 'Giriş yapıldı:',
    signOut: 'Çıkış yap',
    write: 'Bir yorum bırak',
    placeholder: 'Mesaj yaz…',
    send: 'Yorumu gönder',
    sending: 'Gönderiliyor…',
    sent: 'Yorum gönderildi.',
    empty: 'Henüz yorum yok. İlk mesajı sen bırak.',
    reply: 'Yanıtla',
    sendReply: 'Yanıtı gönder',
    cancel: 'Vazgeç',
    replying: 'Yanıt yaz',
    like: 'Beğen',
    heart: 'Kalp',
    rocket: 'Roket',
    react: 'Tepki gönder',
    hide: 'Gizle',
    show: 'Göster',
    hidden: 'Gizli · yalnızca moderatörler görür',
    hiddenByAdmin: 'Bu yorum gizlendi.',
    shownByAdmin: 'Yorum yeniden gösteriliyor.',
    loginRequired: 'Bu işlem için önce GitHub ile giriş yap.',
    rateLimited: 'Çok hızlı denedin. Biraz bekleyip tekrar dene.',
    newAccountLinks: 'Yeni hesaplarda ilk gün bağlantı paylaşımı kısıtlı. Bir süre sonra tekrar dene.',
    requestError: 'İşlem tamamlanamadı. Lütfen tekrar dene.',
    tooLong: 'Yorum en fazla 3000 karakter olabilir.',
    badgeIn: 'GitHub ile giriş',
    writeOut: 'Yazmak için giriş yap…',
    github: 'GitHub',
    emailPh: 'E-postanla giriş yap…',
    emailSend: 'Giriş bağlantısı gönder',
    emailSent: 'Giriş bağlantısını e-postana gönderdik. 15 dakika geçerli, gelen kutunu kontrol et.',
    emailBad: 'Geçerli bir e-posta yaz.',
    alsoNews: "Magic'in ilk haberlerini de e-postayla almak istiyorum. İstediğim zaman çıkabilirim.",
    orGithub: 'veya GitHub ile',
    repos: 'repo',
    followers: 'takipçi',
    since: (y) => `${y}`,
    dateLocale: 'tr-TR',
  },
  en: {
    loading: 'Loading comments…',
    loadError: 'Comments are unavailable right now. Check your connection and try again.',
    refresh: 'Refresh',
    signIn: 'Sign in with GitHub',
    signInHint: 'Sign in with GitHub to join the conversation, comment, and react.',
    signedIn: 'Signed in as',
    signOut: 'Sign out',
    write: 'Leave a comment',
    placeholder: 'Write a message…',
    send: 'Post comment',
    sending: 'Posting…',
    sent: 'Comment posted.',
    empty: 'No comments yet. Start the conversation.',
    reply: 'Reply',
    sendReply: 'Post reply',
    cancel: 'Cancel',
    replying: 'Write a reply',
    like: 'Like',
    heart: 'Heart',
    rocket: 'Rocket',
    react: 'React',
    hide: 'Hide',
    show: 'Show',
    hidden: 'Hidden · moderators only',
    hiddenByAdmin: 'Comment hidden.',
    shownByAdmin: 'Comment is visible again.',
    loginRequired: 'Sign in with GitHub before doing that.',
    rateLimited: 'You’re moving too fast. Wait a moment and try again.',
    newAccountLinks: 'Link sharing is limited during the first day for new accounts. Please try again later.',
    requestError: 'That action did not work. Please try again.',
    tooLong: 'Comments can be up to 3000 characters.',
    badgeIn: 'Sign in with GitHub',
    writeOut: 'Sign in to write…',
    github: 'GitHub',
    emailPh: 'Sign in with your email…',
    emailSend: 'Send sign-in link',
    emailSent: 'We sent a sign-in link to your email. It works for 15 minutes; check your inbox.',
    emailBad: 'Enter a valid email.',
    alsoNews: "Also email me Magic's first news. I can unsubscribe at any time.",
    orGithub: 'or with GitHub',
    repos: 'repos',
    followers: 'followers',
    since: (y) => `since ${y}`,
    dateLocale: 'en',
  },
};

function node(tag, className, text) {
  const result = document.createElement(tag);
  if (className) result.className = className;
  if (text !== undefined) result.textContent = text;
  return result;
}

function brandAvatar() {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('class', 'girco-avatar-star');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('aria-hidden', 'true');
  const star = document.createElementNS('http://www.w3.org/2000/svg', 'path');
  star.setAttribute('d', 'M12 1 14.9 9.1 23 12l-8.1 2.9L12 23l-2.9-8.1L1 12l8.1-2.9z');
  svg.append(star);
  return svg;
}

/* Public GitHub profile of a commenter: avatar and an activity marker (public repos, followers,
   account age). Read from the public REST API, cached for a day per login in localStorage. */
const LOGIN = /^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$/;
const AVATARS = 'https://avatars.githubusercontent.com/';
const DAY = 86_400_000;
const profiles = new Map();

function cached(login) {
  try {
    const hit = JSON.parse(localStorage.getItem(`gh:${login}`) || 'null');
    return hit && Date.now() - hit.at < DAY ? hit.p : null;
  } catch {
    return null;
  }
}

function profile(login) {
  if (!LOGIN.test(login)) return Promise.resolve(null);
  if (!profiles.has(login)) {
    const hit = cached(login);
    profiles.set(
      login,
      hit
        ? Promise.resolve(hit)
        : fetch(`https://api.github.com/users/${login}`, { headers: { Accept: 'application/vnd.github+json' } })
            .then((r) => (r.ok ? r.json() : null))
            .then((u) => {
              if (!u || typeof u !== 'object') return null;
              const p = {
                avatar: typeof u.avatar_url === 'string' && u.avatar_url.startsWith(AVATARS) ? u.avatar_url : '',
                repos: Number(u.public_repos) || 0,
                followers: Number(u.followers) || 0,
                since: String(u.created_at || '').slice(0, 4),
              };
              try {
                localStorage.setItem(`gh:${login}`, JSON.stringify({ at: Date.now(), p }));
              } catch {
                /* storage full or blocked: fine, it is only a cache */
              }
              return p;
            })
            .catch(() => null),
    );
  }
  return profiles.get(login);
}

// People who signed in by email have no GitHub profile: their first letter stands in for it.
function letterAvatar(name) {
  return node('span', 'girco-avatar-letter', (name.trim()[0] || '?').toUpperCase());
}

function avatarImg(p) {
  const img = node('img', 'girco-avatar-img');
  img.src = `${p.avatar}${p.avatar.includes('?') ? '&' : '?'}s=64`;
  img.alt = '';
  img.width = 32;
  img.height = 32;
  img.loading = 'lazy';
  img.decoding = 'async';
  img.referrerPolicy = 'no-referrer';
  return img;
}

/* Fill avatars and markers in place, so the thread is not re-rendered for them. */
function decorate(root, copy, locale) {
  const fmt = new Intl.NumberFormat(locale, { notation: 'compact', maximumFractionDigits: 1 });
  root.querySelectorAll('[data-gh]').forEach((el) => {
    profile(el.dataset.gh).then((p) => {
      if (!p || !el.isConnected) return;
      if (el.classList.contains('girco-avatar') || el.classList.contains('girco-badge-pic')) {
        if (p.avatar) el.replaceChildren(avatarImg(p));
      } else if (el.classList.contains('girco-marker')) {
        const bits = [`${fmt.format(p.repos)} ${copy.repos}`, `${fmt.format(p.followers)} ${copy.followers}`];
        if (/^\d{4}$/.test(p.since)) bits.push(copy.since(p.since));
        el.textContent = bits.join(' · ');
      }
    });
  });
}

/* Office log events in the shared stream: an icon per kind, written as a system line. */
const ICONS = {
  task_added: '📋',
  task_moved: '↪️',
  doc_added: '📄',
  milestone_added: '🚩',
  milestone_done: '🏁',
  funding: '💰',
  award: '🏆',
  status: '📣',
  note: '✨',
};

function eventRow(ev, post, ago) {
  const li = node('li', 'girco-node girco-event');
  li.dataset.kind = ev.kind;
  const icon = node('span', 'girco-event-icon', ICONS[ev.type] || ICONS.note);
  icon.setAttribute('aria-hidden', 'true');
  const text = node('p', 'girco-event-text');
  text.append(node('b', 'girco-event-who', ev.who), document.createTextNode(` ${ev.text} `));
  if (ev.url) {
    const a = node('a', 'girco-event-link', post);
    a.href = ev.url;
    a.target = '_blank';
    a.rel = 'noopener noreferrer';
    text.append(a, ' ');
  }
  const time = node('time', 'girco-event-time', ago(ev.at));
  time.dateTime = ev.at;
  text.append(time);
  li.append(icon, text);
  return li;
}

function actionButton(label, action, className = 'girco-button') {
  const button = node('button', className, label);
  button.type = 'button';
  button.dataset.gircoAction = action;
  return button;
}

function makeForm(copy, lang, { reply = false, parent = '' } = {}) {
  const form = node('form', reply ? 'girco-form girco-reply-form' : 'girco-form');
  form.dataset.gircoForm = reply ? 'reply' : 'comment';
  if (parent) form.dataset.parent = parent;

  const id = `girco-message-${reply ? `reply-${parent}` : 'new'}`;
  const label = node('label', 'girco-label sr-only', reply ? copy.replying : copy.write);
  label.htmlFor = id;
  const input = node('textarea', 'girco-input');
  input.id = id;
  input.name = 'body';
  input.required = true;
  input.maxLength = 3000;
  input.rows = 1;
  input.placeholder = copy.placeholder;
  input.setAttribute('aria-describedby', `${id}-limit`);
  const limit = node('span', 'girco-limit sr-only', '3000');
  limit.id = `${id}-limit`;
  const submit = node('button', 'girco-button girco-button-primary girco-send', '➤');
  submit.type = 'submit';
  submit.setAttribute('aria-label', reply ? copy.sendReply : copy.send);
  const cancel = reply ? actionButton('×', 'cancel-reply', 'girco-button girco-button-quiet girco-cancel') : null;
  if (cancel) cancel.setAttribute('aria-label', copy.cancel);
  form.append(label, input, limit, submit);
  if (cancel) form.append(cancel);
  // one line that grows with the text; Enter sends, Shift+Enter starts a new line
  input.addEventListener('input', () => {
    limit.textContent = String(3000 - input.value.length);
    input.style.height = 'auto';
    input.style.height = `${Math.min(input.scrollHeight, 160)}px`;
  });
  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
      e.preventDefault();
      form.requestSubmit();
    }
  });
  form.lang = lang;
  return form;
}

function dateLabel(value, locale) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return '';
  return new Intl.DateTimeFormat(locale, { dateStyle: 'medium' }).format(date);
}

export function initComments() {
  const root = document.getElementById('girco-comments');
  if (!root) return;

  const lang = root.dataset.lang === 'tr' ? 'tr' : 'en';
  const copy = COPY[lang];
  let data = null;
  let notice = copy.loading;
  let loading = false;
  let office = document.officeEvents || { events: [], post: '' };
  const relative =
    typeof Intl.RelativeTimeFormat === 'function' ? new Intl.RelativeTimeFormat(lang, { numeric: 'auto' }) : null;
  const ago = (iso) => {
    const seconds = (Date.parse(iso) - Date.now()) / 1000;
    if (!relative || Number.isNaN(seconds)) return String(iso).slice(0, 16).replace('T', ' ');
    for (const [unit, size] of [
      ['day', 86400],
      ['hour', 3600],
      ['minute', 60],
    ]) {
      if (Math.abs(seconds) >= size) return relative.format(Math.round(seconds / size), unit);
    }
    return relative.format(0, 'minute');
  };

  // A comment from GitHub is one line in the stream, like the office's own events: the avatar
  // where an event has its icon, then the login, the activity marker, the text and the time, with
  // small reactions and Reply at the end.
  function renderComment(item, children) {
    const id = String(item.id ?? '');
    const author = typeof item.login === 'string' && item.login ? item.login : 'GitHub';
    const card = node('article', `girco-comment girco-line${item.hidden ? ' is-hidden' : ''}`);
    card.dataset.commentId = id;

    const avatar = node('span', 'girco-avatar');
    avatar.setAttribute('aria-hidden', 'true');
    const byEmail = item.provider === 'email';
    avatar.append(byEmail ? letterAvatar(author) : brandAvatar());
    const line = node('p', 'girco-line-text');
    if (byEmail) {
      line.append(node('strong', 'girco-author', author));
    } else if (LOGIN.test(author)) {
      avatar.dataset.gh = author;
      const name = node('a', 'girco-author', author);
      name.href = `https://github.com/${author}`;
      name.target = '_blank';
      name.rel = 'noopener noreferrer';
      const marker = node('span', 'girco-marker');
      marker.dataset.gh = author;
      line.append(name, marker);
    } else {
      line.append(node('strong', 'girco-author', author));
    }
    if (item.hidden && data.admin) line.append(node('span', 'girco-hidden-badge', copy.hidden));
    line.append(node('span', 'girco-comment-body', typeof item.body === 'string' ? item.body : ''));
    const stamp = Date.parse(item.created) || Number(item.created) || 0;
    if (stamp) {
      const iso = new Date(stamp).toISOString();
      const time = node('time', 'girco-date', ago(iso));
      time.dateTime = iso;
      time.title = dateLabel(iso, copy.dateLocale);
      line.append(time);
    }

    const controls = node('span', 'girco-comment-actions');
    const reactions = Array.isArray(item.reactions) ? item.reactions : [];
    const reactionLabels = [copy.like, copy.heart, copy.rocket];
    EMOJIS.forEach((emoji, index) => {
      const reaction = reactions.find((candidate) => candidate.emoji === emoji);
      const total = Number(reaction?.total) || 0;
      if (!data.login && !total) return; // logged out: only the reactions someone gave
      const button = actionButton(`${emoji} ${total || ''}`.trim(), 'react', 'girco-reaction');
      button.dataset.id = id;
      button.dataset.emoji = emoji;
      button.disabled = !data.login || Boolean(item.hidden);
      button.setAttribute('aria-label', `${copy.react}: ${reactionLabels[index]} (${total})`);
      button.setAttribute('aria-pressed', String(Boolean(reaction?.mine)));
      controls.append(button);
    });
    if (data.login && !item.hidden) {
      const reply = actionButton(copy.reply, 'reply', 'girco-line-action');
      reply.dataset.id = id;
      controls.append(reply);
    }
    if (data.admin) {
      const moderate = actionButton(
        item.hidden ? copy.show : copy.hide,
        item.hidden ? 'show' : 'hide',
        'girco-line-action',
      );
      moderate.dataset.id = id;
      controls.append(moderate);
    }
    if (controls.childElementCount) line.append(controls);

    const main = node('div', 'girco-line-main');
    main.append(line, node('div', 'girco-reply-wrap'));
    card.append(avatar, main);

    const article = node('li', 'girco-node');
    article.append(card);
    if (children.length) {
      const list = node('ol', 'girco-thread girco-thread-nested');
      children.forEach((child) => list.append(renderComment(child.item, child.children)));
      article.append(list);
    }
    return article;
  }

  function composer() {
    const row = node('div', 'girco-composer');
    if (data?.login) {
      const badge = node('span', 'girco-badge');
      const pic = node('span', 'girco-badge-pic');
      if (data.provider === 'email') pic.append(letterAvatar(data.login));
      else {
        pic.dataset.gh = data.login;
        pic.append(brandAvatar());
      }
      badge.append(pic, node('span', 'girco-badge-name', data.login));
      const out = actionButton('×', 'logout', 'girco-badge-out');
      out.setAttribute('aria-label', copy.signOut);
      out.title = copy.signOut;
      badge.append(out);
      row.append(badge, makeForm(copy, lang));
      return row;
    }
    // signed out: a one-line email sign-in (creators rarely have GitHub), GitHub as the second way
    const form = node('form', 'girco-form girco-email');
    form.dataset.gircoForm = 'email';
    form.noValidate = true;
    const label = node('label', 'sr-only', copy.emailPh);
    label.htmlFor = 'girco-email';
    const input = node('input', 'girco-input girco-email-input');
    input.id = 'girco-email';
    input.type = 'email';
    input.name = 'email';
    input.required = true;
    input.autocomplete = 'email';
    input.inputMode = 'email';
    input.maxLength = 254;
    input.placeholder = copy.emailPh;
    const send = node('button', 'girco-button girco-button-primary girco-send', '➤');
    send.type = 'submit';
    send.setAttribute('aria-label', copy.emailSend);
    send.title = copy.emailSend;
    form.append(label, input, send);
    const gh = node('a', 'girco-badge girco-badge-gh', copy.github);
    gh.href = `${API}/auth/login?lang=${lang}`;
    gh.title = copy.badgeIn;
    gh.setAttribute('aria-label', copy.badgeIn);
    row.append(form, gh);
    const news = node('label', 'girco-news');
    const box = node('input');
    box.type = 'checkbox';
    box.name = 'subscribe';
    news.append(box, node('span', '', copy.alsoNews));
    const wrap = node('div', 'girco-signin');
    wrap.append(row, news);
    return wrap;
  }

  function render() {
    const old = root.querySelector('.girco-thread');
    const keep = old && old.scrollHeight - old.scrollTop - old.clientHeight > 24 ? old.scrollTop : null;
    const shell = node('div', 'girco-shell');
    const status = node('p', 'girco-status', notice);
    status.setAttribute('role', 'status');
    status.setAttribute('aria-live', 'polite');

    const items = Array.isArray(data?.items) ? data.items : [];
    const visibleItems = items.filter((item) => item.hidden !== 2 && (data?.admin || !item.hidden));
    const time = (item) => Date.parse(item.created) || Number(item.created) || 0;
    visibleItems.sort((a, b) => time(a) - time(b));
    const byId = new Map(visibleItems.map((item) => [String(item.id), { item, children: [] }]));
    const topLevel = [];
    byId.forEach((entry) => {
      const parent = entry.item.parent == null ? null : byId.get(String(entry.item.parent));
      if (parent) parent.children.push(entry);
      else topLevel.push(entry);
    });
    // one stream: the office's events and the comments, oldest first, newest by the composer
    const stream = [
      ...office.events.map((ev) => ({ at: Date.parse(ev.at) || 0, ev })),
      ...topLevel.map((entry) => ({ at: time(entry.item), entry })),
    ].sort((a, b) => a.at - b.at);
    const list = node('ol', 'girco-thread');
    stream.forEach(({ ev, entry }) =>
      list.append(ev ? eventRow(ev, office.post, ago) : renderComment(entry.item, entry.children)),
    );
    if (stream.length) shell.append(list);
    if (data && !topLevel.length) shell.append(node('p', 'girco-empty', copy.empty));
    // messages first, newest at the bottom next to the one-line composer
    shell.append(status, composer());
    root.replaceChildren(shell);
    if (stream.length) list.scrollTop = keep ?? list.scrollHeight;
    decorate(root, copy, copy.dateLocale);
  }

  async function load(silent = false) {
    if (loading) return;
    loading = true;
    if (!silent) {
      notice = copy.loading;
      render();
    }
    try {
      const response = await fetch(`${API}/comments?page=${PAGE}`, {
        method: 'GET',
        mode: 'cors',
        credentials: 'include',
        cache: 'no-store',
        headers: { Accept: 'application/json' },
      });
      if (!response.ok) throw new Error('request failed');
      const result = await response.json();
      if (!result || typeof result !== 'object' || !Array.isArray(result.items)) throw new Error('bad response');
      data = {
        login: typeof result.login === 'string' ? result.login : null,
        provider: result.provider === 'email' ? 'email' : 'github',
        admin: result.admin === true,
        items: result.items.filter((item) => item && typeof item === 'object' && item.id != null),
      };
      notice = '';
      render();
    } catch {
      notice = data ? copy.loadError : copy.loadError;
      render();
    } finally {
      loading = false;
    }
  }

  async function send(payload) {
    try {
      const response = await fetch(`${API}/comments?page=${PAGE}`, {
        method: 'POST',
        mode: 'cors',
        credentials: 'include',
        cache: 'no-store',
        headers: { Accept: 'application/json', 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      if (response.status === 401 || response.status === 403) {
        notice = copy.loginRequired;
        render();
        return false;
      }
      if (response.status === 429) {
        notice = copy.rateLimited;
        render();
        return false;
      }
      if (response.status === 422) {
        notice = copy.newAccountLinks;
        render();
        return false;
      }
      if (!response.ok) throw new Error('request failed');
      return true;
    } catch {
      notice = copy.requestError;
      render();
      return false;
    }
  }

  root.addEventListener('click', async (event) => {
    const button = event.target.closest('button[data-girco-action]');
    if (!button || !root.contains(button)) return;
    const action = button.dataset.gircoAction;
    if (action === 'refresh') {
      await load();
      return;
    }
    if (action === 'cancel-reply') {
      button.closest('.girco-reply-wrap')?.replaceChildren();
      return;
    }
    if (action === 'reply') {
      const wrap = button.closest('.girco-comment')?.querySelector('.girco-reply-wrap');
      if (!wrap) return;
      if (wrap.firstElementChild) {
        wrap.replaceChildren();
      } else {
        wrap.append(makeForm(copy, lang, { reply: true, parent: button.dataset.id }));
        wrap.querySelector('textarea')?.focus();
      }
      return;
    }
    if (action === 'logout') {
      button.disabled = true;
      if (await send({ action: 'logout' })) {
        data = null;
        notice = '';
        await load();
      }
      return;
    }
    if (action === 'react' || action === 'hide' || action === 'show') {
      button.disabled = true;
      const id = Number(button.dataset.id);
      if (!Number.isSafeInteger(id)) return;
      const payload = action === 'react' ? { action, id, emoji: button.dataset.emoji } : { action, id };
      if (await send(payload)) {
        notice = action === 'hide' ? copy.hiddenByAdmin : action === 'show' ? copy.shownByAdmin : '';
        await load(true);
      }
    }
  });

  async function emailSignIn(form) {
    const input = form.elements.namedItem('email');
    const email = String(input?.value || '').trim();
    if (!input.checkValidity() || !email) {
      notice = copy.emailBad;
      render();
      return;
    }
    const subscribe = Boolean(root.querySelector('.girco-news input')?.checked);
    const send = form.querySelector('button[type="submit"]');
    if (send) send.disabled = true;
    try {
      const response = await fetch(`${API}/auth/email`, {
        method: 'POST',
        mode: 'cors',
        credentials: 'omit',
        cache: 'no-store',
        headers: { Accept: 'application/json', 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, lang, subscribe }),
      });
      notice =
        response.status === 429
          ? copy.rateLimited
          : response.status === 400
            ? copy.emailBad
            : response.ok
              ? copy.emailSent
              : copy.requestError;
    } catch {
      notice = copy.requestError;
    }
    render();
  }

  root.addEventListener('submit', async (event) => {
    const form = event.target.closest('form[data-girco-form]');
    if (!form || !root.contains(form)) return;
    event.preventDefault();
    if (form.dataset.gircoForm === 'email') {
      await emailSignIn(form);
      return;
    }
    const input = form.elements.namedItem('body');
    const body = typeof input?.value === 'string' ? input.value.trim() : '';
    if (!body) {
      input?.focus();
      return;
    }
    if (body.length > 3000) {
      notice = copy.tooLong;
      render();
      return;
    }
    const submit = form.querySelector('button[type="submit"]');
    if (submit) {
      submit.disabled = true;
      submit.textContent = copy.sending;
    }
    const parent = form.dataset.parent;
    const parentId = parent === undefined ? null : Number(parent);
    if (parent && !Number.isSafeInteger(parentId)) {
      notice = copy.requestError;
      render();
      return;
    }
    const payload = parent ? { action: 'post', body, parent: parentId } : { action: 'post', body };
    if (await send(payload)) {
      await load(true);
      notice = copy.sent;
      render();
      root.querySelector('.girco-form textarea[name="body"]')?.focus();
    } else if (submit?.isConnected) {
      submit.disabled = false;
      submit.textContent = parent ? copy.sendReply : copy.send;
    }
  });

  let pending = false;
  const refresh = () => {
    if (root.contains(document.activeElement)) pending = true;
    else render();
  };
  document.addEventListener('office:events', (e) => {
    if (e.detail && Array.isArray(e.detail.events)) office = e.detail;
    refresh();
  });
  root.addEventListener('focusout', () =>
    setTimeout(() => {
      if (pending && !root.contains(document.activeElement)) {
        pending = false;
        render();
      }
    }),
  );

  render();
  load();
  window.setInterval(() => {
    if (document.visibilityState === 'visible' && !root.contains(document.activeElement)) load(true);
  }, 30000);
}
