/**
 * Yaratıcı Ekip · countdown page.
 * Entry point: bundled and minified by tools/build.py into assets/app.<hash>.js.
 */
import { readConfig } from './config.js';
import { initCountdown } from './countdown.js';
import { initChat } from './chat.js';
import { initOffice } from './office.js';
import { initFavicon } from './favicon.js';

const config = readConfig();

initCountdown(config);
initChat(config);
initOffice(config);
initFavicon();
