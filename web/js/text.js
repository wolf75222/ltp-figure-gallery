/* LTP Figures: text helpers shared by the scripts: HTML escaping, captions with TeX, folding for search. */
(function () {
  "use strict";

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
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

  // lower case without accents or ligatures: "Bœuf" and "boeuf" match
  function fold(s) { return String(s || "").normalize("NFD").replace(/\p{M}/gu, "").replace(/œ/g, "oe").replace(/æ/g, "ae").replace(/ß/g, "ss").toLowerCase(); }

  window.LTPText = { esc: esc, tex: tex, texText: texText, plain: plain, fold: fold };
})();
