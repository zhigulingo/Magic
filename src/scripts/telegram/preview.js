/**
 * The Telegram mock-up: link card vs. video post, before/after cover, light/dark chat,
 * the video player, copy buttons, the meta-tag dialog and the launch checklist.
 */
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
        window.prompt('Скопируйте текст', s);
        return;
      }
    }
    notify(ok);
  }
  const texts = {
    link: 'При отправке URL Telegram сам выбирает превью. Рассчитывайте на картинку без автозапуска.',
    old: 'Прежняя обложка с таймером и двумя комнатами. Нажмите «После», чтобы увидеть новый вариант.',
    video: 'Ролик можно запустить в чате. Автозапуск зависит от настроек зрителя. На сайт ведёт ссылка под видео.',
  };
  function change(mode) {
    if (mode !== 'old') last = mode;
    stage.dataset.mode = mode;
    $$('.opt').forEach((b) => b.setAttribute('aria-pressed', b.dataset.mode === (mode === 'old' ? 'link' : mode)));
    $('#old').setAttribute('aria-pressed', mode === 'old');
    $('#new').setAttribute('aria-pressed', mode !== 'old');
    $('#explain').textContent = texts[mode];
    action.innerHTML = mode === 'video' ? icon('down') + 'Скачать MP4' : icon('copy') + 'Скопировать ссылку';
    video.pause();
    if (video.readyState) video.currentTime = 0;
    if (mode === 'video' && !matchMedia('(prefers-reduced-motion: reduce)').matches) video.play().catch(() => {});
  }
  action.onclick = () =>
    stage.dataset.mode === 'video' ? $('[data-file=mp4]').click() : copy(url, 'Ссылка скопирована');
  $$('.opt').forEach((b) => (b.onclick = () => change(b.dataset.mode)));
  $('#old').onclick = () => change('old');
  $('#new').onclick = () => change(last);
  $('.theme').onclick = function () {
    const light = $('.phone').classList.toggle('light');
    this.innerHTML = icon(light ? 'moon' : 'sun');
    this.title = light ? 'Тёмная тема чата' : 'Светлая тема чата';
    this.setAttribute('aria-label', this.title);
  };
  play.onclick = () =>
    video.paused ? video.play().catch(() => notify('Загрузите MP4 для просмотра в плеере')) : video.pause();
  function state() {
    play.classList.toggle('playing', !video.paused);
    $('.playicon').textContent = video.paused ? '▶' : 'Ⅱ';
    play.setAttribute('aria-label', video.paused ? 'Воспроизвести видео' : 'Приостановить видео');
  }
  video.onpause = video.onplay = state;
  video.ontimeupdate = () => ($('.clock').textContent = '0:0' + Math.ceil(6 - video.currentTime));
  $('#caption').onclick = () => copy(caption, 'Подпись со ссылкой скопирована');
  $('#showcode').onclick = () => modal.showModal();
  $('#closeModal').onclick = () => modal.close();
  $('#copycode').onclick = () => copy(code, 'Код скопирован');
  modal.onclick = (e) => {
    if (e.target === modal && !e.target.matches(':hover')) modal.close();
  };
  change('link');
  $$('.qa input').forEach(
    (x) => (x.onchange = () => ($('#progress').textContent = $$('.qa input:checked').length + ' из 4')),
  );
}
