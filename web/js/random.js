/* LTP Figures: random figures from the current selection, one large figure or a mosaic of n x n. */
(function () {
  "use strict";
  var L = window.LTP;
  if (!L) return;
  var byIdEl = function (id) { return document.getElementById(id); };
  var esc = L.esc, icon = L.icon, tex = L.tex;
  function rangePct(v, lo, hi) { return ((v - lo) / (hi - lo) * 100).toFixed(1); }

  // Random figures from the current selection: one large figure, or a mosaic of n x n.
  // Click, Space or the arrow draws a new set; the history goes back with the left arrow.
  var shuf = byIdEl("shuffle"), shufHist = [], shufAt = -1;
  var mosaicN = Math.max(1, Math.min(20, +(L.store("ltp-mosaic") || 1)));
  function startShuffle() { shufHist = []; shufAt = -1; showShuffle(1); }
  function draw(n) {
    var pool = L.list.length ? L.list : L.F, ids = [], seen = {};
    if (pool.length <= n) return pool.map(function (f) { return f.id; }).sort(function () { return Math.random() - 0.5; });
    var last = shufHist[shufAt] || [];
    while (ids.length < n) {
      var f = pool[Math.floor(Math.random() * pool.length)];
      if (seen[f.id] || (n === 1 && last[0] === f.id)) continue;
      seen[f.id] = 1;
      ids.push(f.id);
    }
    return ids;
  }
  function showShuffle(step) {
    if (step < 0) { if (shufAt <= 0) return; shufAt--; }
    else if (step > 0 && shufAt < shufHist.length - 1) shufAt++;
    else if (step > 0 || shufAt < 0) { shufHist = shufHist.slice(0, shufAt + 1); shufHist.push(draw(mosaicN * mosaicN)); shufAt = shufHist.length - 1; }
    var ids = shufHist[shufAt], n = Math.round(Math.sqrt(ids.length)) || 1;
    var bar = '<input type="range" class="range mo-size" id="mosaic" min="1" max="20" value="' + mosaicN + '" style="--p:' + rangePct(mosaicN, 1, 20) + '%" aria-label="Figures per side" title="Figures per side">' +
      '<span class="mo-n">' + mosaicN + "×" + mosaicN + "</span>";
    var body, text = "";
    if (ids.length === 1) {
      var f = L.byId[ids[0]], on = L.isSaved(f.id);
      body = '<div class="sh-media" data-sh="next" title="Another figure (Space)" tabindex="-1" autofocus><img src="' + esc(f.full || L.thumbOf(f)) + '" alt="' + esc(f.label) + '"></div>';
      text = '<div class="sh-text"><div class="eyebrow">' + L.eyebrow(f) + '</div><p class="sh-cap">' + tex(f.caption) + "</p>" +
        '<p class="by">' + esc([L.authorsShort(f.p), L.venue(f.p), f.p.year].filter(Boolean).join(" · ")) + "</p></div>" +
        '<button class="icon-btn' + (on ? " on" : "") + '" data-sh="save" title="' + (on ? "Saved" : "Save") + ' (S)" aria-label="Save">' + icon("bookmark", on) + "</button>" +
        '<button class="icon-btn" data-sh="open" title="Details (Enter)" aria-label="Details">' + icon("info") + "</button>";
    } else {
      body = '<div class="sh-mosaic" style="--n:' + n + '" tabindex="-1" autofocus>' + ids.map(function (id, k) {
        var g = L.byId[id], on = L.isSaved(id);
        return '<div class="mo-cell" style="--d:' + Math.floor(Math.random() * 260) + 'ms"><button class="mo-open" data-mo="' + esc(id) + '" title="' + esc(g.label + " · " + g.p.title) + '">' +
          '<img loading="eager" decoding="async" src="' + esc(L.thumbOf(g)) + '" alt=""></button>' +
          (n <= 12 ? '<button class="mo-save' + (on ? " on" : "") + '" data-mo-save="' + esc(id) + '" aria-label="Save">' + icon("bookmark", on) + "</button>" : "") + "</div>";
      }).join("") + "</div>";
      text = '<div class="sh-text"><p class="sh-cap muted">' + ids.length + " random figures from " + (L.list.length || L.F.length).toLocaleString("en") +
        ". Click one to open it.</p></div>";
    }
    shuf.innerHTML = body + '<div class="sh-bar">' + text + '<span class="sh-sep"></span>' + bar + '<span class="sh-sep"></span>' +
      '<button class="icon-btn" data-sh="prev" title="Previous (←)" aria-label="Previous"' + (shufAt ? "" : " disabled") + ">" + icon("left") + "</button>" +
      '<button class="icon-btn" data-sh="next" title="New draw (Space)" aria-label="New draw">' + icon("right") + "</button>" +
      '<button class="icon-btn" data-sh="close" aria-label="Close">' + icon("x") + "</button></div>";
    if (!shuf.open) shuf.showModal();
  }
  function shuffleAct(name) {
    var ids = shufHist[shufAt] || [];
    if (name === "next") showShuffle(1);
    else if (name === "prev") showShuffle(-1);
    else if (name === "save" && ids.length === 1) { L.toggleSave(ids[0]); showShuffle(0); }
    else if (name === "open" && ids.length === 1) L.open(ids[0]);
    else if (name === "close") shuf.close();
  }
  function setMosaic(n) {
    mosaicN = Math.max(1, Math.min(20, n));
    L.store("ltp-mosaic", String(mosaicN));
    shufHist = shufHist.slice(0, shufAt + 1);
    showShuffle(1);
  }
  byIdEl("random").addEventListener("click", startShuffle);
  shuf.addEventListener("click", function (e) {
    if (e.target === shuf) { shuf.close(); return; }
    var s = e.target.closest("[data-mo-save]");
    if (s) {
      var sid = s.getAttribute("data-mo-save");
      L.toggleSave(sid);
      s.classList.toggle("on", L.isSaved(sid));
      s.innerHTML = icon("bookmark", L.isSaved(sid));
      return;
    }
    var m = e.target.closest("[data-mo]");
    if (m) { L.open(m.getAttribute("data-mo")); return; }
    var b = e.target.closest("[data-sh]");
    if (b && !b.disabled) shuffleAct(b.getAttribute("data-sh"));
  });
  shuf.addEventListener("input", function (e) {
    if (e.target.id !== "mosaic") return;
    e.target.nextElementSibling.textContent = e.target.value + "×" + e.target.value;
    e.target.style.setProperty("--p", rangePct(+e.target.value, 1, 20) + "%");
  });
  shuf.addEventListener("change", function (e) { if (e.target.id === "mosaic") setMosaic(+e.target.value); });

  document.addEventListener("keydown", function (e) {
    if (!shuf.open || byIdEl("detail").open || e.metaKey || e.ctrlKey || e.altKey) return;
    if (/^(INPUT|SELECT|TEXTAREA)$/.test(document.activeElement.tagName)) return;
    var keys = { " ": function () { showShuffle(1); }, ArrowRight: function () { showShuffle(1); }, ArrowLeft: function () { showShuffle(-1); },
      s: function () { shuffleAct("save"); }, Enter: function () { shuffleAct("open"); },
      "+": function () { setMosaic(mosaicN + 1); }, "-": function () { setMosaic(mosaicN - 1); } };
    if (keys[e.key]) { e.preventDefault(); keys[e.key](); }
  });
  L.startShuffle = startShuffle;
})();
