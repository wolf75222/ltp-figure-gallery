/* LTP Figures: tooltips of elements with a data-tip attribute. One element, placed in the open dialog (or the
   page) and kept inside the window, so that a scrolling pane or the edge of the screen never cuts it. */
(function () {
  "use strict";
  var tip = document.createElement("div"), current = null;
  tip.className = "tip";
  tip.setAttribute("role", "tooltip");
  tip.hidden = true;

  function host() {
    var open = document.querySelectorAll("dialog[open]");
    return open.length ? open[open.length - 1] : document.body;
  }
  function place(x, y) {  // in window coordinates, whatever the containing block of the tip
    tip.style.left = x + "px";
    tip.style.top = y + "px";
    var b = tip.getBoundingClientRect();
    if (Math.abs(b.left - x) > 0.5 || Math.abs(b.top - y) > 0.5) {
      tip.style.left = (2 * x - b.left) + "px";
      tip.style.top = (2 * y - b.top) + "px";
    }
  }
  function show(el) {
    current = el;
    tip.textContent = el.getAttribute("data-tip");
    var h = host();
    if (tip.parentNode !== h) h.appendChild(tip);
    tip.hidden = false;
    var r = el.getBoundingClientRect(), w = tip.offsetWidth, ht = tip.offsetHeight, m = 8;
    var x = Math.max(m, Math.min(r.left + r.width / 2 - w / 2, window.innerWidth - w - m));
    var y = r.top - ht - 6;
    if (y < m) y = Math.min(r.bottom + 6, window.innerHeight - ht - m);
    place(x, y);
  }
  function hide() {
    current = null;
    tip.hidden = true;
  }
  document.addEventListener("pointerover", function (e) {
    var el = e.target.closest ? e.target.closest("[data-tip]") : null;
    if (el === current) return;
    if (el && el.getAttribute("data-tip")) show(el); else hide();
  });
  document.addEventListener("focusin", function (e) {
    var el = e.target.closest ? e.target.closest("[data-tip]") : null;
    if (el && el.matches(":focus-visible")) show(el);
  });
  ["pointerdown", "keydown", "focusout"].forEach(function (t) { document.addEventListener(t, hide, true); });
  window.addEventListener("scroll", hide, true);
  window.addEventListener("resize", hide);
})();
