/**
 * Flip-clock countdown to launch (1 January 2027, 00:00 Istanbul).
 * Digits update on the wall-clock second; the screen-reader text once a minute.
 * At zero the page switches by itself, also when it is already open: the sign above the clock says
 * that Karne is live, the note under the headline appears, the clock counts up from the launch and
 * the fireworks go on without a pause for the first day.
 */

const pad = (n) => String(n).padStart(2, '0');

const FIRST_DAY = 86400000;

function split(msLeft) {
  const s = Math.floor(msLeft / 1000);
  return [Math.floor(s / 86400), Math.floor(s / 3600) % 24, Math.floor(s / 60) % 60, s % 60];
}

export function initCountdown({ launch, units, timer, timerLive }) {
  const digits = document.querySelectorAll('[data-cd]');
  if (!launch || !digits.length) return;

  const srText = document.querySelector('[data-timer-text]');
  const liveNote = document.querySelector('.live');
  const sign = document.querySelector('.scene-launch');
  const scene = document.querySelector('.scene');
  let live = false;
  let lastMinute = -1;

  const tick = () => {
    const left = launch - Date.now();
    if (left <= 0 && !live) {
      live = true;
      lastMinute = -1;
      if (liveNote) liveNote.hidden = false;
      if (sign?.dataset.live) sign.textContent = sign.dataset.live;
      scene?.classList.add('is-launched');
    }
    if (live) scene?.classList.toggle('is-launch-day', -left < FIRST_DAY);
    // whole seconds: rounded up before the launch, so that zero falls exactly on it
    const parts = split(left > 0 ? left + 999 : -left);

    digits.forEach((el) => {
      const value = pad(parts[Number(el.dataset.cd)]);
      if (el.textContent !== value) el.textContent = value;
    });

    const minute = Math.floor(Math.abs(left) / 60000);
    if (srText && minute !== lastMinute) {
      lastMinute = minute;
      srText.textContent = `${live ? timerLive : timer}: ${parts[0]} ${units[0]}, ${parts[1]} ${units[1]}, ${parts[2]} ${units[2]}`;
    }
  };

  const loop = () => {
    tick();
    setTimeout(loop, 1000 - (Date.now() % 1000) + 5);
  };
  loop();
}
