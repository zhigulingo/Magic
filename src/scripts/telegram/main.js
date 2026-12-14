/**
 * Creator Team · Telegram preview (/telegram/): an internal review page behind a joke gate.
 * Bundled by tools/build.py into assets/telegram.<hash>.js, loaded at the end of the body.
 */
import { drawLandscape } from './landscape.js';
import { initPreview } from './preview.js';
import { initGate } from './gate.js';
import { getLang, setLang } from './i18n.js';
import { initCta } from './cta.js';

const sky = document.getElementById('land');
drawLandscape(sky);
initPreview();
setLang(getLang());
document.querySelectorAll('[data-page-locale]').forEach((b) => {
  b.addEventListener('click', () => setLang(b.dataset.pageLocale));
});
initGate(sky);
initCta();
