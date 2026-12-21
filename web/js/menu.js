/* LTP Figures: the settings menu (columns, theme) and its dialogs: prompt for coding agents, feeds. */
(function () {
  "use strict";
  var L = window.LTP;
  if (!L) return;
  var byIdEl = function (id) { return document.getElementById(id); };
  var D = L.D, esc = L.esc, icon = L.icon, copy = L.copy, lab = L.lab, store = L.store;
  var help = byIdEl("help-dialog");

  // menu of the settings used now and then
  var menuBtn = byIdEl("menu-btn"), menu = byIdEl("menu");
  function themeName() { return document.documentElement.dataset.theme || "auto"; }
  function renderMenu() {
    var c = L.cols() || L.autoCols();
    menu.innerHTML = '<div class="menu-block"><div class="menu-head"><span>Columns</span><span class="menu-val">' +
      '<output id="cols-n">' + (L.cols() || "") + '</output><button class="pill-btn' + (L.cols() ? "" : " on") + '" data-cols-auto title="Fit to the window">Auto</button></span></div>' +
      '<input type="range" class="range" id="cols" min="1" max="16" value="' + c + '" style="--p:' + rangePct(c, 1, 16) + '%" aria-label="Columns"></div>' +
      '<div class="menu-row"><span>Theme</span><div class="seg">' + ["light", "dark", "auto"].map(function (t) {
      return '<button data-pick-theme="' + t + '" class="' + (themeName() === t ? "on" : "") + '">' + t[0].toUpperCase() + t.slice(1) + "</button>";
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
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && !menu.hidden) { toggleMenu(false); menuBtn.focus(); }
  });
  function rangePct(v, lo, hi) { return ((v - lo) / (hi - lo) * 100).toFixed(1); }
  menu.addEventListener("input", function (e) {
    if (e.target.id !== "cols") return;
    L.setCols(+e.target.value, true);
    e.target.style.setProperty("--p", rangePct(+e.target.value, 1, 16) + "%");
    var auto = menu.querySelector("[data-cols-auto]");
    if (auto) auto.classList.remove("on");
  });
  menu.addEventListener("click", function (e) {
    if (e.target.closest("[data-cols-auto]")) { L.setCols(0, true); renderMenu(); return; }
    var t = e.target.closest("[data-pick-theme]");  // not [data-theme]: <html> carries that one
    if (t) {
      var name = t.getAttribute("data-pick-theme");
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
      '<div class="agent-body" tabindex="-1" autofocus><p class="muted">Give this line to Claude Code, Codex or Cursor. When it makes a figure, it finds similar figures here, ' +
      "reads the colour conventions of the field, and fits them to your project's style.</p>" +
      '<p class="agent-prompt">' + esc(agentPrompt()) + "</p>" +
      '<div class="agent-actions"><button class="btn primary" data-agent="copy">' + icon("copy") + "Copy</button>" +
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
    L.state.f.topic.forEach(function (t) { rows.push(["topic:" + t, lab("topics", t)]); });
    L.state.f.type.forEach(function (t) { rows.push(["type:" + t, lab("plots", t)]); });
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

  menuBtn.innerHTML = icon("dots");
  L.openFeeds = openFeeds;
})();
