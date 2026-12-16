/* HEGEMON · tema düğmesi ve dizin süzgeci. Sayfalar derle.py ile üretilir; betik olmadan da okunur. */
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
  ara.value = q.get("q") || "";
  sec.value = q.get("b") || "";
  if (sec.selectedIndex < 0) sec.value = "";
  function ciz() {
    var t = sade(ara.value).split(/\s+/).filter(Boolean), n = 0, p = new URLSearchParams();
    kart.forEach(function (c) {
      var u = (!kat || c.k === kat) && (!sec.value || c.b.indexOf(sec.value) > -1) &&
        t.every(function (x) { return c.m.indexOf(x) > -1; });
      c.e.hidden = !u;
      if (u) n++;
    });
    dug.forEach(function (d) { d.setAttribute("aria-pressed", d.dataset.kat === kat); });
    say.textContent = n + " kayıt";
    document.getElementById("yok").hidden = n > 0;
    if (kat) p.set("kat", kat);
    if (sec.value) p.set("b", sec.value);
    if (ara.value) p.set("q", ara.value);
    p = p.toString();
    history.replaceState(null, "", p ? "?" + p : location.pathname);
  }
  dug.forEach(function (d) { d.addEventListener("click", function () { kat = d.dataset.kat; ciz(); }); });
  ara.addEventListener("input", ciz);
  sec.addEventListener("change", ciz);
  document.getElementById("arac").addEventListener("submit", function (e) { e.preventDefault(); });
  ciz();
})();
