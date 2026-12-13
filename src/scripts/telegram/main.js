/**
 * Creator Team · Telegram preview (/telegram/): an internal review page behind a joke gate.
 * Bundled by tools/build.py into assets/telegram.<hash>.js, loaded at the end of the body.
 */
import { drawLandscape } from './landscape.js';
import { initPreview } from './preview.js';
import { initGate } from './gate.js';

const sky = document.getElementById('land');
drawLandscape(sky);
initPreview();
initGate(sky);
