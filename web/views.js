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
    var x = Math.min(ev.clientX + 14, window.innerWidth - tip.offsetWidth - 8);
    var y = Math.min(ev.clientY + 14, window.innerHeight - tip.offsetHeight - 8);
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
  function renderMap(root) {
    var keys = Object.keys(PARAMS);
    var ids = papersInList().filter(function (id) {
      var pr = P[id].params || {};
      return pr[mapAxes.x] && pr[mapAxes.y];
    });
    var opts = function (sel) {
      return keys.map(function (k) { return '<option value="' + k + '"' + (k === sel ? " selected" : "") + ">" + esc(PARAMS[k].label) + "</option>"; }).join("");
    };
    root.innerHTML = '<div class="viz-bar"><label>x <select class="select" data-axis="x">' + opts(mapAxes.x) + "</select></label>" +
      '<label>y <select class="select" data-axis="y">' + opts(mapAxes.y) + "</select></label>" + legend() +
      '<span class="viz-note">' + ids.length + " papers quote both. Bars span the values each paper reports.</span></div>" +
      '<div class="viz-box" id="map-box"></div>';
    root.querySelectorAll("select[data-axis]").forEach(function (s) {
      s.addEventListener("change", function () { mapAxes[s.getAttribute("data-axis")] = s.value; renderMap(root); });
    });
    var box = root.querySelector("#map-box");
    if (!ids.length) { box.innerHTML = '<p class="empty">No paper in this selection quotes both parameters.</p>'; return; }
    var W = box.clientWidth || 900, H = Math.max(420, Math.min(640, window.innerHeight - 240));
    var m = { l: 72, r: 44, t: 14, b: 46 };
    var ext = function (axis) {
      var lo = Infinity, hi = -Infinity;
      ids.forEach(function (id) { var v = P[id].params[mapAxes[axis]]; lo = Math.min(lo, v[0]); hi = Math.max(hi, v[v.length - 1]); });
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
      tx.textContent = fmt(Math.pow(10, d), mapAxes.x);
      svg.appendChild(tx);
    }
    for (d = ey[0]; d <= ey[1]; d++) {
      svg.appendChild(el("line", { x1: m.l, x2: W - m.r, y1: sy(Math.pow(10, d)), y2: sy(Math.pow(10, d)), class: "grid" }));
      var ty = el("text", { x: m.l - 8, y: sy(Math.pow(10, d)) + 4, class: "tick", "text-anchor": "end" });
      ty.textContent = fmt(Math.pow(10, d), mapAxes.y);
      svg.appendChild(ty);
    }
    var ax = el("text", { x: (m.l + W - m.r) / 2, y: H - 8, class: "axis", "text-anchor": "middle" });
    ax.textContent = PARAMS[mapAxes.x].label;
    svg.appendChild(ax);
    var ay = el("text", { x: 14, y: (m.t + H - m.b) / 2, class: "axis", "text-anchor": "middle", transform: "rotate(-90 14 " + (m.t + H - m.b) / 2 + ")" });
    ay.textContent = PARAMS[mapAxes.y].label;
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
    svg.addEventListener("pointermove", function (e) {
      var g = e.target.closest(".pt");
      if (!g) { hideTip(); return; }
      var p = P[g.getAttribute("data-paper")];
      showTip(paperTip(p, "<span>" + esc(PARAMS[mapAxes.x].label + ": " + p.params[mapAxes.x].map(function (v) { return fmt(v, mapAxes.x); }).join(", ")) +
        "</span><span>" + esc(PARAMS[mapAxes.y].label + ": " + p.params[mapAxes.y].map(function (v) { return fmt(v, mapAxes.y); }).join(", ")) + "</span><em>Click to see its figures</em>"), e);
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
  var view = null, selected = "";
  function renderGraph(root) {
    var nodes = Object.keys(P).filter(function (id) { return P[id].xy; });
    var clusters = L.D.meta.clusters || [];
    root.innerHTML = '<div class="viz-bar">' + legend() + '<span class="viz-note">' + nodes.length +
      " papers linked by citations. Size: citations. Scroll to zoom, drag to pan, click a paper.</span></div>" +
      '<div class="graph-wrap"><div class="viz-box" id="graph-box"></div><aside class="graph-side" id="graph-side"></aside></div>';
    var box = root.querySelector("#graph-box"), side = root.querySelector("#graph-side");
    if (!nodes.length) { box.innerHTML = '<p class="empty">No citation data yet: run "ltpgal graph".</p>'; return; }
    var W = box.clientWidth || 800, H = Math.max(460, Math.min(700, window.innerHeight - 230)), pad = 30;
    var inSet = {};
    papersInList().forEach(function (id) { inSet[id] = 1; });
    var pos = function (id) { return [pad + P[id].xy[0] * (W - 2 * pad), pad + P[id].xy[1] * (H - 2 * pad)]; };
    view = view || { x: 0, y: 0, w: W, h: H };
    var svg = el("svg", { viewBox: [view.x, view.y, view.w, view.h].join(" "), width: W, height: H, class: "viz graph" });
    var gEdges = el("g", {}), gNodes = el("g", {}), gLabels = el("g", {});
    nodes.forEach(function (id) {
      (P[id].cites || []).forEach(function (c) {
        if (!P[c] || !P[c].xy) return;
        var a = pos(id), b = pos(c);
        gEdges.appendChild(el("line", { x1: a[0], y1: a[1], x2: b[0], y2: b[1], class: "edge" + (inSet[id] && inSet[c] ? "" : " faded"), "data-a": id, "data-b": c }));
      });
    });
    var ranked = nodes.slice().sort(function (a, b) { return P[b].citations - P[a].citations; });
    ranked.slice().reverse().forEach(function (id) {
      var p = P[id], xy = pos(id), r = 3.5 + Math.min(8, Math.sqrt(p.citations || 0) / 2.2);
      gNodes.appendChild(el("circle", { cx: xy[0], cy: xy[1], r: r, fill: CATS[category(p)][1], class: "node" + (inSet[id] ? "" : " faded") + (id === selected ? " sel" : ""), "data-paper": id }));
    });
    ranked.filter(function (id) { return inSet[id]; }).slice(0, 10).forEach(function (id) {
      var xy = pos(id), t = el("text", { x: xy[0] + 9, y: xy[1] + 4, class: "nlabel" });
      t.textContent = (P[id].authors[0] || "").split(" ").pop() + " " + P[id].year;
      gLabels.appendChild(t);
    });
    svg.appendChild(gEdges); svg.appendChild(gNodes); svg.appendChild(gLabels);
    box.appendChild(svg);

    function sideHtml() {
      if (selected && P[selected]) {
        var p = P[selected];
        var list = function (ids) {
          return ids.length ? "<ul>" + ids.map(function (id) {
            return '<li><button class="lnk" data-select="' + esc(id) + '">' + esc((P[id].authors[0] || "").split(" ").pop() + " " + P[id].year + " · " + P[id].title) + "</button></li>";
          }).join("") + "</ul>" : '<p class="muted">None in the gallery.</p>';
        };
        return '<div class="side-card"><b>' + esc(p.title) + '</b><span class="muted">' + esc((p.authors[0] || "") + (p.authors.length > 1 ? " et al." : "") + " · " + (p.venue || "arXiv") + " · " + p.year) + "</span>" +
          '<button class="btn primary" data-show="' + esc(selected) + '">Show its figures</button></div>' +
          "<h4>Cites</h4>" + list(p.cites || []) + "<h4>Cited by</h4>" + list(citedBy[selected] || []);
      }
      return "<h4>Communities</h4>" + (clusters.length ? "<ul>" + clusters.map(function (c) {
        return '<li><button class="lnk" data-cluster="' + c.id + '">' + esc(c.label) + '</button> <span class="muted">' + c.n + "</span></li>";
      }).join("") + "</ul>" : '<p class="muted">No community of 3 or more papers.</p>') + '<p class="muted">Click a paper to see what it cites and what cites it.</p>';
    }
    side.innerHTML = sideHtml();
    side.onclick = function (e) {
      var b = e.target.closest("[data-select],[data-show],[data-cluster]");
      if (!b) return;
      if (b.hasAttribute("data-select")) { selected = b.getAttribute("data-select"); renderGraph(root); }
      else if (b.hasAttribute("data-show")) L.showPaper(b.getAttribute("data-show"));
      else { L.state.cl = +b.getAttribute("data-cluster"); L.apply(); }
    };
    function highlight(id) {
      var near = {};
      near[id] = 1;
      (P[id].cites || []).forEach(function (c) { near[c] = 1; });
      (citedBy[id] || []).forEach(function (c) { near[c] = 1; });
      gNodes.querySelectorAll("circle").forEach(function (c) { c.classList.toggle("dim", !near[c.getAttribute("data-paper")]); });
      gEdges.querySelectorAll("line").forEach(function (l) {
        l.classList.toggle("hot", l.getAttribute("data-a") === id || l.getAttribute("data-b") === id);
      });
    }
    function clearHighlight() {
      gNodes.querySelectorAll(".dim").forEach(function (c) { c.classList.remove("dim"); });
      gEdges.querySelectorAll(".hot").forEach(function (l) { l.classList.remove("hot"); });
    }
    if (selected && P[selected] && P[selected].xy) highlight(selected);
    svg.addEventListener("pointermove", function (e) {
      if (drag) return;
      var n = e.target.closest(".node");
      if (!n) { hideTip(); if (!selected) clearHighlight(); return; }
      var id = n.getAttribute("data-paper");
      showTip(paperTip(P[id], "<span>" + (P[id].cites || []).length + " cited here · cited by " + (citedBy[id] || []).length + " here</span>"), e);
      if (!selected) highlight(id);
    });
    svg.addEventListener("pointerleave", function () { hideTip(); if (!selected) clearHighlight(); });
    svg.addEventListener("click", function (e) {
      if (moved) return;
      var n = e.target.closest(".node");
      selected = n ? n.getAttribute("data-paper") : "";
      renderGraph(root);
    });
    svg.addEventListener("wheel", function (e) {
      e.preventDefault();
      var r = svg.getBoundingClientRect(), k = Math.pow(1.0015, e.deltaY);
      var px = view.x + (e.clientX - r.left) / r.width * view.w, py = view.y + (e.clientY - r.top) / r.height * view.h;
      view = { x: px - (px - view.x) * k, y: py - (py - view.y) * k, w: view.w * k, h: view.h * k };
      svg.setAttribute("viewBox", [view.x, view.y, view.w, view.h].join(" "));
    }, { passive: false });
    var drag = null, moved = false;
    svg.addEventListener("pointerdown", function (e) { drag = { x: e.clientX, y: e.clientY, v: view }; moved = false; });
    window.addEventListener("pointerup", function () { drag = null; });
    svg.addEventListener("pointermove", function (e) {
      if (!drag) return;
      var r = svg.getBoundingClientRect(), dx = (e.clientX - drag.x) / r.width * view.w, dy = (e.clientY - drag.y) / r.height * view.h;
      if (Math.abs(e.clientX - drag.x) + Math.abs(e.clientY - drag.y) > 3) moved = true;
      view = { x: drag.v.x - dx, y: drag.v.y - dy, w: view.w, h: view.h };
      svg.setAttribute("viewBox", [view.x, view.y, view.w, view.h].join(" "));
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
      '<div class="cmp-grid n' + figs.length + '">' + figs.map(function (f, i) {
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
    if (b.hasAttribute("data-drop")) { L.toggleCompare(b.getAttribute("data-drop")); if (L.compareIds().length > 1) openCompare(L.compareIds()); else dlg.close(); return; }
    var c = b.getAttribute("data-c");
    if (c === "close") dlg.close();
    else if (c === "reset") { tf.forEach(function (t) { t.s = 1; t.x = 0; t.y = 0; }); paint(); }
    else if (c === "prompt") L.copy(L.boardPrompt(dlg.figs), "Prompt copied for " + dlg.figs.length + " figures");
  });
  L.openCompare = openCompare;
})();
