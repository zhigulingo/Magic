/**
 * The Telegram mock-up: link card vs. video post, before/after cover, light/dark chat,
 * the video player, copy buttons, the meta-tag dialog and the launch checklist.
 */
import { t, onLang } from './i18n.js';

export function initPreview() {
  const $ = (s) => document.querySelector(s),
    $$ = (s) => [...document.querySelectorAll(s)],
    icon = (id) => '<svg><use href="#' + id + '"/></svg>';
  const url = $('.url').href,
    stage = $('#stage'),
    video = $('video'),
    play = $('#play'),
    action = $('#action'),
    modal = $('dialog');
  const caption = 'Creator Team ✨\nAn AI content team for creators.\nLaunch: 01.01.2027.\n' + url;
  const code = document.getElementById('share-meta').textContent;
  $('#codeblock').textContent = code;
  video.muted = true;
  video.src = video.dataset.src; // download links and posters carry their hashed URLs in the markup
  const doodles =
    '<svg xmlns="http://www.w3.org/2000/svg" width="148" height="146" fill="none" stroke="#aac7e2" stroke-width="1.45" stroke-linejoin="round"><path d="m13 18 24-10-5 22-8-5-4 3 1-6 9-9-12 9zM99 11l3 7 8 1-6 6 2 7-7-3-7 3 1-7-6-6 8-1zM10 96l4 7 7 3-7 3-4 8-3-8-6-3 6-3zM124 80l7-7 5 5-7 7-5 1zM65 94l17-4 4 11-18 4zM61 28l6-6m-6 0 6 6M46 125l6 6m0-6-6 6"/><circle cx="52" cy="61" r="11"/><path d="M46 63q6 8 12 0M49 59h1m5 0h1M116 127c-16-8-6-17 0-11 4-8 18-2 0 11z"/><circle cx="106" cy="59" r="3"/><circle cx="12" cy="66" r="2"/><circle cx="94" cy="133" r="2"/></svg>';
  $('.thread').style.setProperty('--doodle', 'url("data:image/svg+xml,' + encodeURIComponent(doodles) + '")');
  let timer,
    last = 'link';
  function notify(s) {
    clearTimeout(timer);
    const toast = $('.toast');
    (modal.open ? modal : document.body).append(toast);
    toast.textContent = s;
    timer = setTimeout(() => (toast.textContent = ''), 2500);
  }
  async function copy(s, ok) {
    try {
      await navigator.clipboard.writeText(s);
    } catch {
      let el = document.createElement('textarea');
      el.value = s;
      el.style.cssText = 'position:fixed;left:-100vw;top:0';
      (modal.open ? modal : document.body).append(el);
      el.select();
      let success = false;
      try {
        success = document.execCommand('copy');
      } catch {}
      el.remove();
      if (!success) {
        window.prompt(t('copy.prompt'), s);
        return;
      }
    }
    notify(ok);
  }
  function change(mode) {
    if (mode !== 'old') last = mode;
    stage.dataset.mode = mode;
    $$('.opt').forEach((b) => b.setAttribute('aria-pressed', b.dataset.mode === (mode === 'old' ? 'link' : mode)));
    $('#old').setAttribute('aria-pressed', mode === 'old');
    $('#new').setAttribute('aria-pressed', mode !== 'old');
    labels();
    video.pause();
    if (video.readyState) video.currentTime = 0;
    if (mode === 'video' && !matchMedia('(prefers-reduced-motion: reduce)').matches) video.play().catch(() => {});
  }
  action.onclick = () => (stage.dataset.mode === 'video' ? $('[data-file=mp4]').click() : copy(url, t('toast.link')));
  $$('.opt').forEach((b) => (b.onclick = () => change(b.dataset.mode)));
  $('#old').onclick = () => change('old');
  $('#new').onclick = () => change(last);
  $('.theme').onclick = function () {
    const light = $('.phone').classList.toggle('light');
    this.innerHTML = icon(light ? 'moon' : 'sun');
    labels();
  };
  play.onclick = () => (video.paused ? video.play().catch(() => notify(t('toast.nomp4'))) : video.pause());
  function state() {
    play.classList.toggle('playing', !video.paused);
    $('.playicon').textContent = video.paused ? '▶' : 'Ⅱ';
    play.setAttribute('aria-label', t(video.paused ? 'video.play' : 'video.pause'));
  }
  video.onpause = video.onplay = state;
  video.ontimeupdate = () => ($('.clock').textContent = '0:0' + Math.ceil(6 - video.currentTime));
  $('#caption').onclick = () => copy(caption, t('toast.caption'));
  $('#showcode').onclick = () => modal.showModal();
  $('#closeModal').onclick = () => modal.close();
  $('#copycode').onclick = () => copy(code, t('toast.code'));
  modal.onclick = (e) => {
    if (e.target === modal && !e.target.matches(':hover')) modal.close();
  };
  /* everything the scripts write themselves, in the current language */
  function labels() {
    const mode = stage.dataset.mode;
    $('#explain').textContent = t('explain.' + mode);
    action.innerHTML = mode === 'video' ? icon('down') : icon('copy');
    action.append(t(mode === 'video' ? 'action.mp4' : 'action.copy'));
    const theme = $('.theme');
    theme.title = t($('.phone').classList.contains('light') ? 'theme.dark' : 'theme.light');
    theme.setAttribute('aria-label', theme.title);
    $('#progress').textContent = t('qa.progress', { n: $$('.qa input:checked').length });
    state();
  }
  onLang(labels);
  change('link');
  $$('.qa input').forEach((x) => (x.onchange = labels));
}
