/* LTP Figures: map (parameter space), citation graph and side-by-side comparison. */
(function () {
  "use strict";
  var L = window.LTP;
  if (!L) return;
  var esc = L.esc, P = L.D.papers, PARAMS = L.T.params || {};
  var SVGNS = "http://www.w3.org/2000/svg";

  // ------------------------------------------------------------------ shared
  var fmt = L.fmtParam;
  function category(p) {
    var m = p.methods || [];
    if (m.indexOf("moments") >= 0) return 2;
    if (m.indexOf("pic") >= 0) return 1;
    if (m.indexOf("fluid") >= 0) return 3;
    return 0;
  }
  var CATS = [["Other", "var(--s0)"], ["PIC", "var(--s1)"], ["Moments", "var(--s2)"], ["Fluid", "var(--s3)"]];
  function legend() {
    return '<div class="legend">' + [1, 2, 3, 0].map(function (c) {
      return '<span><i style="background:' + CATS[c][1] + '"></i>' + CATS[c][0] + "</span>";
    }).join("") + "</div>";
  }
  var tip = document.createElement("div");
  tip.className = "viz-tip";
  tip.hidden = true;
  document.body.appendChild(tip);
  function showTip(html, ev) {
    tip.innerHTML = html;
    tip.hidden = false;
    var x = Math.max(8, Math.min(ev.clientX + 14, window.innerWidth - tip.offsetWidth - 8));
    var y = Math.max(8, Math.min(ev.clientY + 14, window.innerHeight - tip.offsetHeight - 8));
    tip.style.transform = "translate(" + x + "px," + y + "px)";
  }
  function hideTip() { tip.hidden = true; }
  function el(name, attrs) {
    var e = document.createElementNS(SVGNS, name);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    return e;
  }
  function paperTip(p, extra) {
    return "<b>" + esc(p.title) + "</b><span>" + esc((p.authors[0] || "") + (p.authors.length > 1 ? " et al." : "") +
      " · " + (p.venue || "arXiv") + " · " + p.year) + "</span>" + (extra || "");
  }
  function papersInList() {
    var seen = {}, out = [];
    L.list.forEach(function (f) { if (!seen[f.paper]) { seen[f.paper] = 1; out.push(f.paper); } });
    return out;
  }

  // ------------------------------------------------------------------ map
  var mapAxes = { x: "pressure", y: "frequency" };
  // axis tick at 10^d (in SI units): plain between 0.01 and 1000 in the display unit, 10ⁿ otherwise
  function decade(node, d, k) {
    var e = Math.round(d - Math.log10(L.paramUnit(k)[0]));
    if (e >= -2 && e <= 3) { node.textContent = String(+Math.pow(10, e).toPrecision(1)); return; }
    node.textContent = "10";
    var sup = el("tspan", { dy: "-0.5em", "font-size": "0.78em" });
    sup.textContent = e < 0 ? "−" + -e : String(e);
    node.appendChild(sup);
  }
  function axisTitle(k) {
    var u = L.paramUnit(k)[1];
    return PARAMS[k].label + (u ? " (" + u + ")" : "");
  }

  function renderMap(root) {
    var keys = Object.keys(PARAMS);
    var all = papersInList(), has = function (id, k) { return !!(P[id].params || {})[k]; };
    var ids = all.filter(function (id) { return has(id, mapAxes.x) && has(id, mapAxes.y); });
    // papers that quote only one of the two: a mark along that axis, so that they are not left out
    var onlyX = all.filter(function (id) { return has(id, mapAxes.x) && !has(id, mapAxes.y); });
    var onlyY = all.filter(function (id) { return has(id, mapAxes.y) && !has(id, mapAxes.x); });
    var opts = function (sel) {
      return keys.map(function (k) { return '<option value="' + k + '"' + (k === sel ? " selected" : "") + ">" + esc(PARAMS[k].label) + "</option>"; }).join("");
    };
    root.innerHTML = '<div class="viz-bar"><label>x <select class="select" data-axis="x">' + opts(mapAxes.x) + "</select></label>" +
      '<label>y <select class="select" data-axis="y">' + opts(mapAxes.y) + "</select></label>" + legend() +
      '<span class="viz-note">' + ids.length + " papers" + (onlyX.length + onlyY.length ? ", " + (onlyX.length + onlyY.length) + " more with one value (marks along the axes)" : "") + "</span></div>" +
      '<div class="viz-box" id="map-box"></div>';
    root.querySelectorAll("select[data-axis]").forEach(function (s) {
      s.addEventListener("change", function () { mapAxes[s.getAttribute("data-axis")] = s.value; renderMap(root); });
    });
    var box = root.querySelector("#map-box");
    if (!ids.length && !onlyX.length && !onlyY.length) { box.innerHTML = L.empty("scatter", "No paper quotes these parameters", "Choose other axes, or remove a filter."); return; }
    var W = box.clientWidth || 900, H = Math.max(420, Math.min(640, window.innerHeight - 240));
    var m = { l: 72, r: 44, t: 14, b: 46 };
    var ext = function (axis) {
      var lo = Infinity, hi = -Infinity;
      ids.concat(axis === "x" ? onlyX : onlyY).forEach(function (id) { var v = P[id].params[mapAxes[axis]]; lo = Math.min(lo, v[0]); hi = Math.max(hi, v[v.length - 1]); });
      if (lo === Infinity) { lo = 1; hi = 10; }
      lo = Math.floor(Math.log10(lo)); hi = Math.ceil(Math.log10(hi));
      if (hi === lo) hi = lo + 1;
      return [lo, hi];
    };
    var ex = ext("x"), ey = ext("y");
    var sx = function (v) { return m.l + (Math.log10(v) - ex[0]) / (ex[1] - ex[0]) * (W - m.l - m.r); };
    var sy = function (v) { return H - m.b - (Math.log10(v) - ey[0]) / (ey[1] - ey[0]) * (H - m.t - m.b); };
    var svg = el("svg", { viewBox: "0 0 " + W + " " + H, width: W, height: H, class: "viz" });
    for (var d = ex[0]; d <= ex[1]; d++) {
      svg.appendChild(el("line", { x1: sx(Math.pow(10, d)), x2: sx(Math.pow(10, d)), y1: m.t, y2: H - m.b, class: "grid" }));
      var tx = el("text", { x: sx(Math.pow(10, d)), y: H - m.b + 18, class: "tick", "text-anchor": "middle" });
      decade(tx, d, mapAxes.x);
      svg.appendChild(tx);
    }
    for (d = ey[0]; d <= ey[1]; d++) {
      svg.appendChild(el("line", { x1: m.l, x2: W - m.r, y1: sy(Math.pow(10, d)), y2: sy(Math.pow(10, d)), class: "grid" }));
      var ty = el("text", { x: m.l - 8, y: sy(Math.pow(10, d)) + 4, class: "tick", "text-anchor": "end" });
      decade(ty, d, mapAxes.y);
      svg.appendChild(ty);
    }
    var ax = el("text", { x: (m.l + W - m.r) / 2, y: H - 8, class: "axis", "text-anchor": "middle" });
    ax.textContent = axisTitle(mapAxes.x);
    svg.appendChild(ax);
    var ay = el("text", { x: 14, y: (m.t + H - m.b) / 2, class: "axis", "text-anchor": "middle", transform: "rotate(-90 14 " + (m.t + H - m.b) / 2 + ")" });
    ay.textContent = axisTitle(mapAxes.y);
    svg.appendChild(ay);
    var geo = function (v) { return Math.pow(10, v.reduce(function (s, x) { return s + Math.log10(x); }, 0) / v.length); };
    ids.sort(function (a, b) { return category(P[a]) - category(P[b]); }).forEach(function (id) {
      var p = P[id], vx = p.params[mapAxes.x], vy = p.params[mapAxes.y], cx = sx(geo(vx)), cy = sy(geo(vy));
      var color = CATS[category(p)][1];
      var g = el("g", { class: "pt", "data-paper": id });
      if (vx.length > 1) g.appendChild(el("line", { x1: sx(vx[0]), x2: sx(vx[vx.length - 1]), y1: cy, y2: cy, stroke: color, class: "whisker" }));
      if (vy.length > 1) g.appendChild(el("line", { x1: cx, x2: cx, y1: sy(vy[0]), y2: sy(vy[vy.length - 1]), stroke: color, class: "whisker" }));
      g.appendChild(el("circle", { cx: cx, cy: cy, r: 5, fill: color, class: "dot" }));
      g.appendChild(el("circle", { cx: cx, cy: cy, r: 12, class: "hit" }));
      svg.appendChild(g);
    });
    onlyX.forEach(function (id) {
      var p = P[id], c = sx(geo(p.params[mapAxes.x])), y0 = H - m.b;
      var g = el("g", { class: "pt rug", "data-paper": id });
      g.appendChild(el("line", { x1: c, x2: c, y1: y0 - 12, y2: y0 - 2, stroke: CATS[category(p)][1], class: "rug-mark" }));
      g.appendChild(el("rect", { x: c - 4, y: y0 - 14, width: 8, height: 14, class: "hit" }));
      svg.appendChild(g);
    });
    onlyY.forEach(function (id) {
      var p = P[id], c = sy(geo(p.params[mapAxes.y])), x0 = m.l;
      var g = el("g", { class: "pt rug", "data-paper": id });
      g.appendChild(el("line", { x1: x0 + 2, x2: x0 + 12, y1: c, y2: c, stroke: CATS[category(p)][1], class: "rug-mark" }));
      g.appendChild(el("rect", { x: x0, y: c - 4, width: 14, height: 8, class: "hit" }));
      svg.appendChild(g);
    });
    svg.addEventListener("pointermove", function (e) {
      var g = e.target.closest(".pt");
      if (!g) { hideTip(); return; }
      var p = P[g.getAttribute("data-paper")];
      var line = function (k) { return p.params[k] ? "<span>" + esc(PARAMS[k].label + ": " + p.params[k].map(function (v) { return fmt(v, k); }).join(", ")) + "</span>" : ""; };
      showTip(paperTip(p, line(mapAxes.x) + line(mapAxes.y)), e);
    });
    svg.addEventListener("pointerleave", hideTip);
    svg.addEventListener("click", function (e) {
      var g = e.target.closest(".pt");
      if (g) { hideTip(); L.showPaper(g.getAttribute("data-paper")); }
    });
    box.appendChild(svg);
  }

  // ------------------------------------------------------------------ graph
  var citedBy = {};
  Object.keys(P).forEach(function (id) { (P[id].cites || []).forEach(function (c) { (citedBy[c] = citedBy[c] || []).push(id); }); });
  L.citedBy = function (id) { return citedBy[id] || []; };
  var nearBy = {};
  Object.keys(P).forEach(function (id) { (P[id].near || []).forEach(function (c) { (nearBy[c] = nearBy[c] || []).push(id); }); });
  var view = null, selected = "";
  function hull(pts) {  // convex hull, monotone chain
    pts = pts.slice().sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; });
    if (pts.length < 3) return pts;
    var cross = function (o, a, b) { return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); };
    var lo = [], up = [];
    pts.forEach(function (p) { while (lo.length > 1 && cross(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); });
    for (var i = pts.length - 1; i >= 0; i--) {
      while (up.length > 1 && cross(up[up.length - 2], up[up.length - 1], pts[i]) <= 0) up.pop();
      up.push(pts[i]);
    }
    return lo.slice(0, -1).concat(up.slice(0, -1));
  }
  function picked(id) { return (L.state.f.cl || []).indexOf(String(id)) >= 0; }
  function shortName(id) { return (P[id].authors[0] || "").split(" ").pop() + " " + P[id].year; }
  function renderGraph(root) {
    var nodes = Object.keys(P).filter(function (id) { return P[id].xy; });
    var clusters = L.D.meta.clusters || [];
    root.innerHTML = '<div class="graph-wrap"><div class="viz-box graph-box" id="graph-box"><div class="zoom">' +
      '<button class="icon-btn sm" data-z="1" aria-label="Zoom in" title="Zoom in">+</button>' +
      '<button class="icon-btn sm" data-z="-1" aria-label="Zoom out" title="Zoom out">−</button>' +
      '<button class="icon-btn sm" data-z="0" aria-label="Fit" title="Fit">' + L.icon("fit") + "</button></div></div>" +
      '<aside class="graph-side" id="graph-side"></aside></div>';
    var box = root.querySelector("#graph-box"), side = root.querySelector("#graph-side");
    if (!nodes.length) { box.innerHTML = L.empty("graph", "No citation data yet", "Run ltpgal graph, then ltpgal build."); return; }
    var W = box.clientWidth || 800, H = Math.max(480, Math.min(720, window.innerHeight - 190)), pad = 40;
    var inSet = {};
    papersInList().forEach(function (id) { inSet[id] = 1; });
    var xy = {};
    nodes.forEach(function (id) { xy[id] = [pad + P[id].xy[0] * (W - 2 * pad), pad + P[id].xy[1] * (H - 2 * pad)]; });
    view = view || { x: 0, y: 0, w: W, h: H };
    var svg = el("svg", { viewBox: [view.x, view.y, view.w, view.h].join(" "), width: W, height: H, class: "viz graph" });
    var gHull = el("g", {}), gEdges = el("g", {}), gNodes = el("g", {}), gLabels = el("g", {});

    // communities: a soft area behind their papers, named at their centre
    var members = {};
    nodes.forEach(function (id) { if (P[id].cl >= 0) (members[P[id].cl] = members[P[id].cl] || []).push(id); });
    var shown = clusters.filter(function (c) { return (members[c.id] || []).length >= 5; });
    var topics = {};
    shown.forEach(function (c) { topics[c.topic] = (topics[c.topic] || 0) + 1; });
    var boxes = [];
    var free = function (b) {
      return boxes.every(function (o) { return b[0] > o[2] || b[2] < o[0] || b[1] > o[3] || b[3] < o[1]; });
    };
    shown.forEach(function (c) {
      var pts = members[c.id].map(function (id) { return xy[id]; });
      var cx = pts.reduce(function (s, p) { return s + p[0]; }, 0) / pts.length;
      var cy = pts.reduce(function (s, p) { return s + p[1]; }, 0) / pts.length;
      // the area follows the core of the community, not its stray papers
      var dist = pts.map(function (p) { return Math.hypot(p[0] - cx, p[1] - cy); });
      var med = dist.slice().sort(function (a, b) { return a - b; })[dist.length >> 1];
      var core = pts.filter(function (p, i) { return dist[i] <= 2 * med + 10; });
      var h = hull(core.length >= 3 ? core : pts);
      gHull.appendChild(el("path", { d: "M" + h.map(function (p) { return p[0].toFixed(1) + " " + p[1].toFixed(1); }).join("L") + "Z",
        class: "hull" + (picked(c.id) ? " on" : ""), "data-cl": c.id }));
      var name = c.topic ? c.topic + (topics[c.topic] > 1 ? " · " + c.hub.split(" ")[0] : "") : c.label;
      var top = Math.min.apply(null, core.map(function (p) { return p[1]; }));
      var ly = Math.max(top - 8, 14);
      var t = el("text", { x: cx, y: ly, class: "clabel" });
      t.textContent = name;
      gLabels.appendChild(t);
      var w = name.length * 7.4;
      boxes.push([cx - w / 2, ly - 12, cx + w / 2, ly + 4]);
    });
    nodes.forEach(function (id) {
      (P[id].cites || []).forEach(function (c) {
        if (!xy[c]) return;
        gEdges.appendChild(el("line", { x1: xy[id][0], y1: xy[id][1], x2: xy[c][0], y2: xy[c][1], "data-a": id, "data-b": c,
          class: "edge" + (P[id].cl === P[c].cl ? "" : " x") + (inSet[id] && inSet[c] ? "" : " faded") }));
      });
      (P[id].near || []).forEach(function (c) {  // no citation in the gallery: placed by topic
        if (!xy[c]) return;
        gEdges.appendChild(el("line", { x1: xy[id][0], y1: xy[id][1], x2: xy[c][0], y2: xy[c][1], "data-a": id, "data-b": c,
          class: "edge near" + (inSet[id] && inSet[c] ? "" : " faded") }));
      });
    });
    var radius = function (id) { return 3 + Math.min(7, Math.sqrt(P[id].citations || 0) / 2.5); };
    var ranked = nodes.slice().sort(function (a, b) { return P[b].citations - P[a].citations; });
    ranked.slice().reverse().forEach(function (id) {
      gNodes.appendChild(el("circle", { cx: xy[id][0], cy: xy[id][1], r: radius(id), "data-paper": id,
        class: "node" + (inSet[id] ? "" : " faded") + (id === selected ? " sel" : "") }));
    });
    // the most cited papers get a name, where it does not cover another label
    var named = 0;
    ranked.forEach(function (id) {
      if (named >= 14 || !inSet[id]) return;
      var x = xy[id][0] + radius(id) + 4, y = xy[id][1] + 4, label = shortName(id), b = [x, y - 10, x + label.length * 6.2, y + 3];
      if (!free(b)) return;
      boxes.push(b);
      var t = el("text", { x: x, y: y, class: "nlabel" });
      t.textContent = label;
      gLabels.appendChild(t);
      named++;
    });
    svg.appendChild(gHull); svg.appendChild(gEdges); svg.appendChild(gNodes); svg.appendChild(gLabels);
    box.appendChild(svg);

    function sideHtml() {
      if (selected && P[selected]) {
        var p = P[selected];
        var list = function (title, ids) {
          return "<h4>" + title + ' <span class="n">' + ids.length + "</span></h4>" + (ids.length ? "<ul>" + ids.map(function (id) {
            return '<li><button class="lnk" data-select="' + esc(id) + '">' + esc(shortName(id) + " · " + P[id].title) + "</button></li>";
          }).join("") + "</ul>" : "");
        };
        return '<div class="side-card"><div class="side-top"><b>' + esc(p.title) + '</b><button class="icon-btn sm" data-select="" aria-label="Close">' + L.icon("x") + "</button></div>" +
          '<span class="muted">' + esc((p.authors[0] || "") + (p.authors.length > 1 ? " et al." : "") + " · " + (p.venue || "arXiv") + " · " + p.year) + "</span>" +
          '<button class="btn primary" data-show="' + esc(selected) + '">Show its figures</button></div>' +
          list("Cites", p.cites || []) + list("Cited by", citedBy[selected] || []) +
          list("Close in topic", (p.near || []).concat(nearBy[selected] || []));
      }
      return '<div class="side-head"><span>Communities</span><span class="muted">' + nodes.length.toLocaleString("en") + " papers</span></div>" +
        '<ul class="cl-list">' + clusters.map(function (c) {
          return '<li><button class="cl-row' + (picked(c.id) ? " on" : "") + '" data-cluster="' + c.id + '"><span><b>' + esc(c.topic || c.label) + "</b>" +
            (c.hub ? "<small>" + esc(c.hub) + "</small>" : "") + '</span><span class="n">' + c.n + "</span></button></li>";
        }).join("") + "</ul>";
    }
    side.innerHTML = sideHtml();
    side.onclick = function (e) {
      var b = e.target.closest("[data-select],[data-show],[data-cluster]");
      if (!b) return;
      if (b.hasAttribute("data-select")) { selected = b.getAttribute("data-select"); renderGraph(root); }
      else if (b.hasAttribute("data-show")) L.showPaper(b.getAttribute("data-show"));
      else {
        var sel = L.state.f.cl, id = b.getAttribute("data-cluster");
        if (!sel) return;
        if (sel.indexOf(id) >= 0) sel.splice(sel.indexOf(id), 1); else sel.push(id);
        L.apply(true);
      }
    };
    side.onpointerover = function (e) {
      var b = e.target.closest("[data-cluster]");
      gHull.querySelectorAll(".hull").forEach(function (h) { h.classList.toggle("hot", !!b && h.getAttribute("data-cl") === b.getAttribute("data-cluster")); });
    };
    side.onpointerleave = function () { gHull.querySelectorAll(".hot").forEach(function (h) { h.classList.remove("hot"); }); };

    function highlight(id) {
      var near = {};
      near[id] = 1;
      (P[id].cites || []).concat(citedBy[id] || [], P[id].near || [], nearBy[id] || []).forEach(function (c) { near[c] = 1; });
      gNodes.querySelectorAll("circle").forEach(function (c) { c.classList.toggle("dim", !near[c.getAttribute("data-paper")]); });
      gEdges.querySelectorAll("line").forEach(function (l) {
        l.classList.toggle("hot", l.getAttribute("data-a") === id || l.getAttribute("data-b") === id);
      });
    }
    function clearHighlight() {
      gNodes.querySelectorAll(".dim").forEach(function (c) { c.classList.remove("dim"); });
      gEdges.querySelectorAll(".hot").forEach(function (l) { l.classList.remove("hot"); });
    }
    if (selected && xy[selected]) highlight(selected);
    function setView(v) { view = v; svg.setAttribute("viewBox", [v.x, v.y, v.w, v.h].join(" ")); }
    function zoomAt(k, px, py) { setView({ x: px - (px - view.x) * k, y: py - (py - view.y) * k, w: view.w * k, h: view.h * k }); }
    function glide(to) {  // animated zoom for the buttons
      var from = view, t0 = performance.now();
      if (matchMedia("(prefers-reduced-motion: reduce)").matches) { setView(to); return; }
      (function step(now) {
        var t = Math.min(1, (now - t0) / 220), e = 1 - Math.pow(1 - t, 3);
        setView({ x: from.x + (to.x - from.x) * e, y: from.y + (to.y - from.y) * e, w: from.w + (to.w - from.w) * e, h: from.h + (to.h - from.h) * e });
        if (t < 1) requestAnimationFrame(step);
      })(t0);
    }
    box.querySelector(".zoom").onclick = function (e) {
      var b = e.target.closest("[data-z]");
      if (!b) return;
      var z = +b.getAttribute("data-z");
      var k = z > 0 ? 0.7 : 1 / 0.7, cx = view.x + view.w / 2, cy = view.y + view.h / 2;
      glide(!z ? { x: 0, y: 0, w: W, h: H } : { x: cx - (cx - view.x) * k, y: cy - (cy - view.y) * k, w: view.w * k, h: view.h * k });
    };
    svg.addEventListener("pointermove", function (e) {
      if (drag) return;
      var n = e.target.closest(".node");
      if (!n) { hideTip(); if (!selected) clearHighlight(); return; }
      var id = n.getAttribute("data-paper");
      showTip(paperTip(P[id], "<span>Cites " + (P[id].cites || []).length + " · cited by " + (citedBy[id] || []).length + " here</span>"), e);
      if (!selected) highlight(id);
    });
    svg.addEventListener("pointerleave", function () { hideTip(); if (!selected) clearHighlight(); });
    svg.addEventListener("click", function (e) {
      if (moved) return;
      var n = e.target.closest(".node");
      selected = n ? n.getAttribute("data-paper") : "";
      renderGraph(root);
    });
    svg.addEventListener("dblclick", function () { glide({ x: 0, y: 0, w: W, h: H }); });
    svg.addEventListener("wheel", function (e) {
      e.preventDefault();
      var r = svg.getBoundingClientRect();
      zoomAt(Math.pow(1.0015, e.deltaY), view.x + (e.clientX - r.left) / r.width * view.w, view.y + (e.clientY - r.top) / r.height * view.h);
    }, { passive: false });
    var drag = null, moved = false;
    svg.addEventListener("pointerdown", function (e) { drag = { x: e.clientX, y: e.clientY, v: view }; moved = false; });
    window.addEventListener("pointerup", function () { drag = null; });
    svg.addEventListener("pointermove", function (e) {
      if (!drag) return;
      var r = svg.getBoundingClientRect(), dx = (e.clientX - drag.x) / r.width * view.w, dy = (e.clientY - drag.y) / r.height * view.h;
      if (Math.abs(e.clientX - drag.x) + Math.abs(e.clientY - drag.y) > 3) moved = true;
      setView({ x: drag.v.x - dx, y: drag.v.y - dy, w: view.w, h: view.h });
    });
  }

  L.registerView("map", renderMap);
  L.registerView("graph", renderGraph);

  // ------------------------------------------------------------------ comparison
  var dlg = document.createElement("dialog");
  dlg.className = "compare";
  document.body.appendChild(dlg);
  var sync = true, tf = [];
  function openCompare(ids) {
    var figs = ids.map(function (id) { return L.byId[id]; }).filter(Boolean);
    if (figs.length < 2) { L.toast("Pick at least two figures to compare"); return; }
    tf = figs.map(function () { return { s: 1, x: 0, y: 0 }; });
    dlg.innerHTML = '<div class="cmp-bar"><b>Compare ' + figs.length + ' figures</b><span class="grow"></span>' +
      '<label class="opt"><input type="checkbox" id="cmp-sync"' + (sync ? " checked" : "") + '><span class="name">Sync zoom</span></label>' +
      '<button class="btn" data-c="reset">Reset</button><button class="btn" data-c="prompt">' + L.icon("spark") + "Copy prompt</button>" +
      '<button class="icon-btn" data-c="close" aria-label="Close">' + L.icon("x") + "</button></div>" +
      '<div class="cmp-grid n' + figs.length + '" tabindex="-1" autofocus>' + figs.map(function (f, i) {
        return '<div class="cmp-pane"><div class="cmp-head"><button class="lnk" data-open="' + esc(f.id) + '">' + esc(f.label + " · " + L.authorsShort(f.p) + " " + f.p.year) +
          '</button><button class="icon-btn sm" data-drop="' + esc(f.id) + '" aria-label="Remove">' + L.icon("x") + '</button></div><div class="cmp-view" data-i="' + i + '"><img draggable="false" src="' +
          esc(f.full || L.thumbOf(f)) + '" alt=""></div></div>';
      }).join("") + "</div>";
    if (!dlg.open) dlg.showModal();
    dlg.figs = figs;
  }
  function paint() {
    dlg.querySelectorAll(".cmp-view img").forEach(function (img, i) {
      var t = tf[i];
      img.style.transform = "translate(" + t.x + "px," + t.y + "px) scale(" + t.s + ")";
    });
  }
  function each(i, fn) { if (sync) tf.forEach(fn); else fn(tf[i]); }
  dlg.addEventListener("wheel", function (e) {
    var v = e.target.closest(".cmp-view");
    if (!v) return;
    e.preventDefault();
    var r = v.getBoundingClientRect(), k = Math.pow(1.0018, -e.deltaY), cx = e.clientX - r.left - r.width / 2, cy = e.clientY - r.top - r.height / 2;
    each(+v.getAttribute("data-i"), function (t) {
      var s = Math.min(12, Math.max(1, t.s * k)), kk = s / t.s;
      t.x = cx - (cx - t.x) * kk; t.y = cy - (cy - t.y) * kk; t.s = s;
      if (s === 1) { t.x = 0; t.y = 0; }
    });
    paint();
  }, { passive: false });
  var pan = null;
  dlg.addEventListener("pointerdown", function (e) {
    var v = e.target.closest(".cmp-view");
    if (v) { pan = { i: +v.getAttribute("data-i"), x: e.clientX, y: e.clientY }; v.setPointerCapture(e.pointerId); }
  });
  dlg.addEventListener("pointermove", function (e) {
    if (!pan) return;
    var dx = e.clientX - pan.x, dy = e.clientY - pan.y;
    pan.x = e.clientX; pan.y = e.clientY;
    each(pan.i, function (t) { t.x += dx; t.y += dy; });
    paint();
  });
  dlg.addEventListener("pointerup", function () { pan = null; });
  dlg.addEventListener("dblclick", function () { tf.forEach(function (t) { t.s = 1; t.x = 0; t.y = 0; }); paint(); });
  dlg.addEventListener("change", function (e) { if (e.target.id === "cmp-sync") sync = e.target.checked; });
  dlg.addEventListener("click", function (e) {
    if (e.target === dlg) { dlg.close(); return; }
    var b = e.target.closest("[data-c],[data-open],[data-drop]");
    if (!b) return;
    if (b.hasAttribute("data-open")) { dlg.close(); L.open(b.getAttribute("data-open")); return; }
    if (b.hasAttribute("data-drop")) {
      var rest = dlg.figs.map(function (f) { return f.id; }).filter(function (id) { return id !== b.getAttribute("data-drop"); });
      if (rest.length > 1) openCompare(rest); else dlg.close();
      return;
    }
    var c = b.getAttribute("data-c");
    if (c === "close") dlg.close();
    else if (c === "reset") { tf.forEach(function (t) { t.s = 1; t.x = 0; t.y = 0; }); paint(); }
    else if (c === "prompt") L.copy(L.boardPrompt(dlg.figs), "Prompt copied for " + dlg.figs.length + " figures");
  });
  L.openCompare = openCompare;
})();
