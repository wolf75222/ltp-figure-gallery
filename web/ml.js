/* LTP Figures: semantic search and search by image, in the browser (transformers.js, loaded on demand). */
(function () {
  "use strict";
  var L = window.LTP;
  if (!L) return;
  var LIB = "https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.8.1";
  var META = L.D.meta.vectors || {};
  var lib = null, models = {}, vectors = {};

  function progress(what) {
    var files = {};
    return function (p) {
      if (p.status !== "progress" || !p.total) return;
      files[p.file] = [p.loaded, p.total];
      var a = 0, b = 0;
      for (var k in files) { a += files[k][0]; b += files[k][1]; }
      L.status("Loading " + what + "… " + Math.round(100 * a / b) + "% of " + Math.round(b / 1e6) + " MB (once, then cached)");
    };
  }
  function loadLib() { return lib || (lib = import(LIB)); }
  function loadVectors(kind) {
    if (vectors[kind]) return vectors[kind];
    var m = META[kind];
    if (!m) return Promise.reject(new Error("This gallery has no " + kind + " vectors (run ltpgal embed)."));
    vectors[kind] = fetch(m.file).then(function (r) {
      if (!r.ok) throw new Error("Could not load " + m.file);
      return r.arrayBuffer();
    }).then(function (buf) { return { data: new Int8Array(buf), dim: m.dim }; });
    vectors[kind].catch(function () { delete vectors[kind]; });
    return vectors[kind];
  }
  function scores(q, v) {
    var n = v.data.length / v.dim, out = new Float32Array(n), d = v.dim, data = v.data;
    for (var i = 0; i < n; i++) {
      var s = 0, o = i * d;
      for (var j = 0; j < d; j++) s += q[j] * data[o + j];
      out[i] = s / 127;
    }
    return out;
  }
  function unit(a) {
    var s = 0;
    for (var i = 0; i < a.length; i++) s += a[i] * a[i];
    s = Math.sqrt(s) || 1;
    return Float32Array.from(a, function (x) { return x / s; });
  }
  function fail(err) {
    L.status("");
    var offline = location.protocol === "file:";
    L.toast(offline ? "Semantic and image search need ltpgal serve or the website" : String(err.message || err));
  }

  // -------------------------------------------------------------- semantic search
  var pending = 0;
  function textModel() {
    return models.text || (models.text = loadLib().then(function (T) {
      return T.pipeline("feature-extraction", META.text.model, { dtype: "q8", progress_callback: progress("language model") });
    }));
  }
  L.hooks.semantic = function (q) {
    var ticket = ++pending;
    if (!q) { L.setRank(null); return; }
    Promise.all([textModel(), loadVectors("text")]).then(function (r) {
      return r[0]([L.expand(q)], { pooling: "mean", normalize: true }).then(function (t) {
        if (ticket !== pending) return;
        L.status("");
        L.setRank(scores(t.data, r[1]), { kind: "text", mode: "meaning", label: q, sticky: true });
      });
    }).catch(fail);
  };

  // -------------------------------------------------------------- image search
  function imageModel() {
    return models.image || (models.image = loadLib().then(function (T) {
      var cb = progress("image model");
      return Promise.all([T.AutoProcessor.from_pretrained(META.image.model, { progress_callback: cb }),
        T.CLIPVisionModelWithProjection.from_pretrained(META.image.model, { dtype: "q8", progress_callback: cb })])
        .then(function (r) { return { T: T, proc: r[0], model: r[1] }; });
    }));
  }
  L.searchImage = function (blob, name) {
    L.status("Reading your image…");
    Promise.all([imageModel(), loadVectors("image")]).then(function (r) {
      var m = r[0];
      return m.T.RawImage.fromBlob(blob).then(function (img) { return m.proc(img); }).then(function (inputs) {
        return m.model(inputs);
      }).then(function (out) {
        L.status("");
        L.setRank(scores(unit(out.image_embeds.data), r[1]), { kind: "image", mode: "image", label: name || "your image", thumb: URL.createObjectURL(blob) });
      });
    }).catch(fail);
  };

  // -------------------------------------------------------------- "more like this" (no model needed)
  L.rankLike = function (f, kind) {
    var i = L.F.indexOf(f);
    loadVectors(kind).then(function (v) {
      var q = new Float32Array(v.dim), o = i * v.dim, empty = true;
      for (var j = 0; j < v.dim; j++) { q[j] = v.data[o + j] / 127; if (q[j]) empty = false; }
      if (empty) { L.toast("No " + (kind === "image" ? "image" : "text") + " vector for this figure yet"); return; }
      L.setRank(scores(q, v), { kind: kind, mode: "like", label: (kind === "image" ? "Looks like " : "Same subject as ") + f.label + " · " + L.authorsShort(f.p), thumb: L.thumbOf(f) });
    }).catch(fail);
  };

  // -------------------------------------------------------------- drop zone
  var dz = document.createElement("dialog");
  dz.className = "dropzone";
  dz.innerHTML = '<div class="dz-head"><b>Search by image</b><button class="icon-btn" data-close aria-label="Close">' + L.icon("x") + "</button></div>" +
    '<label class="dz-area" id="dz-area"><input type="file" accept="image/*" hidden id="dz-file">' + L.icon("image") +
    "<span>Drop a figure, paste it (⌘V) or <u>choose a file</u></span><small>The figure stays on your computer. The model (90 MB) loads once.</small></label>";
  document.body.appendChild(dz);
  function take(file) { if (file && /^image\//.test(file.type)) { dz.close(); L.searchImage(file, file.name || "pasted image"); } }
  dz.addEventListener("click", function (e) { if (e.target === dz || e.target.closest("[data-close]")) dz.close(); });
  dz.querySelector("#dz-file").addEventListener("change", function (e) { take(e.target.files[0]); });
  var area = dz.querySelector("#dz-area");
  ["dragenter", "dragover"].forEach(function (t) { area.addEventListener(t, function (e) { e.preventDefault(); area.classList.add("over"); }); });
  ["dragleave", "drop"].forEach(function (t) { area.addEventListener(t, function () { area.classList.remove("over"); }); });
  area.addEventListener("drop", function (e) { e.preventDefault(); take(e.dataTransfer.files[0]); });
  document.addEventListener("paste", function (e) {
    var item = Array.prototype.find.call(e.clipboardData ? e.clipboardData.items : [], function (it) { return it.type.indexOf("image/") === 0; });
    if (item && (dz.open || !/^(INPUT|TEXTAREA)$/.test(document.activeElement.tagName))) { e.preventDefault(); take(item.getAsFile()); }
  });
  if (L.state.sem && L.state.q) L.hooks.semantic(L.state.q);
  L.openImageSearch = function () {
    if (!META.image) { L.toast("This gallery has no image vectors (run ltpgal embed)"); return; }
    dz.showModal();
  };
})();
