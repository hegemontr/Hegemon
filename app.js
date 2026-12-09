/* HEGEMON · Bölüm Dosyaları ve Referans Dizini
   Bütün içerik data.json'dan okunur. Adresler:
     ./                      bölüm dosyaları (ana sayfa)
     ./?bolum=<id>           tek bir bölüm dosyası
     ./?dizin[&kat=&b=&q=]   referans dizini                         */
(function () {
  "use strict";

  var DB = null;
  var main = document.getElementById("icerik");
  var AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"];

  /* ---------- tema ---------- */
  var temaBtn = document.getElementById("tema");
  function aktifTema() {
    var t = document.documentElement.getAttribute("data-theme");
    if (t) return t;
    return window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }
  function temaYaz() { temaBtn.textContent = aktifTema() === "dark" ? "Açık tema" : "Koyu tema"; }
  temaBtn.addEventListener("click", function () {
    var yeni = aktifTema() === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", yeni);
    try { localStorage.setItem("hegemon-tema", yeni); } catch (e) {}
    temaYaz();
  });
  temaYaz();

  /* ---------- yardımcılar ---------- */
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function saniye(t) {
    var p = String(t).split(":").map(Number), s = 0;
    for (var i = 0; i < p.length; i++) s = s * 60 + p[i];
    return s;
  }
  function ytLink(ep, t) {
    var u = "https://www.youtube.com/watch?v=" + encodeURIComponent(ep.youtube);
    return t ? u + "&t=" + saniye(t) + "s" : u;
  }
  function tarih(iso) {
    var p = iso.split("-");
    return Number(p[2]) + " " + AYLAR[Number(p[1]) - 1] + " " + p[0];
  }
  function no(n) { return (n < 10 ? "0" : "") + n; }
  function bolum(id) {
    for (var i = 0; i < DB.bolumler.length; i++) if (DB.bolumler[i].id === id) return DB.bolumler[i];
    return null;
  }
  function katAd(id) {
    for (var i = 0; i < DB.kategoriler.length; i++) if (DB.kategoriler[i].id === id) return DB.kategoriler[i].ad;
    return id;
  }
  function sade(s) {
    return String(s).toLocaleLowerCase("tr")
      .replace(/ç/g, "c").replace(/ğ/g, "g").replace(/ı/g, "i").replace(/ö/g, "o").replace(/ş/g, "s").replace(/ü/g, "u")
      .normalize("NFD").replace(/[̀-ͯ]/g, "");
  }
  var sirala = new Intl.Collator("tr", { sensitivity: "base", ignorePunctuation: true });
  function bolumRefleri(id) {
    return DB.referanslar.filter(function (r) { return r.bolumler.some(function (b) { return b.id === id; }); });
  }
  var DIS = 'target="_blank" rel="noopener"';

  /* Kaynakça satırları yalnız <i>, <em>, <b> ve http(s) bağlantısı taşıyabilir. */
  function guvenli(html) {
    var tpl = document.createElement("template");
    tpl.innerHTML = html;
    function yuru(node) {
      var out = "";
      node.childNodes.forEach(function (n) {
        if (n.nodeType === 3) { out += esc(n.textContent); return; }
        if (n.nodeType !== 1) return;
        var tag = n.tagName.toLowerCase(), ic = yuru(n);
        if (tag === "i" || tag === "em" || tag === "b" || tag === "strong") out += "<" + tag + ">" + ic + "</" + tag + ">";
        else if (tag === "a" && /^https?:\/\//i.test(n.getAttribute("href") || "")) out += '<a href="' + esc(n.getAttribute("href")) + '" ' + DIS + ">" + ic + "</a>";
        else out += ic;
      });
      return out;
    }
    return yuru(tpl.content);
  }

  /* ---------- yönlendirme ---------- */
  function git(url, degistir) {
    history[degistir ? "replaceState" : "pushState"]({}, "", url);
    yol();
    if (!degistir) { window.scrollTo(0, 0); main.focus({ preventScroll: true }); }
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[data-ic]");
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
    e.preventDefault();
    git(a.getAttribute("href"));
  });
  window.addEventListener("popstate", yol);

  function menuIsaretle(hangi) {
    document.querySelectorAll(".menu a[data-nav]").forEach(function (a) {
      if (a.getAttribute("data-nav") === hangi) a.setAttribute("aria-current", "page");
      else a.removeAttribute("aria-current");
    });
  }
  document.querySelectorAll("a[data-nav]").forEach(function (a) { a.setAttribute("data-ic", ""); });

  function yol() {
    var q = new URLSearchParams(location.search);
    if (q.has("bolum")) {
      var ep = bolum(q.get("bolum"));
      if (ep) return bolumSayfasi(ep);
      return bulunamadi();
    }
    if (q.has("dizin")) return dizinSayfasi(q);
    return anaSayfa();
  }

  /* ---------- parçalar ---------- */
  function kesitCizgi() { return '<div class="kesit-cizgi" aria-hidden="true"><i></i><i></i><i></i></div>'; }

  function bolumKarti(ep, h) {
    h = h || "h2";
    var refSay = bolumRefleri(ep.id).length;
    return '<article class="kart">' +
      '<p class="ust-etiket"><span class="no">BÖLÜM ' + no(ep.no) + "</span> · " + tarih(ep.tarih) + "</p>" +
      "<" + h + '><a data-ic href="./?bolum=' + esc(ep.id) + '">' + esc(ep.baslik) + "</a></" + h + ">" +
      '<p class="tez">' + esc(ep.kesit.cevap) + "</p>" +
      '<div class="kunye"><span>' + esc(ep.sure) + "</span><span>" + ep.bolumler.length + " başlık</span><span>" + refSay + " referans</span></div>" +
      "</article>";
  }

  function refKarti(r, aktifBolum) {
    var sira = [], gruplar = {};
    r.bolumler.forEach(function (b) {
      if (!gruplar[b.id]) { gruplar[b.id] = []; sira.push(b.id); }
      if (b.t && gruplar[b.id].indexOf(b.t) === -1) gruplar[b.id].push(b.t);
    });
    var zamanlar = sira.map(function (id) {
      var ep = bolum(id);
      if (!ep) return "";
      var s = "";
      if (!aktifBolum) s += '<a class="etiket" data-ic href="./?bolum=' + esc(ep.id) + '" title="Bölüm dosyasını aç">' + esc(ep.baslik) + "</a>";
      gruplar[id].sort(function (a, b) { return saniye(a) - saniye(b); }).forEach(function (t) {
        s += '<a class="etiket zaman" ' + DIS + ' href="' + esc(ytLink(ep, t)) + '" title="' + esc(ep.baslik) + " · videoda " + esc(t) + '">' + esc(t) + "</a>";
      });
      return s;
    }).join("");
    var baslik = r.link ? '<a href="' + esc(r.link) + '" ' + DIS + ">" + esc(r.baslik) + "</a>" : esc(r.baslik);
    return '<li class="ref">' +
      '<div class="ref-ust"><span class="ref-kat">' + esc(katAd(r.kat)) + (r.etiket ? " · " + esc(r.etiket) : "") + "</span></div>" +
      "<h4>" + baslik + "</h4>" +
      (r.alt ? '<p class="ref-alt">' + esc(r.alt) + "</p>" : "") +
      (r.aciklama ? '<p class="ref-acik">' + esc(r.aciklama) + "</p>" : "") +
      '<div class="ref-etiketler">' + zamanlar + "</div></li>";
  }

  /* ---------- ana sayfa ---------- */
  function anaSayfa() {
    document.title = "HEGEMON · Bölüm Dosyaları ve Referans Dizini";
    menuIsaretle("ana");
    var sayac = {};
    DB.referanslar.forEach(function (r) { sayac[r.kat] = (sayac[r.kat] || 0) + 1; });
    var h = '<section class="giris">' +
      '<p class="ust-etiket"><b>Hegemon</b> · ' + esc(DB.kanal.slogan) + "</p>" +
      "<h1>Bölüm Dosyaları</h1>" +
      "<p>" + esc(DB.kanal.aciklama) + "</p>" +
      '<div class="sayilar"><span><b>' + DB.bolumler.length + "</b>bölüm</span><span><b>" + DB.referanslar.length + "</b>referans</span><span><b>" +
      DB.bolumler.reduce(function (a, e) { return a + e.bolumler.length; }, 0) + "</b>zaman damgası</span></div>" +
      kesitCizgi() + "</section>" +
      '<section aria-label="Bölümler"><div class="kartlar">' + DB.bolumler.map(function (e) { return bolumKarti(e, "h2"); }).join("") + "</div></section>" +
      '<section><div class="bolum-basi"><h2>Referans Dizini</h2><a data-ic href="./?dizin">Bütün kayıtlar →</a></div>' +
      '<div class="kat-kutular">' + DB.kategoriler.map(function (k) {
        return '<a class="kat-kutu" data-ic href="./?dizin&kat=' + k.id + '"><b>' + (sayac[k.id] || 0) + "</b><span>" + esc(k.ad) + "</span></a>";
      }).join("") + "</div></section>";
    main.innerHTML = h;
  }

  /* ---------- bölüm dosyası ---------- */
  function bolumSayfasi(ep) {
    document.title = ep.baslik + " · Bölüm Dosyası · HEGEMON";
    menuIsaretle("ana");
    var k = ep.kesit;
    var refs = bolumRefleri(ep.id);
    var h = '<p class="ekmek"><a data-ic href="./">Bölüm Dosyaları</a> / Bölüm ' + no(ep.no) + "</p>" +
      '<header class="dosya-bas">' +
      '<p class="ust-etiket"><b>Bölüm ' + no(ep.no) + "</b> · " + tarih(ep.tarih) + " · " + esc(ep.sure) + "</p>" +
      "<h1>" + esc(ep.baslik) + "</h1>" +
      '<p class="ozet">' + esc(ep.ozet) + "</p>" +
      '<div class="dugmeler"><a class="dugme dolu" ' + DIS + ' href="' + esc(ytLink(ep)) + '">YouTube\'da izle</a>' +
      '<a class="dugme" href="#kaynaklar">Referanslar (' + refs.length + ")</a>" +
      '<a class="dugme" href="#kaynakca">Tam kaynakça</a></div>' +
      kesitCizgi() + "</header>";

    h += '<div class="iki-sutun"><div>';

    h += '<section class="blok" id="tam-kesit"><div class="tam-kesit">' +
      '<p class="ust-etiket">' + (k.yuzey ? "Tam kesit" : "Ana tez") + "</p>" +
      (k.tez ? '<p class="tez-cumle">' + esc(k.tez) + "</p>" : "") +
      (k.yuzey ? "<dl>" +
        '<div class="katman"><dt>Yüzey</dt><dd>' + esc(k.yuzey) + "</dd></div>" +
        '<div class="katman k2"><dt>Kurum</dt><dd>' + esc(k.kurum) + "</dd></div>" +
        '<div class="katman k3"><dt>Altyapı</dt><dd>' + esc(k.altyapi) + "</dd></div></dl>" : "") +
      '<p class="cevap">' + esc(k.cevap) + "</p>" +
      '<p class="acik-soru">Açık soru: ' + esc(k.soru) + "</p></div></section>";

    if (ep.itiraz) {
      h += '<section class="blok"><div class="itiraz"><h3>' + esc(ep.itiraz.baslik) + "</h3><p>" + esc(ep.itiraz.metin) + "</p></div></section>";
    }
    if (ep.senaryolar && ep.senaryolar.length) {
      h += '<section class="blok"><h2>Dört senaryo</h2><p class="not">Çıkış yolları bölümünden.</p><ol class="senaryolar">' +
        ep.senaryolar.map(function (s) { return "<li><span>" + esc(s) + "</span></li>"; }).join("") + "</ol></section>";
    }
    if (ep.anlar && ep.anlar.length) {
      h += '<section class="blok"><h2>Önemli anlar</h2><p class="not">Tıklayın; video o saniyeden açılır.</p><ul class="zamanlar anlar">' +
        ep.anlar.map(function (a) {
          return '<li><a ' + DIS + ' href="' + esc(ytLink(ep, a.t)) + '"><span class="zt">' + esc(a.t) + "</span><span>" + esc(a.metin) + "</span></a></li>";
        }).join("") + "</ul></section>";
    }

    h += '<section class="blok" id="kaynaklar"><h2>Bu bölümde geçenler</h2><p class="not">' + refs.length +
      ' kayıt. Zaman etiketi videoda o ana gider; başlık varsa kaynağa bağlanır. <a data-ic href="./?dizin&b=' + esc(ep.id) + '">Dizinde aç →</a></p>';
    DB.kategoriler.forEach(function (kat) {
      var grup = refs.filter(function (r) { return r.kat === kat.id; });
      if (!grup.length) return;
      grup.sort(function (a, b) {
        var ta = a.bolumler.filter(function (x) { return x.id === ep.id; })[0].t;
        var tb = b.bolumler.filter(function (x) { return x.id === ep.id; })[0].t;
        return (ta ? saniye(ta) : 1e9) - (tb ? saniye(tb) : 1e9);
      });
      h += '<div class="ref-grup"><h3>' + esc(kat.ad) + " · " + grup.length + '</h3><ul class="refler">' +
        grup.map(function (r) {
          var kopya = Object.assign({}, r, { bolumler: r.bolumler.filter(function (x) { return x.id === ep.id; }) });
          return refKarti(kopya, true);
        }).join("") + "</ul></div>";
    });
    h += "</section>";

    h += '<section class="blok kaynakca" id="kaynakca"><h2>Tam kaynakça</h2><p class="not">Videonun açıklamasındaki kaynakçanın tamamı: veriler, kayıtlar, görseller, müzik.</p>';
    ep.kaynakca.bolumler.forEach(function (s, i) {
      var toplam = s.gruplar.reduce(function (a, g) { return a + g.ogeler.length; }, 0);
      h += "<details" + (i === 0 ? " open" : "") + "><summary>" + esc(s.baslik) + "<span>" + toplam + '</span></summary><div class="ic">' +
        (s.not ? "<p>" + esc(s.not) + "</p>" : "") +
        s.gruplar.map(function (g) {
          return (g.baslik ? "<h4>" + esc(g.baslik) + "</h4>" : "") + "<ol>" + g.ogeler.map(function (o) { return "<li>" + guvenli(o) + "</li>"; }).join("") + "</ol>";
        }).join("") + "</div></details>";
    });
    if (ep.kaynakca.dipnot) h += '<p class="dipnot">' + esc(ep.kaynakca.dipnot) + "</p>";
    h += "</section>";

    h += '</div><aside class="yan"><section class="blok"><h2>Bölümler</h2><p class="not">YouTube\'da o saniyeye gider.</p><ul class="zamanlar">' +
      ep.bolumler.map(function (b) {
        return '<li><a ' + DIS + ' href="' + esc(ytLink(ep, b.t)) + '"><span class="zt">' + esc(b.t) + "</span><span>" + esc(b.baslik) + "</span></a></li>";
      }).join("") + "</ul></section></aside></div>";

    var digerleri = DB.bolumler.filter(function (e) { return e.id !== ep.id; });
    if (digerleri.length) {
      h += '<section class="diger"><div class="bolum-basi"><h2>Diğer bölüm dosyaları</h2><a data-ic href="./">Tümü →</a></div><div class="kartlar">' +
        digerleri.map(function (e) { return bolumKarti(e, "h3"); }).join("") + "</div></section>";
    }
    main.innerHTML = h;
    if (location.hash) { var hedef = document.getElementById(location.hash.slice(1)); if (hedef) hedef.scrollIntoView(); }
  }

  /* ---------- referans dizini ---------- */
  var araZaman = null;
  function dizinSayfasi(q) {
    document.title = "Referans Dizini · HEGEMON";
    menuIsaretle("dizin");
    var kat = q.get("kat") || "", b = q.get("b") || "", ara = q.get("q") || "";
    var h = '<header class="dizin-bas"><p class="ust-etiket"><b>Hegemon</b> · Referans dizini</p><h1>Referans Dizini</h1>' +
      "<p>Bütün bölümlerde geçen kitaplar, makaleler, isimler, filmler, oyunlar, arşiv ve ses kayıtları, veriler. Zaman etiketine tıklayın; video o saniyeden açılır.</p></header>" +
      '<div class="arac"><label class="atla" for="ara">Dizinde ara</label>' +
      '<input id="ara" class="ara" type="search" placeholder="Ara: Hayek, Sulukule, Tetris, TÜİK…" autocomplete="off" value="' + esc(ara) + '">' +
      '<div class="filtreler" id="filtreler"></div></div>' +
      '<p class="sonuc-say" id="sonuc-say" aria-live="polite"></p><div class="dizin-liste" id="liste"></div>';
    main.innerHTML = h;
    var input = document.getElementById("ara");
    input.addEventListener("input", function () {
      clearTimeout(araZaman);
      araZaman = setTimeout(function () { durum({ q: input.value }); }, 120);
    });
    ciz(kat, b, ara);
  }

  function durum(degisen) {
    var q = new URLSearchParams(location.search);
    var kat = "kat" in degisen ? degisen.kat : q.get("kat") || "";
    var b = "b" in degisen ? degisen.b : q.get("b") || "";
    var ara = "q" in degisen ? degisen.q : q.get("q") || "";
    var u = "./?dizin" + (kat ? "&kat=" + encodeURIComponent(kat) : "") + (b ? "&b=" + encodeURIComponent(b) : "") + (ara ? "&q=" + encodeURIComponent(ara) : "");
    history.replaceState({}, "", u);
    ciz(kat, b, ara);
  }

  function ciz(kat, b, ara) {
    var terimler = sade(ara).split(/\s+/).filter(Boolean);
    function uyar(r) {
      if (!terimler.length) return true;
      var metin = sade([r.baslik, r.alt, r.aciklama, r.etiket, katAd(r.kat)].concat(r.bolumler.map(function (x) { var e = bolum(x.id); return e ? e.baslik : ""; })).join(" "));
      return terimler.every(function (t) { return metin.indexOf(t) !== -1; });
    }
    var araUyan = DB.referanslar.filter(uyar);
    var bolumUyan = araUyan.filter(function (r) { return !b || r.bolumler.some(function (x) { return x.id === b; }); });
    var sonuc = bolumUyan.filter(function (r) { return !kat || r.kat === kat; });

    var f = '<button type="button" class="filtre" data-kat="" aria-pressed="' + (!kat) + '">Tümü<span class="say">' + bolumUyan.length + "</span></button>";
    DB.kategoriler.forEach(function (k) {
      var n = bolumUyan.filter(function (r) { return r.kat === k.id; }).length;
      f += '<button type="button" class="filtre" data-kat="' + k.id + '" aria-pressed="' + (kat === k.id) + '">' + esc(k.ad) + '<span class="say">' + n + "</span></button>";
    });
    f += '<span class="filtre-ayrac" aria-hidden="true"></span>';
    f += '<button type="button" class="filtre" data-b="" aria-pressed="' + (!b) + '">Bütün bölümler</button>';
    DB.bolumler.forEach(function (e) {
      f += '<button type="button" class="filtre" data-b="' + esc(e.id) + '" aria-pressed="' + (b === e.id) + '">Bölüm ' + no(e.no) + "</button>";
    });
    var fEl = document.getElementById("filtreler");
    fEl.innerHTML = f;
    fEl.querySelectorAll("button").forEach(function (btn) {
      btn.addEventListener("click", function () {
        if (btn.hasAttribute("data-kat")) durum({ kat: btn.getAttribute("data-kat") });
        else durum({ b: btn.getAttribute("data-b") });
      });
    });

    sonuc.sort(function (x, y) { return sirala.compare(x.baslik, y.baslik); });
    var h = "", sonHarf = null;
    sonuc.forEach(function (r) {
      var ilk = r.baslik.replace(/^[^A-Za-zÇĞİÖŞÜçğıöşüÂâ0-9]+/, "").charAt(0).toLocaleUpperCase("tr");
      if (/[0-9]/.test(ilk)) ilk = "0–9";
      if (ilk !== sonHarf) { h += '<h2 class="harf">' + esc(ilk) + "</h2>"; sonHarf = ilk; }
      h += refKarti(r, false);
    });
    var liste = document.getElementById("liste");
    liste.innerHTML = h ? '<ul class="refler" style="display:contents">' + h.replace(/<h2 class="harf">(.*?)<\/h2>/g, '<li class="harf" role="presentation">$1</li>') + "</ul>" : '<p class="bos">Bu aramaya uyan kayıt yok.</p>';
    var bEp = b ? bolum(b) : null;
    document.getElementById("sonuc-say").textContent = sonuc.length + " kayıt" + (bEp ? " · " + bEp.baslik : "") + (kat ? " · " + katAd(kat) : "") + (ara ? " · “" + ara + "”" : "");
  }

  function bulunamadi() {
    document.title = "Bulunamadı · HEGEMON";
    main.innerHTML = '<h1>Bu bölüm dosyası bulunamadı</h1><p><a data-ic href="./">Bütün bölüm dosyalarına dönün.</a></p>';
  }

  /* ---------- başlat ---------- */
  fetch("data.json", { cache: "no-cache" })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (d) { DB = d; yol(); })
    .catch(function () { main.innerHTML = '<p class="bos">Veri yüklenemedi. Sayfayı yenileyin.</p>'; });
})();
