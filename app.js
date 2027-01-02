/* HEGEMON · tema düğmesi, sayfa içi oynatıcı ve dizin süzgeci. Sayfalar derle.py ile üretilir; betik olmadan da okunur. */
(function () {
  "use strict";
  var kok = document.documentElement, tema = document.getElementById("tema");
  function yaz() { tema.textContent = kok.dataset.theme === "light" ? "Koyu zemin" : "Açık zemin"; }
  tema.addEventListener("click", function () {
    if (kok.dataset.theme === "light") delete kok.dataset.theme; else kok.dataset.theme = "light";
    try { localStorage.setItem("hegemon-tema", kok.dataset.theme || "dark"); } catch (e) {}
    yaz();
  });
  yaz();

  // Kapak tıklanınca oynatıcı bu sayfada açılır; YouTube'dan o ana kadar hiçbir şey yüklenmez.
  [].forEach.call(document.querySelectorAll("a.oynat"), function (a) {
    a.addEventListener("click", function (e) {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      var f = document.createElement("iframe");
      f.title = a.getAttribute("aria-label").replace(/^[^:]*: /, "");
      f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
      f.allowFullscreen = true;
      f.referrerPolicy = "strict-origin-when-cross-origin";
      f.src = "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(a.dataset.video) + "?autoplay=1&rel=0&hl=tr";
      a.replaceWith(f);
      f.focus();
    });
  });

  var liste = document.getElementById("liste");
  if (!liste) return;
  function sade(s) {
    return s.toLocaleLowerCase("tr").replace(/ı/g, "i").normalize("NFD").replace(/[̀-ͯ]/g, "");
  }
  var ara = document.getElementById("ara"), sec = document.getElementById("b"), say = document.getElementById("say");
  var dug = [].slice.call(document.querySelectorAll("[data-kat]"));
  var kart = [].map.call(liste.children, function (e) {
    return { e: e, m: sade(e.textContent), k: e.dataset.k, b: e.dataset.b.split(" ") };
  });
  var q = new URLSearchParams(location.search), kat = q.get("kat") || "";
  var ADIM = 40, sinir = ADIM, daha = document.getElementById("daha");  // liste parça parça açılır; arama hepsine bakar
  ara.value = q.get("q") || "";
  sec.value = q.get("b") || "";
  if (sec.selectedIndex < 0) sec.value = "";
  function ciz() {
    var t = sade(ara.value).split(/\s+/).filter(Boolean), n = 0, p = new URLSearchParams();
    kart.forEach(function (c) {
      var u = (!kat || c.k === kat) && (!sec.value || c.b.indexOf(sec.value) > -1) &&
        t.every(function (x) { return c.m.indexOf(x) > -1; });
      if (u) n++;
      c.e.hidden = !u || n > sinir;
    });
    dug.forEach(function (d) { d.setAttribute("aria-pressed", d.dataset.kat === kat); });
    say.textContent = n + " kayıt";
    daha.hidden = n <= sinir;
    daha.textContent = "Daha fazla göster (" + (n - sinir) + ")";
    document.getElementById("yok").hidden = n > 0;
    if (kat) p.set("kat", kat);
    if (sec.value) p.set("b", sec.value);
    if (ara.value) p.set("q", ara.value);
    p = p.toString();
    history.replaceState(null, "", p ? "?" + p : location.pathname);
  }
  function bas() { sinir = ADIM; ciz(); }
  dug.forEach(function (d) { d.addEventListener("click", function () { kat = d.dataset.kat; bas(); }); });
  ara.addEventListener("input", bas);
  sec.addEventListener("change", bas);
  daha.addEventListener("click", function () {
    var ilk = kart.filter(function (c) { return !c.e.hidden; }).length;
    sinir += ADIM * 2;
    ciz();
    var y = kart.filter(function (c) { return !c.e.hidden; })[ilk];
    if (y) { y.e.tabIndex = -1; y.e.focus({ preventScroll: true }); }
  });
  document.getElementById("arac").addEventListener("submit", function (e) { e.preventDefault(); });
  ciz();
})();
