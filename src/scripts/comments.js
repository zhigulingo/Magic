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
    placeholder: 'Fikrini, sorunu ya da bir selamı yaz…',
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
    placeholder: 'Share an idea, a question, or just say hello…',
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
  const label = node('label', 'girco-label', reply ? copy.replying : copy.write);
  label.htmlFor = id;
  const input = node('textarea', 'girco-input');
  input.id = id;
  input.name = 'body';
  input.required = true;
  input.maxLength = 3000;
  input.rows = reply ? 3 : 4;
  input.placeholder = copy.placeholder;
  input.setAttribute('aria-describedby', `${id}-limit`);
  const limit = node('span', 'girco-limit', '3000');
  limit.id = `${id}-limit`;
  const controls = node('div', 'girco-form-controls');
  const submit = node('button', 'girco-button girco-button-primary', reply ? copy.sendReply : copy.send);
  submit.type = 'submit';
  const cancel = reply ? actionButton(copy.cancel, 'cancel-reply', 'girco-button girco-button-quiet') : null;
  controls.append(submit);
  if (cancel) controls.append(cancel);
  form.append(label, input, limit, controls);
  input.addEventListener('input', () => {
    limit.textContent = String(3000 - input.value.length);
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

  function renderComment(item, children) {
    const id = String(item.id ?? '');
    const author = typeof item.login === 'string' && item.login ? item.login : 'GitHub';
    const card = node('article', `girco-comment${item.hidden ? ' is-hidden' : ''}`);
    card.dataset.commentId = id;

    const heading = node('header', 'girco-comment-head');
    const avatar = node('span', 'girco-avatar');
    avatar.setAttribute('aria-hidden', 'true');
    avatar.append(brandAvatar());
    const identity = node('div', 'girco-identity');
    identity.append(node('strong', 'girco-author', author));
    const created = dateLabel(item.created, copy.dateLocale);
    if (created) {
      const time = node('time', 'girco-date', created);
      time.dateTime = String(item.created);
      identity.append(time);
    }
    heading.append(avatar, identity);
    if (item.hidden && data.admin) heading.append(node('span', 'girco-hidden-badge', copy.hidden));

    const body = node('div', 'girco-comment-body', typeof item.body === 'string' ? item.body : '');
    const controls = node('div', 'girco-comment-actions');
    const reactions = Array.isArray(item.reactions) ? item.reactions : [];
    const reactionLabels = [copy.like, copy.heart, copy.rocket];
    EMOJIS.forEach((emoji, index) => {
      const reaction = reactions.find((candidate) => candidate.emoji === emoji);
      const total = Number(reaction?.total) || 0;
      const button = actionButton(`${emoji} ${total || ''}`.trim(), 'react', 'girco-reaction');
      button.dataset.id = id;
      button.dataset.emoji = emoji;
      button.disabled = !data.login || Boolean(item.hidden);
      button.setAttribute('aria-label', `${copy.react}: ${reactionLabels[index]} (${total})`);
      button.setAttribute('aria-pressed', String(Boolean(reaction?.mine)));
      controls.append(button);
    });

    if (data.login && !item.hidden) {
      const reply = actionButton(copy.reply, 'reply', 'girco-button girco-button-quiet');
      reply.dataset.id = id;
      controls.append(reply);
    }
    if (data.admin) {
      const moderate = actionButton(item.hidden ? copy.show : copy.hide, item.hidden ? 'show' : 'hide', 'girco-button girco-button-quiet');
      moderate.dataset.id = id;
      controls.append(moderate);
    }

    card.append(heading, body, controls);
    const wrap = node('div', 'girco-reply-wrap');
    card.append(wrap);

    const article = node('li', 'girco-node');
    article.append(card);
    if (children.length) {
      const list = node('ol', 'girco-thread girco-thread-nested');
      children.forEach((child) => list.append(renderComment(child.item, child.children)));
      article.append(list);
    }
    return article;
  }

  function render() {
    const shell = node('div', 'girco-shell');
    const top = node('div', 'girco-topline');
    const status = node('p', 'girco-status', notice);
    status.setAttribute('role', 'status');
    status.setAttribute('aria-live', 'polite');
    top.append(status, actionButton(copy.refresh, 'refresh', 'girco-button girco-button-quiet'));

    const community = node('div', 'girco-community');
    if (data?.login) {
      const who = node('p', 'girco-signed-in');
      who.append(document.createTextNode(`${copy.signedIn} `), node('strong', '', data.login));
      community.append(who, actionButton(copy.signOut, 'logout', 'girco-button girco-button-quiet'));
    } else {
      const invitation = node('p', 'girco-login-hint', copy.signInHint);
      const login = node('a', 'girco-button girco-button-primary', copy.signIn);
      login.href = `${API}/auth/login?lang=${lang}`;
      community.append(invitation, login);
    }

    shell.append(top, community);
    if (data?.login) shell.append(makeForm(copy, lang));

    const items = Array.isArray(data?.items) ? data.items : [];
    const visibleItems = items.filter((item) => item.hidden !== 2 && (data?.admin || !item.hidden));
    if (!visibleItems.length && data) {
      shell.append(node('p', 'girco-empty', copy.empty));
    } else if (visibleItems.length) {
      const byId = new Map(visibleItems.map((item) => [String(item.id), { item, children: [] }]));
      const topLevel = [];
      byId.forEach((entry) => {
        const parent = entry.item.parent == null ? null : byId.get(String(entry.item.parent));
        if (parent) parent.children.push(entry);
        else topLevel.push(entry);
      });
      const list = node('ol', 'girco-thread');
      topLevel.forEach((entry) => list.append(renderComment(entry.item, entry.children)));
      shell.append(list);
    }
    root.replaceChildren(shell);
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
      const payload = action === 'react'
        ? { action, id, emoji: button.dataset.emoji }
        : { action, id };
      if (await send(payload)) {
        notice = action === 'hide' ? copy.hiddenByAdmin : action === 'show' ? copy.shownByAdmin : '';
        await load(true);
      }
    }
  });

  root.addEventListener('submit', async (event) => {
    const form = event.target.closest('form[data-girco-form]');
    if (!form || !root.contains(form)) return;
    event.preventDefault();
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

  render();
  load();
  window.setInterval(() => {
    if (document.visibilityState === 'visible' && !root.contains(document.activeElement)) load(true);
  }, 30000);
}
