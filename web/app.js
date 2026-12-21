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
    shuffle: '<path d="M3 7h2.5c2.2 0 3.6 1 4.8 2.9l3.4 5.2c1.2 1.9 2.6 2.9 4.8 2.9H21"/><path d="M3 17h2.5c1.6 0 2.8-.5 3.8-1.5M14.7 8.5c1-1 2.2-1.5 3.8-1.5H21"/><path d="m18 4 3 3-3 3M18 14l3 3-3 3"/>',
    palette: '<path d="M12 3.5a8.5 8.5 0 1 0 0 17c1.2 0 1.8-.8 1.8-1.7 0-1.2-1-1.6-1-2.6 0-.9.7-1.5 1.7-1.5h2.2a3.8 3.8 0 0 0 3.8-3.8c0-4.2-3.8-7.4-8.5-7.4z"/><circle cx="7.6" cy="11.4" r="1.1" fill="currentColor" stroke="none"/><circle cx="10.2" cy="7.6" r="1.1" fill="currentColor" stroke="none"/><circle cx="14.6" cy="7.8" r="1.1" fill="currentColor" stroke="none"/>',
    cols: '<rect x="3" y="4" width="7.5" height="16" rx="1.5"/><rect x="13.5" y="4" width="7.5" height="16" rx="1.5"/>',
    rss: '<path d="M5 19h.01M5 12a7 7 0 0 1 7 7M5 5a14 14 0 0 1 14 14"/>',
    sidebar: '<rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><path d="M9.5 4.5v15"/>',
    dots: '<circle cx="6" cy="12" r="1.3" fill="currentColor" stroke="none"/><circle cx="12" cy="12" r="1.3" fill="currentColor" stroke="none"/><circle cx="18" cy="12" r="1.3" fill="currentColor" stroke="none"/>',
    keyboard: '<rect x="3" y="6" width="18" height="12" rx="2"/><path d="M7 10h.01M11 10h.01M15 10h.01M7 14h10"/>',
    alert: '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5v5.5M12 16.5h.01"/>',
    grid: '<rect x="4" y="4" width="6.5" height="6.5" rx="1"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1"/>',
    scatter: '<path d="M4 4v16h16"/><circle cx="9" cy="14" r="1.6"/><circle cx="13" cy="9" r="1.6"/><circle cx="17" cy="12" r="1.6"/>',
    dice: '<rect x="4" y="4" width="16" height="16" rx="3.5"/><circle cx="9" cy="9" r="1.3" fill="currentColor" stroke="none"/><circle cx="15" cy="15" r="1.3" fill="currentColor" stroke="none"/><circle cx="15" cy="9" r="1.3" fill="currentColor" stroke="none"/><circle cx="9" cy="15" r="1.3" fill="currentColor" stroke="none"/>',
    info: '<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5M12 8h.01"/>',
    fit: '<path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/>',
    graph: '<circle cx="6" cy="7" r="2.2"/><circle cx="18" cy="6" r="2.2"/><circle cx="12" cy="17" r="2.2"/><path d="M8 7.6l7.9-1.1M7.2 8.9l3.7 6.3M16.9 7.9l-3.8 7.2"/>'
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
    degree: "°", percent: "%", quad: " ", qquad: "  ", lvert: "|", rvert: "|", vert: "|", mid: "|",
    ast: "∗", star: "⋆", varrho: "ϱ", varsigma: "ς", ll: "≪", gg: "≫", forall: "∀", exists: "∃", odot: "⊙", oplus: "⊕",
    otimes: "⊗", lesssim: "≲", gtrsim: "≳", equiv: "≡", bot: "⊥", ne: "≠", blacktriangle: "▲", triangle: "△", square: "□",
    diamond: "⋄", bullet: "•", setminus: "∖", wedge: "∧", vee: "∨", cap: "∩", cup: "∪", subset: "⊂", supset: "⊃",
    Leftrightarrow: "⇔", Leftarrow: "⇐", longrightarrow: "⟶", mapsto: "↦", uparrow: "↑", downarrow: "↓",
    rightleftharpoons: "⇌", dagger: "†", ddagger: "‡", vdots: "⋮", ddots: "⋱", colon: ":", aleph: "ℵ",
    upalpha: "α", upbeta: "β", upgamma: "γ", updelta: "δ", upepsilon: "ε", uplambda: "λ", upmu: "μ", uppi: "π",
    upsigma: "σ", uptau: "τ", upphi: "φ", upomega: "ω", textmu: "µ", textdegree: "°", textendash: "–", textemdash: "—" };
  var FUNCS = /^(ln|log|exp|sin|cos|tan|sinh|cosh|tanh|arcsin|arccos|arctan|max|min|sup|inf|lim|det|arg|deg|dim|ker|Pr|sgn|erf|erfc)$/;
  var UNWRAP = /^(mbox|textup|textmd|textsc|textnormal|textsf|texttt|mathtt|mathscr|mathfrak|EuFrak|emph|smash|ce|mathrel|mathbin|mathop|acute|grave|uline)$/;
  var DROP = /^(vphantom|hphantom|phantom|label|tag)$/;          // commands whose argument is not printed
  var SPACING = /^(penalty|hskip|vskip|kern|mkern|hspace|vspace|mspace)$/;   // commands followed by a length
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
      if (s[i] === "[" && /^(smash|sqrt)$/.test(name)) { var close = s.indexOf("]", i); i = close < 0 ? i : close + 1; }
      if (name === "textsubscript") return "<sub>" + arg() + "</sub>";
      if (name === "textsuperscript") return "<sup>" + arg() + "</sup>";
      if (DROP.test(name)) { arg(); return ""; }
      if (SPACING.test(name)) {
        if (s[i] === "{") arg();
        else { var len = /^\s*-?[\d.]+\s*(pt|em|ex|mm|cm|mu|bp)?/.exec(s.slice(i)); if (len) i += len[0].length; }
        return " ";
      }
      if (UNWRAP.test(name)) return arg();
      if (/^(overset|underset|stackrel)$/.test(name)) { arg(); return arg(); }
      if (FUNCS.test(name)) return '<span class="fn">' + name + "</span>";
      if (name === "frac" || name === "tfrac" || name === "dfrac") {
        var a = arg(), b = arg();
        return (a.length > 1 ? "(" + a + ")" : a) + "/" + (b.length > 1 ? "(" + b + ")" : b);
      }
      if (name === "sqrt") return "√(" + arg() + ")";
      if (name === "bar" || name === "overline") return '<span class="ov">' + arg() + "</span>";
      if (STYLE.test(name)) return (s[i] === "{" || /^(hat|widehat|tilde|widetilde|vec|dot|ddot|check|breve|mathring|underline)$/.test(name)) ? arg() : "";
      return SYM[name] !== undefined ? SYM[name] : "";  // unknown commands print nothing rather than their name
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
  // TeX commands left in plain text (unpaired $, mhchem): keep their content, drop the command
  function texText(t) {
    if (t.indexOf("\\") < 0) return t;
    return t.replace(/\\(?:text|textrm|mathrm|mbox|textit|textbf|emph|textup|ce)\{([^{}]*)\}/g, "$1")
      .replace(/\\ce(?=[A-Z(])/g, "")
      .replace(/\\[,;:! ]/g, " ")
      .replace(/\\([A-Za-z]+) ?/g, function (m, n) { return SYM[n] !== undefined ? SYM[n] : ""; });
  }
  var texCache = {};
  function tex(s) {
    if (texCache[s] !== undefined) return texCache[s];
    var parts = String(s || "").split(/\$([^$]{1,400})\$/), out = "";
    for (var k = 0; k < parts.length; k++) out += k % 2 ? '<span class="tex">' + texMath(parts[k]) + "</span>" : esc(texText(parts[k]));
    return (texCache[s] = out);
  }
  function plain(s) { var d = document.createElement("div"); d.innerHTML = tex(s); return d.textContent; }

  var toastTimer = 0, toastEl = byIdEl("toast");
  function toast(msg) {
    var t = toastEl;  // kept by reference: it moves into open dialogs, whose content is rebuilt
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
  var VENUE = { journal: "Journal", preprint: "Preprint", conference: "Conference", thesis: "Thesis", report: "Report", other: "Other" };
  var paperIds = Object.keys(P).sort(function (a, b) { return P[b].score - P[a].score; });
  var paperRank = {};
  paperIds.forEach(function (id, k) { paperRank[id] = k; });

  var SYN = D.meta.synonyms || {};
  // lower case without accents or ligatures: "Bœuf" and "boeuf" match
  function fold(s) { return String(s || "").normalize("NFD").replace(/\p{M}/gu, "").replace(/œ/g, "oe").replace(/æ/g, "ae").replace(/ß/g, "ss").toLowerCase(); }
  Object.keys(P).forEach(function (id) { P[id].absLow = fold(P[id].abstract); P[id].titleLow = fold(P[id].title); });
  var F = D.figures;
  var byId = {}, byPaper = {};
  F.forEach(function (f, i) {
    f.i = i;
    var p = f.p = P[f.paper];
    f.hay = [f.label, plain(f.caption), p.title, p.authors.join(" "), p.venue, lab("plots", f.type), f.tags.join(" "),
      f.quantities.join(" "), f.compares.join(" "), p.topics.join(" "), p.methods.join(" "), p.gases.join(" "),
      f.colormap || "", f.cycle || "", f.note || "", p.doi, p.arxiv].join(" ");
    f.hay = fold(f.hay);
    f.capLow = fold(f.caption);
    f.authorsLow = fold(p.authors.join(" "));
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
      colors: f.colormap ? f.colormap + " colormap" : f.cycle ? f.cycle + " colour cycle (" + pal.join(", ") + ")" : (pal.length ? pal.join(", ") : "as in the image")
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

  var CLUSTER = {};
  (D.meta.clusters || []).forEach(function (c) { CLUSTER[c.id] = c; });
  var BUILT = Date.parse(D.meta.built) || Date.now();
  var OPEN_LICENCE = /^(cc|public|pd)/i;
  var FACETS = [
    { key: "type", title: "Type", get: function (f) { return [f.type]; }, label: function (v) { return lab("plots", v); } },
    { key: "topic", title: "Topic", get: function (f) { return f.p.topics; }, label: function (v) { return lab("topics", v); } },
    { key: "method", title: "Method", get: function (f) { return f.p.methods; }, label: function (v) { return lab("methods", v); } },
    { key: "qty", title: "Quantity", get: function (f) { return f.quantities; }, label: function (v) { return lab("quantities", v); } },
    { key: "gas", title: "Gas", get: function (f) { return f.p.gases; }, label: function (v) { return lab("gases", v); }, folded: true },
    { key: "cl", title: "Community", get: function (f) { return CLUSTER[f.p.cl] ? [String(f.p.cl)] : []; },
      label: function (v) { var c = CLUSTER[v]; return c ? (c.topic || c.label) + (c.hub ? " · " + c.hub : "") : v; }, folded: true },
    { key: "cmap", title: "Colormap", get: function (f) { return f.colormap ? [f.colormap] : []; }, label: function (v) { return v; }, folded: true },
    { key: "cycle", title: "Palette", get: function (f) { return f.cycle ? [f.cycle] : []; }, label: function (v) { return v; }, folded: true },
    { key: "cites", title: "Citations", get: function (f) { var c = f.p.citations || 0; return [c >= 200 ? "a" : c >= 50 ? "b" : c >= 10 ? "c" : "d"]; },
      label: function (v) { return { a: "200 or more", b: "50 to 199", c: "10 to 49", d: "Fewer than 10" }[v]; }, order: true, folded: true },
    { key: "journal", title: "Journal", get: function (f) { return f.p.venue ? [f.p.venue] : []; }, label: function (v) { return v; }, folded: true },
    { key: "venue", title: "Publication", get: function (f) { return [f.p.venue_type]; }, label: function (v) { return VENUE[v] || v; }, folded: true },
    { key: "lic", title: "Licence", get: function (f) { return [OPEN_LICENCE.test(f.p.license || "") ? "open" : "other"]; },
      label: function (v) { return v === "open" ? "Open (Creative Commons, public domain)" : "Publisher or arXiv licence"; }, folded: true }
  ];
  // a facet with a single value in the whole gallery filters nothing: leave it out
  FACETS = FACETS.filter(function (fc) {
    var seen = {}, n = 0;
    for (var i = 0; i < F.length && n < 2; i++) fc.get(F[i]).forEach(function (v) { if (!seen[v]) { seen[v] = 1; n++; } });
    return n > 1;
  });
  var FACET = {};
  FACETS.forEach(function (fc) { FACET[fc.key] = fc; });

  // ------------------------------------------------------------------ state <-> URL
  function blank() {
    var s = { q: "", y0: "", y1: "", saved: false, paper: "", author: "", ids: [], sort: "relevance", f: {},
      view: "grid", pr: {}, sem: false };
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
    state.saved = h.get("saved") === "1";
    state.paper = P[h.get("paper")] ? h.get("paper") : "";
    state.author = h.get("author") || "";
    state.sort = h.get("sort") || "relevance";
    state.ids = (h.get("ids") || "").split(",").filter(function (id) { return byId[id]; });
    state.view = /^(grid|map|graph)$/.test(h.get("view")) ? h.get("view") : "grid";
    state.sem = h.get("sem") === "1";
    Object.keys(T.params || {}).forEach(function (k) {
      var r = (h.get(k) || "").split("_");
      if (r.length === 2) state.pr[k] = [r[0] === "" ? 0 : +r[0], r[1] === "" ? Infinity : +r[1]];
    });
    FACETS.forEach(function (fc) { state.f[fc.key] = (h.get(fc.key) || "").split(",").filter(Boolean); });
    return h.get("fig") || "";
  }
  function writeHash(replace) {
    var h = new URLSearchParams();
    if (state.q) h.set("q", state.q);
    FACETS.forEach(function (fc) { if (state.f[fc.key].length) h.set(fc.key, state.f[fc.key].join(",")); });
    if (state.y0) h.set("from", state.y0);
    if (state.y1) h.set("to", state.y1);
    if (state.saved) h.set("saved", "1");
    if (state.paper) h.set("paper", state.paper);
    if (state.author) h.set("author", state.author);
    if (state.ids.length) h.set("ids", state.ids.join(","));
    if (state.view !== "grid") h.set("view", state.view);
    if (state.sem) h.set("sem", "1");
    Object.keys(state.pr).forEach(function (k) {
      var r = state.pr[k];
      h.set(k, (r[0] || "") + "_" + (r[1] === Infinity ? "" : r[1]));
    });
    if (state.sort !== "relevance") h.set("sort", state.sort);
    if (openFig) h.set("fig", openFig);
    var s = h.toString().replace(/%2C/g, ",");
    if (restoring || s === location.hash.replace(/^#/, "")) return;
    // each change is a step of the browser history (Back undoes it), except while typing a query
    var url = s ? "#" + s : location.pathname + location.search;
    if (replace) history.replaceState(null, "", url); else history.pushState(null, "", url);
  }
  var restoring = false;  // true while the state is read back from the history
  window.addEventListener("popstate", function () {
    restoring = true;
    try {
      var fig = readHash();
      rank = null;
      renderSem();
      apply(true);
      figStep = false;  // the dialog's close event comes later: it must not go back again
      if (fig && byId[fig]) open(fig); else closeDetail();
    } finally { restoring = false; }
  });
  function figUrl(id) { return location.href.split("#")[0] + "#fig=" + encodeURIComponent(id); }

  // ------------------------------------------------------------------ filtering
  // Query syntax: words, "exact phrase", -exclude, author:name, year:2020 or year:2018-2024, type:vdf
  var query = { must: [], not: [], author: [], types: [], y0: 0, y1: 0 };
  function parseQuery(q) {
    var out = { must: [], not: [], author: [], types: [], y0: 0, y1: 0 };
    var re = /(-?)(?:(\w+):)?(?:"([^"]+)"|(\S+))/g, m;
    while ((m = re.exec(q))) {
      var neg = m[1] === "-", field = (m[2] || "").toLowerCase(), val = fold(m[3] || m[4] || "");
      if (!val) continue;
      if (field === "author") out.author.push(val);
      else if (field === "type") out.types.push(val);
      else if (field === "year") { var y = val.split("-"); out.y0 = +y[0] || 0; out.y1 = +(y[1] || y[0]) || 0; }
      else if (neg) out.not.push(field ? field + ":" + val : val);
      else out.must.push([field ? field + ":" + val : val].concat(SYN[val] || []));  // a term and its synonyms
    }
    return out;
  }
  var terms = [];
  var rank = null;  // {scores, min, info}: semantic, image or "more like this" ranking
  function paramValues(f, k) { return (f.params && f.params[k]) || (f.p.params && f.p.params[k]) || null; }
  // Which filters a figure fails: null when a search or scope condition fails (no filter can bring it
  // back), else the keys of the failing facets and parameter ranges. Computed once per change.
  function failures(f) {
    if (state.y0 && f.p.year < +state.y0) return null;
    if (state.y1 && f.p.year > +state.y1) return null;
    if (state.saved && !saved.has(f.id)) return null;
    if (state.paper && f.paper !== state.paper) return null;
    if (state.author && f.p.authors.indexOf(state.author) < 0) return null;
    if (state.ids.length && state.ids.indexOf(f.id) < 0) return null;
    if (rank && rank.scores[f.i] < rank.min) return null;
    var hay = f.hay, abs = f.p.absLow, t;
    for (t = 0; t < query.must.length; t++) {
      if (!query.must[t].some(function (a) { return hay.indexOf(a) >= 0 || abs.indexOf(a) >= 0; })) return null;
    }
    for (t = 0; t < query.not.length; t++) if (hay.indexOf(query.not[t]) >= 0) return null;
    for (t = 0; t < query.author.length; t++) if (f.authorsLow.indexOf(query.author[t]) < 0) return null;
    if (query.types.length && !query.types.some(function (x) { return f.type.indexOf(x) === 0; })) return null;
    if (query.y0 && (f.p.year < query.y0 || f.p.year > query.y1)) return null;
    var out = [];
    for (var k = 0; k < FACETS.length; k++) {
      var fc = FACETS[k], sel = state.f[fc.key];
      if (!sel.length) continue;
      var vals = fc.get(f), ok = false;
      for (var j = 0; j < sel.length && !ok; j++) ok = vals.indexOf(sel[j]) >= 0;
      if (!ok) out.push(fc.key);
    }
    for (var pk in state.pr) {
      var rng = state.pr[pk], pv = paramValues(f, pk);
      if (!pv || !pv.some(function (v) { return v >= rng[0] && v <= rng[1]; })) out.push("pr:" + pk);
    }
    return out;
  }
  var fails = [];  // failures of each figure, by index
  // passes all filters, or all but the one named by skip (to count the values of that filter)
  function passes(f, skip) {
    var fl = fails[f.i];
    return !!fl && (fl.length === 0 || (fl.length === 1 && fl[0] === skip));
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
    query = parseQuery(state.sem ? "" : state.q);
    terms = query.must;
    fails = F.map(failures);
    list = F.filter(function (f) { return passes(f, null); });
    // within a paper, results come before schematics and unclassified figures
    var pos = {}, seen = {};
    list.slice().sort(function (a, b) { return (LATE[a.type] || 0) - (LATE[b.type] || 0) || a.num - b.num; }).forEach(function (f) {
      seen[f.paper] = (seen[f.paper] || 0) + 1;
      pos[f.id] = seen[f.paper];
    });
    list.forEach(function (f) {
      var s = 0;
      terms.forEach(function (alts) {
        if (alts.some(function (a) { return f.capLow.indexOf(a) >= 0; })) s += 2;
        if (alts.some(function (a) { return f.p.titleLow.indexOf(a) >= 0; })) s += 1;
      });
      f._q = s;
    });
    var byPaperOrder = function (a, b) { return (paperRank[a.paper] - paperRank[b.paper]) || (a.num - b.num); };
    var sorts = {
      relevance: rank ? function (a, b) { return rank.scores[b.i] - rank.scores[a.i]; }
        : function (a, b) { return (b._q - a._q) || (pos[a.id] - pos[b.id]) || byPaperOrder(a, b); },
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
    renderFocus();
    renderView();
    writeHash(replaceNext);
    replaceNext = false;
    if (!keepScroll) window.scrollTo({ top: 0 });
  }

  // ------------------------------------------------------------------ sidebar
  var expanded = {};
  var PARAM_DISPLAY = { pressure: [1, "Pa"], frequency: [1e6, "MHz"], voltage: [1, "V"], field: [1e-3, "mT"], power: [1, "W"] };
  var UNIT = { mTorr: 0.133322, Torr: 133.322, Pa: 1, kPa: 1e3, mbar: 100, Hz: 1, kHz: 1e3, MHz: 1e6, GHz: 1e9,
    V: 1, kV: 1e3, T: 1, mT: 1e-3, G: 1e-4, kG: 0.1, W: 1, kW: 1e3 };
  function parseParam(text, k) {
    var m = /^\s*([\d.]+(?:e-?\d+)?)\s*([A-Za-z]*)\s*$/.exec(text || "");
    if (!m) return null;
    var factor = m[2] ? UNIT[m[2]] : PARAM_DISPLAY[k][0];
    return factor ? +m[1] * factor : null;
  }
  var facetsEl = byIdEl("facets");
  function section(key, title, body, nsel, foldedByDefault) {
    var shut = nsel ? false : folded[key] !== undefined ? folded[key] : foldedByDefault;
    return '<section class="fgroup' + (shut ? " folded" : "") + '" data-group="' + key + '"><h3><button class="fh" aria-expanded="' + !shut + '">' + title +
      (nsel ? '<span class="fsel">' + nsel + "</span>" : "") + '<i class="chev"></i></button></h3><div class="fbody"><div>' + body + "</div></div></section>";
  }
  // Filters grouped in a few sections, folded until opened or used
  var GROUPS = [
    ["figure", "Figure", ["type", "qty"], true],
    ["physics", "Physics", ["topic", "method", "gas"], true],
    ["conditions", "Conditions", ["params", "year"], true],
    ["paper", "Paper", ["venue", "journal", "cites", "lic"], true],
    ["style", "Style", ["cmap", "cycle"], true]
  ];
  function facetBlock(fc) {
    var counts = {};
    F.forEach(function (f) {
      if (!passes(f, fc.key)) return;
      fc.get(f).forEach(function (v) { counts[v] = (counts[v] || 0) + 1; });
    });
    var sel = state.f[fc.key];
    sel.forEach(function (v) { if (!counts[v]) counts[v] = 0; });
    var keys = Object.keys(counts).sort(fc.order ? undefined : function (a, b) {
      return (sel.indexOf(b) >= 0) - (sel.indexOf(a) >= 0) || counts[b] - counts[a] || fc.label(a).localeCompare(fc.label(b));
    });
    if (!keys.length) return "";
    var limit = expanded[fc.key] ? keys.length : 5;
    var html = '<div class="facet" data-key="' + fc.key + '"><h4>' + fc.title + "</h4><ul>";
    keys.slice(0, limit).forEach(function (v) {
      html += '<li><label class="opt"><input type="checkbox" value="' + esc(v) + '"' + (sel.indexOf(v) >= 0 ? " checked" : "") +
        '><span class="name">' + esc(fc.label(v)) + '</span><span class="n">' + counts[v] + "</span></label></li>";
    });
    html += "</ul>";
    if (keys.length > 5) html += '<button class="link more">' + (expanded[fc.key] ? "Show less" : "Show all " + keys.length) + "</button>";
    return html + "</div>";
  }
  function paramsBlock() {
    var prows = Object.keys(T.params || {}).map(function (k) {
      var n = 0, lo = Infinity, hi = 0;
      F.forEach(function (f) {
        var v = paramValues(f, k);
        if (!v || !passes(f, "pr:" + k)) return;
        n++; lo = Math.min(lo, v[0]); hi = Math.max(hi, v[v.length - 1]);
      });
      if (!n && !state.pr[k]) return "";
      var d = PARAM_DISPLAY[k], r = state.pr[k] || [0, Infinity];
      var val = function (x, inf) { return x === inf ? "" : +(x / d[0]).toPrecision(4); };
      return '<div class="prow"><span class="plabel">' + esc(T.params[k].label) + '<span class="n">' + n + "</span></span>" +
        '<div class="pin" title="Type a value with its unit: 10 mTorr, 13.56 MHz, 20 mT"><input class="input" data-pr="' + k + '" data-end="0" inputmode="decimal" placeholder="' + (n ? +(lo / d[0]).toPrecision(2) : "min") + '" value="' + val(r[0], 0) + '">' +
        '<span>–</span><input class="input" data-pr="' + k + '" data-end="1" inputmode="decimal" placeholder="' + (n ? +(hi / d[0]).toPrecision(2) : "max") + '" value="' + val(r[1], Infinity) + '">' +
        '<span class="unit">' + d[1] + "</span></div></div>";
    }).join("");
    return prows ? '<div class="facet-plain"><h4>Parameters</h4>' + prows + "</div>" : "";
  }
  function yearBlock() {
    var yo = function (sel) {
      var o = '<option value="">Any</option>';
      for (var y = maxYear; y >= minYear; y--) o += "<option" + (String(y) === sel ? " selected" : "") + ">" + y + "</option>";
      return o;
    };
    return '<div class="facet-plain"><h4>Year</h4><div class="years"><select class="select" id="y0" aria-label="From year">' + yo(state.y0) +
      '</select><span>to</span><select class="select" id="y1" aria-label="To year">' + yo(state.y1) + "</select></div></div>";
  }
  function renderFacets() {
    facetsEl.innerHTML = GROUPS.map(function (g) {
      var nsel = 0, body = g[2].map(function (key) {
        if (key === "params") { nsel += Object.keys(state.pr).length; return paramsBlock(); }
        if (key === "year") { nsel += state.y0 || state.y1 ? 1 : 0; return yearBlock(); }
        if (!FACET[key]) return "";
        nsel += state.f[key].length;
        return facetBlock(FACET[key]);
      }).join("");
      return body ? section(g[0], g[1], body, nsel, g[3]) : "";
    }).join("");
  }
  facetsEl.addEventListener("change", function (e) {
    var t = e.target;
    if (t.id === "y0" || t.id === "y1") { state[t.id] = t.value; apply(); return; }
    if (t.hasAttribute("data-pr")) {
      var k = t.getAttribute("data-pr"), inputs = facetsEl.querySelectorAll('[data-pr="' + k + '"]');
      var lo = parseParam(inputs[0].value, k), hi = parseParam(inputs[1].value, k);
      if (lo === null && hi === null) delete state.pr[k];
      else state.pr[k] = [lo === null ? 0 : lo, hi === null ? Infinity : hi];
      apply(true);
      return;
    }
    var key = t.closest(".facet").getAttribute("data-key"), sel = state.f[key];
    if (t.checked) sel.push(t.value); else sel.splice(sel.indexOf(t.value), 1);
    apply();
  });
  var folded = {};  // groups opened or closed by hand, remembered between visits
  try { folded = JSON.parse(store("ltp-folded") || "{}") || {}; } catch (e) { folded = {}; }
  facetsEl.addEventListener("click", function (e) {
    var h = e.target.closest(".fh");
    if (h) {
      var sec = h.closest(".fgroup"), shut = !sec.classList.contains("folded");
      folded[sec.getAttribute("data-group")] = shut;
      store("ltp-folded", JSON.stringify(folded));
      sec.classList.toggle("folded", shut);
      h.setAttribute("aria-expanded", String(!shut));
      return;
    }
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
    byIdEl("summary").innerHTML = "<b>" + list.length.toLocaleString("en") + "</b> figure" + (list.length === 1 ? "" : "s") +
      '<span class="from"> from <b>' + Object.keys(papers).length + "</b> paper" + (Object.keys(papers).length === 1 ? "" : "s") + "</span>";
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
    if (state.q && !state.sem) pills.push(pill("q", "", "“" + state.q + "”", "Search"));
    if (state.paper) pills.push(pill("paper", "", P[state.paper].title, "Paper"));
    if (state.ids.length) pills.push(pill("ids", "", state.ids.length + " figures", "Shared"));
    if (state.author) pills.push(pill("author", "", state.author, "Author"));
    if (rank) pills.push('<span class="pill">' + (rank.info.thumb ? '<img src="' + esc(rank.info.thumb) + '" alt="">' : "") +
      "<span><em>" + ({ meaning: "Meaning", image: "Image", like: "Similar", colours: "Colours" }[rank.info.mode] || "") + "</em> " +
      esc(rank.info.label) + '</span><button data-kind="rank" aria-label="Remove">' + icon("x") + "</button></span>");
    Object.keys(state.pr).forEach(function (k) {
      var r = state.pr[k], f = L.fmtParam || function (v) { return v; };
      pills.push(pill("pr", k, (r[0] ? f(r[0], k) : "…") + " – " + (r[1] !== Infinity ? f(r[1], k) : "…"), T.params[k].label));
    });
    FACETS.forEach(function (fc) {
      state.f[fc.key].forEach(function (v) { pills.push(pill("facet:" + fc.key, v, fc.label(v), fc.title)); });
    });
    if (state.y0 || state.y1) pills.push(pill("years", "", (state.y0 || minYear) + "–" + (state.y1 || maxYear), "Year"));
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
    else if (kind === "rank") { if (rank && rank.info.sticky) state.q = ""; rank = null; }
    else if (kind === "pr") delete state.pr[v];
    else if (kind === "years") state.y0 = state.y1 = "";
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
      if (!state.f[key]) return false;  // no such filter in this gallery
      if (state.f[key].indexOf(v) < 0) state.f[key].push(v);
    } else return false;
    closeDetail();
    apply();
    return true;
  }
  // query text with the expansions of known acronyms, for semantic search
  function expand(q) {
    var extra = [];
    q.toLowerCase().split(/[^\w×-]+/).forEach(function (w) { if (SYN[w]) extra.push(SYN[w][0]); });
    return extra.length ? q + " (" + extra.join(", ") + ")" : q;
  }
  function clearAll() {
    var keep = { sort: state.sort, view: state.view, sem: state.sem };
    state = blank();
    for (var k in keep) state[k] = keep[k];
    rank = null;
    apply();
  }
  function goHome() {
    state = blank();
    rank = null;
    closeDetail();
    if (shuf.open) shuf.close();
    document.body.classList.remove("filters-open");
    renderSem();
    apply();
  }
  function showPaper(pid) {
    state = blank();
    state.paper = pid;
    state.sort = "paper";
    rank = null;
    closeDetail();
    apply();
  }
  function fmtParam(v, k) {
    var d = PARAM_DISPLAY[k] || [1, ""], x = v / d[0];
    var s = x >= 1e4 || (x > 0 && x < 1e-2) ? x.toExponential(0).replace("e+", "e") : x >= 100 ? Math.round(x) : +x.toPrecision(x >= 1 ? 3 : 2);
    return s + " " + d[1];
  }
  byIdEl("clear").addEventListener("click", clearAll);
  byIdEl("home").addEventListener("click", function (e) { e.preventDefault(); goHome(); });
  byIdEl("sort").addEventListener("change", function (e) {
    state.sort = e.target.value;
    if (state.sort === "shuffle") seed = Math.floor(Math.random() * 1e9);
    apply();
  });
  var qTimer = 0;
  // the first keystroke of a query is a history step, the following ones replace it
  var replaceNext = false, typingQuery = false;
  byIdEl("q").addEventListener("input", function (e) {
    clearTimeout(qTimer);
    qTimer = setTimeout(function () {
      state.q = e.target.value.trim();
      replaceNext = typingQuery;
      typingQuery = true;
      if (state.sem && L.hooks.semantic) L.hooks.semantic(state.q); else apply();
    }, state.sem ? 450 : 120);
  });
  byIdEl("q").addEventListener("blur", function () { typingQuery = false; });
  // ------------------------------------------------------------------ search suggestions
  // Filter values and authors whose name contains what is typed, most used first
  var SUGGEST = null, sgEl = byIdEl("suggest"), sgAt = -1;
  var SG_KIND = { type: "Figure type", topic: "Topic", method: "Method", qty: "Quantity", gas: "Gas", journal: "Journal",
    cmap: "Colormap", cycle: "Palette", author: "Author" };
  function suggestIndex() {
    var counts = {};
    F.forEach(function (f) {
      ["type", "topic", "method", "qty", "gas", "journal", "cmap", "cycle"].forEach(function (k) {
        if (FACET[k]) FACET[k].get(f).forEach(function (v) { var id = k + "¦" + v; counts[id] = (counts[id] || 0) + 1; });
      });
      f.p.authors.forEach(function (a) { var id = "author¦" + a; counts[id] = (counts[id] || 0) + 1; });
    });
    return Object.keys(counts).map(function (id) {
      var cut = id.indexOf("¦"), k = id.slice(0, cut), v = id.slice(cut + 1), label = k === "author" ? v : FACET[k].label(v);
      return { k: k, v: v, label: label, low: fold(label), n: counts[id] };
    });
  }
  function renderSuggest() {
    var q = fold(byIdEl("q").value.trim());
    if (state.sem || q.length < 2 || /[":-]/.test(q)) { sgEl.hidden = true; return; }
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
    if (k === "author") state.author = v;
    else if (state.f[k] && state.f[k].indexOf(v) < 0) state.f[k].push(v);
    state.q = "";
    byIdEl("q").value = "";
    sgEl.hidden = true;
    apply();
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

  function renderSem() {
    var b = byIdEl("sem");
    b.classList.toggle("on", state.sem);
    b.setAttribute("aria-pressed", String(state.sem));
    byIdEl("q").placeholder = state.sem ? "Describe the figure you need" : "Search figures";
  }
  byIdEl("sem").addEventListener("click", function () {
    state.sem = !state.sem;
    renderSem();
    if (state.sem && state.q && L.hooks.semantic) L.hooks.semantic(state.q);
    else { if (rank && rank.info.sticky) rank = null; apply(); }
    byIdEl("q").focus();
  });
  byIdEl("img-search").addEventListener("click", function () { if (L.openImageSearch) L.openImageSearch(); });
  byIdEl("saved-toggle").addEventListener("click", function () { state.saved = !state.saved; apply(); });

  // grid columns: 0 lets the width decide; from 7 columns on, cards show the figure only
  var cols = 0;
  function setCols(n, save) {
    cols = Math.max(0, Math.min(16, n | 0));
    grid.classList.toggle("fixed", cols > 0);
    grid.classList.toggle("dense", cols >= 7);
    grid.style.setProperty("--cols", cols || 4);
    var out = byIdEl("cols-n");
    if (out) out.textContent = cols ? String(cols) : "";
    if (save) store("ltp-cols", String(cols));
    cardHeight();
    if (typeof sentinel !== "undefined") more();  // more columns: fill the screen
  }
  function autoCols() { return Math.max(1, Math.round((grid.clientWidth || 1100) / 280)); }

  // menu of the settings used now and then
  var menuBtn = byIdEl("menu-btn"), menu = byIdEl("menu");
  function themeName() { return document.documentElement.dataset.theme || "auto"; }
  function renderMenu() {
    var c = cols || autoCols();
    menu.innerHTML = '<div class="menu-block"><div class="menu-head"><span>Columns</span><span class="menu-val">' +
      '<output id="cols-n">' + (cols || "") + '</output><button class="pill-btn' + (cols ? "" : " on") + '" data-cols-auto title="Fit to the window">Auto</button></span></div>' +
      '<input type="range" class="range" id="cols" min="1" max="16" value="' + c + '" style="--p:' + rangePct(c, 1, 16) + '%" aria-label="Columns"></div>' +
      '<div class="menu-row"><span>Theme</span><div class="seg">' + ["light", "dark", "auto"].map(function (t) {
      return '<button data-theme="' + t + '" class="' + (themeName() === t ? "on" : "") + '">' + t[0].toUpperCase() + t.slice(1) + "</button>";
    }).join("") + "</div></div>" +
      '<button class="menu-item" data-m="agent">' + icon("spark") + "Prompt for your coding agent</button>" +
      '<button class="menu-item" data-m="help">' + icon("keyboard") + "Keyboard shortcuts<kbd>?</kbd></button>" +
      '<button class="menu-item" data-m="feeds">' + icon("rss") + "Follow new figures</button>" +
      '<a class="menu-item" href="data/gallery.json" target="_blank" rel="noopener">' + icon("download") + "Data (JSON)</a>" +
      '<a class="menu-item" href="https://github.com/wolf75222/ltp-figure-gallery" target="_blank" rel="noopener">' + icon("ext") + "Source and documentation</a>";
  }
  function toggleMenu(open) {
    open = open === undefined ? menu.hidden : open;
    if (open) { renderMenu(); menu.hidden = false; requestAnimationFrame(function () { menu.classList.add("on"); }); }
    else { menu.classList.remove("on"); setTimeout(function () { if (!menu.classList.contains("on")) menu.hidden = true; }, 150); }
    menuBtn.setAttribute("aria-expanded", String(open));
  }
  menuBtn.addEventListener("click", function (e) { e.stopPropagation(); toggleMenu(); });
  document.addEventListener("click", function (e) { if (!menu.hidden && !menu.contains(e.target)) toggleMenu(false); });
  function rangePct(v, lo, hi) { return ((v - lo) / (hi - lo) * 100).toFixed(1); }
  menu.addEventListener("input", function (e) {
    if (e.target.id !== "cols") return;
    setCols(+e.target.value, true);
    e.target.style.setProperty("--p", rangePct(+e.target.value, 1, 16) + "%");
    var auto = menu.querySelector("[data-cols-auto]");
    if (auto) auto.classList.remove("on");
  });
  menu.addEventListener("click", function (e) {
    if (e.target.closest("[data-cols-auto]")) { setCols(0, true); renderMenu(); return; }
    var t = e.target.closest("[data-theme]");
    if (t) {
      var name = t.getAttribute("data-theme");
      document.documentElement.classList.add("theming");
      setTimeout(function () { document.documentElement.classList.remove("theming"); }, 320);
      if (name === "auto") { delete document.documentElement.dataset.theme; store("ltp-theme", ""); }
      else { document.documentElement.dataset.theme = name; store("ltp-theme", name); }
      renderMenu();
      return;
    }
    var m = e.target.closest("[data-m]");
    if (!m) return;
    toggleMenu(false);
    var what = m.getAttribute("data-m");
    if (what === "help") help.showModal(); else if (what === "agent") openAgent(); else openFeeds();
  });

  // filters panel: hidden or shown on wide screens, a drawer on narrow ones
  function toggleFilters() {
    if (matchMedia("(max-width: 900px)").matches) { document.body.classList.toggle("filters-open"); return; }
    var hidden = document.body.classList.toggle("filters-hidden");
    store("ltp-filters", hidden ? "hidden" : "shown");
  }
  byIdEl("toggle-filters").addEventListener("click", toggleFilters);
  // the filters panel starts hidden; once opened, it stays open on later visits
  if (store("ltp-filters") !== "shown") document.body.classList.add("filters-hidden");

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
  // a paper or an author in focus: a short header above its figures
  function renderFocus() {
    var el = byIdEl("focus");
    if (state.paper && P[state.paper]) {
      var p = P[state.paper], n = byPaper[state.paper] ? byPaper[state.paper].length : 0, links = [];
      if (p.doi) links.push('<a href="https://doi.org/' + esc(p.doi) + '" target="_blank" rel="noopener">' + icon("ext") + "DOI</a>");
      if (p.arxiv) links.push('<a href="https://arxiv.org/abs/' + esc(p.arxiv) + '" target="_blank" rel="noopener">' + icon("ext") + "arXiv</a>");
      el.innerHTML = '<div class="focus-main"><span class="focus-kind">' + (VENUE[p.venue_type] || "Paper") + " · " + n + " figure" + (n === 1 ? "" : "s") + "</span>" +
        "<h2>" + esc(p.title) + "</h2>" +
        '<p class="focus-meta">' + esc(p.authors.slice(0, 6).join(", ") + (p.authors.length > 6 || p.more_authors ? " et al." : "")) + " · " +
        esc([p.venue || "arXiv", p.year].filter(Boolean).join(" · ")) + (p.citations ? " · " + p.citations + " citations" : "") + "</p>" +
        (p.abstract ? '<details class="d-abs"><summary>Abstract</summary><p>' + tex(p.abstract) + "</p></details>" : "") + "</div>" +
        '<div class="focus-actions">' + links.join("") + '<button class="btn" data-focus="bib">' + icon("quote") + "BibTeX</button></div>";
      el.hidden = false;
    } else if (state.author) {
      var figs = F.filter(function (f) { return f.p.authors.indexOf(state.author) >= 0; }), papers = {};
      figs.forEach(function (f) { papers[f.paper] = 1; });
      el.innerHTML = '<div class="focus-main"><span class="focus-kind">Author</span><h2>' + esc(state.author) + "</h2>" +
        '<p class="focus-meta">' + figs.length + " figures from " + Object.keys(papers).length + " papers in the gallery</p></div>";
      el.hidden = false;
    } else el.hidden = true;
  }
  byIdEl("focus").addEventListener("click", function (e) {
    if (e.target.closest('[data-focus="bib"]') && state.paper) copy(bibtex(P[state.paper]), "BibTeX copied");
  });
  function renderSavedBar() {
    var bar = byIdEl("saved-bar");
    bar.hidden = !state.saved && !state.ids.length;
    if (bar.hidden) return;
    var shared = state.ids.length && !state.saved;
    var compare = '<button class="btn primary" data-export="compare"' + (list.length < 2 ? " disabled" : "") +
      ' title="Side by side, up to 4 figures">' + icon("cols") + "Compare</button>";
    if (shared) {
      bar.innerHTML = '<span class="grow">' + state.ids.length + " shared figures</span>" + compare +
        '<button class="btn" data-export="prompt">' + icon("spark") + "Copy prompt</button>" +
        '<button class="btn" data-export="keep">' + icon("bookmark") + "Save all</button>";
      return;
    }
    bar.innerHTML = '<span class="grow">' + saved.size + " saved</span>" + compare +
      '<button class="btn" data-export="prompt">' + icon("spark") + "Copy prompt</button>" +
      '<button class="btn" data-export="share">' + icon("share") + "Share</button>" +
      '<select class="select" id="export" aria-label="Export"><option value="">Export</option>' +
      '<option value="bib">BibTeX</option><option value="md">Markdown</option><option value="json">JSON</option></select>' +
      '<button class="icon-btn" data-export="clear" title="Clear saved figures" aria-label="Clear saved figures">' + icon("x") + "</button>";
  }
  byIdEl("saved-bar").addEventListener("change", function (e) {
    if (e.target.id !== "export" || !e.target.value) return;
    exportFigs(e.target.value);
    e.target.value = "";
  });
  byIdEl("saved-bar").addEventListener("click", function (e) {
    var b = e.target.closest("[data-export]");
    if (b) exportFigs(b.getAttribute("data-export"));
  });
  function exportFigs(kind) {
    var figs = state.ids.length && !state.saved ? state.ids.map(function (id) { return byId[id]; }) : savedFigures();
    if (kind === "compare") { L.openCompare(list.slice(0, 4).map(function (f) { return f.id; })); return; }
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
  }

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
  function card(f, k) {
    var src = thumbOf(f), on = saved.has(f.id), alt = f.images && f.images[0] && f.images[0] !== src ? f.images[0] : "";
    return '<article class="card" data-id="' + esc(f.id) + '" tabindex="0" style="--i:' + (k || 0) + '">' +
      '<div class="thumb">' + (src ? '<img loading="lazy" decoding="async" src="' + esc(src) + '"' + (alt ? ' data-alt="' + esc(alt) + '"' : "") + ' alt="' + esc(f.label) + '">' : "") + "</div>" +
      '<div class="quick"><button class="qbtn" data-q="prompt" aria-label="Copy AI prompt" title="Copy AI prompt">' + icon("spark") + "</button>" +
      '<button class="qbtn save' + (on ? " on" : "") + '" data-q="save" aria-label="Save" title="Save">' + icon("bookmark", on) + "</button></div>" +
      '<div class="card-body"><div class="eyebrow">' + eyebrow(f) + "</div>" +
      '<p class="cap">' + tex(f.caption) + "</p>" +
      '<p class="by">' + [f.p.authors[0] ? '<span class="lnk" role="link" data-author="' + esc(f.p.authors[0]) + '" title="All figures by ' + esc(f.p.authors[0]) + '">' + esc(authorsShort(f.p)) + "</span>" : "",
        f.p.venue ? '<span class="lnk" role="link" data-filter="journal" data-value="' + esc(f.p.venue) + '" title="All figures from ' + esc(f.p.venue) + '">' + esc(venue(f.p)) + "</span>" : "",
        f.p.year ? '<span class="lnk" role="link" data-year="' + esc(f.p.year) + '" title="All figures from ' + esc(f.p.year) + '">' + esc(f.p.year) + "</span>" : ""]
        .filter(Boolean).join(" · ") + "</p></div></article>";
  }
  var views = {}, viz = byIdEl("viz");
  function renderView() {
    var v = views[state.view] && state.view !== "grid" ? views[state.view] : null;
    grid.hidden = !!v;
    viz.hidden = !v;
    byIdEl("views").querySelectorAll("button").forEach(function (b) { b.classList.toggle("on", b.getAttribute("data-view") === state.view); });
    byIdEl("sort").hidden = !!v;  // sorting only applies to the grid
    try { if (v) v(viz); else renderGrid(); }
    catch (err) {
      console.error(err);
      (v ? viz : grid).innerHTML = empty("alert", "This view could not be drawn", String(err.message || err), '<button class="btn" onclick="location.reload()">Reload</button>');
    }
  }
  byIdEl("views").addEventListener("click", function (e) {
    var b = e.target.closest("[data-view]");
    if (b) { state.view = b.getAttribute("data-view"); apply(); }
  });
  function setRank(scores, info) {
    if (!scores) { rank = null; apply(); return; }
    var sorted = Array.from(scores).sort(function (a, b) { return b - a; });
    var floor = { text: 0.2, colour: 0.35 }[info.kind] || 0;
    rank = { scores: scores, info: info, min: Math.max(floor, sorted[Math.min(299, sorted.length - 1)]) };
    state.sort = "relevance";
    apply();
  }
  function empty(ic, title, hint, actions) {
    return '<div class="empty"><span class="empty-icon">' + icon(ic) + "</span><p class=\"empty-title\">" + esc(title) + "</p>" +
      '<p class="empty-hint">' + esc(hint) + "</p>" + (actions || "") + "</div>";
  }
  function renderGrid() {
    shown = 0;
    if (!list.length) {
      grid.innerHTML = state.saved && !saved.size
        ? empty("bookmark", "No saved figures yet", "Use the bookmark on a figure to keep it here, then compare, export or share your selection.", "")
        : empty("search", "No figures match", "Try fewer words, another filter, or search by meaning with ✦.", '<button class="btn" id="empty-clear">Clear filters</button>');
      return;
    }
    grid.innerHTML = "";
    more();
  }
  // cards are added by batches of about eight rows, as long as the end of the grid is in view
  // (the observer only fires when the end comes into view: fill until it is out of view)
  function more() {
    for (var guard = 0; guard < 30; guard++) {
      if (shown >= list.length || grid.hidden) return;
      var first = shown === 0, n = Math.max(BATCH, columns() * 8);
      grid.insertAdjacentHTML("beforeend", list.slice(shown, shown + n).map(function (f, k) { return card(f, first ? k : 0); }).join(""));
      shown += n;
      if (sentinel.getBoundingClientRect().top > window.innerHeight + 1200) return;
    }
  }
  function columns() { return getComputedStyle(grid).gridTemplateColumns.split(" ").length || 4; }
  // off-screen cards are not laid out (content-visibility): tell the browser their likely height
  function cardHeight() {
    var n = columns(), gap = parseFloat(getComputedStyle(grid).columnGap) || 16;
    var w = (grid.clientWidth - gap * (n - 1)) / n;
    grid.style.setProperty("--card-h", Math.round(w * 0.75 + (grid.classList.contains("dense") ? 2 : 132)) + "px");
  }
  window.addEventListener("resize", function () { cardHeight(); });
  var sentinel = byIdEl("sentinel");
  new IntersectionObserver(function (entries) {
    if (entries[0].isIntersecting) more();
  }, { rootMargin: "1200px" }).observe(sentinel);

  grid.addEventListener("click", function (e) {
    if (e.target.id === "empty-clear") { clearAll(); return; }
    var c = e.target.closest(".card");
    if (!c) return;
    var link = e.target.closest("[data-author],[data-year],[data-filter]");
    if (link && explore(link)) return;
    var q = e.target.closest("[data-q]");
    if (q) {
      var kindQ = q.getAttribute("data-q");
      if (kindQ === "save") toggleSave(c.getAttribute("data-id"));
      else copyPrompt(byId[c.getAttribute("data-id")]);
      return;
    }
    open(c.getAttribute("data-id"));
  });
  grid.addEventListener("keydown", function (e) {
    var c = e.target.closest(".card");
    if (!c) return;
    var id = c.getAttribute("data-id");
    if (e.key === "Enter") open(id);
    else if (e.key === "p") copyPrompt(byId[id]);
    else if (e.key === "s") { e.stopPropagation(); toggleSave(id); }
    else if (/^Arrow/.test(e.key)) {
      // move through the grid: as many cards per row as columns
      e.preventDefault();
      var cards = Array.prototype.slice.call(grid.querySelectorAll(".card")), at = cards.indexOf(c);
      var cols = getComputedStyle(grid).gridTemplateColumns.split(" ").length;
      var step = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -cols, ArrowDown: cols }[e.key];
      var next = cards[Math.max(0, Math.min(cards.length - 1, at + step))];
      if (at + step >= cards.length - cols) more();
      if (next) { next.focus(); next.scrollIntoView({ block: "nearest", behavior: "smooth" }); }
    }
  });
  // images: a skeleton until they load, a fallback source, then a clear placeholder
  document.addEventListener("load", function (e) {
    if (e.target.tagName === "IMG") e.target.classList.add("ok");
  }, true);
  document.addEventListener("error", function (e) {
    var img = e.target;
    if (img.tagName !== "IMG") return;
    var alt = img.getAttribute("data-alt");
    if (alt) { img.removeAttribute("data-alt"); img.src = alt; return; }
    if (!img.hasAttribute("data-retried")) {  // a busy server or a network hiccup: try once more
      img.setAttribute("data-retried", "");
      var src = img.getAttribute("src");
      setTimeout(function () { img.src = src + (src.indexOf("?") < 0 ? "?" : "&") + "retry=1"; }, 1200);
      return;
    }
    img.classList.add("broken");
    if (img.parentNode) img.parentNode.classList.add("img-broken");
  }, true);

  // ------------------------------------------------------------------ colours
  // OKLab: distances follow perceived colour differences
  var labCache = {};
  function oklab(hex) {
    if (labCache[hex]) return labCache[hex];
    var c = [1, 3, 5].map(function (i) {
      var v = parseInt(hex.slice(i, i + 2), 16) / 255;
      return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
    });
    var l = Math.cbrt(0.4122214708 * c[0] + 0.5363325363 * c[1] + 0.0514459929 * c[2]);
    var m = Math.cbrt(0.2119034982 * c[0] + 0.6806995451 * c[1] + 0.1073969566 * c[2]);
    var s = Math.cbrt(0.0883024619 * c[0] + 0.2817188376 * c[1] + 0.6299787005 * c[2]);
    return (labCache[hex] = [0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
      1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s, 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s]);
  }
  function dE(a, b) { var p = oklab(a), q = oklab(b); return Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]); }
  var NAMES = { red: "#e6194b", crimson: "#b0122c", maroon: "#800000", salmon: "#fa8072", pink: "#f6a5c0", magenta: "#e11cc4",
    purple: "#7e2f8e", violet: "#8f5bd6", indigo: "#3f2b96", navy: "#001f7a", blue: "#1f4fe0", "royal blue": "#2f6fdf",
    "sky blue": "#5ab4e8", cyan: "#16c6d6", teal: "#108080", turquoise: "#3fd0c0", green: "#2ca02c", "dark green": "#0b6623",
    lime: "#8fe33a", olive: "#808000", "yellow-green": "#b5c42a", yellow: "#f4d71c", gold: "#e0a800", orange: "#f28c18",
    "burnt orange": "#cc5500", brown: "#8b4f2b", tan: "#c8a57a", beige: "#e8d8b0" };
  function colourName(hex) {
    var best = "", d = 9;
    for (var n in NAMES) { var x = dE(hex, NAMES[n]); if (x < d) { d = x; best = n; } }
    return best;
  }
  // known palette the colours follow: the detected one, else the closest cycle
  function paletteGuess(f) {
    if (f.colormap) return { kind: "cmap", name: f.colormap, sure: true };
    if (f.cycle) return { kind: "cycle", name: f.cycle, sure: true };
    var pal = f.palette || [], best = null;
    Object.keys(T.cycles || {}).forEach(function (name) {
      var hits = pal.filter(function (c) { return T.cycles[name].some(function (r) { return dE(c, r) < 0.09; }); }).length;
      if (hits >= 2 && (!best || hits > best.hits)) best = { kind: "cycle", name: name, hits: hits };
    });
    return best;
  }
  function cycleIndex(f, c) {  // position of a colour in its cycle, e.g. C3 for matplotlib
    var ref = f.cycle && T.cycles[f.cycle];
    if (!ref) return "";
    var k = -1, d = 0.05;
    ref.forEach(function (r, i) { var x = dE(c, r); if (x < d) { d = x; k = i; } });
    return k < 0 ? "" : /^tab10/.test(f.cycle) ? "C" + k : "#" + (k + 1) + " in " + f.cycle;
  }
  var PAL_FORMATS = { hex: "Hex", python: "Python list", cycler: "Matplotlib cycler", tikz: "TikZ colours", css: "CSS variables", cmap: "Colormap" };
  var MPL_MAPS = /^(viridis|plasma|inferno|magma|cividis|twilight|turbo|jet|rainbow|gist_rainbow|nipy_spectral|hsv|coolwarm|bwr|seismic|RdBu|RdYlBu|RdYlGn|Spectral|PiYG|PRGn|BrBG|PuOr|hot|afmhot|gist_heat|copper|cool|spring|summer|autumn|winter|bone|pink|YlOrRd|YlGnBu|ocean|terrain|gnuplot|gnuplot2|CMRmap|cubehelix|Wistia)$/;
  function paletteAs(f, fmt) {
    var pal = f.palette || [], q = pal.map(function (c) { return '"' + c + '"'; }).join(", ");
    if (fmt === "hex") return pal.join(", ");
    if (fmt === "python") return "colors = [" + q + "]";
    if (fmt === "cycler") return 'plt.rcParams["axes.prop_cycle"] = plt.cycler(color=[' + q + "])";
    if (fmt === "tikz") return pal.map(function (c, i) { return "\\definecolor{c" + (i + 1) + "}{HTML}{" + c.slice(1).toUpperCase() + "}"; }).join("\n");
    if (fmt === "css") return pal.map(function (c, i) { return "--color-" + (i + 1) + ": " + c + ";"; }).join("\n");
    var cm = f.colormap;
    return MPL_MAPS.test(cm) ? 'cmap = plt.get_cmap("' + cm + '")'
      : 'cmap = matplotlib.colors.LinearSegmentedColormap.from_list("' + cm + '", [' + (T.colormaps[cm] || []).map(function (c) { return '"' + c + '"'; }).join(", ") + "])";
  }
  function coloursHtml(f) {
    var pal = f.palette || [], cm = f.colormap;
    if (!pal.length && !cm) return "";
    var g = paletteGuess(f), tip;
    if (!g) tip = "No known palette: custom colours";
    else if (g.kind === "cmap") tip = "Probably the " + g.name + " colormap";
    else if (g.sure) tip = / \(sampled\)$/.test(g.name) ? "Probably colours sampled from " + g.name.replace(/ \(sampled\)$/, "") : "Probably " + g.name;
    else tip = "Closest known palette: " + g.name + " (" + g.hits + " of " + pal.length + " colours)";
    var html = '<div class="d-sec d-colours"><h4>Colours<button class="link" data-like="colour">Similar colours</button></h4><div class="pal-row">';
    if (cm) html += '<button class="cmap" data-filter="cmap" data-value="' + esc(cm) + '" title="All figures with ' + esc(cm) + '"><i style="background:linear-gradient(90deg,' +
      (T.colormaps[cm] || []).join(",") + ')"></i></button>';
    html += pal.map(function (c) {
      var idx = cycleIndex(f, c);
      return '<button class="sw" data-color="' + esc(c) + '" data-tip="' + esc(c + " · " + (idx || colourName(c))) + '" style="background:' + esc(c) + '" aria-label="Copy ' + esc(c) + '"></button>';
    }).join("");
    html += (g ? '<button class="pal-guess" data-tip="' + esc(tip) + '"' + (g.kind === "cmap" ? ' data-filter="cmap"' : ' data-filter="cycle"') + ' data-value="' + esc(g.name) + '" aria-label="' + esc(tip) + '">' + icon("palette") + "</button>"
      : '<span class="pal-guess" data-tip="' + esc(tip) + '">' + icon("palette") + "</span>");
    html += '<select class="select" id="pal-copy" aria-label="Copy the palette as"><option value="">Copy as</option>' +
      Object.keys(PAL_FORMATS).filter(function (k) { return k === "cmap" ? !!cm : pal.length; }).map(function (k) {
        return '<option value="' + k + '">' + PAL_FORMATS[k] + "</option>";
      }).join("") + "</select></div></div>";
    return html;
  }
  function rankColours(f) {
    var pal = f.palette || [];
    var scores = new Float32Array(F.length);
    F.forEach(function (g, i) {
      var q = g.palette || [];
      if (!pal.length || !q.length) { scores[i] = f.colormap && g.colormap === f.colormap ? 1 : -1; return; }
      var a = 0, b = 0;
      pal.forEach(function (c) { a += Math.min.apply(null, q.map(function (d) { return dE(c, d); })); });
      q.forEach(function (d) { b += Math.min.apply(null, pal.map(function (c) { return dE(c, d); })); });
      scores[i] = 1 - (a / pal.length + b / q.length) / 2 / 0.2 + (f.colormap && g.colormap === f.colormap ? 0.3 : 0);
    });
    setRank(scores, { kind: "colour", mode: "colours", label: f.label + " · " + authorsShort(f.p), thumb: thumbOf(f) });
  }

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
  function paperList(title, ids) {
    if (!ids.length) return "";
    return '<div class="plist"><span>' + title + "</span><ul>" + ids.slice(0, 12).map(function (pid) {
      var q = P[pid];
      return '<li><button class="lnk" data-paper="' + esc(pid) + '">' + esc(lastName(q.authors[0] || "") + " " + q.year + " · " + q.title) + "</button></li>";
    }).join("") + (ids.length > 12 ? "<li class=\"muted\">+" + (ids.length - 12) + " more</li>" : "") + "</ul></div>";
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
    var links = [];
    if (f.anchor) links.push('<a href="' + esc(f.anchor) + '" target="_blank" rel="noopener">' + icon("ext") + "Open in source</a>");
    if (p.doi) links.push('<a href="https://doi.org/' + esc(p.doi) + '" target="_blank" rel="noopener">' + icon("ext") + "DOI</a>");
    if (p.arxiv) links.push('<a href="https://arxiv.org/abs/' + esc(p.arxiv) + '" target="_blank" rel="noopener">' + icon("ext") + "arXiv</a>");
    var siblings = byPaper[f.paper] || [];
    // similar figures: by image first, then by caption; heuristics when the gallery has no vectors
    var likeKind = f.sim && f.sim.length ? "image" : f.rel && f.rel.length ? "text" : "";
    var near = [], seen = {};
    (f.sim || []).concat(f.rel || []).forEach(function (i) { if (!seen[i] && near.length < 8) { seen[i] = 1; near.push(F[i]); } });
    if (!near.length) near = similar(f);
    var cites = (p.cites || []).filter(function (c) { return P[c]; }), citedBy = L.citedBy ? L.citedBy(f.paper) : [];
    detail.innerHTML =
      '<div class="d-media" id="d-media">' + imgs.map(function (u) {
        var alt = f.images && f.images[0] && f.images[0] !== u ? f.images[0] : f.thumb && f.thumb !== u ? f.thumb : "";
        return '<img src="' + esc(u) + '"' + (alt ? ' data-alt="' + esc(alt) + '"' : "") + ' alt="' + esc(f.label) + '">';
      }).join("") + (f.anchor ? '<a class="img-source" href="' + esc(f.anchor) + '" target="_blank" rel="noopener">Open the figure in its source</a>' : "") + "</div>" +
      '<div class="d-side">' +
      '<div class="d-bar"><button class="icon-btn" data-nav="-1" aria-label="Previous"' + (idx <= 0 ? " disabled" : "") + ">" + icon("left") + "</button>" +
      '<button class="icon-btn" data-nav="1" aria-label="Next"' + (idx < 0 || idx >= list.length - 1 ? " disabled" : "") + ">" + icon("right") + "</button>" +
      '<span class="pos">' + (idx >= 0 ? (idx + 1) + " / " + list.length : "") + "</span>" +
      '<button class="icon-btn" data-close aria-label="Close">' + icon("x") + "</button></div>" +
      '<div class="d-body">' +
      '<div class="eyebrow">' + eyebrow(f) + "</div>" +
      '<p class="d-cap">' + tex(f.caption) + "</p>" +
      (f.note ? '<div class="note">' + esc(f.note) + "</div>" : "") +
      '<div class="prompt-row"><button class="btn primary grow" data-act="prompt">' + icon("spark") + "Copy prompt</button>" +
      '<select class="select" id="prompt-kind" aria-label="Prompt template">' + promptKeys.map(function (k) {
        return '<option value="' + esc(k) + '"' + (k === promptKey ? " selected" : "") + ">" + esc(PROMPTS[k].label) + "</option>";
      }).join("") + "</select></div>" +
      '<div class="d-actions">' + [
        ["save", on ? "Saved (S)" : "Save (S)", "bookmark", on],
        ["image", localImage(f) ? "Copy image (I)" : "Image hosted on arXiv: Copy prompt carries its URL", "image"],
        ["bib", "Copy BibTeX (B)", "quote"],
        ["link", "Copy link (L)", "link"],
        ["download", "Download (D)", "download"]
      ].map(function (a) {
        return '<button class="icon-btn' + (a[3] ? " on" : "") + '" data-act="' + a[0] + '" title="' + esc(a[1]) + '" aria-label="' + esc(a[1]) + '">' + icon(a[2], a[3]) + "</button>";
      }).join("") + "</div>" +
      '<div class="d-paper"><button class="t" data-paper="' + esc(f.paper) + '" title="Show all figures from this paper">' + esc(p.title) + "</button>" +
      '<div class="a">' + p.authors.map(function (a) {
        return '<button class="lnk" data-author="' + esc(a) + '" title="All figures by ' + esc(a) + '">' + esc(a) + "</button>";
      }).join(", ") + (p.more_authors ? ", et al." : "") + "</div>" +
      '<div class="v">' + (p.venue ? '<button class="lnk" data-filter="journal" data-value="' + esc(p.venue) + '">' + esc(p.venue) + "</button>" : "Preprint") +
      ' · <button class="lnk" data-year="' + esc(p.year) + '">' + esc(p.year) + "</button>" +
      (p.citations ? " · " + p.citations + " citations" : "") + "</div>" +
      (p.abstract ? '<details class="d-abs"><summary>Abstract</summary><p>' + tex(p.abstract) + "</p></details>" : "") + licenceHtml(p) + "</div>" +
      keywords(f) +
      (links.length ? '<div class="d-links">' + links.join("") + "</div>" : "") +
      coloursHtml(f) +
      (siblings.length > 1 ? '<div class="d-sec"><h4>From this paper' + (siblings.length > 8 ? '<button class="link" data-paper="' + esc(f.paper) + '">All ' + siblings.length + "</button>" : "") +
        "</h4>" + strip(siblings.length > 8 ? siblings.slice(0, 8) : siblings, id) + "</div>" : "") +
      (near.length ? '<div class="d-sec"><h4>Similar' + (likeKind ? '<button class="link" data-like="' + likeKind + '">Show all</button>' : "") + "</h4>" + strip(near, id) + "</div>" : "") +
      (cites.length || citedBy.length ? '<details class="d-sec d-cite"><summary>Cites ' + cites.length + " · Cited by " + citedBy.length + " in the gallery</summary>" +
        paperList("Cites", cites) + paperList("Cited by", citedBy) + "</details>" : "") +
      "</div></div>";
    var first = !detail.open;
    if (first) detail.showModal();
    detail.querySelector(".d-side").scrollTop = 0;
    if (first && !restoring) figStep = true;
    writeHash(!first);
  }
  var figStep = false;  // the open figure has its own history entry
  function closeDetail() { if (detail.open) { openFig = ""; detail.close(); } }
  // licence of the paper, small: what it allows on hover, its text on click
  var LICENCES = {
    "cc-by": ["CC BY", "Reuse allowed, with credit to the authors", "https://creativecommons.org/licenses/by/4.0/"],
    "cc-by-sa": ["CC BY-SA", "Reuse allowed with credit; adaptations under the same licence", "https://creativecommons.org/licenses/by-sa/4.0/"],
    "cc-by-nd": ["CC BY-ND", "Sharing allowed with credit, without changes", "https://creativecommons.org/licenses/by-nd/4.0/"],
    "cc-by-nc": ["CC BY-NC", "Reuse allowed with credit, not for commercial use", "https://creativecommons.org/licenses/by-nc/4.0/"],
    "cc-by-nc-sa": ["CC BY-NC-SA", "Non-commercial reuse with credit; adaptations under the same licence", "https://creativecommons.org/licenses/by-nc-sa/4.0/"],
    "cc-by-nc-nd": ["CC BY-NC-ND", "Non-commercial sharing with credit, without changes", "https://creativecommons.org/licenses/by-nc-nd/4.0/"],
    "public-domain": ["Public domain", "No restriction", "https://creativecommons.org/publicdomain/zero/1.0/"],
    "cc0": ["Public domain", "No restriction", "https://creativecommons.org/publicdomain/zero/1.0/"],
    "arxiv": ["arXiv licence", "arXiv may distribute it; other reuse needs the authors' permission", "https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html"],
    "other-oa": ["Open access", "Free to read; reuse terms are set by the publisher", ""]
  };
  function licenceHtml(p) {
    var l = LICENCES[(p.license || "").toLowerCase()] || ["© Authors or publisher", "Shown for research; ask the publisher before reusing", ""];
    var cc = /^cc|public/.test(p.license || "");
    var mark = cc ? '<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M10.6 10.2a2.4 2.4 0 1 0 0 3.6M16.4 10.2a2.4 2.4 0 1 0 0 3.6"/></svg>'
      : '<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M14.6 9.8a3.2 3.2 0 1 0 0 4.4"/></svg>';
    var body = mark + "<span>" + esc(l[0]) + "</span>";
    return l[2] ? '<a class="lic" href="' + l[2] + '" target="_blank" rel="noopener" data-tip="' + esc(l[1]) + '">' + body + "</a>"
      : '<span class="lic" data-tip="' + esc(l[1]) + '">' + body + "</span>";
  }
  function keywords(f) {  // clickable filters: other figure types, topics, methods, quantities, gases
    var chips = [];
    f.tags.forEach(function (t) { if (t !== f.type && T.plots[t]) chips.push(["type", t, lab("plots", t)]); });
    [["topic", f.p.topics, "topics"], ["method", f.p.methods, "methods"], ["qty", f.quantities, "quantities"], ["gas", f.p.gases, "gases"]]
      .forEach(function (g) { g[1].forEach(function (v) { chips.push([g[0], v, lab(g[2], v)]); }); });
    var chip = function (c) { return '<button class="chip" data-filter="' + c[0] + '" data-value="' + esc(c[1]) + '">' + esc(c[2]) + "</button>"; };
    if (!chips.length) return "";
    var rest = chips.slice(8);
    return '<div class="chips">' + chips.slice(0, 8).map(chip).join("") +
      (rest.length ? '<span class="chips-rest" hidden>' + rest.map(chip).join("") + '</span><button class="chip more-chips" data-more-chips>+' + rest.length + "</button>" : "") + "</div>";
  }
  detail.addEventListener("change", function (e) {
    if (e.target.id === "prompt-kind") { promptKey = e.target.value; store("ltp-prompt", promptKey); }
    if (e.target.id === "pal-copy" && e.target.value) {
      var fmt = e.target.value;
      copy(paletteAs(byId[openFig], fmt), PAL_FORMATS[fmt] + " copied");
      e.target.value = "";
    }
  });

  detail.addEventListener("close", function () {
    openFig = "";
    if (restoring) return;
    // closed by the user: back to the entry before the figure; closed to go elsewhere: stay
    var back = figStep && /(^|[#&])fig=/.test(location.hash);
    figStep = false;
    if (back) history.back(); else writeHash(true);
  });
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
    else if (name === "open" && f.anchor) window.open(f.anchor, "_blank", "noopener");
  }
  detail.addEventListener("click", function (e) {
    var t = e.target;
    if (t === detail || t.closest("[data-close]")) { closeDetail(); return; }
    if (t.closest("#d-media")) { byIdEl("d-media").classList.toggle("zoom"); return; }
    var mc = t.closest("[data-more-chips]");
    if (mc) { mc.previousElementSibling.hidden = false; mc.remove(); return; }
    var like = t.closest("[data-like]");
    if (like) {
      var lf = byId[openFig], kind = like.getAttribute("data-like");
      closeDetail();
      if (kind === "colour") rankColours(lf); else L.rankLike(lf, kind);
      return;
    }
    var b = t.closest("[data-nav],[data-act],[data-open],[data-paper],[data-filter],[data-color],[data-author],[data-year]");
    if (!b) return;
    if (b.hasAttribute("data-nav")) nav(+b.getAttribute("data-nav"));
    else if (b.hasAttribute("data-act")) act(b.getAttribute("data-act"));
    else if (b.hasAttribute("data-open")) open(b.getAttribute("data-open"));
    else if (b.hasAttribute("data-color")) copy(b.getAttribute("data-color"), b.getAttribute("data-color") + " copied");
    else if (b.hasAttribute("data-paper")) { closeDetail(); state = blank(); state.paper = b.getAttribute("data-paper"); state.sort = "paper"; apply(); }
    else explore(b);
  });

  // ------------------------------------------------------------------ random figures
  // Random figures from the current selection: one large figure, or a mosaic of n x n.
  // Click, Space or the arrow draws a new set; the history goes back with the left arrow.
  var shuf = byIdEl("shuffle"), shufHist = [], shufAt = -1;
  var mosaicN = Math.max(1, Math.min(20, +(store("ltp-mosaic") || 1)));
  function startShuffle() { shufHist = []; shufAt = -1; showShuffle(1); }
  function draw(n) {
    var pool = list.length ? list : F, ids = [], seen = {};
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
      var f = byId[ids[0]], on = saved.has(f.id);
      body = '<div class="sh-media" data-sh="next" title="Another figure (Space)"><img src="' + esc(f.full || thumbOf(f)) + '" alt="' + esc(f.label) + '"></div>';
      text = '<div class="sh-text"><div class="eyebrow">' + eyebrow(f) + '</div><p class="sh-cap">' + tex(f.caption) + "</p>" +
        '<p class="by">' + esc([authorsShort(f.p), venue(f.p), f.p.year].filter(Boolean).join(" · ")) + "</p></div>" +
        '<button class="icon-btn' + (on ? " on" : "") + '" data-sh="save" title="' + (on ? "Saved" : "Save") + ' (S)" aria-label="Save">' + icon("bookmark", on) + "</button>" +
        '<button class="icon-btn" data-sh="open" title="Details (Enter)" aria-label="Details">' + icon("info") + "</button>";
    } else {
      body = '<div class="sh-mosaic" style="--n:' + n + '">' + ids.map(function (id, k) {
        var g = byId[id], on = saved.has(id);
        return '<div class="mo-cell" style="--d:' + Math.floor(Math.random() * 260) + 'ms"><button class="mo-open" data-mo="' + esc(id) + '" title="' + esc(g.label + " · " + g.p.title) + '">' +
          '<img loading="eager" decoding="async" src="' + esc(thumbOf(g)) + '" alt=""></button>' +
          (n <= 12 ? '<button class="mo-save' + (on ? " on" : "") + '" data-mo-save="' + esc(id) + '" aria-label="Save">' + icon("bookmark", on) + "</button>" : "") + "</div>";
      }).join("") + "</div>";
      text = '<div class="sh-text"><p class="sh-cap muted">' + ids.length + " random figures from " + (list.length || F.length).toLocaleString("en") +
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
    else if (name === "save" && ids.length === 1) { toggleSave(ids[0]); showShuffle(0); }
    else if (name === "open" && ids.length === 1) open(ids[0]);
    else if (name === "close") shuf.close();
  }
  function setMosaic(n) {
    mosaicN = Math.max(1, Math.min(20, n));
    store("ltp-mosaic", String(mosaicN));
    shufHist = shufHist.slice(0, shufAt + 1);
    showShuffle(1);
  }
  byIdEl("random").addEventListener("click", startShuffle);
  shuf.addEventListener("click", function (e) {
    if (e.target === shuf) { shuf.close(); return; }
    var s = e.target.closest("[data-mo-save]");
    if (s) {
      var sid = s.getAttribute("data-mo-save");
      toggleSave(sid);
      s.classList.toggle("on", saved.has(sid));
      s.innerHTML = icon("bookmark", saved.has(sid));
      return;
    }
    var m = e.target.closest("[data-mo]");
    if (m) { open(m.getAttribute("data-mo")); return; }
    var b = e.target.closest("[data-sh]");
    if (b && !b.disabled) shuffleAct(b.getAttribute("data-sh"));
  });
  shuf.addEventListener("input", function (e) {
    if (e.target.id !== "mosaic") return;
    e.target.nextElementSibling.textContent = e.target.value + "×" + e.target.value;
    e.target.style.setProperty("--p", rangePct(+e.target.value, 1, 20) + "%");
  });
  shuf.addEventListener("change", function (e) { if (e.target.id === "mosaic") setMosaic(+e.target.value); });

  // ------------------------------------------------------------------ coding agents
  // One line to give to an agent (Claude Code, Codex, Cursor...): it then reads agent.md, which
  // explains how to find similar figures and the field's colour conventions, and keeps the house style.
  var agentDlg = byIdEl("agent-dialog");
  function siteUrl() {  // the public site: an address any agent can reach
    if (D.meta.url) return D.meta.url.replace(/\/?$/, "/");
    return location.href.split("#")[0].replace(/[^/]*$/, "");
  }
  function agentPrompt() {
    var field = (D.meta.description || "the field").replace(/^Reference figures from /i, "").replace(/ research$/i, "");
    return "Before you make or restyle a scientific figure, read " + siteUrl() + "agent.md and follow it. " +
      "It gives you a search over figures of published " + field + " papers: find figures like the one you are making, " +
      "see which layouts and colours the field uses, then apply them within this project's own style.";
  }
  function openAgent() {
    agentDlg.innerHTML = '<div class="help-head"><strong>Prompt for your coding agent</strong><button class="icon-btn" data-close aria-label="Close">' + icon("x") + "</button></div>" +
      '<div class="agent-body"><p class="muted">Give this line to Claude Code, Codex or Cursor. When it makes a figure, it finds similar figures here, ' +
      "reads the colour conventions of the field, and fits them to your project's style.</p>" +
      '<p class="agent-prompt">' + esc(agentPrompt()) + "</p>" +
      '<div class="agent-actions"><button class="btn primary" data-agent="copy" autofocus>' + icon("copy") + "Copy</button>" +
      '<a class="btn" href="agent.md" target="_blank" rel="noopener">' + icon("ext") + "Instructions</a>" +
      '<a class="btn" href="data/styles.json" target="_blank" rel="noopener">' + icon("palette") + "Conventions</a></div></div>";
    agentDlg.showModal();
  }
  agentDlg.addEventListener("click", function (e) {
    if (e.target === agentDlg || e.target.closest("[data-close]")) { agentDlg.close(); return; }
    if (e.target.closest('[data-agent="copy"]')) copy(agentPrompt(), "Prompt copied");
  });

  // ------------------------------------------------------------------ feeds
  var feedsDlg = byIdEl("feeds-dialog");
  function openFeeds() {
    var feeds = D.meta.feeds || {}, rows = [["all", "All new figures"]];
    state.f.topic.forEach(function (t) { rows.push(["topic:" + t, lab("topics", t)]); });
    state.f.type.forEach(function (t) { rows.push(["type:" + t, lab("plots", t)]); });
    var abs = function (path) { return new URL(path, location.href).href; };
    feedsDlg.innerHTML = '<div class="help-head"><strong>Follow new figures</strong><button class="icon-btn" data-close aria-label="Close">×</button></div>' +
      '<div class="feeds" tabindex="-1" autofocus>' + rows.filter(function (r) { return feeds[r[0]]; }).map(function (r) {
        return '<div class="feed"><span>' + icon("rss") + esc(r[1]) + '</span><button class="link" data-feed="' + esc(abs(feeds[r[0]])) + '">Copy link</button>' +
          '<a class="link" href="' + esc(feeds[r[0]]) + '" target="_blank" rel="noopener">Open</a></div>';
      }).join("") + '<p class="muted">Paste a link into any feed reader. Select a topic or a figure type to follow it alone.</p></div>';
    feedsDlg.showModal();
  }
  feedsDlg.addEventListener("click", function (e) {
    if (e.target === feedsDlg || e.target.closest("[data-close]")) { feedsDlg.close(); return; }
    var b = e.target.closest("[data-feed]");
    if (b) copy(b.getAttribute("data-feed"), "Feed link copied");
  });

  // ------------------------------------------------------------------ keyboard, mobile, help
  var help = byIdEl("help-dialog");
  help.addEventListener("click", function (e) { if (e.target === help || e.target.closest("[data-close]")) help.close(); });
  document.addEventListener("keydown", function (e) {
    var typing = /^(INPUT|SELECT|TEXTAREA)$/.test(document.activeElement.tagName);
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") { e.preventDefault(); closeDetail(); byIdEl("q").focus(); byIdEl("q").select(); return; }
    if (typing) { if (e.key === "Escape") document.activeElement.blur(); return; }
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    if (shuf.open && !detail.open) {
      var sk = { " ": function () { showShuffle(1); }, ArrowRight: function () { showShuffle(1); }, ArrowLeft: function () { showShuffle(-1); },
        s: function () { shuffleAct("save"); }, Enter: function () { shuffleAct("open"); },
        "+": function () { setMosaic(mosaicN + 1); }, "-": function () { setMosaic(mosaicN - 1); } };
      if (sk[e.key]) { e.preventDefault(); sk[e.key](); }
      return;
    }
    if (detail.open) {
      var keys = { ArrowLeft: function () { nav(-1); }, ArrowRight: function () { nav(1); }, s: function () { act("save"); },
        b: function () { act("bib"); }, l: function () { act("link"); }, o: function () { act("open"); },
        p: function () { act("prompt"); }, i: function () { act("image"); }, d: function () { act("download"); } };
      if (keys[e.key]) { e.preventDefault(); keys[e.key](); }
      return;
    }
    if (e.key === "/") { e.preventDefault(); byIdEl("q").focus(); }
    else if (e.key === "?") help.showModal();
    else if (e.key === "r") startShuffle();
  });
  byIdEl("toggle-filters").innerHTML = icon("sidebar");
  menuBtn.innerHTML = icon("dots");
  byIdEl("scrim").addEventListener("click", function () { document.body.classList.remove("filters-open"); });
  document.querySelector(".search-icon").innerHTML = icon("search");
  byIdEl("sem").innerHTML = icon("spark");
  byIdEl("img-search").innerHTML = icon("image");
  byIdEl("random").innerHTML = icon("shuffle");
  [["grid", "grid"], ["map", "scatter"], ["graph", "graph"]].forEach(function (v) {
    byIdEl("views").querySelector('[data-view="' + v[0] + '"]').innerHTML = icon(v[1]);
  });

  // ------------------------------------------------------------------ errors
  // Unexpected errors: one discreet notice, the page keeps working
  var errShown = false;
  function oops(err) {
    console.error(err);
    if (errShown) return;
    errShown = true;
    var n = document.createElement("div");
    n.className = "oops";
    n.innerHTML = icon("alert") + "<span>Something went wrong. Some parts may not respond.</span>" +
      '<button class="link" onclick="location.reload()">Reload</button><button class="icon-btn sm" aria-label="Dismiss">' + icon("x") + "</button>";
    n.lastChild.addEventListener("click", function () { n.remove(); });
    document.body.appendChild(n);
  }
  window.addEventListener("error", function (e) { if (e.error) oops(e.error); });
  window.addEventListener("unhandledrejection", function (e) { oops(e.reason); });

  // ------------------------------------------------------------------ start
  var m = D.meta;
  byIdEl("title").textContent = m.title;
  document.title = m.title;
  byIdEl("foot").innerHTML = "<span>Figures belong to their authors and publishers.</span>" +
    '<button class="link" id="foot-feeds">Follow new figures</button><a href="data/gallery.json">Data</a><a href="llms.txt">llms.txt</a>';
  byIdEl("foot-feeds").addEventListener("click", function () { openFeeds(); });
  var L = window.LTP = {
    D: D, F: F, T: T, byId: byId, esc: esc, icon: icon, lab: lab, toast: toast, copy: copy, thumbOf: thumbOf,
    authorsShort: authorsShort, boardPrompt: boardPrompt, expand: expand, empty: empty, fmtParam: fmtParam, apply: apply, open: open,
    showPaper: showPaper, setRank: setRank, hooks: {},
    status: function (msg) { byIdEl("status").textContent = msg || ""; },
    registerView: function (name, fn) { views[name] = fn; if (state.view === name) renderView(); }
  };
  Object.defineProperty(L, "state", { get: function () { return state; } });
  Object.defineProperty(L, "list", { get: function () { return list; } });
  setCols(+(store("ltp-cols") || 0));
  var startFig = readHash();
  renderSem();
  apply(true);
  if (startFig && byId[startFig]) open(startFig);
})();
