/**
 * The headline now and then retypes itself: "We are building… ✨ Magic?" is erased letter by letter
 * and "We are making… ✨ Big numbers" is typed in its place, then back, with the caret that already
 * blinks after it. Its height is reserved for the taller of the two, so nothing below jumps.
 * Screen readers keep the first line (aria-label on the h1). With reduced motion it stays still.
 */
const HOLD_MAIN = 8000;
const HOLD_ALT = 5000;
const TYPE_MS = 55;
const ERASE_MS = 28;

export function initHeadline() {
  const h1 = document.querySelector('h1[data-alt-lead]');
  const lead = h1?.querySelector('.h1-lead');
  const em = h1?.querySelector('.h1-em');
  const star = h1?.querySelector('.sparkle');
  if (!h1 || !lead || !em || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const states = [
    { lead: lead.textContent, em: em.textContent },
    { lead: h1.dataset.altLead || '', em: h1.dataset.altEm || '' },
  ];
  if (!states[1].lead && !states[1].em) return;

  const set = (s) => {
    lead.textContent = s.lead;
    em.textContent = s.em;
    if (star) star.hidden = false;
  };
  const reserve = () => {
    h1.style.minHeight = '';
    let tallest = 0;
    for (const s of states) {
      set(s);
      tallest = Math.max(tallest, h1.offsetHeight);
    }
    set(states[current]);
    h1.style.minHeight = `${tallest}px`;
  };
  let current = 0;
  reserve();
  addEventListener('resize', () => {
    if (!busy) reserve();
  });

  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  let busy = false;
  const erase = async () => {
    while (em.textContent) {
      em.textContent = em.textContent.slice(0, -1);
      await wait(ERASE_MS);
    }
    if (star) star.hidden = true;
    while (lead.textContent) {
      lead.textContent = lead.textContent.slice(0, -1);
      await wait(ERASE_MS);
    }
  };
  const type = async (s) => {
    for (const ch of s.lead) {
      lead.textContent += ch;
      await wait(TYPE_MS);
    }
    if (star) star.hidden = false;
    for (const ch of s.em) {
      em.textContent += ch;
      await wait(TYPE_MS);
    }
  };
  const cycle = async () => {
    await wait(current ? HOLD_ALT : HOLD_MAIN);
    if (document.hidden) return cycle(); // not while nobody looks
    busy = true;
    await erase();
    current = 1 - current;
    await type(states[current]);
    busy = false;
    cycle();
  };
  cycle();
}
