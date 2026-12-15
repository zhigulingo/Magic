// GirCo Office v4. Alpha sprite atlas + procedural tyre smoke. No dependencies.
const dimensions = [
  [210, 73],
  [205, 74],
  [192, 77],
  [164, 79],
  [132, 80],
  [106, 81],
];
// Rim centres and paired headlamps in the local coordinate system of each sprite.
const rims = [
  [
    [45, 55, 13, 13],
    [171, 55, 13, 13],
  ],
  [
    [65, 56, 12, 13],
    [175, 56, 11, 13],
  ],
  [
    [91, 57, 9, 14],
    [174, 54, 8, 13],
  ],
  [
    [105, 59, 6, 14],
    [151, 55, 5, 12],
  ],
  [
    [104, 59, 4, 14],
    [127, 57, 3, 10],
  ],
  [],
];
const lights = [
  [41, 7],
  [42, 4, 7, 27, 31],
  [43, 9, 15, 49, 57],
  [45, 10, 19, 73, 83],
  [46, 11, 21, 78, 88],
  [47, 10, 20, 79, 89],
];
const clip = (x) => Math.max(0, Math.min(1, x)),
  ramp = (t, a, b) => clip((t - a) / (b - a));
function smooth(t, a, b) {
  const x = ramp(t, a, b);
  return x * x * (3 - 2 * x);
}
const mix = (a, b, t) => a + (b - a) * t,
  round = Math.round,
  PI = Math.PI;
