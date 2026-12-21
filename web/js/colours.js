/* LTP Figures: the colours of a figure: names, the palette they come from, copy formats, similar colours. */
(function () {
  "use strict";
  var L = window.LTP;
  if (!L) return;
  var T = L.T, F = L.F, esc = L.esc, icon = L.icon;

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
    var copyAs = '<select class="select" id="pal-copy" aria-label="Copy the palette as"><option value="">Copy as</option>' +
      Object.keys(PAL_FORMATS).filter(function (k) { return k === "cmap" ? !!cm : pal.length; }).map(function (k) {
        return '<option value="' + k + '">' + PAL_FORMATS[k] + "</option>";
      }).join("") + "</select>";
    var html = '<div class="d-sec d-colours"><h4>Colours<span class="h4-tools">' + copyAs +
      '<button class="link" data-like="colour">Similar</button></span></h4><div class="pal-row">';
    if (cm) html += '<button class="cmap" data-filter="cmap" data-value="' + esc(cm) + '" title="All figures with ' + esc(cm) + '"><i style="background:linear-gradient(90deg,' +
      (T.colormaps[cm] || []).join(",") + ')"></i></button>';
    html += pal.map(function (c) {
      var idx = cycleIndex(f, c);
      return '<button class="sw" data-color="' + esc(c) + '" data-tip="' + esc(c + " · " + (idx || colourName(c))) + '" style="background:' + esc(c) + '" aria-label="Copy ' + esc(c) + '"></button>';
    }).join("");
    html += (g ? '<button class="pal-guess" data-tip="' + esc(tip) + '"' + (g.kind === "cmap" ? ' data-filter="cmap"' : ' data-filter="cycle"') + ' data-value="' + esc(g.name) + '" aria-label="' + esc(tip) + '">' + icon("palette") + "</button>"
      : '<span class="pal-guess" data-tip="' + esc(tip) + '">' + icon("palette") + "</span>");
    return html + "</div></div>";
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
    L.setRank(scores, { kind: "colour", mode: "colours", label: f.label + " · " + L.authorsShort(f.p), thumb: L.thumbOf(f) });
  }


  L.colours = { html: coloursHtml, rank: rankColours, as: paletteAs, formats: PAL_FORMATS };
})();
