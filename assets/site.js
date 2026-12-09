(function () {
  "use strict";
  var cfg = window.__YE || {};
  var launch = cfg.launch;
  var nums = document.querySelectorAll("[data-cd]");
  var srText = document.querySelector("[data-timer-text]");
  var live = document.querySelector(".live");
  var lastMinute = -1;

  function pad(n) { return n < 10 ? "0" + n : String(n); }

  function tick() {
    var left = Math.max(0, launch - Date.now());
    var s = Math.floor(left / 1000);
    var parts = [Math.floor(s / 86400), Math.floor(s / 3600) % 24, Math.floor(s / 60) % 60, s % 60];
    for (var i = 0; i < nums.length; i++) {
      var v = pad(parts[+nums[i].getAttribute("data-cd")]);
      if (nums[i].textContent !== v) nums[i].textContent = v;
    }
    // screen readers: update once a minute, never chatter every second
    var minute = Math.floor(s / 60);
    if (srText && minute !== lastMinute) {
      lastMinute = minute;
      var u = cfg.units || [];
      srText.textContent = cfg.timer + ": " + parts[0] + " " + u[0] + ", " + parts[1] + " " + u[1] + ", " + parts[2] + " " + u[2];
    }
    if (left === 0) {
      if (live) live.hidden = false;
      return false;
    }
    return true;
  }

  if (typeof launch === "number" && nums.length) {
    if (tick()) {
      // align to the wall-clock second so digits change together
      setTimeout(function loop() {
        if (tick()) setTimeout(loop, 1000 - (Date.now() % 1000) + 5);
      }, 1000 - (Date.now() % 1000) + 5);
    }
  }

  // "Ask us" dialog -------------------------------------------------------
  var dlg = document.querySelector("dialog.chat");
  var opener = document.querySelector("[data-open-chat]");
  if (!dlg || !opener) return;
  var supported = typeof dlg.showModal === "function";
  if (!supported) dlg.setAttribute("hidden", "");

  function setLang(code) {
    var t = (cfg.chat || {})[code];
    if (!t) return;
    var els = dlg.querySelectorAll("[data-chat]");
    for (var i = 0; i < els.length; i++) els[i].textContent = t[els[i].getAttribute("data-chat")];
    var inp = dlg.querySelector("[data-chat-ph]");
    if (inp) { inp.placeholder = t.input; inp.setAttribute("aria-label", t.input); }
    var btns = dlg.querySelectorAll("[data-chat-lang]");
    for (var j = 0; j < btns.length; j++) btns[j].setAttribute("aria-pressed", String(btns[j].getAttribute("data-chat-lang") === code));
    dlg.setAttribute("lang", code);
  }

  opener.addEventListener("click", function () {
    if (supported) { dlg.showModal(); }
    else { dlg.removeAttribute("hidden"); dlg.setAttribute("open", ""); }
  });
  function close() {
    if (supported && dlg.open) dlg.close();
    else { dlg.removeAttribute("open"); dlg.setAttribute("hidden", ""); }
  }
  dlg.addEventListener("click", function (e) {
    if (e.target === dlg) close();
    var b = e.target.closest && e.target.closest("[data-chat-lang]");
    if (b) setLang(b.getAttribute("data-chat-lang"));
    if (e.target.closest && e.target.closest("[data-close-chat]")) close();
  });
  dlg.addEventListener("close", function () { opener.focus(); });
})();
