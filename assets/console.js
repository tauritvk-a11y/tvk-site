/* TVK mix console: plays a mix on the page and follows the tracklist.
   Data comes from /assets/mixdata.js, which build.py writes from data/. */
(function () {
  var root = document.getElementById("cx");
  if (!root) return;
  var M = window.TVK_MIXES || [];
  var lang = document.documentElement.lang === "es" ? "es" : "en";
  var base = root.dataset.base || "";
  var px = lang === "es" ? base + "/es" : base;
  var L = {
    en: { play: "Play the mix", now: "Now playing", first: "Starts with", jump: "Jump to", tracks: "tracks", page: "Full tracklist page", yt: "Watch on YouTube" },
    es: { play: "Reproducir la sesión", now: "Sonando ahora", first: "Empieza con", jump: "Saltar a", tracks: "temas", page: "Página con el tracklist", yt: "Ver en YouTube" }
  }[lang];

  var $ = function (s) { return root.querySelector(s); };
  var screen = $(".cx-screen"), nowK = $(".cx-now .k"), nowT = $(".cx-now .t"), line = $(".cx-line"),
    ends = $(".cx-ends"), head = $(".cx-head"), list = $(".cx-list"), foot = $(".cx-foot");
  var shelf = document.querySelector(".cx-shelf[data-live]");
  var cur = null, player = null, ready = false, pending = null, idx = -1, hover = -1, live = false;

  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }
  function fmt(s) { s = Math.floor(s); var h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60; return (h ? h + ":" + (m < 10 ? "0" : "") : "") + m + ":" + (x < 10 ? "0" : "") + x; }
  function dur(s) { var m = Math.round(s / 60); return m >= 60 ? Math.floor(m / 60) + " h" + (m % 60 ? " " + (m % 60) + " min" : "") : m + " min"; }
  function find(id) { for (var i = 0; i < M.length; i++) if (M[i].id === id) return M[i]; return null; }
  function track(name, data) { try { window.umami && window.umami.track(name, data); } catch (e) { } }
  function label(m) { return m.artists.join(", ") + " | " + m.title; }
  function endOf(m, i) { return i + 1 < m.tracks.length ? m.tracks[i + 1][0] : m.len; }

  function showNow(i, k) {
    var t = cur.tracks[i];
    nowK.textContent = k;
    nowT.innerHTML = esc(t[2]) + "<span>" + esc(t[1]) + "</span>";
  }

  function render(m, t0) {
    cur = m; idx = -1; hover = -1;
    root.dataset.side = m.side; root.dataset.id = m.id;
    if (!live) {
      screen.innerHTML = '<img alt="" src="https://i.ytimg.com/vi/' + m.id + '/maxresdefault.jpg"><span class="cx-go"><i></i><span>' + L.play + "</span></span>";
      var im = screen.querySelector("img");
      im.onerror = function () { im.onerror = null; im.src = im.src.replace("maxresdefault", "hqdefault"); };
      screen.setAttribute("aria-label", L.play + ": " + label(m));
    }
    line.innerHTML = m.tracks.map(function (t, i) {
      return '<button class="cx-seg" style="flex-grow:' + Math.max(1, endOf(m, i) - t[0]) + '" data-i="' + i + '" aria-label="' + esc(fmt(t[0]) + " " + t[1] + " - " + t[2]) + '"><b></b></button>';
    }).join("");
    ends.innerHTML = "<span>0:00</span><span>" + fmt(m.len) + "</span>";
    head.innerHTML = '<p class="a">' + esc(m.artists.join(", ")) + '</p><p class="s">' + esc(m.title) + '</p><p class="m">' + m.tracks.length + " " + L.tracks + " · " + dur(m.len) + "</p>";
    list.innerHTML = m.tracks.map(function (t, i) {
      return '<li><button class="cx-tr" data-i="' + i + '"><time>' + fmt(t[0]) + "</time><span>" + esc(t[2]) + "<em>" + esc(t[1]) + "</em></span></button></li>";
    }).join("");
    list.scrollTop = 0;
    if (foot) foot.innerHTML = (foot.dataset.page === "0" ? "" : '<a class="pg" href="' + px + "/mixes/" + m.slug + '/">' + L.page + " →</a>") +
      '<a href="https://www.youtube.com/watch?v=' + m.id + '" target="_blank" rel="noopener">' + L.yt + "</a>";
    if (shelf) [].forEach.call(shelf.querySelectorAll(".cx-card"), function (c) { c.classList.toggle("on", c.dataset.id === m.id); });
    paint(t0 || 0, true);
    if (!live) nowK.textContent = t0 ? L.jump + " " + fmt(m.tracks[idx][0]) : L.first;
  }

  function paint(t, force) {
    var m = cur, i = 0;
    for (var k = 0; k < m.tracks.length; k++) if (m.tracks[k][0] <= t + 0.25) i = k;
    var segs = line.children;
    if (i !== idx || force) {
      for (var s = 0; s < segs.length; s++) {
        segs[s].classList.toggle("done", s < i);
        segs[s].classList.toggle("on", s === i);
        if (s !== i) segs[s].firstChild.style.width = "";
      }
      var rows = list.querySelectorAll(".cx-tr");
      for (var r = 0; r < rows.length; r++) rows[r].classList.toggle("on", r === i);
      if (hover < 0) showNow(i, L.now);
      if (rows[i] && list.scrollHeight > list.clientHeight + 4 && !list.matches(":hover")) {
        var li = rows[i].parentNode;
        list.scrollTo({ top: Math.max(0, li.offsetTop - list.offsetTop - list.clientHeight / 2 + li.offsetHeight / 2), behavior: idx < 0 ? "auto" : "smooth" });
      }
      idx = i;
    }
    var a = m.tracks[i][0], b = endOf(m, i);
    if (segs[i]) segs[i].firstChild.style.width = Math.max(0, Math.min(100, (t - a) / Math.max(1, b - a) * 100)) + "%";
  }

  function loadApi(cb) {
    if (window.YT && window.YT.Player) return cb();
    var prev = window.onYouTubeIframeAPIReady;
    window.onYouTubeIframeAPIReady = function () { prev && prev(); cb(); };
    if (!document.getElementById("yt-api")) {
      var s = document.createElement("script"); s.id = "yt-api"; s.src = "https://www.youtube.com/iframe_api";
      document.head.appendChild(s);
    }
  }

  function play(m, t) {
    t = Math.max(0, Math.floor(t || 0));
    if (!live) {
      live = true;
      screen.classList.add("live"); screen.removeAttribute("role"); screen.removeAttribute("tabindex");
      screen.innerHTML = '<div id="cx-yt"></div>';
      pending = { m: m, t: t };
      loadApi(function () {
        var p = pending; pending = null;
        player = new YT.Player("cx-yt", {
          host: "https://www.youtube-nocookie.com", videoId: p.m.id, width: "100%", height: "100%",
          playerVars: { autoplay: 1, rel: 0, playsinline: 1, start: p.t },
          events: {
            onReady: function () {
              ready = true;
              if (pending) { var q = pending; pending = null; go(q.m, q.t); }
              setInterval(function () {
                var d = player && player.getVideoData && player.getVideoData();
                if (d && cur && d.video_id === cur.id && player.getCurrentTime) paint(player.getCurrentTime() || 0);
              }, 500);
            }
          }
        });
      });
      track("Mix play", { mix: label(m) });
    } else if (!ready) { pending = { m: m, t: t }; }
    else go(m, t);
    paint(t, true);
  }
  function go(m, t) {
    var d = player.getVideoData && player.getVideoData();
    if (!d || d.video_id !== m.id) { player.loadVideoById({ videoId: m.id, startSeconds: t }); track("Mix play", { mix: label(m) }); }
    else { player.seekTo(t, true); player.playVideo(); }
  }

  // Start state: the mix the page was built for, or the first one.
  var start = find(root.dataset.id) || M[0];
  if (!start) return;
  var t0 = 0, q = /[?&]t=(\d+)/.exec(location.search);
  if (q) t0 = Math.min(parseInt(q[1], 10), start.len - 1);
  render(start, t0);

  screen.addEventListener("click", function () { if (!live) play(cur, t0); });
  screen.addEventListener("keydown", function (e) { if (!live && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); play(cur, t0); } });
  function jump(e) {
    var b = e.target.closest("[data-i]"); if (!b) return;
    var i = +b.dataset.i; hover = -1;
    play(cur, cur.tracks[i][0]);
    track("Track jump", { mix: label(cur), track: cur.tracks[i][1] + " - " + cur.tracks[i][2] });
  }
  list.addEventListener("click", jump);
  line.addEventListener("click", jump);
  line.addEventListener("mouseover", function (e) { var b = e.target.closest("[data-i]"); if (b) { hover = +b.dataset.i; showNow(hover, L.jump + " " + fmt(cur.tracks[hover][0])); } });
  line.addEventListener("mouseleave", function () { hover = -1; if (idx >= 0) showNow(idx, live ? L.now : L.first); });

  document.addEventListener("click", function (e) {
    var j = e.target.closest("[data-jump]"); if (!j) return;
    e.preventDefault();
    play(cur, +j.dataset.jump);
    root.scrollIntoView({ behavior: "smooth", block: "start" });
    track("Moment jump", { mix: label(cur) });
  });

  if (shelf) {
    shelf.addEventListener("click", function (e) {
      var c = e.target.closest(".cx-card"); if (!c || e.metaKey || e.ctrlKey) return;
      var m = find(c.dataset.id); if (!m) return;
      e.preventDefault(); t0 = 0;
      render(m); play(m, 0);
      root.scrollIntoView({ behavior: "smooth", block: "start" });
    });
    var tabs = document.querySelectorAll(".cx-bar .tab");
    var show = function (side, follow) {
      [].forEach.call(shelf.querySelectorAll(".cx-card"), function (c) { c.hidden = c.dataset.side !== side; });
      [].forEach.call(tabs, function (t) { var on = t.dataset.p === side; t.classList.toggle("on", on); t.setAttribute("aria-selected", on); });
      shelf.scrollLeft = 0;
      if (follow && !live && cur.side !== side) {
        var m = M.filter(function (x) { return x.side === side && x.best; })[0] || M.filter(function (x) { return x.side === side; })[0];
        if (m) { t0 = 0; render(m); }
      }
    };
    [].forEach.call(tabs, function (t) { t.addEventListener("click", function () { show(t.dataset.p, true); }); });
    show(cur.side, false);
  }
})();