function pulse(t, start, len) {
  return (
    smooth(t, start, start + 0.045) *
    (1 - smooth(t, start + len - 0.095, start + len))
  );
}
function canvas(w, h) {
  const el = document.createElement("canvas");
  el.width = w;
  el.height = h;
  return el;
}
function oval(c, color, x, y, w, h) {
  c.fillStyle = color;
  c.beginPath();
  c.ellipse(round(x), round(y), w, h, 0, 0, 2 * PI);
  c.fill();
}
function halo(c, x, y, r, color, power) {
  if (power <= 0) return;
  c.save();
  c.globalAlpha = power;
  const g = c.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, color);
  g.addColorStop(0.32, color + "77");
  g.addColorStop(1, color + "00");
  c.fillStyle = g;
  c.fillRect(x - r, y - r, r * 2, r * 2);
  c.restore();
}
// Render the stepped silhouettes once, then advect these small textures at runtime.
function cloud(seed) {
  const el = canvas(50, 40),
    c = el.getContext("2d");
  let s = seed + 239;
  const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const lobes = [[24, 22, 15]];
  for (let j = 0; j < 10; j++) {
    const a = (j * PI) / 5;
    lobes.push([
      round(24 + Math.cos(a) * 14),
      round(21 + Math.sin(a) * 10),
      5 + round(rnd() * 4),
    ]);
  }
  for (let y = 0; y < 40; y++)
    for (let x = 0; x < 50; x++) {
      let d = -20,
        light = 0;
      for (const [X, Y, R] of lobes) {
        const v = R - Math.hypot(x - X, y - Y);
        if (v > d) {
          d = v;
          light = (Y - y + (X - x) * 0.45) / R;
        }
      }
      if (d < 0) continue;
      c.fillStyle =
        y > 32
          ? "#655576"
          : light > 0.63
            ? "#fff0da"
            : light > 0.22
              ? "#e2d7da"
              : light > -0.38
                ? "#b6aabe"
                : "#90829f";
      c.fillRect(x, y, 1, 1);
    }
  return el;
}
const clouds = Array.from({ length: 6 }, (_, i) => cloud(i * 177));
function pose(t, W, base) {
  // Distance is decoupled from yaw. The tail keeps moving after hard braking.
  const advance = ramp(t, 0.42, 2.35),
    depart = ramp(t, 5.18, 6.3);
  const ease = 1 - Math.pow(1 - advance, 1.62);
  const turn = smooth(t, 4.98, 5.97);
  let yaw =
    1.05 * smooth(t, 1.12, 1.61) +
    3.26 * smooth(t, 1.55, 2.24) -
    1.31 * smooth(t, 2.25, 2.74) +
    7 * turn;
  const angle = round(yaw),
    flip = angle > 5,
    i = flip ? 10 - angle : angle;
  const z =
    0.88 +
    0.12 * smooth(t, 1.26, 2.35) +
    0.09 * smooth(t, 4.93, 5.55) -
    0.16 * smooth(t, 5.55, 6.28);
  const stop = W * 0.475,
    travel = W + 139 - stop;
  const X =
    stop +
    travel * (1 - ease) +
    travel * depart ** 1.87 -
    10 * Math.sin(PI * smooth(t, 1.62, 2.89)) -
    9 * Math.sin(PI * smooth(t, 4.86, 5.64));
  const Y =
    base -
    17 * (1 - smooth(t, 1.16, 2.4)) +
    6 * Math.sin(PI * smooth(t, 4.86, 6.2));
  const [w, h] = dimensions[i],
    rear = rims[i][1]?.[0] ?? w / 2;
  return {
    X,
    Y,
    z,
    i,
    flip,
    w,
    h,
    angle,
    tail: X + z * (rear - w / 2) * (flip ? -1 : 1),
  };
}
function particles() {
  const events = [];
  const burst = (a, b, step, density) => {
    for (let time = a; time < b; time += step) {
      const r = Math.random;
      events.push({
        time,
        life: (0.68 + r() * 0.64) * Math.min(1, (7 - time) / 1.28),
        lift: 12 + r() * 56,
        drift: r() * 79,
        size: (0.5 + r() * 0.77) * density,
        tex: clouds[Math.floor(r() * 6)],
        front: r() < 0.31,
        jitter: r() * 25 - 12,
        spark: r() < 0.45,
      });
    }
  };
  burst(0.68, 1.53, 0.051, 0.8);
  burst(1.53, 2.47, 0.021, 1.12);
  burst(4.26, 5.35, 0.023, 1.15);
  burst(5.35, 6.23, 0.015, 1.32);
  return events;
}
function smoke(c, events, t, W, base, front) {
  for (const a of events) {
    const age = t - a.time,
      f = age / a.life;
    if (f < 0 || f > 1 || front !== a.front) continue;
    const p = pose(a.time, W, base),
      dir = p.flip ? -1 : 1;
    const x = p.tail + dir * (a.drift * (1 - (1 - f) ** 2) + a.jitter);
    const y = p.Y - 3 - a.lift * f * (front ? 0.46 : 1);
    const w = round((12 + 59 * Math.sqrt(f)) * a.size * (front ? 0.78 : 1));
    const h = round(w * 0.76);
    c.globalAlpha = (1 - f ** 1.6) * (front ? 0.6 : 0.83);
    c.drawImage(a.tex, round(x - w / 2), round(y - h * 0.69), w, h);
    if (a.spark && age < 0.34) {
      c.fillStyle = f < 0.09 ? "#ffe298" : "#fa743f";
      c.fillRect(
        round(x + dir * age * 110),
        round(p.Y - 10 * Math.sin((PI * age) / 0.34)),
        3,
        1,
      );
    }
  }
  c.globalAlpha = 1;
}
// Temporary Office v4 teaser. Add data-no-teaser to the module tag to retire it.
function makeTeaser() {
  const badge = canvas(158, 42);
  const ctx = badge.getContext("2d");
  const letters = {
    C: [14, 17, 16, 16, 16, 17, 14],
    O: [14, 17, 17, 17, 17, 17, 14],
    M: [17, 27, 21, 21, 17, 17, 17],
    I: [31, 4, 4, 4, 4, 4, 31],
    N: [17, 25, 25, 21, 19, 19, 17],
    G: [14, 17, 16, 23, 17, 17, 14],
    S: [15, 16, 16, 14, 1, 1, 30],
  };
  function rect(color, x, y, w, h) {
    ctx.fillStyle = color;
    ctx.fillRect(x, y, w, h);
  }
  function box(x, y, w, h, color) {
    rect(color, x + 4, y, w - 8, h);
    rect(color, x + 2, y + 2, w - 4, h - 4);
    rect(color, x, y + 4, w, h - 8);
  }
  const ink = "#1b1022",
    gold = "#ffd35b";
  box(0, 2, 158, 32, ink);
  box(0, 0, 158, 32, ink);
  box(2, 2, 154, 28, gold);
  box(4, 4, 150, 24, "#30192b");
  rect("#9c372b", 6, 26, 146, 2);
  for (let k = 0; k < 5; k++) {
    rect(ink, 69 + k * 2, 32 + k * 2, 20 - 4 * k, 2);
    if (k < 3) rect(gold, 73 + k * 2, 30 + k * 2, 12 - 4 * k, 2);
  }
  let x = 15;
  for (const ch of "COMING SOON") {
    if (ch !== " ") {
      letters[ch].forEach((row, y) => {
        for (let j = 0; j < 5; j++)
          if (row & (16 >> j)) {
            rect(x < 87 ? "#fff2d9" : gold, x + j * 2, 9 + y * 2, 2, 2);
          }
      });
    }
    x += 12;
  }
  return badge;
}
const teaser = document.querySelector(
  "script[data-girco-drift][data-no-teaser]",
)
  ? null
  : makeTeaser();
