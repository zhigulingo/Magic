/**
 * Yaratıcı Ekip · countdown page.
 * Entry point: bundled and minified by tools/build.py into assets/app.<hash>.js.
 */
import { readConfig } from './config.js';
import { initCountdown } from './countdown.js';
import { initChat } from './chat.js';
import { initOffice } from './office.js';
import { initSparkle } from './sparkle.js';
import { initPan } from './pan.js';
import { initNews } from './news.js';
import { initWalkers } from './walkers.js';

import { initAgents } from './agents.js';
import { initComments } from './comments.js';
import { initSignup } from './signup.js';
import { initSparks } from './sparks.js';
import { initHeadline } from './headline.js';
import { initKarne } from './karne.js';
import { initCofounders } from './cofounders.js';
import { initNewYear } from './newyear.js';
import { initStardust } from './stardust.js';
import { initLive } from './live.js';
import { initVisits } from './visits.js';
const config = readConfig();

initCountdown(config);
initChat(config);
initOffice(config);
initSparkle();
initPan();
initNews(config);
initWalkers();
initAgents();
initComments();
initSignup();
initSparks();
initHeadline();
initKarne();
initCofounders();
initNewYear();
initStardust();
initLive();
initVisits();
