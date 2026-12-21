/* LTP Figures: client. No dependencies; data comes from data/gallery.js. */
(function () {
  "use strict";

  var D = window.GALLERY;
  var byIdEl = function (id) { return document.getElementById(id); };
  var grid = byIdEl("grid");
  if (!D) {
    grid.innerHTML = '<div class="empty"><p>No data yet.</p><code>ltpgal build</code></div>';
    return;
  }
  var T = D.taxonomy, P = D.papers;

  // ------------------------------------------------------------------ helpers
  var ICON = {
    search: '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    bookmark: '<path d="M6 3.5h12v17l-6-4-6 4z"/>',
    sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M4.6 4.6l1.4 1.4M18 18l1.4 1.4M2.5 12h2M19.5 12h2M4.6 19.4 6 18M18 6l1.4-1.4"/>',
    moon: '<path d="M20.5 13.2A8.5 8.5 0 1 1 10.8 3.5a6.6 6.6 0 0 0 9.7 9.7z"/>',
    x: '<path d="M17 7 7 17M7 7l10 10"/>',
    left: '<path d="m15 18-6-6 6-6"/>',
    right: '<path d="m9 18 6-6-6-6"/>',
    ext: '<path d="M14 4h6v6M10 14 20 4M19 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1h5"/>',
    copy: '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5a1 1 0 0 1 1-1h9"/>',
    link: '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
    sliders: '<path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="17" r="2"/>',
    quote: '<path d="M7 7h4v4H7zM7 11c0 3-1 5-3 6M15 7h4v4h-4zM15 11c0 3-1 5-3 6"/>',
    download: '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',
    spark: '<path d="M11 3.5 12.8 8.7 18 10.5 12.8 12.3 11 17.5 9.2 12.3 4 10.5 9.2 8.7z"/><path d="M18.5 15v5M16 17.5h5"/>',
    image: '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="m21 16-5-5-9 9"/>',
    share: '<circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="6" r="2.5"/><circle cx="18" cy="18" r="2.5"/><path d="m8.2 10.8 7.6-3.6M8.2 13.2l7.6 3.6"/>',
    shuffle: '<path d="M3 7h3c5 0 7 10 12 10h3M3 17h3c2 0 3.5-1.6 5-4M15 7h6M18 4l3 3-3 3M18 14l3 3-3 3"/>'
  };
  function icon(name, fill) {
    return '<svg class="i' + (fill ? " fill" : "") + '" viewBox="0 0 24 24" aria-hidden="true">' + ICON[name] + "</svg>";
  }
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function lab(group, id) { var g = T[group] || {}; return (g[id] && g[id].label) || id; }
  function shortMethod(id) { var m = T.methods[id] || {}; return m.short || m.label || id; }
  function lastName(n) { var parts = String(n || "").trim().split(/\s+/); return parts[parts.length - 1] || ""; }
  function authorsShort(p) {
    var a = p.authors || [];
    if (!a.length) return "";
    if (a.length === 1) return lastName(a[0]);
    if (a.length === 2 && !p.more_authors) return lastName(a[0]) + " & " + lastName(a[1]);
    return lastName(a[0]) + " et al.";
  }
  var ABBR = { journal: "J.", physics: "Phys.", physical: "Phys.", review: "Rev.", letters: "Lett.", applied: "Appl.",
    science: "Sci.", sciences: "Sci.", technology: "Technol.", computational: "Comput.", controlled: "Control.",
    communications: "Commun.", international: "Int.", transactions: "Trans.", proceedings: "Proc.", research: "Res.",
    mathematics: "Math.", mathematical: "Math.", engineering: "Eng.", frontiers: "Front.", processes: "Process.",
    scientific: "Sci.", reports: "Rep.", advances: "Adv.", chemistry: "Chem.", materials: "Mater.", fluid: "Fluid",
    mechanics: "Mech.", numerical: "Numer.", analysis: "Anal.", methods: "Methods", plasma: "Plasma", plasmas: "Plasmas" };
  var venueCache = {};
  function venue(p) {
    var v = p.venue || (p.venue_type === "preprint" ? "arXiv" : "");
    if (venueCache[v] !== undefined) return venueCache[v];
    var words = v.replace(/[.:]/g, " ").split(/\s+/).filter(function (w) { return w && !/^(of|the|and|&|in|on|for)$/i.test(w); });
    var out = words.length > 2 || v.length > 16 ? words.map(function (w) { return ABBR[w.toLowerCase()] || w; }).join(" ") : v;
    return (venueCache[v] = out);
  }

  // Minimal TeX to HTML for captions: Greek, symbols, sub/superscripts, \frac, \mathrm...
  var SYM = { alpha: "α", beta: "β", gamma: "γ", delta: "δ", epsilon: "ϵ", varepsilon: "ε", zeta: "ζ", eta: "η", theta: "θ",
    vartheta: "ϑ", iota: "ι", kappa: "κ", lambda: "λ", mu: "μ", nu: "ν", xi: "ξ", pi: "π", rho: "ρ", sigma: "σ", tau: "τ",
    upsilon: "υ", phi: "ϕ", varphi: "φ", chi: "χ", psi: "ψ", omega: "ω", Gamma: "Γ", Delta: "Δ", Theta: "Θ", Lambda: "Λ",
    Xi: "Ξ", Pi: "Π", Sigma: "Σ", Phi: "Φ", Psi: "Ψ", Omega: "Ω", times: "×", cdot: "·", pm: "±", mp: "∓", leq: "≤",
    le: "≤", geq: "≥", ge: "≥", neq: "≠", approx: "≈", sim: "∼", simeq: "≃", propto: "∝", infty: "∞", partial: "∂",
    nabla: "∇", parallel: "∥", perp: "⊥", langle: "⟨", rangle: "⟩", to: "→", rightarrow: "→", leftarrow: "←",
    Rightarrow: "⇒", leftrightarrow: "↔", ell: "ℓ", hbar: "ħ", prime: "′", circ: "∘", int: "∫", sum: "∑", prod: "∏",
    dots: "…", ldots: "…", cdots: "⋯", in: "∈", AA: "Å", SIUnitSymbolMicro: "µ", SIUnitSymbolCelsius: "°C",
    degree: "°", percent: "%", quad: " ", qquad: "  ", lvert: "|", rvert: "|", vert: "|", mid: "|" };
  var STYLE = /^(mathrm|text|textrm|mathbf|mathit|mathsf|mathcal|mathbb|boldsymbol|bm|operatorname|textit|textbf|textsf|mathnormal|rm|bf|it|displaystyle|textstyle|scriptstyle|left|right|big|Big|bigl|bigr|Bigl|Bigr|limits|nolimits|hat|widehat|tilde|widetilde|vec|dot|ddot|check|breve|mathring|underline)$/;
  function texMath(s) {
    var i = 0;
    function arg() {
      while (s[i] === " ") i++;
      if (s[i] === "{") { i++; return seq(true); }
      if (s[i] === "\\") return cmd();
      return i < s.length ? esc(s[i++]) : "";
    }
    function cmd() {
      i++;
      var m = /^[A-Za-z]+/.exec(s.slice(i));
      if (!m) { var c = s[i++] || ""; return ",;:! ".indexOf(c) >= 0 ? " " : esc(c); }
      var name = m[0];
      i += name.length;
      if (s[i] === " ") i++;  // TeX: a space after a command name is not printed
      if (name === "frac" || name === "tfrac" || name === "dfrac") {
        var a = arg(), b = arg();
        return (a.length > 1 ? "(" + a + ")" : a) + "/" + (b.length > 1 ? "(" + b + ")" : b);
      }
      if (name === "sqrt") return "√(" + arg() + ")";
      if (name === "bar" || name === "overline") return '<span class="ov">' + arg() + "</span>";
      if (STYLE.test(name)) return (s[i] === "{" || /^(hat|widehat|tilde|widetilde|vec|dot|ddot|check|breve|mathring|underline)$/.test(name)) ? arg() : "";
      return SYM[name] !== undefined ? SYM[name] : esc(name);
    }
    function seq(inGroup) {
      var out = "";
      while (i < s.length) {
        var c = s[i];
        if (c === "}") { i++; if (inGroup) return out; continue; }
        if (c === "{") { i++; out += seq(true); continue; }
        if (c === "\\") { out += cmd(); continue; }
        if (c === "^" || c === "_") { i++; var t = c === "^" ? "sup" : "sub"; out += "<" + t + ">" + arg() + "</" + t + ">"; continue; }
        if (c === "~") { i++; out += " "; continue; }
        out += /[A-Za-z]/.test(c) ? "<i>" + c + "</i>" : esc(c);
        i++;
      }
      return out;
    }
    return seq(false);
  }
  var texCache = {};
  function tex(s) {
    if (texCache[s] !== undefined) return texCache[s];
    var parts = String(s || "").split(/\$([^$]{1,400})\$/), out = "";
    for (var k = 0; k < parts.length; k++) out += k % 2 ? '<span class="tex">' + texMath(parts[k]) + "</span>" : esc(parts[k]);
    return (texCache[s] = out);
  }
  function plain(s) { var d = document.createElement("div"); d.innerHTML = tex(s); return d.textContent; }

  var toastTimer = 0;
  function toast(msg) {
    var t = byIdEl("toast");
    // a modal dialog sits in the top layer: show the toast inside it, or it would appear behind
    var host = document.querySelector("dialog[open]") || document.body;
    if (t.parentNode !== host) host.appendChild(t);
    t.textContent = msg;
    t.classList.add("on");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { t.classList.remove("on"); }, 1600);
  }
  function copy(text, msg) {
    function done() { toast(msg || "Copied"); }
    function fallback() {
      var ta = document.createElement("textarea");
      ta.value = text; ta.style.position = "fixed"; ta.style.opacity = "0";
      document.body.appendChild(ta); ta.select();
      try { document.execCommand("copy"); done(); } catch (e) { toast("Copy failed"); }
      ta.remove();
    }
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).then(done, fallback);
    else fallback();
  }
  function download(name, text, type) {
    var a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([text], { type: type }));
    a.download = name;
    a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
  }
  function store(key, value) {
    try {
      if (value === undefined) return localStorage.getItem(key);
      localStorage.setItem(key, value);
    } catch (e) { return null; }
  }

  // ------------------------------------------------------------------ data
  var SOURCE = { "arxiv-html": "arXiv HTML", "arxiv-pdf": "arXiv PDF", "open-access": "Open-access PDF",
    library: "Your library", tdm: "Publisher (TDM)" };
  var VENUE = { journal: "Journal", preprint: "Preprint", conference: "Conference", other: "Other" };
  var paperIds = Object.keys(P).sort(function (a, b) { return P[b].score - P[a].score; });
  var paperRank = {};
  paperIds.forEach(function (id, k) { paperRank[id] = k; });

  var F = D.figures;
  var byId = {}, byPaper = {};
  F.forEach(function (f) {
    var p = f.p = P[f.paper];
    f.hay = [f.label, plain(f.caption), p.title, p.authors.join(" "), p.venue, lab("plots", f.type), f.tags.join(" "),
      f.quantities.join(" "), f.compares.join(" "), p.topics.join(" "), p.methods.join(" "), p.gases.join(" "),
      f.colormap || "", f.note || "", p.doi, p.arxiv].join(" ").toLowerCase();
    f.capLow = f.caption.toLowerCase();
    f.authorsLow = p.authors.join(" ").toLowerCase();
    byId[f.id] = f;
    (byPaper[f.paper] = byPaper[f.paper] || []).push(f);
  });
  Object.keys(byPaper).forEach(function (k) { byPaper[k].sort(function (a, b) { return a.num - b.num; }); });
  var years = F.map(function (f) { return f.p.year; }).filter(Boolean);
  var minYear = Math.min.apply(null, years), maxYear = Math.max.apply(null, years);

  var saved;
  try { saved = new Set(JSON.parse(store("ltp-saved") || "[]")); } catch (e) { saved = new Set(); }
  function persistSaved() { store("ltp-saved", JSON.stringify(Array.from(saved))); }

  // ------------------------------------------------------------------ AI prompts
  var PROMPTS = D.meta.prompts || {};
  var promptKeys = Object.keys(PROMPTS).filter(function (k) { return k !== "board"; });
  var promptKey = promptKeys.indexOf(store("ltp-prompt")) >= 0 ? store("ltp-prompt") : promptKeys[0];
  function siteBase() {
    if (D.meta.public && D.meta.url) return D.meta.url.replace(/\/?$/, "/");
    var local = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname);
    return /^https?:$/.test(location.protocol) && !local ? location.href.split("#")[0].replace(/[^/]*$/, "") : "";
  }
  function imageUrl(f) {
    if (f.images && f.images.length) return f.images[0];
    var base = siteBase();
    if (base && (f.full || f.thumb)) return base + (f.full || f.thumb);
    return f.anchor || "";
  }
  function fill(text, f, extra) {
    var p = f.p, pal = f.palette || [];
    var vals = {
      image: imageUrl(f), source: f.anchor || (p.doi ? "https://doi.org/" + p.doi : ""), label: f.label,
      type: lab("plots", f.type).toLowerCase(), caption: clip(plain(f.caption), 400),
      title: p.title, authors: authorsShort(p), venue: p.venue || "arXiv", year: p.year, doi: p.doi || "",
      colors: f.colormap ? f.colormap + " colormap" : (pal.length ? pal.join(", ") : "as in the image")
    };
    for (var k in extra || {}) vals[k] = extra[k];
    return text.replace(/\{(\w+)\}/g, function (m, k) { return vals[k] != null ? vals[k] : m; });
  }
  function clip(s, n) {
    s = s.replace(/\s+([,.;:)\]])/g, "$1").replace(/([(\[])\s+/g, "$1");
    return s.length > n ? s.slice(0, n) + "…" : s;
  }
  function promptFor(f, key) { var t = PROMPTS[key || promptKey]; return t ? fill(t.text, f) : ""; }
  function boardPrompt(figs) {
    var b = PROMPTS.board;
    if (!b) return figs.map(function (f) { return promptFor(f); }).join("\n\n");
    return fill(b.text, figs[0], { count: figs.length }) + "\n\n" +
      figs.map(function (f, i) { return fill(b.figure, f, { n: i + 1 }); }).join("\n");
  }
  function copyPrompt(f, key) { copy(promptFor(f, key), "Prompt copied: " + (PROMPTS[key || promptKey] || {}).label); }

  // Image to clipboard (PNG). Works for local thumbnails/crops, over http(s) or localhost.
  function localImage(f) { return f.full || f.thumb || ""; }
  function pngBlob(src) {
    return new Promise(function (resolve, reject) {
      var img = new Image();
      img.onload = function () {
        var c = document.createElement("canvas");
        c.width = img.naturalWidth; c.height = img.naturalHeight;
        var g = c.getContext("2d");
        g.fillStyle = "#fff"; g.fillRect(0, 0, c.width, c.height); g.drawImage(img, 0, 0);
        c.toBlob(function (b) { if (b) resolve(b); else reject(new Error("png")); }, "image/png");
      };
      img.onerror = reject;
      img.src = src;
    });
  }
  function copyImage(f) {
    var src = localImage(f);
    if (!src) { toast("Image is hosted on arXiv: use Copy prompt, it carries the URL"); return; }
    if (!navigator.clipboard || !window.ClipboardItem || !window.isSecureContext) { toast("Copying images needs ltpgal serve or https"); return; }
    navigator.clipboard.write([new ClipboardItem({ "image/png": pngBlob(src) })])
      .then(function () { toast("Image copied"); }, function () { toast("Could not copy the image"); });
  }
  function downloadImage(f) {
    var src = localImage(f) || imageUrl(f);
    if (!src) return;
    var a = document.createElement("a");
    a.href = src; a.download = f.id + (localImage(f) ? ".webp" : ""); a.target = "_blank"; a.rel = "noopener";
    a.click();
  }

  var FACETS = [
    { key: "type", title: "Figure type", get: function (f) { return [f.type]; }, label: function (v) { return lab("plots", v); } },
    { key: "topic", title: "Topic", get: function (f) { return f.p.topics; }, label: function (v) { return lab("topics", v); } },
    { key: "method", title: "Method", get: function (f) { return f.p.methods; }, label: function (v) { return lab("methods", v); } },
    { key: "qty", title: "Quantity", get: function (f) { return f.quantities; }, label: function (v) { return lab("quantities", v); } },
    { key: "gas", title: "Gas", get: function (f) { return f.p.gases; }, label: function (v) { return lab("gases", v); } },
    { key: "cmap", title: "Colormap", get: function (f) { return f.colormap ? [f.colormap] : []; }, label: function (v) { return v; } },
    { key: "source", title: "Source", get: function (f) { return [f.source]; }, label: function (v) { return SOURCE[v] || v; } },
    { key: "journal", title: "Journal", get: function (f) { return f.p.venue ? [f.p.venue] : []; }, label: function (v) { return v; } },
    { key: "venue", title: "Publication", get: function (f) { return [f.p.venue_type]; }, label: function (v) { return VENUE[v] || v; } }
  ];
  var FACET = {};
  FACETS.forEach(function (fc) { FACET[fc.key] = fc; });

  // ------------------------------------------------------------------ state <-> URL
  function blank() {
    var s = { q: "", y0: "", y1: "", cmp: false, saved: false, paper: "", author: "", ids: [], sort: "relevance", f: {} };
    FACETS.forEach(function (fc) { s.f[fc.key] = []; });
    return s;
  }
  var state = blank();
  var openFig = "";

  function readHash() {
    var h = new URLSearchParams(location.hash.slice(1));
    state = blank();
    state.q = h.get("q") || "";
    state.y0 = h.get("from") || "";
    state.y1 = h.get("to") || "";
    state.cmp = h.get("cmp") === "1";
    state.saved = h.get("saved") === "1";
    state.paper = P[h.get("paper")] ? h.get("paper") : "";
    state.author = h.get("author") || "";
    state.sort = h.get("sort") || "relevance";
    state.ids = (h.get("ids") || "").split(",").filter(function (id) { return byId[id]; });
    FACETS.forEach(function (fc) { state.f[fc.key] = (h.get(fc.key) || "").split(",").filter(Boolean); });
    return h.get("fig") || "";
  }
  function writeHash() {
    var h = new URLSearchParams();
    if (state.q) h.set("q", state.q);
    FACETS.forEach(function (fc) { if (state.f[fc.key].length) h.set(fc.key, state.f[fc.key].join(",")); });
    if (state.y0) h.set("from", state.y0);
    if (state.y1) h.set("to", state.y1);
    if (state.cmp) h.set("cmp", "1");
    if (state.saved) h.set("saved", "1");
    if (state.paper) h.set("paper", state.paper);
    if (state.author) h.set("author", state.author);
    if (state.ids.length) h.set("ids", state.ids.join(","));
    if (state.sort !== "relevance") h.set("sort", state.sort);
    if (openFig) h.set("fig", openFig);
    var s = h.toString().replace(/%2C/g, ",");
    history.replaceState(null, "", s ? "#" + s : location.pathname + location.search);
  }
  function figUrl(id) { return location.href.split("#")[0] + "#fig=" + encodeURIComponent(id); }

  // ------------------------------------------------------------------ filtering
  // Query syntax: words, "exact phrase", -exclude, author:name, year:2020 or year:2018-2024, type:vdf
  var query = { must: [], not: [], author: [], types: [], y0: 0, y1: 0 };
  function parseQuery(q) {
    var out = { must: [], not: [], author: [], types: [], y0: 0, y1: 0 };
    var re = /(-?)(?:(\w+):)?(?:"([^"]+)"|(\S+))/g, m;
    while ((m = re.exec(q))) {
      var neg = m[1] === "-", field = (m[2] || "").toLowerCase(), val = (m[3] || m[4] || "").toLowerCase();
      if (!val) continue;
      if (field === "author") out.author.push(val);
      else if (field === "type") out.types.push(val);
      else if (field === "year") { var y = val.split("-"); out.y0 = +y[0] || 0; out.y1 = +(y[1] || y[0]) || 0; }
      else (neg ? out.not : out.must).push(field ? field + ":" + val : val);
    }
    return out;
  }
  var terms = [];
  function passes(f, skip) {
    for (var k = 0; k < FACETS.length; k++) {
      var fc = FACETS[k], sel = state.f[fc.key];
      if (fc.key === skip || !sel.length) continue;
      var vals = fc.get(f), ok = false;
      for (var j = 0; j < sel.length && !ok; j++) ok = vals.indexOf(sel[j]) >= 0;
      if (!ok) return false;
    }
    if (state.y0 && f.p.year < +state.y0) return false;
    if (state.y1 && f.p.year > +state.y1) return false;
    if (state.cmp && skip !== "cmp" && f.tags.indexOf("comparison") < 0) return false;
    if (state.saved && !saved.has(f.id)) return false;
    if (state.paper && f.paper !== state.paper) return false;
    if (state.author && f.p.authors.indexOf(state.author) < 0) return false;
    if (state.ids.length && state.ids.indexOf(f.id) < 0) return false;
    var hay = f.hay;
    for (var t = 0; t < query.must.length; t++) if (hay.indexOf(query.must[t]) < 0) return false;
    for (t = 0; t < query.not.length; t++) if (hay.indexOf(query.not[t]) >= 0) return false;
    for (t = 0; t < query.author.length; t++) if (f.authorsLow.indexOf(query.author[t]) < 0) return false;
    if (query.types.length && !query.types.some(function (x) { return f.type.indexOf(x) === 0; })) return false;
    if (query.y0 && (f.p.year < query.y0 || f.p.year > query.y1)) return false;
    return true;
  }

  var list = [];
  var LATE = { other: 1, schematic: 2 };
  var seed = Math.floor(Math.random() * 1e9);
  function rank(f) {  // stable pseudo-random order for one seed
    var h = seed;
    for (var i = 0; i < f.id.length; i++) h = Math.imul(h ^ f.id.charCodeAt(i), 2654435761);
    return (h ^ (h >>> 15)) >>> 0;
  }
  function apply(keepScroll) {
    query = parseQuery(state.q);
    terms = query.must;
    list = F.filter(function (f) { return passes(f, null); });
    // within a paper, results come before schematics and unclassified figures
    var pos = {}, seen = {};
    list.slice().sort(function (a, b) { return (LATE[a.type] || 0) - (LATE[b.type] || 0) || a.num - b.num; }).forEach(function (f) {
      seen[f.paper] = (seen[f.paper] || 0) + 1;
      pos[f.id] = seen[f.paper];
    });
    list.forEach(function (f) {
      var s = 0;
      terms.forEach(function (t) { if (f.capLow.indexOf(t) >= 0) s += 2; if (f.p.title.toLowerCase().indexOf(t) >= 0) s += 1; });
      f._q = s;
    });
    var byPaperOrder = function (a, b) { return (paperRank[a.paper] - paperRank[b.paper]) || (a.num - b.num); };
    var sorts = {
      relevance: function (a, b) { return (b._q - a._q) || (pos[a.id] - pos[b.id]) || byPaperOrder(a, b); },
      newest: function (a, b) { return ((b.p.year || 0) - (a.p.year || 0)) || byPaperOrder(a, b); },
      cited: function (a, b) { return (b.p.citations - a.p.citations) || byPaperOrder(a, b); },
      paper: byPaperOrder,
      shuffle: function (a, b) { return rank(a) - rank(b); }
    };
    list.sort(sorts[state.sort] || sorts.relevance);
    renderFacets();
    renderPills();
    renderSummary();
    renderSavedBar();
    renderGrid();
    writeHash();
    if (!keepScroll) window.scrollTo({ top: 0 });
  }

  // ------------------------------------------------------------------ sidebar
  var expanded = {};
  var facetsEl = byIdEl("facets");
  function renderFacets() {
    var nCmp = 0;
    F.forEach(function (f) { if (f.tags.indexOf("comparison") >= 0 && passes(f, "cmp")) nCmp++; });
    var html = '<section class="facet"><label class="toggle"><input type="checkbox" id="cmp"' + (state.cmp ? " checked" : "") +
      '><span class="sw"></span><span class="name">Comparisons only</span><span class="n">' + nCmp + "</span></label>" +
      '<p class="hint">Figures confronting methods: PIC ↔ moments, fluid ↔ kinetic, simulation ↔ experiment.</p></section>';
    FACETS.forEach(function (fc) {
      var counts = {};
      F.forEach(function (f) {
        if (!passes(f, fc.key)) return;
        fc.get(f).forEach(function (v) { counts[v] = (counts[v] || 0) + 1; });
      });
      var sel = state.f[fc.key];
      sel.forEach(function (v) { if (!counts[v]) counts[v] = 0; });
      var keys = Object.keys(counts).sort(function (a, b) {
        return (sel.indexOf(b) >= 0) - (sel.indexOf(a) >= 0) || counts[b] - counts[a] || fc.label(a).localeCompare(fc.label(b));
      });
      if (!keys.length) return;
      var limit = expanded[fc.key] ? keys.length : 6;
      html += '<section class="facet" data-key="' + fc.key + '"><h3>' + fc.title + "</h3><ul>";
      keys.slice(0, limit).forEach(function (v) {
        html += '<li><label class="opt"><input type="checkbox" value="' + esc(v) + '"' + (sel.indexOf(v) >= 0 ? " checked" : "") +
          '><span class="name">' + esc(fc.label(v)) + '</span><span class="n">' + counts[v] + "</span></label></li>";
      });
      html += "</ul>";
      if (keys.length > 6) html += '<button class="link more">' + (expanded[fc.key] ? "Show less" : "Show all " + keys.length) + "</button>";
      html += "</section>";
    });
    var yo = function (sel) {
      var o = '<option value="">Any</option>';
      for (var y = maxYear; y >= minYear; y--) o += '<option' + (String(y) === sel ? " selected" : "") + ">" + y + "</option>";
      return o;
    };
    html += '<section class="facet"><h3>Year</h3><div class="years"><select class="select" id="y0" aria-label="From year">' + yo(state.y0) +
      '</select><span>to</span><select class="select" id="y1" aria-label="To year">' + yo(state.y1) + "</select></div></section>";
    facetsEl.innerHTML = html;
  }
  facetsEl.addEventListener("change", function (e) {
    var t = e.target;
    if (t.id === "cmp") { state.cmp = t.checked; apply(); return; }
    if (t.id === "y0" || t.id === "y1") { state[t.id] = t.value; apply(); return; }
    var key = t.closest(".facet").getAttribute("data-key"), sel = state.f[key];
    if (t.checked) sel.push(t.value); else sel.splice(sel.indexOf(t.value), 1);
    apply();
  });
  facetsEl.addEventListener("click", function (e) {
    var b = e.target.closest(".more");
    if (!b) return;
    var key = b.closest(".facet").getAttribute("data-key");
    expanded[key] = !expanded[key];
    renderFacets();
  });

  // ------------------------------------------------------------------ toolbar
  function renderSummary() {
    var papers = {};
    list.forEach(function (f) { papers[f.paper] = 1; });
    byIdEl("summary").innerHTML = "<b>" + list.length.toLocaleString("en") + "</b> figures from <b>" +
      Object.keys(papers).length + "</b> papers";
    byIdEl("sort").value = state.sort;
    byIdEl("q").value !== state.q && (byIdEl("q").value = state.q);
    var st = byIdEl("saved-toggle");
    st.setAttribute("aria-pressed", String(state.saved));
    st.innerHTML = icon("bookmark", state.saved) + '<span class="label">Saved</span><span class="count">' + saved.size + "</span>";
  }
  function renderPills() {
    var pills = [];
    var pill = function (kind, value, text, sub) {
      return '<span class="pill"><span>' + (sub ? "<em>" + esc(sub) + "</em> " : "") + esc(text) +
        '</span><button data-kind="' + kind + '" data-value="' + esc(value) + '" aria-label="Remove">' + icon("x") + "</button></span>";
    };
    if (state.q) pills.push(pill("q", "", "“" + state.q + "”", "Search"));
    if (state.paper) pills.push(pill("paper", "", P[state.paper].title, "Paper"));
    if (state.ids.length) pills.push(pill("ids", "", state.ids.length + " figures", "Shared"));
    if (state.author) pills.push(pill("author", "", state.author, "Author"));
    FACETS.forEach(function (fc) {
      state.f[fc.key].forEach(function (v) { pills.push(pill("facet:" + fc.key, v, fc.label(v), fc.title)); });
    });
    if (state.y0 || state.y1) pills.push(pill("years", "", (state.y0 || minYear) + "–" + (state.y1 || maxYear), "Year"));
    if (state.cmp) pills.push(pill("cmp", "", "Comparisons"));
    if (state.saved) pills.push(pill("saved", "", "Saved"));
    byIdEl("pills").innerHTML = pills.join("");
  }
  byIdEl("pills").addEventListener("click", function (e) {
    var b = e.target.closest("button[data-kind]");
    if (!b) return;
    var kind = b.getAttribute("data-kind"), v = b.getAttribute("data-value");
    if (kind === "q") state.q = "";
    else if (kind === "paper") state.paper = "";
    else if (kind === "ids") state.ids = [];
    else if (kind === "author") state.author = "";
    else if (kind === "years") state.y0 = state.y1 = "";
    else if (kind === "cmp") state.cmp = false;
    else if (kind === "saved") state.saved = false;
    else { var sel = state.f[kind.slice(6)]; sel.splice(sel.indexOf(v), 1); }
    apply();
  });
  // Filter shortcuts from links on cards and in the figure view
  function explore(el) {
    if (el.hasAttribute("data-author")) { state.author = el.getAttribute("data-author"); }
    else if (el.hasAttribute("data-year")) { state.y0 = state.y1 = el.getAttribute("data-year"); }
    else if (el.hasAttribute("data-filter")) {
      var key = el.getAttribute("data-filter"), v = el.getAttribute("data-value");
      if (state.f[key].indexOf(v) < 0) state.f[key].push(v);
    } else return false;
    closeDetail();
    apply();
    return true;
  }
  function clearAll() { var keepSort = state.sort; state = blank(); state.sort = keepSort; apply(); }
  byIdEl("clear").addEventListener("click", clearAll);
  byIdEl("home").addEventListener("click", function (e) { e.preventDefault(); clearAll(); });
  byIdEl("sort").addEventListener("change", function (e) {
    state.sort = e.target.value;
    if (state.sort === "shuffle") seed = Math.floor(Math.random() * 1e9);
    apply();
  });
  var qTimer = 0;
  byIdEl("q").addEventListener("input", function (e) {
    clearTimeout(qTimer);
    qTimer = setTimeout(function () { state.q = e.target.value.trim(); apply(); }, 120);
  });
  byIdEl("saved-toggle").addEventListener("click", function () { state.saved = !state.saved; apply(); });

  var density = store("ltp-density") || "m";
  function setDensity(d) {
    density = d;
    store("ltp-density", d);
    grid.className = "grid " + d;
    byIdEl("density").querySelectorAll("button").forEach(function (b) { b.classList.toggle("on", b.getAttribute("data-d") === d); });
  }
  byIdEl("density").addEventListener("click", function (e) {
    var b = e.target.closest("button[data-d]");
    if (b) setDensity(b.getAttribute("data-d"));
  });

  function isDark() {
    var t = document.documentElement.dataset.theme;
    return t ? t === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
  }
  function renderTheme() { byIdEl("theme").innerHTML = icon(isDark() ? "sun" : "moon"); }
  byIdEl("theme").addEventListener("click", function () {
    var t = isDark() ? "light" : "dark";
    document.documentElement.dataset.theme = t;
    store("ltp-theme", t);
    renderTheme();
  });

  // ------------------------------------------------------------------ saved
  function toggleSave(id) {
    if (saved.has(id)) saved.delete(id); else saved.add(id);
    persistSaved();
    document.querySelectorAll('.card[data-id="' + CSS.escape(id) + '"] .save').forEach(function (b) {
      b.classList.toggle("on", saved.has(id));
      b.innerHTML = icon("bookmark", saved.has(id));
    });
    renderSummary();
    renderSavedBar();
    toast(saved.has(id) ? "Saved" : "Removed from saved");
  }
  function savedFigures() { return F.filter(function (f) { return saved.has(f.id); }); }
  function renderSavedBar() {
    var bar = byIdEl("saved-bar");
    bar.hidden = !state.saved && !state.ids.length;
    if (bar.hidden) return;
    if (state.ids.length && !state.saved) {
      bar.innerHTML = '<span class="grow">' + state.ids.length + " figures shared with you.</span>" +
        '<button class="btn" data-export="prompt">' + icon("spark") + "Copy prompt</button>" +
        '<button class="btn" data-export="keep">' + icon("bookmark") + "Save all</button>";
      return;
    }
    bar.innerHTML = '<span class="grow">' + saved.size + " saved figure" + (saved.size === 1 ? "" : "s") + ".</span>" +
      '<button class="btn primary" data-export="prompt">' + icon("spark") + "Copy prompt</button>" +
      '<button class="btn" data-export="share">' + icon("share") + "Share link</button>" +
      '<button class="btn" data-export="bib">' + icon("quote") + "BibTeX</button>" +
      '<button class="btn" data-export="md">' + icon("download") + "Markdown</button>" +
      '<button class="btn" data-export="json">' + icon("download") + "JSON</button>" +
      '<button class="btn" data-export="clear">Clear</button>';
  }
  byIdEl("saved-bar").addEventListener("click", function (e) {
    var b = e.target.closest("[data-export]");
    if (!b) return;
    var kind = b.getAttribute("data-export");
    var figs = state.ids.length && !state.saved ? state.ids.map(function (id) { return byId[id]; }) : savedFigures();
    if (kind === "keep") { figs.forEach(function (f) { saved.add(f.id); }); persistSaved(); renderSummary(); toast(figs.length + " figures saved"); return; }
    if (kind === "clear") {
      if (confirm("Remove all saved figures?")) { saved.clear(); persistSaved(); apply(); }
      return;
    }
    if (!figs.length) { toast("Nothing saved yet"); return; }
    if (kind === "prompt") { copy(boardPrompt(figs.slice(0, 12)), "Prompt copied for " + Math.min(figs.length, 12) + " figures"); return; }
    if (kind === "share") {
      copy(location.href.split("#")[0] + "#ids=" + figs.map(function (f) { return f.id; }).join(","), "Share link copied");
      return;
    }
    if (kind === "bib") {
      var seen = {}, bibs = [];
      figs.forEach(function (f) { if (!seen[f.paper]) { seen[f.paper] = 1; bibs.push(bibtex(f.p)); } });
      download("saved-figures.bib", bibs.join("\n\n") + "\n", "application/x-bibtex");
    } else if (kind === "md") {
      download("saved-figures.md", "# Saved figures\n\n" + figs.map(function (f) {
        return "- **" + f.label + "**, " + f.p.title + " (" + authorsShort(f.p) + ", " + f.p.year + "). " +
          plain(f.caption).slice(0, 220) + (f.anchor ? " [source](" + f.anchor + ")" : "");
      }).join("\n") + "\n", "text/markdown");
    } else {
      download("saved-figures.json", JSON.stringify(figs.map(function (f) {
        return { id: f.id, label: f.label, type: f.type, caption: f.caption, anchor: f.anchor, title: f.p.title,
          authors: f.p.authors, year: f.p.year, doi: f.p.doi, arxiv: f.p.arxiv, image: imageUrl(f) };
      }), null, 1), "application/json");
    }
  });

  function bibtex(p) {
    var key = (lastName(p.authors[0] || "anon").normalize("NFD").replace(/[^A-Za-z]/g, "") || "anon").toLowerCase() +
      (p.year || "") + ((p.title.match(/[A-Za-z]{4,}/) || ["paper"])[0]).toLowerCase();
    var f = [["title", "{" + p.title + "}"], ["author", p.authors.join(" and ") + (p.more_authors ? " and others" : "")], ["year", p.year]];
    if (p.venue && p.venue_type !== "preprint") f.push(["journal", p.venue]);
    if (p.doi) f.push(["doi", p.doi]);
    if (p.arxiv) { f.push(["eprint", p.arxiv]); f.push(["archivePrefix", "arXiv"]); }
    return "@article{" + key + ",\n" + f.map(function (x) { return "  " + x[0] + " = {" + x[1] + "}"; }).join(",\n") + "\n}";
  }

  // ------------------------------------------------------------------ grid
  var BATCH = 48, shown = 0;
  function thumbOf(f) { return f.thumb || (f.images && f.images[0]) || ""; }
  function eyebrow(f) {
    var parts = [esc(f.label.replace(/^Figure/i, "Fig.")), esc(lab("plots", f.type))];
    if (f.compares.length > 1) parts.push(esc(f.compares.map(shortMethod).join(" ↔ ")));
    if (f.colormap) parts.push(esc(f.colormap));
    if (f.pick) parts.unshift("★ Pick");
    return parts.join('<span class="dot">·</span>');
  }
  function card(f) {
    var src = thumbOf(f), on = saved.has(f.id);
    return '<article class="card" data-id="' + esc(f.id) + '" tabindex="0">' +
      '<div class="thumb">' + (src ? '<img loading="lazy" decoding="async" src="' + esc(src) + '" alt="' + esc(f.label) + '">' : '<span class="none">No image</span>') + "</div>" +
      '<div class="quick"><button class="qbtn" data-q="prompt" aria-label="Copy AI prompt" title="Copy AI prompt">' + icon("spark") + "</button>" +
      '<button class="qbtn save' + (on ? " on" : "") + '" data-q="save" aria-label="Save" title="Save">' + icon("bookmark", on) + "</button></div>" +
      '<div class="card-body"><div class="eyebrow">' + eyebrow(f) + "</div>" +
      '<p class="cap">' + tex(f.caption) + "</p>" +
      '<p class="by">' + (f.p.authors[0] ? '<button class="lnk" data-author="' + esc(f.p.authors[0]) + '" title="All figures by ' + esc(f.p.authors[0]) + '">' + esc(authorsShort(f.p)) + "</button> · " : "") +
      (f.p.venue ? '<button class="lnk" data-filter="journal" data-value="' + esc(f.p.venue) + '" title="All figures from ' + esc(f.p.venue) + '">' + esc(venue(f.p)) + "</button> · " : "") +
      '<button class="lnk" data-year="' + esc(f.p.year) + '">' + esc(f.p.year) + "</button></p></div></article>";
  }
  function renderGrid() {
    shown = 0;
    if (!list.length) {
      grid.innerHTML = '<div class="empty"><p>No figures match these filters.</p><button class="btn" id="empty-clear">Clear filters</button></div>';
      return;
    }
    grid.innerHTML = "";
    more();
  }
  function more() {
    if (shown >= list.length) return;
    grid.insertAdjacentHTML("beforeend", list.slice(shown, shown + BATCH).map(card).join(""));
    shown += BATCH;
  }
  new IntersectionObserver(function (entries) {
    if (entries[0].isIntersecting) more();
  }, { rootMargin: "1200px" }).observe(byIdEl("sentinel"));

  grid.addEventListener("click", function (e) {
    if (e.target.id === "empty-clear") { clearAll(); return; }
    var c = e.target.closest(".card");
    if (!c) return;
    var link = e.target.closest("[data-author],[data-year],[data-filter]");
    if (link && explore(link)) return;
    var q = e.target.closest("[data-q]");
    if (q) {
      if (q.getAttribute("data-q") === "save") toggleSave(c.getAttribute("data-id"));
      else copyPrompt(byId[c.getAttribute("data-id")]);
      return;
    }
    open(c.getAttribute("data-id"));
  });
  grid.addEventListener("keydown", function (e) {
    var c = e.target.closest(".card");
    if (c && e.key === "Enter") open(c.getAttribute("data-id"));
    if (c && e.key === "p") copyPrompt(byId[c.getAttribute("data-id")]);
  });
  grid.addEventListener("error", function (e) {
    var img = e.target;
    if (img.tagName !== "IMG" || img.dataset.fallback) return;
    var f = byId[img.closest(".card").getAttribute("data-id")];
    img.dataset.fallback = "1";
    if (f && f.images && f.images[0] && img.getAttribute("src") !== f.images[0]) img.src = f.images[0];
  }, true);

  // ------------------------------------------------------------------ detail
  var detail = byIdEl("detail");
  function similar(f) {
    var scored = [];
    F.forEach(function (g) {
      if (g.paper === f.paper) return;
      var s = (g.type === f.type ? 3 : 0);
      g.quantities.forEach(function (q) { if (f.quantities.indexOf(q) >= 0) s += 1; });
      g.compares.forEach(function (m) { if (f.compares.indexOf(m) >= 0) s += 1; });
      g.p.topics.forEach(function (t) { if (f.p.topics.indexOf(t) >= 0) s += 0.5; });
      if (s >= 4) scored.push([s, g]);
    });
    scored.sort(function (a, b) { return b[0] - a[0] || paperRank[a[1].paper] - paperRank[b[1].paper]; });
    var out = [], used = {};
    for (var k = 0; k < scored.length && out.length < 8; k++) {
      if (used[scored[k][1].paper]) continue;
      used[scored[k][1].paper] = 1;
      out.push(scored[k][1]);
    }
    return out;
  }
  function strip(figs, current) {
    return '<div class="strip">' + figs.map(function (g) {
      return '<button data-open="' + esc(g.id) + '" class="' + (g.id === current ? "on" : "") + '" title="' + esc(g.label + " · " + g.p.title) + '">' +
        '<img loading="lazy" src="' + esc(thumbOf(g)) + '" alt=""></button>';
    }).join("") + "</div>";
  }
  function open(id) {
    var f = byId[id];
    if (!f) return;
    openFig = id;
    var p = f.p, idx = list.indexOf(f), on = saved.has(id);
    var imgs = f.full ? [f.full] : (f.images && f.images.length ? f.images : [thumbOf(f)]);
    var chips = [["type", f.type, lab("plots", f.type)]];
    f.tags.forEach(function (t) { if (t !== f.type && T.plots[t]) chips.push(["type", t, lab("plots", t)]); });
    if (f.tags.indexOf("comparison") >= 0) chips.push(["cmp", "1", "Comparison"]);
    var links = [];
    if (f.anchor) links.push('<a href="' + esc(f.anchor) + '" target="_blank" rel="noopener">' + icon("ext") + "Open in source</a>");
    if (p.doi) links.push('<a href="https://doi.org/' + esc(p.doi) + '" target="_blank" rel="noopener">' + icon("ext") + "DOI</a>");
    if (p.arxiv) links.push('<a href="https://arxiv.org/abs/' + esc(p.arxiv) + '" target="_blank" rel="noopener">' + icon("ext") + "arXiv</a>");
    var siblings = byPaper[f.paper] || [];
    var sim = similar(f);
    detail.innerHTML =
      '<div class="d-media" id="d-media">' + imgs.map(function (u) { return '<img src="' + esc(u) + '" alt="' + esc(f.label) + '">'; }).join("") + "</div>" +
      '<div class="d-side">' +
      '<div class="d-bar"><button class="icon-btn" data-nav="-1" aria-label="Previous"' + (idx <= 0 ? " disabled" : "") + ">" + icon("left") + "</button>" +
      '<button class="icon-btn" data-nav="1" aria-label="Next"' + (idx < 0 || idx >= list.length - 1 ? " disabled" : "") + ">" + icon("right") + "</button>" +
      '<span class="pos">' + (idx >= 0 ? (idx + 1) + " / " + list.length : "") + "</span>" +
      '<button class="icon-btn" data-close aria-label="Close">' + icon("x") + "</button></div>" +
      '<div class="d-body">' +
      '<div class="eyebrow">' + eyebrow(f) + "</div>" +
      '<p class="d-cap">' + tex(f.caption) + "</p>" +
      (f.note ? '<div class="note">' + esc(f.note) + "</div>" : "") +
      (chips.length ? '<div class="chips">' + chips.map(function (c) {
        return '<button class="chip" data-filter="' + c[0] + '" data-value="' + esc(c[1]) + '">' + esc(c[2]) + "</button>";
      }).join("") + "</div>" : "") +
      '<div class="d-paper"><button class="t" data-paper="' + esc(f.paper) + '" title="Show all figures from this paper">' + esc(p.title) + "</button>" +
      '<div class="a">' + p.authors.map(function (a) {
        return '<button class="lnk" data-author="' + esc(a) + '" title="All figures by ' + esc(a) + '">' + esc(a) + "</button>";
      }).join(", ") + (p.more_authors ? ", et al." : "") + "</div>" +
      '<div class="v">' + (p.venue ? '<button class="lnk" data-filter="journal" data-value="' + esc(p.venue) + '">' + esc(p.venue) + "</button>" : "Preprint") +
      ' · <button class="lnk" data-year="' + esc(p.year) + '">' + esc(p.year) + "</button>" +
      (p.citations ? " · " + p.citations + " citations" : "") + "</div></div>" +
      keywords(f) +
      (links.length ? '<div class="d-links">' + links.join("") + "</div>" : "") +
      '<div class="prompt-row"><button class="btn primary grow" data-act="prompt">' + icon("spark") + "Copy prompt</button>" +
      '<select class="select" id="prompt-kind" aria-label="Prompt template">' + promptKeys.map(function (k) {
        return '<option value="' + esc(k) + '"' + (k === promptKey ? " selected" : "") + ">" + esc(PROMPTS[k].label) + "</option>";
      }).join("") + "</select></div>" +
      '<div class="d-actions">' +
      '<button class="btn" data-act="image"' + (localImage(f) ? "" : ' title="Hosted on arXiv: the prompt carries its URL"') + ">" + icon("image") + "Copy image</button>" +
      '<button class="btn' + (on ? " on" : "") + '" data-act="save">' + icon("bookmark", on) + (on ? "Saved" : "Save") + "</button>" +
      '<button class="btn" data-act="bib">' + icon("quote") + "BibTeX</button>" +
      '<button class="btn" data-act="link">' + icon("link") + "Copy link</button>" +
      '<button class="btn" data-act="cap">' + icon("copy") + "Caption</button>" +
      '<button class="btn" data-act="download">' + icon("download") + "Download</button></div>" +

      (f.palette && f.palette.length ? '<div class="swatches">' + f.palette.map(function (c) {
        return '<button data-color="' + esc(c) + '" title="' + esc(c) + '" style="background:' + esc(c) + '"></button>';
      }).join("") + '<button class="link" data-act="palette">Copy palette</button></div>' : "") +
      (siblings.length > 1 ? '<div class="d-sec"><h4>From this paper</h4>' + strip(siblings, id) + "</div>" : "") +
      (sim.length ? '<div class="d-sec"><h4>Similar figures</h4>' + strip(sim, id) + "</div>" : "") +
      "</div></div>";
    if (!detail.open) detail.showModal();
    detail.querySelector(".d-side").scrollTop = 0;
    writeHash();
  }
  function closeDetail() { if (detail.open) detail.close(); }
  function keywords(f) {
    var groups = [["Topics", "topic", f.p.topics, "topics"], ["Methods", "method", f.p.methods, "methods"],
      ["Quantities", "qty", f.quantities, "quantities"], ["Gases", "gas", f.p.gases, "gases"]];
    var rows = groups.filter(function (g) { return g[2].length; }).map(function (g) {
      return '<div class="kw"><span>' + g[0] + "</span><div>" + g[2].map(function (v) {
        return '<button class="chip" data-filter="' + g[1] + '" data-value="' + esc(v) + '">' + esc(lab(g[3], v)) + "</button>";
      }).join("") + "</div></div>";
    });
    return rows.length ? '<div class="d-sec"><h4>Detected keywords</h4>' + rows.join("") + "</div>" : "";
  }
  detail.addEventListener("change", function (e) {
    if (e.target.id === "prompt-kind") { promptKey = e.target.value; store("ltp-prompt", promptKey); }
  });

  detail.addEventListener("close", function () { openFig = ""; writeHash(); });
  function nav(step) {
    var idx = list.indexOf(byId[openFig]);
    if (idx >= 0 && list[idx + step]) open(list[idx + step].id);
  }
  function act(name) {
    var f = byId[openFig];
    if (!f) return;
    if (name === "save") { toggleSave(f.id); open(f.id); }
    else if (name === "prompt") copyPrompt(f);
    else if (name === "image") copyImage(f);
    else if (name === "download") downloadImage(f);
    else if (name === "bib") copy(bibtex(f.p), "BibTeX copied");
    else if (name === "link") copy(figUrl(f.id), "Link copied");
    else if (name === "cap") copy(f.label + ". " + plain(f.caption), "Caption copied");
    else if (name === "palette") copy("[" + f.palette.map(function (c) { return '"' + c + '"'; }).join(", ") + "]", "Palette copied");
    else if (name === "open" && f.anchor) window.open(f.anchor, "_blank", "noopener");
  }
  detail.addEventListener("click", function (e) {
    var t = e.target;
    if (t === detail || t.closest("[data-close]")) { closeDetail(); return; }
    if (t.closest("#d-media")) { byIdEl("d-media").classList.toggle("zoom"); return; }
    var b = t.closest("[data-nav],[data-act],[data-open],[data-paper],[data-filter],[data-color],[data-author],[data-year]");
    if (!b) return;
    if (b.hasAttribute("data-nav")) nav(+b.getAttribute("data-nav"));
    else if (b.hasAttribute("data-act")) act(b.getAttribute("data-act"));
    else if (b.hasAttribute("data-open")) open(b.getAttribute("data-open"));
    else if (b.hasAttribute("data-color")) copy(b.getAttribute("data-color"), b.getAttribute("data-color") + " copied");
    else if (b.hasAttribute("data-paper")) { closeDetail(); state = blank(); state.paper = b.getAttribute("data-paper"); state.sort = "paper"; apply(); }
    else if (b.getAttribute("data-filter") === "cmp") { closeDetail(); state.cmp = true; apply(); }
    else explore(b);
  });

  // ------------------------------------------------------------------ keyboard, mobile, help
  var help = byIdEl("help-dialog");
  byIdEl("help").addEventListener("click", function () { help.showModal(); });
  help.addEventListener("click", function (e) { if (e.target === help || e.target.closest("[data-close]")) help.close(); });
  document.addEventListener("keydown", function (e) {
    var typing = /^(INPUT|SELECT|TEXTAREA)$/.test(document.activeElement.tagName);
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") { e.preventDefault(); closeDetail(); byIdEl("q").focus(); byIdEl("q").select(); return; }
    if (typing) { if (e.key === "Escape") document.activeElement.blur(); return; }
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    if (detail.open) {
      var keys = { ArrowLeft: function () { nav(-1); }, ArrowRight: function () { nav(1); }, s: function () { act("save"); },
        b: function () { act("bib"); }, l: function () { act("link"); }, o: function () { act("open"); },
        p: function () { act("prompt"); }, i: function () { act("image"); }, d: function () { act("download"); } };
      if (keys[e.key]) { e.preventDefault(); keys[e.key](); }
      return;
    }
    if (e.key === "/") { e.preventDefault(); byIdEl("q").focus(); }
    else if (e.key === "?") help.showModal();
  });
  byIdEl("open-filters").innerHTML = icon("sliders");
  byIdEl("open-filters").addEventListener("click", function () { document.body.classList.add("filters-open"); });
  byIdEl("scrim").addEventListener("click", function () { document.body.classList.remove("filters-open"); });
  document.querySelector(".search-icon").innerHTML = icon("search");

  // ------------------------------------------------------------------ start
  var m = D.meta;
  byIdEl("title").textContent = m.title;
  document.title = m.title;
  byIdEl("foot").innerHTML = "<span>" + m.figures.toLocaleString("en") + " figures from " + m.papers + " papers</span>" +
    "<span>Built " + esc(m.built.slice(0, 10)) + "</span>" +
    '<a href="data/gallery.json">gallery.json</a><a href="llms.txt">llms.txt</a>' +
    "<span>Figures belong to their authors and publishers. Cite the paper.</span>";
  setDensity(density);
  renderTheme();
  var startFig = readHash();
  apply(true);
  if (startFig && byId[startFig]) open(startFig);
})();
