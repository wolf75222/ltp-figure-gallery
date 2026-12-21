/* LTP Figures: suggestions under the search field: filter values and authors, most used first. */
(function () {
  "use strict";
  var L = window.LTP;
  if (!L) return;
  var byIdEl = function (id) { return document.getElementById(id); };
  var esc = L.esc, fold = window.LTPText.fold;

  // Filter values and authors whose name contains what is typed, most used first
  var SUGGEST = null, sgEl = byIdEl("suggest"), sgAt = -1;
  var SG_KIND = { type: "Figure type", topic: "Topic", method: "Method", qty: "Quantity", gas: "Gas", journal: "Journal",
    cmap: "Colormap", cycle: "Palette", author: "Author" };
  function suggestIndex() {
    var counts = {};
    L.F.forEach(function (f) {
      ["type", "topic", "method", "qty", "gas", "journal", "cmap", "cycle"].forEach(function (k) {
        if (L.FACET[k]) L.FACET[k].get(f).forEach(function (v) { var id = k + "¦" + v; counts[id] = (counts[id] || 0) + 1; });
      });
      f.p.authors.forEach(function (a) { var id = "author¦" + a; counts[id] = (counts[id] || 0) + 1; });
    });
    return Object.keys(counts).map(function (id) {
      var cut = id.indexOf("¦"), k = id.slice(0, cut), v = id.slice(cut + 1), label = k === "author" ? v : L.FACET[k].label(v);
      return { k: k, v: v, label: label, low: fold(label), n: counts[id] };
    });
  }
  function renderSuggest() {
    var q = fold(byIdEl("q").value.trim());
    if (L.state.sem || q.length < 2 || /[":-]/.test(q)) { sgEl.hidden = true; return; }
    SUGGEST = SUGGEST || suggestIndex();
    var hits = SUGGEST.filter(function (s) { return s.low.indexOf(q) >= 0; }).sort(function (a, b) {
      return (b.low.indexOf(q) === 0) - (a.low.indexOf(q) === 0) || b.n - a.n;
    }).slice(0, 8);
    sgAt = -1;
    if (!hits.length) { sgEl.hidden = true; return; }
    sgEl.innerHTML = hits.map(function (s, i) {
      var at = s.low.indexOf(q), label = s.low.length !== s.label.length ? esc(s.label)
        : esc(s.label.slice(0, at)) + "<b>" + esc(s.label.slice(at, at + q.length)) + "</b>" + esc(s.label.slice(at + q.length));
      return '<button class="sg" data-i="' + i + '" data-k="' + esc(s.k) + '" data-v="' + esc(s.v) + '"><span class="sg-kind">' + SG_KIND[s.k] +
        '</span><span class="sg-label">' + label + '</span><span class="n">' + s.n + "</span></button>";
    }).join("");
    sgEl.hidden = false;
  }
  function pickSuggest(b) {
    var k = b.getAttribute("data-k"), v = b.getAttribute("data-v");
    if (k === "author") L.state.author = v;
    else if (L.state.f[k] && L.state.f[k].indexOf(v) < 0) L.state.f[k].push(v);
    L.state.q = "";
    byIdEl("q").value = "";
    sgEl.hidden = true;
    L.apply();
  }
  byIdEl("q").addEventListener("input", renderSuggest);
  byIdEl("q").addEventListener("keydown", function (e) {
    if (sgEl.hidden) return;
    var items = sgEl.querySelectorAll(".sg");
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      sgAt += e.key === "ArrowDown" ? 1 : -1;
      if (sgAt >= items.length) sgAt = -1;
      if (sgAt < -1) sgAt = items.length - 1;
      items.forEach(function (b, i) { b.classList.toggle("on", i === sgAt); });
    } else if (e.key === "Enter" && sgAt >= 0) { e.preventDefault(); pickSuggest(items[sgAt]); }
    else if (e.key === "Escape") sgEl.hidden = true;
  });
  sgEl.addEventListener("mousedown", function (e) { e.preventDefault(); });  // keep the focus in the field
  sgEl.addEventListener("click", function (e) { var b = e.target.closest(".sg"); if (b) pickSuggest(b); });
  byIdEl("q").addEventListener("blur", function () { sgEl.hidden = true; });

})();
