(function () {
  const TYPE_LABELS = {
    kitap: "Kitap & Makale",
    isim: "İsim",
    medya: "Film & Oyun",
    arsiv: "Arşiv & Veri"
  };

  let DB = null;
  let state = {
    view: "episodes", // 'episodes' | 'index' | 'episode'
    episodeId: null,
    filter: "all",
    query: ""
  };

  // Theme
  const savedTheme = localStorage.getItem("hegemon-theme");
  if (savedTheme) document.documentElement.setAttribute("data-theme", savedTheme);
  const themeBtn = document.getElementById("theme-toggle");
  function syncThemeBtn() {
    const isDark = document.documentElement.getAttribute("data-theme") === "dark";
    themeBtn.textContent = isDark ? "Açık Tema" : "Koyu Tema";
  }
  syncThemeBtn();
  themeBtn.addEventListener("click", () => {
    const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    localStorage.setItem("hegemon-theme", next);
    syncThemeBtn();
  });

  function toSec(t) {
    const p = t.split(":").map(Number);
    return p[0] * 60 + p[1];
  }

  function getEpById(id) {
    return DB.episodes.find((e) => e.id === id);
  }

  function setUrl(params) {
    const url = new URL(window.location.href);
    url.search = "";
    Object.entries(params).forEach(([k, v]) => {
      if (v) url.searchParams.set(k, v);
    });
    window.history.pushState({}, "", url);
  }

  function openEpisode(id) {
    state.view = "episode";
    state.episodeId = id;
    state.filter = "all";
    state.query = "";
    setUrl({ bolum: id });
    render();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function openView(view) {
    state.view = view;
    state.episodeId = null;
    state.filter = "all";
    state.query = "";
    setUrl(view === "index" ? { gorunum: "dizin" } : {});
    render();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function renderRefCard(r, showEpisodeBadges) {
    const epBadges = showEpisodeBadges
      ? r.episodes
          .map((epId) => {
            const ep = getEpById(epId);
            if (!ep) return "";
            return `<button class="badge badge-ep" data-open-ep="${ep.id}" type="button">Bölüm ${ep.number}</button>`;
          })
          .join(" ")
      : "";

    const linkHtml = r.url
      ? `<a href="${r.url}" target="_blank" rel="noopener">Kaynağa Git &rarr;</a>`
      : `<span></span>`;

    return `
      <article class="ref-card">
        <div>
          <div class="ref-head">
            <span class="badge">${TYPE_LABELS[r.type] || r.type}</span>
            <span class="ref-creator">${r.year || ""}</span>
          </div>
          <div class="ref-title">${r.title}</div>
          ${r.creator ? `<div class="ref-creator" style="margin-top:2px;">${r.creator}</div>` : ""}
          <p class="ref-note" style="margin-top:6px;">${r.note}</p>
        </div>
        <div class="ref-footer">
          <div>${epBadges}</div>
          ${linkHtml}
        </div>
      </article>
    `;
  }

  function filterRefs(list) {
    const q = state.query.toLowerCase().trim();
    return list.filter((r) => {
      const okType = state.filter === "all" || r.type === state.filter;
      const hay = `${r.title} ${r.creator} ${r.note} ${r.year}`.toLowerCase();
      const okQ = !q || hay.includes(q);
      return okType && okQ;
    });
  }

  function renderFilterBar(totalCount) {
    const tabs = [
      ["all", "Tümü"],
      ["kitap", "Kitap & Makale"],
      ["isim", "İsimler"],
      ["medya", "Film & Oyun"],
      ["arsiv", "Arşiv & Veri"]
    ];
    return `
      <div class="toolbar">
        <div class="chips">
          ${tabs
            .map(
              ([k, label]) =>
                `<button class="chip ${state.filter === k ? "active" : ""}" data-filter="${k}" type="button">${label}</button>`
            )
            .join("")}
        </div>
        <input id="ref-search" class="search-input" type="search" value="${state.query.replace(/"/g, "&quot;")}" placeholder="Ara (${totalCount} kayıt)..." />
      </div>
    `;
  }

  function bindDynamicEvents() {
    document.querySelectorAll("[data-open-ep]").forEach((el) => {
      el.addEventListener("click", (e) => {
        e.stopPropagation();
        openEpisode(el.getAttribute("data-open-ep"));
      });
    });

    document.querySelectorAll("[data-filter]").forEach((el) => {
      el.addEventListener("click", () => {
        state.filter = el.getAttribute("data-filter");
        render();
      });
    });

    const search = document.getElementById("ref-search");
    if (search) {
      search.focus();
      search.setSelectionRange(search.value.length, search.value.length);
      search.addEventListener("input", (e) => {
        state.query = e.target.value;
        render();
      });
    }
  }

  function syncNav() {
    document.querySelectorAll(".nav-btn").forEach((b) => {
      const v = b.getAttribute("data-view");
      b.classList.toggle("active", state.view === v || (state.view === "episode" && v === "episodes"));
    });
  }

  function render() {
    syncNav();
    const app = document.getElementById("app");

    if (state.view === "episodes") {
      const counts = {
        kitap: DB.references.filter((r) => r.type === "kitap").length,
        isim: DB.references.filter((r) => r.type === "isim").length,
        medya: DB.references.filter((r) => r.type === "medya").length,
        arsiv: DB.references.filter((r) => r.type === "arsiv").length
      };
      app.innerHTML = `
        <section class="hero">
          <div class="container">
            <div class="kicker">Bölüm Dosyaları &amp; Referans Arşivi</div>
            <h1>Yüzeyin altındaki kaynaklar.</h1>
            <p style="color:var(--muted); max-width:650px;">${DB.channel.tagline}</p>
            <div class="stats-bar">
              <span><strong>${DB.episodes.length}</strong> Bölüm</span>
              <span><strong>${counts.kitap}</strong> Kitap &amp; Makale</span>
              <span><strong>${counts.isim}</strong> İsim</span>
              <span><strong>${counts.medya}</strong> Film &amp; Oyun</span>
              <span><strong>${counts.arsiv}</strong> Arşiv &amp; Veri</span>
            </div>
          </div>
        </section>
        <main class="container">
          <section class="section">
            <h2 class="section-title">Yayımlanan Bölüm Dosyaları</h2>
            <div class="episode-grid">
              ${DB.episodes
                .map((ep) => {
                  const refCount = DB.references.filter((r) => r.episodes.includes(ep.id)).length;
                  return `
                    <article class="episode-card" data-open-ep="${ep.id}">
                      <span class="badge">Bölüm ${ep.number} · ${ep.date} · ${ep.duration}</span>
                      <h2>${ep.title}</h2>
                      <p>${ep.summary}</p>
                      <div class="episode-footer">
                        <span>${ep.chapters.length} zaman damgası · ${refCount} referans</span>
                        <strong style="color:var(--accent);">Bölüm Dosyasını Aç &rarr;</strong>
                      </div>
                    </article>
                  `;
                })
                .join("")}
            </div>
          </section>
        </main>
      `;
    } else if (state.view === "index") {
      const filtered = filterRefs(DB.references);
      app.innerHTML = `
        <section class="hero">
          <div class="container">
            <div class="kicker">Tüm Kanal Referansları</div>
            <h1>Referans Dizini</h1>
            <p style="color:var(--muted); max-width:650px;">
              Hegemon bölümlerinde adı geçen tüm kitaplar, düşünürler, filmler, oyunlar ve arşiv kayıtları tek bir aranabilir dizinde.
            </p>
          </div>
        </section>
        <main class="container">
          <section class="section">
            ${renderFilterBar(DB.references.length)}
            <div class="ref-grid">
              ${
                filtered.length
                  ? filtered.map((r) => renderRefCard(r, true)).join("")
                  : `<p style="color:var(--muted);">Aramanızla eşleşen kayıt bulunamadı.</p>`
              }
            </div>
          </section>
        </main>
      `;
    } else if (state.view === "episode") {
      const ep = getEpById(state.episodeId) || DB.episodes[0];
      const epRefs = DB.references.filter((r) => r.episodes.includes(ep.id));
      const filtered = filterRefs(epRefs);
      const others = DB.episodes.filter((e) => e.id !== ep.id);

      app.innerHTML = `
        <section class="hero">
          <div class="container">
            <div class="kicker">Bölüm ${ep.number} · Dosya &amp; Kaynakça</div>
            <h1>${ep.title}</h1>
            <div class="meta">
              <span>Yayın: ${ep.date}</span>
              <span>Süre: ${ep.duration}</span>
              <a href="${ep.youtube_url}" target="_blank" rel="noopener">YouTube'da İzle &rarr;</a>
            </div>
            <p style="color:var(--muted);">${ep.summary}</p>
            <div class="thesis-box">
              <strong>Tam Kesit</strong>
              ${ep.thesis}
            </div>
          </div>
        </section>
        <main class="container">
          <section class="section">
            <h2 class="section-title">Bölüm Zaman Damgaları</h2>
            <div class="chapters">
              ${ep.chapters
                .map(
                  (c) =>
                    `<a class="chapter-link" href="${ep.youtube_url}&t=${toSec(c.time)}s" target="_blank" rel="noopener"><span class="timecode">${c.time}</span><span>${c.title}</span></a>`
                )
                .join("")}
            </div>
          </section>

          <section class="section" id="kitaplar">
            <h2 class="section-title">Bu Bölümde Geçenler (${epRefs.length} kayıt)</h2>
            ${renderFilterBar(epRefs.length)}
            <div class="ref-grid">
              ${
                filtered.length
                  ? filtered.map((r) => renderRefCard(r, false)).join("")
                  : `<p style="color:var(--muted);">Bu filtrede kayıt yok.</p>`
              }
            </div>
          </section>

          ${
            others.length
              ? `
            <section class="section">
              <h2 class="section-title">Diğer Bölüm Dosyaları</h2>
              <div class="episode-grid">
                ${others
                  .map(
                    (o) => `
                  <article class="episode-card" data-open-ep="${o.id}">
                    <span class="badge">Bölüm ${o.number} · ${o.date}</span>
                    <h2>${o.title}</h2>
                    <p>${o.summary}</p>
                  </article>
                `
                  )
                  .join("")}
              </div>
            </section>`
              : ""
          }
        </main>
      `;
    }

    bindDynamicEvents();
  }

  document.getElementById("brand-home").addEventListener("click", () => openView("episodes"));
  document.querySelectorAll(".nav-btn").forEach((btn) => {
    btn.addEventListener("click", () => openView(btn.getAttribute("data-view")));
  });

  function readRouteFromUrl() {
    const p = new URLSearchParams(window.location.search);
    const bolum = p.get("bolum");
    const gorunum = p.get("gorunum");
    if (bolum) {
      state.view = "episode";
      state.episodeId = bolum;
    } else if (gorunum === "dizin") {
      state.view = "index";
      state.episodeId = null;
    } else {
      state.view = "episodes";
      state.episodeId = null;
    }
  }

  window.addEventListener("popstate", () => {
    readRouteFromUrl();
    render();
  });

  fetch("data.json")
    .then((r) => r.json())
    .then((json) => {
      DB = json;
      readRouteFromUrl();
      render();
    })
    .catch(() => {
      document.getElementById("app").innerHTML =
        '<div class="container" style="padding:40px 20px;">Veri yüklenemedi. Dosyaları GitHub Pages veya yerel sunucu üzerinden açın.</div>';
    });
})();
