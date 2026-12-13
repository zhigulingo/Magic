/**
 * The pixel sunset behind the phone mock-up: Dahab sun on the left, the Bosphorus bridge
 * on the right, drawn once into a 280x280 canvas. The entry gate reuses this canvas.
 */
export function drawLandscape(canvas) {
  const c = canvas.getContext('2d');
  let seed = 973363;
  const rnd = () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296,
    n = (x) => Math.floor(x * rnd());
  function rect(x, y, w, h, col) {
    c.fillStyle = col;
    c.fillRect(Math.floor(x), Math.floor(y), w, h);
  }
  function gradient(top, bot, ...colors) {
    let g = c.createLinearGradient(0, top, 0, bot);
    colors.forEach((color, i) => g.addColorStop(i / (colors.length - 1), color));
    rect(0, top, 280, bot - top, g);
  }
  function glow(x, y, r, color) {
    let g = c.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, color);
    g.addColorStop(1, color.slice(0, 7) + '00');
    rect(x - r, y - r, r * 2, r * 2, g);
  }
  function line(x, y, u, v, col, w = 1) {
    let L = Math.max(Math.abs(x - u), Math.abs(y - v));
    for (let i = 0; i <= L; i++) rect(x + ((u - x) * i) / L, y + ((v - y) * i) / L, w, w, col);
  }
  function disc(x, y, r, col) {
    for (let i = -r; i <= r; i++) {
      let k = Math.round(Math.sqrt(r * r - i * i));
      rect(x - k, y + i, k * 2 + 1, 1, col);
    }
  }
  function sparkle(x, y, b, col) {
    rect(x, y - b, 1, b * 2 + 1, col);
    rect(x - b, y, 2 * b + 1, 1, col);
    if (b > 2) rect(x - 1, y - 1, 3, 3, col);
  }
  gradient(0, 172, '#252357', '#59489a', '#9658ae', '#e98392', '#ffca80');
  for (let j = 0; j < 144; j++) {
    let x = n(280),
      y = n(105);
    if (j % 14 == 1) sparkle(x, y, n(2) + 1, '#ffecb0');
    else rect(x, y, 1, 1, rnd() < 0.4 ? '#fff8d9' : '#ffe9fa86');
  }
  for (let j = 0; j < 55; j++) {
    const x = n(340) - 54,
      y = n(87) + 55,
      w = n(60) + 10;
    for (let i = 0; i < 4; i++)
      rect(x + n(15), y - i * 2, w - i * 2, 2, ['#ffb18e63', '#f9acc056', '#c593d937', '#ffc8be30'][i]);
  }
  glow(31, 124, 76, '#ff976ee6');
  disc(31, 124, 17, '#ffeda0');
  disc(31, 124, 15, '#fff7b8');
  for (let i = 0; i < 4; i++) rect(12 + n(5), 127 + i * 4, 38 - n(9), 1, '#ffb66e');
  glow(232, 44, 25, '#ffc17f75');
  for (let y = -8; y <= 8; y++)
    for (let x = -8; x <= 8; x++)
      if (x * x + y * y < 66 && (x + 3) ** 2 + (y + 3) ** 2 > 50) rect(232 + x, 44 + y, 1, 1, '#fff8ca');
  for (let j = 0; j < 3; j++) {
    let h = 0;
    for (let x = 0; x < 285; x += 2) {
      h = h * 0.86 + n(4) - 1.5;
      let y = 134 + j * 9 + Math.sin((x + j * 26) / 13) * 7 + Math.sin(x / 5 + j * 9) * 4 + h;
      rect(x, y, 2, 63, ['#b05d88', '#74477f', '#483568'][j]);
    }
  }
  for (let x = 165; x < 280; ) {
    let w = 3 + n(9),
      y = 128 + n(30);
    rect(x, y, w, 190 - y, '#392e62');
    rect(x, y, w, 1, '#a867a0');
    if (n(2)) rect(x + 2, y - 3, 2, 3, '#392e62');
    for (let i = x + 1; i < x + w - 1; i += 2)
      for (let k = y + 2; k < 169; k += 3) if (n(4) == 0) rect(i, k, 1, 1, n(2) ? '#ffc977' : '#cf89ca');
    x += w + 1;
  }
  for (let x = 170; x < 280; x++) {
    let y =
      x <= 253 ? 105 + 23 * Math.sin((Math.PI * (x - 170)) / 83) : 105 + 23 * Math.sin((Math.PI * (x - 253)) / 83);
    if (x % 4 == 0) rect(x, y, 1, 145 - Math.floor(y), '#695185');
    rect(x, y, 1, 1, '#ffddad');
    if (x % 6 === 0) {
      glow(x, Math.floor(y), 6, '#ffe58b99');
      rect(x, y, 1, 2, '#fff8cc');
    }
  }
  rect(250, 99, 6, 73, '#402d56');
  rect(250, 99, 1, 68, '#ffc087');
  rect(250, 99, 6, 2, '#ffd687');
  rect(252, 94, 1, 5, '#402d56');
  rect(252, 93, 1, 2, '#ff5f62');
  rect(170, 144, 110, 4, '#352650');
  rect(170, 144, 110, 1, '#ffb973');
  for (let x = 171; x < 280; x += 4) rect(x, 143, 1, 1, '#fff7bd');
  gradient(169, 251, '#db7e94', '#91588b', '#40326c', '#211e49');
  glow(29, 173, 49, '#ffa067e8');
  for (let j = 0; j < 520; j++) {
    let x = n(280),
      y = n(55) + 169;
    rect(x, y, 1 + n(10), 1, x < 49 && Math.abs(x - 28) < n(22) ? '#ffe99d' : '#ffcecf6e');
  }
  for (let x = 0; x < 280; x += 2) {
    let y = Math.floor(219 + Math.sin(x * 0.14) * 5 + n(6));
    rect(x, y, 2, 60, '#221e43');
    if (n(3) == 0) rect(x, y - n(6), 2, 5, '#313054');
  }
  for (let j = 0; j < 2; j++) {
    let x0 = j ? 277 : 2,
      y0 = j ? 195 : 176;
    for (let i = 0; i < 42; i++) rect(x0 + (j ? -1 : 1) * Math.floor((i * i) / 270), y0 + i, 3, 2, '#221e43');
    for (let s of [-1, 1])
      for (let z = 0; z < 4; z++)
        for (let i = 0; i < 24 - z * 3; i++) {
          let y = y0 - (z * 1.15 + 0.55) * i + (z * 0.055 + 0.032) * i * i;
          rect(x0 + i * s, y, 2, i % 4 == 0 ? 6 : 3, '#221e43');
        }
  }
  gradient(244, 280, '#4f396b', '#261e46', '#18172f');
  rect(0, 244, 280, 2, '#ffc18c');
  rect(0, 247, 280, 2, '#a25c80');
  for (let y = 252; y < 280; y += 8) {
    rect(0, y, 280, 1, '#211d3d');
    for (let x = n(30); x < 280; x += 44) rect(x, y - 7, 1, 7, '#1f1e39');
  }
  for (let i = 0; i < 65; i++) rect(n(280), 251 + n(29), n(7) + 2, 1, '#ed87a42e');
}
