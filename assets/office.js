/* Yaratıcı Ekip: the project office.
   Draws the office on a pixel canvas from window.__YE.layouts + data/office.json,
   moves Gleb, Sude and the agent's drone, and polls the data file for new events. */
(() => {
  'use strict';
  const Y = window.__YE || {};
  const LAY = Y.layouts;
  if (!LAY) return;
  const lang = document.documentElement.lang === 'tr' ? 'tr' : 'en';
  const base = Y.base || '';
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const POLL_MS = 30000;

  let data = Y.office || { tasks: [], docs: [], milestones: [], events: [], presence: {} };
  const hidden = new Set();     // item ids drawn only once their errand finishes
  const override = {};          // id -> previous state while an errand plays

  /* ---------- tiny drawing kit (native pixels) ---------- */
  const OUT = '#0b0908';
  const R = (x, c, a, b, w, h) => { x.fillStyle = c; x.fillRect(a, b, w, h); };
  const B = (x, c, a, b, w, h, o = OUT) => { R(x, o, a, b, w, h); if (w > 2 && h > 2) R(x, c, a + 1, b + 1, w - 2, h - 2); };
  const disc = (x, c, cx, cy, r) => { for (let dy = -r; dy <= r; dy++) { const w = Math.floor(Math.sqrt(r * r - dy * dy + r * .8)); R(x, c, cx - w, cy + dy, w * 2 + 1, 1); } };
  const rng = seed => { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); };
  const layer = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return { c, x: c.getContext('2d') }; };
  const pick = (r, a) => a[Math.floor(r() * a.length)];

  /* ---------- sprites: 12x24, front-facing ---------- */
  const SPR = {
    gleb: { rows: [
      '...oooooo...', '..oGCCCCGo..', '.oGCCrrCCGo.', '.oGccccccGo.', '.oGhSSSShGo.', '.oGSeSSeSGo.',
      '.oGSSSSSSGo.', '.oGSmwwmSGo.', '.oGoSSSSoGo.', '..oGGssGGo..', '.oGGTGGTGGo.', 'oGGGTGGTGGGo',
      'oGgGGGGGGgGo', 'oGgGGGGGGgGo', 'oGgGGGGGGgGo', 'oSoggggggoSo', '..oJJJJJJo..', '..oJJjjJJo..',
      '..oJJooJJo..', '..oJJooJJo..', '..oJJooJJo..', '..oKKooKKo..', '.oKKKooKKKo.', '.oooo..oooo.'],
      pal: { o: '#120d0c', G: '#6f8a45', g: '#4b5f2e', C: '#5d5c66', c: '#3c3b43', r: '#d8323d', S: '#f0c09e', s: '#cf9476',
        h: '#9a7452', e: '#241816', m: '#7a3034', w: '#f4ece2', T: '#e4d3a3', J: '#3b4a6b', j: '#2c3852', K: '#e9e2d0' },
      arm: '#6f8a45' },
    sude: { rows: [
      '...oooooo...', '..oHHHHHHo..', '.oHhHHHHHHo.', '.oHHSSSSHHo.', '.oHSeSSeSHo.', '.oHSSSSSSHo.',
      '.oHSSmmSSHo.', '.oHHSSSSHHo.', '.oHHoSSoHHo.', '.oHaKPPKaHo.', 'oKaaKPPKaaKo', 'oKKKKPPKKKKo',
      'okKKKPPKKKKo', 'okKKKKKKKKKo', 'okKKKKKKKKKo', 'oSoKKKKKKoSo', '..oTTTTTTo..', '..oTTTTTTo..',
      '..oTTooTTo..', '..oTTooTTo..', '..oTTooTTo..', '..oBBooBBo..', '.oBBBooBBBo.', '.oooo..oooo.'],
      pal: { o: '#120d0c', H: '#3a2420', h: '#5c3a2c', a: '#b97a4a', S: '#f0c09e', e: '#1e1214', m: '#b2475a',
        K: '#34303e', k: '#4a4560', P: '#7a44b0', T: '#2a2530', B: '#5a3426' },
      arm: '#34303e' },
  };
  const BOT = { rows: ['...r...', '..ooo..', '.oBBBo.', 'oByyyBo', '.oBBBo.', '..o.o..'],
    pal: { o: '#120d0c', B: '#c9c0b0', y: '#ffc46b', r: '#e30a17' } };

  /* ---------- room (back layer) ---------- */
  function drawWindow(x, z) {
    const r = rng(7), { x: x0, y: y0, w, h } = z, hz = y0 + Math.round(h * .7);
    B(x, '#3e2a20', x0 - 2, y0 - 2, w + 4, h + 4);
    const sky = ['#0a090d', '#0e0c10', '#141013', '#1d1512', '#2a1d14'];
    for (let yy = y0; yy <= hz; yy++) {
      const t = (yy - y0) / (hz - y0) * (sky.length - 1), k = Math.floor(t), f = t - k;
      for (let xx = x0; xx < x0 + w; xx++) R(x, f > ((xx + yy) % 2 ? .25 : .75) ? sky[Math.min(k + 1, 4)] : sky[k], xx, yy, 1, 1);
    }
    for (let i = 0; i < w * h / 120; i++) R(x, pick(r, ['#e9e2d0', '#7a7064']), x0 + 1 + Math.floor(r() * (w - 2)), y0 + 1 + Math.floor(r() * h * .4), 1, 1);
    const mr = Math.max(3, Math.round(w / 13)), mx = x0 + Math.round(w * .24), my = y0 + mr + 3;
    disc(x, '#e8dcc0', mx, my, mr); disc(x, sky[0], mx + Math.ceil(mr * .6), my - 1, mr);
    R(x, '#e8dcc0', mx + mr + 2, my - 1, 1, 3); R(x, '#e8dcc0', mx + mr + 1, my, 3, 1);
    for (let i = 0; i < 3; i++) { const cx = x0 + Math.floor(r() * w * .8), cy = y0 + Math.round(h * (.25 + r() * .2)), cw = 8 + Math.floor(r() * w / 4);
      R(x, '#241b16', Math.max(x0, cx + 1), cy, Math.min(cw, x0 + w - cx - 1), 1); R(x, '#4a3624', Math.max(x0, cx), cy + 1, Math.min(cw, x0 + w - cx), 1); }
    for (let xx = x0; xx < x0 + w; xx++) { const t = (xx - x0) / w, top = hz - Math.round(3 + 4 * Math.max(0, 1 - Math.abs(t - .35) * 2.4) + (t > .7 ? 2 : 0));
      R(x, '#120e0c', xx, top, 1, hz - top + 1); if (r() < .4) R(x, pick(r, ['#ffc46b', '#e8913a', '#ffdd99']), xx, top + 1 + Math.floor(r() * (hz - top)), 1, 1); }
    const mq = x0 + Math.round(w * .32), bs = hz - 6;
    R(x, '#5a4128', mq - 7, bs - 2, 15, 3); disc(x, '#9a7442', mq, bs - 4, 4); R(x, '#c49a58', mq - 2, bs - 7, 1, 2); R(x, '#c49a58', mq, bs - 10, 1, 2);
    for (const dx of [-9, -6, 6, 9]) { R(x, '#c49a58', mq + dx, bs - (Math.abs(dx) > 7 ? 13 : 10), 1, Math.abs(dx) > 7 ? 13 : 10); }
    const gt = x0 + Math.round(w * .78);
    R(x, '#6a4f30', gt - 1, hz - 13, 3, 11); R(x, '#2a1f17', gt - 1, hz - 15, 3, 2); R(x, '#2a1f17', gt, hz - 17, 1, 2); R(x, '#ffc46b', gt - 1, hz - 12, 3, 1);
    const deck = hz - 1, ta = x0 + 3, tb = x0 + w - 4, top = deck - Math.max(7, Math.round(h / 5));
    for (const tx of [ta, tb]) R(x, '#b4ab9c', tx, top, 1, deck - top + 3);
    for (let xx = ta; xx <= tb; xx++) { const t = (xx - ta) / (tb - ta), cy = Math.round(top + (deck - 2 - top) * (1 - (2 * t - 1) ** 2));
      R(x, '#8a8276', xx, cy, 1, 1); if ((xx - ta) % 3 === 0 && cy < deck - 1) R(x, '#3a332d', xx, cy + 1, 1, deck - cy - 1); }
    R(x, '#3a2f25', x0, deck, w, 1); for (let xx = x0 + 1; xx < x0 + w; xx += 2) R(x, '#ffc46b', xx, deck, 1, 1);
    R(x, '#090808', x0, hz + 1, w, y0 + h - hz - 1);
    for (let xx = x0 + 1; xx < x0 + w; xx += 2) { if (r() < .5) continue;
      for (let yy = hz + 2; yy < y0 + h; yy++) { const f = (yy - hz) / (y0 + h - hz); if (r() < .5 - .35 * f) R(x, f < .4 ? pick(r, ['#c98a3c', '#ffc46b', '#7a5428']) : '#4a3220', xx, yy, 1, 1); } }
    R(x, '#3e2a20', x0 + (w >> 1), y0, 1, h); R(x, '#6b4a3a', x0 - 3, y0 + h + 2, w + 6, 2);
  }

  const NOTE = { gleb: '#cfe89a', sude: '#ffc9d6', agent: '#ffe08a' };
  const KIND = { brief: '#c0392b', research: '#2b6e8a', script: '#c98a3c', design: '#7a44b0', other: '#5f7a3a' };
  const COLS = ['todo', 'doing', 'done'], COLC = { todo: '#8a8276', doing: '#e8913a', done: '#4f9a4a' };

  function drawPlan(x, z, hits) {
    B(x, '#8a8276', z.x, z.y, z.w, z.h); R(x, '#efe2c8', z.x + 2, z.y + 2, z.w - 4, z.h - 4);
    const cw = Math.floor((z.w - 4) / 3), per = Math.max(1, Math.floor((cw - 2) / 8)), rows = Math.floor((z.h - 10) / 7);
    COLS.forEach((s, ci) => {
      const cx = z.x + 2 + ci * cw;
      if (ci) R(x, '#cfc2a6', cx, z.y + 2, 1, z.h - 4);
      R(x, COLC[s], cx + 2, z.y + 4, cw - 4, 2);
      const list = data.tasks.filter(t => !hidden.has(t.id) && (override[t.id] || t.status) === s);
      list.slice(0, per * rows).forEach((t, i) => {
        const nx = cx + 2 + (i % per) * 8, ny = z.y + 9 + Math.floor(i / per) * 7;
        R(x, '#00000033', nx + 1, ny + 1, 7, 6); R(x, NOTE[t.owner] || NOTE.agent, nx, ny, 7, 6);
        R(x, '#8a7a60', nx + 1, ny + 2, 4, 1); R(x, '#8a7a60', nx + 1, ny + 4, 3, 1); R(x, '#e30a17', nx + 3, ny, 1, 1);
        hits.push([nx, ny, 7, 6, t.title[lang] + ' · ' + statusName(s)]);
      });
    });
  }

  function drawArchive(x, z, hits) {
    B(x, '#3e2a20', z.x, z.y, z.w, z.h); R(x, '#1a120e', z.x + 2, z.y + 2, z.w - 4, z.h - 4);
    const n = Math.max(2, Math.floor((z.h - 4) / 13)), s = (z.h - 4) / n, per = Math.floor((z.w - 6) / 4);
    const docs = data.docs.filter(d => !hidden.has(d.id));
    for (let i = 0; i < n; i++) {
      const py = z.y + 2 + Math.round(s * (i + 1)) - 1;
      R(x, '#6b4a3a', z.x + 1, py, z.w - 2, 1);
      docs.slice(i * per, (i + 1) * per).forEach((d, k) => {
        const bh = Math.round(s) - 4, bx = z.x + 3 + k * 4, by = py - bh;
        R(x, KIND[d.kind] || KIND.other, bx, by, 3, bh); R(x, '#efe2c8', bx + 1, by + 2, 1, 2);
        hits.push([bx, by, 3, bh, d.title[lang]]);
      });
    }
  }

  function drawRoadmap(x, z, hits) {
    B(x, '#14100e', z.x, z.y, z.w, z.h, '#3e2a20');
    const mid = z.y + Math.round(z.h * .62), ms = data.milestones.filter(m => !hidden.has(m.id));
    const x0 = z.x + 5, x1 = z.x + z.w - 9, endX = z.x + z.w - 5;
    R(x, '#3a2f25', x0, mid, endX - x0, 1);
    const xs = ms.map((m, i) => ms.length === 1 ? x0 + 2 : Math.round(x0 + 2 + i * (x1 - x0 - 4) / (ms.length - 1)));
    let last = -1; ms.forEach((m, i) => { if (m.done && !override[m.id]) last = i; });
    if (last >= 0) R(x, '#ffc46b', x0, mid, xs[last] - x0 + 1, 1);
    ms.forEach((m, i) => {
      const sx = xs[i], done = m.done && !override[m.id];
      if (done) { R(x, '#c9c0b0', sx, mid - 7, 1, 7); R(x, '#ffc46b', sx + 1, mid - 7, 4, 3); }
      else B(x, '#14100e', sx - 1, mid - 1, 3, 3, '#8a8276');
      hits.push([sx - 2, mid - 8, 6, 10, m.title[lang] + (done ? ' ✓' : '')]);
    });
    R(x, '#e30a17', endX - 1, mid - 3, 3, 7); R(x, '#e30a17', endX - 3, mid - 1, 7, 3); R(x, '#ffdd99', endX, mid, 1, 1);
    hits.push([endX - 3, mid - 4, 7, 8, lang === 'tr' ? 'Lansman · 01.01.2027' : 'Launch · 01.01.2027']);
  }

  function drawLounge(x, z) {
    const big = z.w >= 32, cw = big ? z.w - 12 : z.w, cy = z.y + z.h - 12;
    B(x, '#3e2a20', z.x, cy, cw, 12); R(x, '#6b4a3a', z.x + 1, cy + 1, cw - 2, 1);
    B(x, '#2a2522', z.x + 2, cy - 11, 9, 11); R(x, '#e30a17', z.x + 8, cy - 9, 1, 1); R(x, '#0b0908', z.x + 4, cy - 5, 4, 4); R(x, '#e9dcc2', z.x + 5, cy - 3, 2, 2);
    for (const dx of [13, 16]) { if (dx + 2 < cw) { R(x, '#b5541c', z.x + dx, cy - 3, 2, 3); R(x, '#e9dcc2', z.x + dx, cy - 4, 2, 1); } }
    if (big) { const wx = z.x + z.w - 10; B(x, '#8a8276', wx, z.y + z.h - 15, 9, 15); B(x, '#9fc7d8', wx + 1, z.y + z.h - 26, 7, 12); R(x, '#d8eef6', wx + 2, z.y + z.h - 24, 1, 6); R(x, '#2b6e8a', wx + 3, z.y + z.h - 11, 3, 2); }
  }

  function drawPlant(x, px, py) {
    B(x, '#9a5634', px, py - 8, 8, 8);
    for (const [dx, dy] of [[-3, -12], [1, -15], [5, -13], [7, -10], [-2, -9], [3, -10]]) { B(x, '#4f7a3a', px + dx, py + dy, 5, 4); R(x, '#34552a', px + dx + 2, py + dy + 2, 1, 1); }
  }

  function drawBack(L) {
    const { c, x } = layer(L.W, L.H), hits = [];
    R(x, '#0a0908', 0, 0, L.W, L.H);
    R(x, '#1d1714', 0, L.ceil, L.W, L.wall - L.ceil);
    for (let i = 8; i < L.W; i += 16) R(x, '#211a16', i, L.ceil, 1, L.wall - L.ceil - 10);
    R(x, '#181210', 0, L.wall - 9, L.W, 9); R(x, '#2a201a', 0, L.wall - 10, L.W, 1); R(x, '#0e0b0a', 0, L.wall - 2, L.W, 2);
    R(x, '#141010', 0, 0, L.W, L.ceil); R(x, '#0b0908', 0, L.ceil - 1, L.W, 1);
    for (let i = 14; i < L.W - 20; i += 44) { R(x, '#3a2f25', i, L.ceil - 3, 22, 2); R(x, '#ffe7b8', i + 1, L.ceil - 2, 20, 1); }
    for (let i = 3, k = 0; i < L.W; i += 6, k++) R(x, ['#ffc46b', '#e8913a', '#ffdd99'][k % 3], i, L.ceil + 1 + (k % 2), 1, 1);
    R(x, '#231a15', 0, L.wall, L.W, L.H - L.wall);
    for (let yy = L.wall + 3, k = 0; yy < L.H; yy += 3 + Math.floor((yy - L.wall) / 14), k++) {
      R(x, '#1c1511', 0, yy, L.W, 1); for (let xx = (k * 13) % 31; xx < L.W; xx += 31) R(x, '#1c1511', xx, yy + 1, 1, 2);
    }
    const Z = L.zones;
    if (Z.window) drawWindow(x, Z.window);
    if (Z.plan) drawPlan(x, Z.plan, hits);
    if (Z.archive) drawArchive(x, Z.archive, hits);
    if (Z.roadmap) drawRoadmap(x, Z.roadmap, hits);
    if (Z.lounge) drawLounge(x, Z.lounge);
    if (L.neon) { const { x: nx, y: ny } = L.neon; x.strokeStyle = '#ff4a55'; R(x, '#ff4a55', nx, ny, 15, 1); R(x, '#ff4a55', nx, ny + 8, 15, 1); R(x, '#ff4a55', nx, ny, 1, 9); R(x, '#ff4a55', nx + 14, ny, 1, 9); R(x, '#ff4a55', nx + 3, ny + 9, 1, 2); R(x, '#ff4a55', nx + 2, ny + 11, 1, 1);
      for (const i of [4, 7, 10]) R(x, '#ffd2d5', nx + i, ny + 4, 1, 1); }
    if (L.poster) { const p = L.poster; B(x, '#efe2c8', p.x, p.y, p.w, p.h); R(x, '#e30a17', p.x + 2, p.y + 2, p.w - 4, p.h - 4);
      const cx = p.x + (p.w >> 1) - 1, cy = p.y + (p.h >> 1); disc(x, '#efe2c8', cx, cy, 3); disc(x, '#e30a17', cx + 1, cy, 2); R(x, '#efe2c8', cx + 4, cy, 1, 1); }
    return { c, hits };
  }

  /* ---------- desk (front layer) ---------- */
  function drawProp(x, p, top) {
    const [k, px, col] = p, by = top + 4;
    if (k === 'laptop') { B(x, '#b4ab9c', px, by - 10, 15, 10); R(x, '#d6cfc2', px + 1, by - 9, 13, 1); R(x, '#e30a17', px + 6, by - 6, 2, 2); R(x, '#8a8276', px - 1, by, 17, 2); }
    else if (k === 'notebook') { B(x, col, px, by - 1, 9, 4); R(x, '#efe2c8', px + 7, by, 1, 2); }
    else if (k === 'bottle') { B(x, '#9fc7d8', px, by - 9, 4, 10); R(x, '#d8eef6', px + 1, by - 7, 1, 5); R(x, '#2b6e8a', px, by - 11, 4, 2); }
    else if (k === 'mug') { B(x, col, px, by - 5, 5, 6); R(x, OUT, px + 5, by - 3, 1, 2); }
    else if (k === 'papers') { R(x, '#efe2c8', px, by, 8, 2); R(x, '#d6cfc2', px + 1, by - 1, 7, 1); }
    else if (k === 'books') { B(x, '#7a2a3a', px, by - 1, 11, 3); B(x, '#2b4d6e', px + 1, by - 3, 9, 3); B(x, '#c98a3c', px, by - 5, 10, 3); }
    else if (k === 'magazines') { B(x, '#efe2c8', px, by, 10, 2); B(x, '#e30a17', px + 1, by - 1, 9, 2); B(x, '#ffc46b', px, by - 2, 9, 2); }
    else if (k === 'plant') { B(x, '#9a5634', px, by - 4, 6, 5); B(x, '#4f7a3a', px - 1, by - 9, 4, 5); B(x, '#4f7a3a', px + 3, by - 10, 4, 6); }
  }

  function drawFront(L) {
    const { c, x } = layer(L.W, L.H), t = L.table, w = t.x1 - t.x0;
    R(x, '#00000055', t.x0 + 3, t.bottom, w - 6, 3);
    B(x, '#8a6048', t.x0, t.top, w, t.surf); R(x, '#a8795a', t.x0 + 1, t.top + 1, w - 2, 1);
    R(x, '#e30a17', t.x0, t.top + t.surf, w, 1);
    B(x, '#2a1f19', t.x0 + 2, t.top + t.surf + 1, w - 4, t.bottom - t.top - t.surf - 5);
    for (let xx = t.x0 + 14; xx < t.x1 - 8; xx += 24) R(x, '#231a15', xx, t.top + t.surf + 2, 1, t.bottom - t.top - t.surf - 7);
    // legs under the modesty panel, a brass name plate
    R(x, '#3e2a20', t.x0 + 3, t.bottom - 4, 4, 4); R(x, '#3e2a20', t.x1 - 7, t.bottom - 4, 4, 4);
    const pl = t.plate; B(x, '#c49a58', pl.x, pl.y, pl.w, pl.h, '#5a4128'); R(x, '#e0bd7a', pl.x + 1, pl.y + 1, pl.w - 2, 1);
    // flip clock standing on the desk: the countdown
    const ck = t.clock;
    R(x, '#00000055', ck.x + 2, ck.y + ck.h, ck.w - 2, 1);
    B(x, '#2a2522', ck.x, ck.y, ck.w, ck.h); R(x, '#3a3330', ck.x + 1, ck.y + 1, ck.w - 2, 1);
    R(x, OUT, ck.x + 3, ck.y + ck.h, 3, 1); R(x, OUT, ck.x + ck.w - 6, ck.y + ck.h, 3, 1);
    R(x, '#e30a17', ck.x + ck.w - 4, ck.y + 1, 2, 1);
    for (let i = 0; i < 4; i++) {
      const cx = ck.x + 2 + i * (ck.card + ck.gap), cy = ck.y + 2, half = Math.floor(ck.ch / 2);
      B(x, '#1d1819', cx, cy, ck.card, ck.ch);
      R(x, '#151112', cx + 1, cy + half, ck.card - 2, ck.ch - half - 1);
      R(x, '#060505', cx, cy + half, ck.card, 1);
      R(x, '#5a5048', cx - 1, cy + half - 1, 1, 3); R(x, '#5a5048', cx + ck.card, cy + half - 1, 1, 3);
    }
    for (const p of L.props) drawProp(x, p, t.top);
    for (const p of L.plants) drawPlant(x, p.x, p.y);
    return c;
  }

  /* ---------- characters ---------- */
  const cache = {};
  function rowsFor(who, facing, blink) {
    const key = who + facing + blink;
    if (cache[key]) return cache[key];
    const src = SPR[who].rows.map(r => r.split(''));
    const out = src.map(r => r.slice());
    src.forEach((r, y) => r.forEach((ch, x) => {
      if (ch !== 'e') return;
      out[y][x] = 'S';
      if (!blink) out[y][Math.min(10, Math.max(1, x + facing))] = 'e';
    }));
    return (cache[key] = out);
  }

  function drawChar(x, ch, t) {
    const s = SPR[ch.id], seated = ch.mode === 'sit';
    const blink = (t + ch.phase) % 4.2 < .14;
    const rows = rowsFor(ch.id, ch.mode === 'walk' ? ch.facing : 0, blink);
    const frame = ch.mode === 'walk' ? Math.floor(ch.walkT * 7) % 2 : -1;
    const ox = Math.round(ch.x) - 6, oy = L.feet - 24 + (seated ? 3 : 0) - (frame === 1 ? 1 : 0);
    rows.forEach((r, ry) => r.forEach((c, rx) => {
      if (c === '.') return;
      let yy = ry;
      if (frame >= 0 && ry >= 18 && (frame === 0 ? rx < 6 : rx >= 6)) yy = ry - 1;
      R(x, s.pal[c], ox + rx, oy + yy, 1, 1);
    }));
    if (ch.mode === 'reach') { R(x, OUT, ox + 11, oy + 1, 4, 12); R(x, s.arm, ox + 12, oy + 4, 2, 8); R(x, s.pal.S, ox + 12, oy + 2, 2, 2); }
    return [ox, oy];
  }

  function drawBot(x, bot, t) {
    const ox = Math.round(bot.x) - 3, oy = Math.round(bot.y + (reduce.matches ? 0 : Math.sin(t * 3) * 1.2)) - 3;
    BOT.rows.forEach((r, ry) => r.split('').forEach((c, rx) => {
      if (c === '.') return;
      if (c === 'r' && Math.floor(t * 2) % 2) return;
      R(x, BOT.pal[c], ox + rx, oy + ry, 1, 1);
    }));
    if (bot.busy && Math.floor(t * 6) % 2) R(x, '#ffc46b', ox + 3, oy + 6, 1, 2);
    return [ox, oy];
  }

  /* ---------- simulation ---------- */
  let L, view, bg, fg, ctx, k = 1, dirty = true;
  const people = {
    gleb: { id: 'gleb', x: 0, mode: 'sit', facing: 0, q: [], idle: 6, walkT: 0, phase: 0, bubble: null },
    sude: { id: 'sude', x: 0, mode: 'sit', facing: 0, q: [], idle: 11, walkT: 0, phase: 1.7, bubble: null },
  };
  const bot = { id: 'agent', x: 0, y: 0, q: [], busy: false, bubble: null };

  const statusName = s => ({ tr: { todo: 'yapılacak', doing: 'sürüyor', done: 'bitti' }, en: { todo: 'to do', doing: 'in progress', done: 'done' } })[lang][s] || s;
  const ZONE_OF = { task_added: 'plan', task_moved: 'plan', doc_added: 'archive', milestone_added: 'roadmap', milestone_done: 'roadmap', note: 'table' };
  const AMBIENT = {
    gleb: [['plan', { tr: 'Plana bakıyorum', en: 'Checking the plan' }], ['lounge', { tr: 'Çay molası', en: 'Tea break' }], ['window', { tr: 'İstanbul…', en: 'Istanbul…' }]],
    sude: [['archive', { tr: 'Notları okuyorum', en: 'Reading the notes' }], ['roadmap', { tr: 'Yol haritası', en: 'Roadmap check' }], ['lounge', { tr: 'Çay?', en: 'Tea?' }]],
  };
  const seatX = who => L.seats[who];
  const standX = (zone, who) => zone === 'table' ? seatX(who) : (L.zones[zone] ? L.zones[zone].stand + (who === 'sude' ? 5 : -5) : seatX(who));
  const zoneTop = zone => { const z = L.zones[zone]; return z ? { x: z.x + z.w / 2, y: z.y + Math.min(z.h / 2, 24) } : { x: L.W / 2, y: L.table.top - 18 }; };
  const say = (who, txt, dur = 3.2) => { const a = who === 'agent' ? bot : people[who]; a.bubble = { txt: trim(txt), t: dur }; bubbleDirty = true; };
  const trim = s => (s.length > 30 ? s.slice(0, 29) + '…' : s);

  function titleOf(ev) {
    for (const coll of ['tasks', 'docs', 'milestones']) { const it = data[coll].find(i => i.id === ev.ref); if (it) return it.title[lang]; }
    return ev.text ? ev.text[lang] : '';
  }

  function errand(ev, delay = 0) {
    const zone = ZONE_OF[ev.type] || 'table', ref = ev.ref, title = titleOf(ev);
    if (ev.type === 'task_moved') override[ref] = ev.from;
    else if (ev.type === 'milestone_done') override[ref] = 'pending';
    else if (ref) hidden.add(ref);
    dirty = true;
    const plus = ev.type === 'note' ? title : (ev.type === 'task_moved' ? '→ ' + statusName(ev.to) + ': ' : '+ ') + (ev.type === 'note' ? '' : title);
    const land = () => { if (ref) { hidden.delete(ref); delete override[ref]; } dirty = true; };
    if (ev.who === 'agent') {
      const tgt = zoneTop(zone);
      bot.q.push({ do: 'wait', t: delay }, { do: 'fly', x: tgt.x, y: tgt.y }, { do: 'work', t: 1.4, say: plus, land }, { do: 'fly', x: L.dock.x, y: L.dock.y });
      return;
    }
    const p = people[ev.who] || people.gleb;
    if (zone === 'table') { p.q.push({ do: 'wait', t: delay }, { do: 'say', txt: plus }); return; }
    p.q.push({ do: 'wait', t: delay }, { do: 'stand' }, { do: 'walk', to: standX(zone, p.id) }, { do: 'reach', t: 1.2, say: plus, land },
      { do: 'wait', t: 1.4 }, { do: 'walk', to: seatX(p.id) }, { do: 'sit' });
  }

  function ambient(p) {
    const [zone, line] = AMBIENT[p.id][Math.floor(Math.random() * AMBIENT[p.id].length)];
    const other = people[p.id === 'gleb' ? 'sude' : 'gleb'];
    if (other.q.length && other.q.some(a => a.to === standX(zone, other.id))) return;
    p.q.push({ do: 'stand' }, { do: 'walk', to: standX(zone, p.id) }, { do: 'reach', t: zone === 'lounge' || zone === 'window' ? 0 : .9, say: line[lang] },
      { do: 'wait', t: 2.2 }, { do: 'walk', to: seatX(p.id) }, { do: 'sit' });
  }

  function stepPerson(p, dt) {
    if (p.bubble && (p.bubble.t -= dt) <= 0) { p.bubble = null; bubbleDirty = true; }
    const a = p.q[0];
    if (!a) {
      if (p.mode !== 'sit') p.mode = 'sit';
      if ((p.idle -= dt) <= 0) {
        p.idle = 12 + Math.random() * 14;
        const doing = data.presence && data.presence[p.id] && data.presence[p.id].doing;
        if (doing && Math.random() < .35) say(p.id, doing[lang], 3.5); else ambient(p);
      }
      return;
    }
    switch (a.do) {
      case 'wait': if ((a.t -= dt) <= 0) p.q.shift(); break;
      case 'stand': p.mode = 'stand'; p.q.shift(); break;
      case 'sit': p.mode = 'sit'; p.facing = 0; p.q.shift(); break;
      case 'say': say(p.id, a.txt); p.q.shift(); break;
      case 'walk': {
        const dx = a.to - p.x, sp = 28 * dt;
        if (reduce.matches || Math.abs(dx) <= sp) { p.x = a.to; p.mode = 'stand'; p.q.shift(); }
        else { p.mode = 'walk'; p.x += Math.sign(dx) * sp; p.facing = Math.sign(dx); p.walkT += dt; }
        break;
      }
      case 'reach':
        if (!a.started) { a.started = true; if (a.t > 0) p.mode = 'reach'; if (a.say) say(p.id, a.say); }
        if ((a.t -= dt) <= 0) { if (a.land) a.land(); p.mode = 'stand'; p.q.shift(); }
        break;
    }
  }

  function stepBot(dt) {
    if (bot.bubble && (bot.bubble.t -= dt) <= 0) { bot.bubble = null; bubbleDirty = true; }
    const a = bot.q[0];
    if (!a) { bot.busy = false; return; }
    bot.busy = true;
    if (a.do === 'wait') { if ((a.t -= dt) <= 0) bot.q.shift(); }
    else if (a.do === 'fly') {
      const dx = a.x - bot.x, dy = a.y - bot.y, d = Math.hypot(dx, dy), sp = 40 * dt;
      if (reduce.matches || d <= sp) { bot.x = a.x; bot.y = a.y; bot.q.shift(); } else { bot.x += dx / d * sp; bot.y += dy / d * sp; }
    } else if (a.do === 'work') {
      if (!a.started) { a.started = true; if (a.say) say('agent', a.say); }
      if ((a.t -= dt) <= 0) { if (a.land) a.land(); bot.q.shift(); }
    }
  }

  /* ---------- overlay (live text) ---------- */
  let bubbleDirty = true;
  function place(who, cx, top) {
    const tag = view.querySelector(`[data-tag="${who}"]`);
    if (tag) tag.setAttribute('transform', `translate(${cx} ${top - 1.5})`);
    const g = view.querySelector(`[data-bubble="${who}"]`), a = who === 'agent' ? bot : people[who];
    if (!g) return;
    if (!a.bubble) { g.setAttribute('visibility', 'hidden'); return; }
    const text = g.querySelector('text');
    if (bubbleDirty || text.textContent !== a.bubble.txt) text.textContent = a.bubble.txt;
    const fs = L.fs.bubble, w = Math.max(10, text.getComputedTextLength() + 4), h = fs + 3;
    let bx = Math.round(cx - w / 2); bx = Math.max(2, Math.min(L.W - w - 2, bx));
    const by = Math.max(L.ceil + 1, top - 8 - h);
    text.setAttribute('x', bx + 2); text.setAttribute('y', by + fs + .4);
    const r = g.querySelector('rect'); r.setAttribute('x', bx); r.setAttribute('y', by); r.setAttribute('width', w); r.setAttribute('height', h);
    g.querySelector('path').setAttribute('d', `M${cx - 1.5} ${by + h}h3l-1.5 2.5z`);
    g.setAttribute('visibility', 'visible');
  }

  function refreshHits(hits) {
    const g = view.querySelector('.hits'); if (!g) return;
    g.textContent = '';
    for (const [x, y, w, h, title] of hits) {
      const r = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
      r.setAttribute('x', x); r.setAttribute('y', y); r.setAttribute('width', w); r.setAttribute('height', h); r.setAttribute('class', 'hit');
      const t = document.createElementNS('http://www.w3.org/2000/svg', 'title'); t.textContent = title; r.appendChild(t); g.appendChild(r);
    }
    const counts = { plan: data.tasks.length, archive: data.docs.length, roadmap: data.milestones.filter(m => m.done).length + '/' + data.milestones.length };
    view.querySelectorAll('[data-count]').forEach(s => { s.textContent = '· ' + counts[s.dataset.count]; });
  }

  /* ---------- loop ---------- */
  function fit() {
    const w = view.clientWidth || L.W;
    k = Math.max(1, Math.ceil(w * (window.devicePixelRatio || 1) / L.W));
    ctx.canvas.width = L.W * k; ctx.canvas.height = L.H * k;
    ctx.imageSmoothingEnabled = false;
  }

  function mount() {
    const want = matchMedia('(min-width: 700px)').matches ? 'd' : 'm';
    view = document.querySelector(`.office-${want}`);
    if (!view) return false;
    L = LAY[want];
    ctx = view.querySelector('canvas').getContext('2d');
    for (const p of Object.values(people)) { p.q = []; p.x = seatX(p.id); p.mode = 'sit'; p.bubble = null; }
    bot.q = []; bot.x = L.dock.x; bot.y = L.dock.y; bot.bubble = null;
    hidden.clear(); for (const key in override) delete override[key];
    view.querySelectorAll('.bubble').forEach(g => g.setAttribute('visibility', 'hidden'));
    fit(); dirty = true;
    return true;
  }

  let last = performance.now(), acc = 0;
  function frame(now) {
    const dt = Math.min(.1, (now - last) / 1000); last = now; acc += dt;
    stepPerson(people.gleb, dt); stepPerson(people.sude, dt); stepBot(dt);
    if (acc >= 1 / 15 || dirty) {
      acc = 0;
      if (dirty) { const b = drawBack(L); bg = b.c; fg = drawFront(L); refreshHits(b.hits); dirty = false; }
      ctx.setTransform(k, 0, 0, k, 0, 0);
      ctx.drawImage(bg, 0, 0);
      const t = now / 1000;
      const order = Object.values(people).sort((a, b) => (a.mode === 'sit') - (b.mode === 'sit'));
      for (const p of order) {
        const [ox, oy] = drawChar(ctx, p, t);
        place(p.id, ox + 6, oy);
        const m = view.querySelector(`.ch-${p.id}`); if (m) { m.setAttribute('x', ox); m.setAttribute('y', oy); }
      }
      ctx.drawImage(fg, 0, 0);
      const [bx, byy] = drawBot(ctx, bot, t);
      place('agent', bx + 3, byy);
      bubbleDirty = false;
    }
    requestAnimationFrame(frame);
  }

  /* ---------- feed + polling ---------- */
  const NAME = { gleb: 'Gleb', sude: 'Sude', agent: lang === 'tr' ? 'Ajan' : 'Agent' };
  const TXT = {
    tr: { task_added: 'plana görev ekledi: ', task_moved: 'görevi taşıdı ({s}): ', doc_added: 'arşive belge ekledi: ', milestone_added: 'yol haritasına ekledi: ', milestone_done: 'kilometre taşını tamamladı: ', note: '' },
    en: { task_added: 'added a task to the plan: ', task_moved: 'moved a task ({s}): ', doc_added: 'added a doc to the archive: ', milestone_added: 'added to the roadmap: ', milestone_done: 'completed a milestone: ', note: '' },
  }[lang];
  const rtf = window.Intl && Intl.RelativeTimeFormat ? new Intl.RelativeTimeFormat(lang, { numeric: 'auto' }) : null;
  function ago(iso) {
    const s = (Date.parse(iso) - Date.now()) / 1000;
    if (!rtf || isNaN(s)) return iso.slice(0, 16).replace('T', ' ');
    for (const [u, n] of [['day', 86400], ['hour', 3600], ['minute', 60]]) if (Math.abs(s) >= n) return rtf.format(Math.round(s / n), u);
    return rtf.format(0, 'minute');
  }
  function renderFeed() {
    const ol = document.querySelector('[data-feed]'); if (!ol) return;
    const evs = data.events.slice(-4).reverse();
    ol.textContent = '';
    for (const ev of evs) {
      const li = document.createElement('li'), b = document.createElement('b'), tm = document.createElement('time');
      b.textContent = NAME[ev.who] || ev.who;
      tm.dateTime = ev.at; tm.textContent = ago(ev.at);
      li.append(b, ' ' + (TXT[ev.type] || '').replace('{s}', statusName(ev.to)) + titleOf(ev) + ' ', tm);
      ol.appendChild(li);
    }
  }

  function ingest(nd) {
    if (!nd || !Array.isArray(nd.events)) return;
    const known = new Set(data.events.map(e => e.id));
    const fresh = nd.events.filter(e => !known.has(e.id));
    data = nd;
    fresh.forEach((e, i) => errand(e, 1 + i * 2.5));
    dirty = true; renderFeed();
  }
  async function poll() {
    if (document.hidden) return;
    try {
      const r = await fetch(base + 'data/office.json', { cache: 'no-store' });
      if (r.ok) ingest(await r.json());
    } catch (e) { /* offline: keep the last state */ }
  }

  function start() {
    if (!mount()) return;
    renderFeed();
    const lastEv = data.events[data.events.length - 1];
    if (lastEv) errand(lastEv, 1.6);   // replay the newest event so the office shows how it fills
    requestAnimationFrame(t => { last = t; frame(t); });
    poll(); setInterval(poll, POLL_MS);
    document.addEventListener('visibilitychange', () => { if (!document.hidden) poll(); });
    addEventListener('resize', fit);
    const mq = matchMedia('(min-width: 700px)');
    if (mq.addEventListener) mq.addEventListener('change', mount); else if (mq.addListener) mq.addListener(mount);
    setInterval(renderFeed, 60000);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
