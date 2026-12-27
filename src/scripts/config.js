/**
 * Page configuration, rendered by tools/build.py into
 * <script type="application/json" id="app-config"> (data, never executed).
 */

const EMPTY_OFFICE = { tasks: [], docs: [], milestones: [], events: [], presence: {} };

/** @returns {{launch: number, units: string[], timer: string, timerLive: string, chat: object, base: string, office: object}} */
export function readConfig() {
  const node = document.getElementById('app-config');
  let raw = {};
  try {
    raw = node ? JSON.parse(node.textContent) : {};
  } catch {
    raw = {};
  }
  return {
    launch: Number(raw.launch) || 0,
    units: Array.isArray(raw.units) ? raw.units : [],
    timer: typeof raw.timer === 'string' ? raw.timer : '',
    timerLive: typeof raw.timerLive === 'string' ? raw.timerLive : '',
    chat: raw.chat && typeof raw.chat === 'object' ? raw.chat : {},
    base: typeof raw.base === 'string' ? raw.base : '',
    office: raw.office && typeof raw.office === 'object' ? raw.office : EMPTY_OFFICE,
  };
}

export const pageLang = () => (document.documentElement.lang === 'tr' ? 'tr' : 'en');