function drawCar(c, img, t, W, base, events) {
  const { X, Y, z, i, w, h, flip, angle, tail } = pose(t, W, base);
  const burn = smooth(t, 4.22, 4.52) * (1 - smooth(t, 5.55, 6.04));
  const flash = pulse(t, 3.26, 0.26) + pulse(t, 3.71, 0.33);
  const enter = pulse(t, 0.42, 1.45) * 0.5;
  c.save();
  c.translate(round(X), round(Y));
  c.scale(z, z);
  oval(c, "#100b1c55", 0, -1, w * 0.55, 9);
  oval(c, "#110c1ee0", 0, 0, w * 0.48, 5);
  c.save();
  c.scale(1, 0.15);
  halo(c, 0, -12, w * 0.57, "#ff3820", 0.29 + 0.23 * burn);
  halo(c, -w * 0.43 - 18, 4, 91, "#ffd781", flash * 0.92);
  c.restore();
  c.restore();
  smoke(c, events, t, W, base, false);
  if (t < 6.35) {
    c.save();
    c.translate(round(X), round(Y));
    c.scale(z, z);
    const bounce =
      t > 2.18 ? 3 * Math.sin((t - 2.18) * 19) * Math.exp(-(t - 2.18) * 4) : 0;
    const kick = (burn > 0.1 ? Math.sin(t * 63) * 0.9 : 0) + bounce;
    const pitch =
      0.026 * Math.sin(PI * smooth(t, 1.55, 2.4)) +
      0.023 * Math.sin(PI * smooth(t, 5.17, 5.98));
    c.rotate(-pitch);
    c.translate(-round(w / 2), -h + round(kick));
    const idx = i + (flip ? 6 : 0);
    c.drawImage(
      img,
      (idx % 3) * 216 + 3,
      Math.floor(idx / 3) * 84 + 83 - h,
      w,
      h,
      0,
      0,
      w,
      h,
    );
    if (flip) {
      c.translate(w, 0);
      c.scale(-1, 1);
    }
    const travel = (X - W * 0.475) / 16;
    rims[i].forEach(([x, y, rx, ry], n) => {
      const theta =
        travel * (flip ? -1 : 1) -
        (n
          ? Math.max(0, Math.min(t, 5.5) - 4.22) * 31 +
            Math.max(0, Math.min(t, 2.34) - 1.41) * 20
          : 0);
      c.save();
      c.translate(x, y);
      c.scale(rx / ry, 1);
      c.beginPath();
      c.arc(0, 0, ry, 0, 2 * PI);
      c.clip();
      c.rotate(theta);
      c.scale(ry / rx, 1);
      c.drawImage(
        img,
        (i % 3) * 216 + 3 + x - rx,
        Math.floor(i / 3) * 84 + 83 - h + y - ry,
        rx * 2,
        ry * 2,
        -rx,
        -ry,
        rx * 2,
        ry * 2,
      );
      c.restore();
    });
    if (burn > 0.01) {
      halo(c, w - 1, h - 11, 25, "#ff4519", burn * 0.65);
      if ((t > 4.61 && t < 4.76) || (t > 5.76 && t < 5.85)) {
        c.fillStyle = "#ff5c20";
        c.fillRect(w - 2, h - 13, 13, 4);
        c.fillRect(w + 9, h - 12, 9, 2);
        c.fillStyle = "#ffe3a3";
        c.fillRect(w - 1, h - 12, 9, 2);
      }
    }
    const [ly, ...lx] = lights[i],
      power = flash + enter;
    if (power > 0) {
      for (const x of lx) {
        halo(c, x, ly, 25, "#ffc04e", power * 0.96);
        c.globalAlpha = power;
        oval(c, "#fff8c9", x, ly, i === 0 ? 2 : 4, 4);
        c.fillStyle = "#fffef3";
        c.fillRect(x - 11, ly - 1, 23, 2);
        c.fillRect(x - 1, ly - 8, 2, 16);
        c.globalAlpha = 1;
      }
      if (flash > 0.01) {
        const gradient = c.createLinearGradient(0, ly, 0, h + 5);
        gradient.addColorStop(0, "#fff4acb8");
        gradient.addColorStop(1, "#ffd97300");
        c.fillStyle = gradient;
        c.globalAlpha = flash;
        for (const x of [lx[0], lx[lx.length - 1]]) {
          c.beginPath();
          c.moveTo(x - 4, ly);
          c.lineTo(x - 77, h + 5);
          c.lineTo(x + 10, h + 5);
          c.lineTo(x + 5, ly);
          c.fill();
        }
        c.globalAlpha = 1;
      }
    }
    c.restore();
  }
  smoke(c, events, t, W, base, true);
  if (teaser && t > 2.56 && t < 6.32) {
    const appear = smooth(t, 2.56, 2.78);
    c.save();
    c.globalAlpha = appear;
    c.drawImage(
      teaser,
      round(X) - 79,
      round(Y - 133 + 9 * (1 - appear) - (7 * (z - 1)) / 0.09),
    );
    c.restore();
  }
}
function installShelf(root) {
  const btn = root.querySelector('.egg[aria-label*="Dodge Challenger"]');
  const mask = canvas(210, 75);
  mask.ariaHidden = "true";
  mask.style.cssText =
    "position:absolute;left:81.875%;top:22%;width:13.125%;height:7.5%;pointer-events:none;image-rendering:pixelated";
  root.querySelector(".scene-img")?.after(mask);
  const g = mask.getContext("2d"),
    bg = canvas(210, 75),
    b = bg.getContext("2d");
  const fill = b.createLinearGradient(0, 0, 0, 69);
  for (const [k, v] of [
    [0, "#292138"],
    [0.42, "#1b142a"],
    [0.72, "#26162c"],
    [1, "#421d30"],
  ])
    fill.addColorStop(k, v);
  b.fillStyle = fill;
  b.fillRect(0, 0, 210, 70);
  let n = 9;
  for (let y = 0; y < 70; y += 5)
    for (let x = 0; x < 210; x += 5) {
      n = (n * 16807) % 2147483647;
      b.fillStyle = "rgba(8,5,20," + (n / 2147483647) * 0.23 + ")";
      b.fillRect(x, y, 5, 5);
    }
  b.fillStyle = "#130f1d";
  b.fillRect(5, 67, 200, 4);
  b.fillStyle = "#69405a";
  b.fillRect(20, 68, 170, 1);
  b.fillStyle = "#e84545";
  b.fillRect(56, 68, 96, 1);
  return {
    btn,
    draw(t) {
      g.clearRect(0, 0, 210, 75);
      g.globalAlpha = smooth(t, 0.31, 0.49) * (1 - smooth(t, 6.39, 6.8));
      g.drawImage(bg, 0, 0);
      g.globalAlpha = 1;
      const f = pulse(t, 0.025, 0.31) + pulse(t, 6.67, 0.29);
      halo(g, 8, 40, 39, "#ffb648", f);
      g.fillStyle = "#fffbbd";
      g.globalAlpha = f;
      g.fillRect(2, 38, 18, 2);
      g.fillRect(7, 34, 3, 11);
      g.globalAlpha = 1;
    },
    mask,
  };
}
export function mountDrift({
  root = document.querySelector(".scene-frame"),
  host = document.body,
  preview = false,
  onFrame = () => {},
  scale = 1,
} = {}) {
  if (!root) return null;
  const img = new Image(),
    layer = canvas(1, 1),
    c = layer.getContext("2d");
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const shelf = installShelf(root),
    key = "girco-drift-v1",
    listeners = new AbortController(),
    signal = listeners.signal;
  const listen = (e, k, f) => e?.addEventListener(k, f, { signal });
  let speed = 1,
    time = 0,
    playing = false,
    prev = 0,
    id = 0,
    events = particles(),
    loaded = false,
    destroyed = false,
    touched = false;
  let startTimer = 0;
  const bottom = preview ? "0px" : "max(12px,env(safe-area-inset-bottom))";
  layer.style.cssText =
    "position:" +
    (preview ? "absolute" : "fixed") +
    ";bottom:" +
    bottom +
    ";left:0;z-index:6;width:100%;pointer-events:none;image-rendering:pixelated";
  layer.setAttribute("aria-hidden", "true");
  layer.hidden = true;
  host.append(layer);
  let outside = null;
  function fit() {
    const width = outside
      ? outside.documentElement.clientWidth
      : preview
        ? host.clientWidth
        : document.documentElement.clientWidth;
    const height = outside
      ? outside.documentElement.clientHeight
      : preview
        ? host.clientHeight
        : innerHeight;
    const carWidth = Math.min(
      height * (preview && !outside ? 1.04 : 0.78),
      width *
        (preview && !outside
          ? width < 490
            ? 0.57
            : 0.443
          : width < 700
            ? 0.55
            : Math.min(0.39, Math.max(0.25, 278 / width))) *
        scale,
      540,
    );
    layer.width = Math.max(300, round((width * 210) / Math.max(1, carWidth)));
    layer.height = 198;
    layer.style.height = round((width * layer.height) / layer.width) + "px";
    c.imageSmoothingEnabled = false;
    draw();
  }
  function draw() {
    const t = time;
    layer.hidden = !loaded || t <= 0 || t >= 7;
    shelf.draw(loaded ? t : 0);
    if (!layer.hidden) {
      c.clearRect(0, 0, layer.width, layer.height);
      drawCar(c, img, t, layer.width, layer.height - 18, events);
    }
    onFrame(t, playing);
  }
  function step(now) {
    if (!playing) return;
    if (prev)
      time = Math.min(7, time + speed * Math.min(0.1, (now - prev) / 1000));
    prev = now;
    if (time >= 7) playing = false;
    draw();
    if (playing) id = requestAnimationFrame(step);
  }
  function cancelAuto() {
    clearTimeout(startTimer);
    touched = true;
  }
  function pause() {
    playing = false;
    cancelAnimationFrame(id);
    draw();
  }
  function play(reset = false) {
    if (!loaded || destroyed) return;
    cancelAuto();
    if (!preview) {
      try {
        sessionStorage.setItem(key, "1");
      } catch {}
    }
    if (reset || time >= 7) {
      time = 0;
      events = particles();
    }
    playing = true;
    prev = 0;
    cancelAnimationFrame(id);
    id = requestAnimationFrame(step);
  }
  function seek(t) {
    cancelAuto();
    time = Math.max(0, Math.min(7, t));
    prev = 0;
    pause();
  }
  const start = () => play(true);
  function auto() {
    if (preview || touched || reduced.matches || document.hidden || destroyed)
      return;
    try {
      if (sessionStorage.getItem(key)) return;
    } catch {}
    if (
      root.classList.contains("crew-still") ||
      document.querySelector("dialog[open]")
    )
      return;
    start();
  }
  const ready = new Promise((resolve, reject) => {
    img.onload = () => {
      if (destroyed) return;
      loaded = true;
      fit();
      const b = shelf.btn;
      if (b) {
        b.setAttribute("role", "button");
        b.style.cursor = "pointer";
        b.setAttribute(
          "aria-label",
          document.documentElement.lang === "tr"
            ? "Dodge Challenger sürüşünü göster"
            : preview
              ? "Запустить заезд Dodge Challenger"
              : "Play Dodge Challenger drift",
        );
        listen(b, "click", start);
        listen(b, "keydown", (e) => {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            if (!e.repeat) start();
          }
        });
      }
      if (!preview && !reduced.matches) startTimer = setTimeout(auto, 30000);
      resolve();
    };
    img.onerror = () => reject(Error("Missing dodge.png"));
    img.src = new URL("./dodge.png", import.meta.url).href;
  });
  listen(window, "resize", fit);
  listen(document, "visibilitychange", () => {
    if (document.hidden) {
      cancelAnimationFrame(id);
      prev = 0;
    } else if (playing) {
      cancelAnimationFrame(id);
      id = requestAnimationFrame(step);
    }
  });
  listen(reduced, "change", () => {
    if (reduced.matches) seek(0);
  });
  return {
    projectTo(doc) {
      if (!preview) return;
      outside = doc;
      (outside?.body || host).append(layer);
      layer.style.position = doc ? "fixed" : "absolute";
      layer.style.bottom = doc
        ? "max(12px,env(safe-area-inset-bottom))"
        : bottom;
      fit();
    },
    set speed(v) {
      speed = v === 0.5 ? 0.5 : 1;
    },
    ready,
    play,
    pause,
    seek,
    fit,
    get playing() {
      return playing;
    },
    get time() {
      return time;
    },
    destroy() {
      destroyed = true;
      cancelAuto();
      pause();
      listeners.abort();
      shelf.mask.remove();
      layer.remove();
      if (shelf.btn) {
        shelf.btn.setAttribute("role", "img");
        shelf.btn.style.cursor = "";
        shelf.btn.setAttribute(
          "aria-label",
          shelf.btn.querySelector("title")?.textContent || "Dodge Challenger",
        );
      }
    },
  };
}

// Opt in with an external script tag so the site's script-src 'self' stays intact.
if (document.querySelector("script[data-girco-drift]")) {
  const controller = mountDrift();
  if (controller) {
    window.gircoDrift = controller;
    controller.ready.catch(console.error);
  }
}
