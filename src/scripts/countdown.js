/**
 * Flip-clock countdown to launch (1 January 2027, 00:00 Istanbul).
 * Digits update on the wall-clock second; the screen-reader text once a minute.
 */

const pad = (n) => String(n).padStart(2, '0');

function split(msLeft) {
  const s = Math.floor(msLeft / 1000);
  return [Math.floor(s / 86400), Math.floor(s / 3600) % 24, Math.floor(s / 60) % 60, s % 60];
}

export function initCountdown({ launch, units, timer }) {
  const digits = document.querySelectorAll('[data-cd]');
  if (!launch || !digits.length) return;

  const srText = document.querySelector('[data-timer-text]');
  const liveNote = document.querySelector('.live');
  let lastMinute = -1;

  const tick = () => {
    const left = Math.max(0, launch - Date.now());
    const parts = split(left);

    digits.forEach((el) => {
      const value = pad(parts[Number(el.dataset.cd)]);
      if (el.textContent !== value) el.textContent = value;
    });

    const minute = Math.floor(left / 60000);
    if (srText && minute !== lastMinute) {
      lastMinute = minute;
      srText.textContent = `${timer}: ${parts[0]} ${units[0]}, ${parts[1]} ${units[1]}, ${parts[2]} ${units[2]}`;
    }

    if (left === 0) {
      if (liveNote) liveNote.hidden = false;
      return false;
    }
    return true;
  };

  const schedule = () => setTimeout(() => tick() && schedule(), 1000 - (Date.now() % 1000) + 5);
  if (tick()) schedule();
}
