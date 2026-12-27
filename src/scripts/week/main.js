/** The weekly page (tools/week.py): story or post card, saving, sharing, the text to copy, the chat theme. */
import { drawLandscape } from '../telegram/landscape.js';
import { drawCard } from './card.js';

const $ = (s) => document.querySelector(s);
const data = JSON.parse($('#week-data').textContent);
const stage = $('#stage');
const save = $('[data-save]');
const format = () => stage.dataset.format;
const icon = (id) => `<svg aria-hidden="true"><use href="#${id}"/></svg>`;

let timer;
const notify = (s) => {
  clearTimeout(timer);
  const toast = $('.toast');
  toast.textContent = s;
  timer = setTimeout(() => (toast.textContent = ''), 2500);
};

const load = (src) =>
  new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = reject;
    img.src = src;
  });

const blobOf = (canvas) => new Promise((resolve) => canvas.toBlob(resolve, 'image/png'));

// phones can hand the picture straight to Instagram, LinkedIn or Telegram; elsewhere it is downloaded
const probe = () => {
  try {
    const file = new File([new Blob(['x'], { type: 'image/png' })], 'x.png', { type: 'image/png' });
    return matchMedia('(pointer: coarse)').matches && !!navigator.canShare?.({ files: [file] });
  } catch {
    return false;
  }
};

async function start() {
  drawLandscape($('#land'));
  const [office, name] = await Promise.all([
    load(data.images.office),
    load(data.images.name),
    document.fonts?.load('700 40px "Karne Pixel"', 'Şığ 0123').catch(() => {}),
  ]);
  const files = {};
  for (const canvas of document.querySelectorAll('[data-card]')) {
    const kind = canvas.dataset.card;
    drawCard(canvas, kind, data, { office, name });
    // ready before the tap: Safari only opens the share sheet right after one
    const blob = await blobOf(canvas);
    if (blob) files[kind] = new File([blob], `karne-${data.slug}-${kind}.png`, { type: 'image/png' });
  }
  document.documentElement.classList.add('is-drawn');

  const canShare = probe();
  if (canShare) save.lastElementChild.textContent = data.text.share;
  save.addEventListener('click', async () => {
    const file = files[format()];
    if (!file) return;
    if (canShare) {
      try {
        return await navigator.share({ files: [file] });
      } catch (e) {
        if (e.name === 'AbortError') return;
      }
    }
    const a = document.createElement('a');
    a.href = URL.createObjectURL(file);
    a.download = file.name;
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 30000);
    notify(data.text.saved);
  });
}

document.querySelectorAll('.opt').forEach((b) =>
  b.addEventListener('click', () => {
    stage.dataset.format = b.dataset.format;
    document.querySelectorAll('.opt').forEach((o) => o.setAttribute('aria-pressed', String(o === b)));
  }),
);
$('[data-copy]').addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText(data.caption);
    notify(data.text.copied);
  } catch {
    window.prompt(data.text.prompt, data.caption);
  }
});
$('[data-theme]').addEventListener('click', (e) => {
  const light = $('.phone').classList.toggle('light');
  const b = e.currentTarget;
  b.innerHTML = icon(light ? 'moon' : 'sun');
  b.title = data.text[light ? 'dark' : 'light'];
  b.setAttribute('aria-label', b.title);
});
start();
