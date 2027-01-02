"""Hegemon sitesini data.json + gorseller.json'dan durağan sayfalara derler.

  python derle.py

Çıktı: index.html, dizin/index.html, <bölüm id>/index.html, 404.html, sitemap.xml
Yalnız standart kütüphane kullanır. Veri değişince yeniden çalıştırılır.
"""
import hashlib, html, json, re
from html.parser import HTMLParser
from pathlib import Path

KOK = Path(__file__).resolve().parent
ADRES = "https://hegemontr.github.io/Hegemon/"
DB = json.loads((KOK / "data.json").read_text(encoding="utf-8"))
GR = json.loads((KOK / "gorseller.json").read_text(encoding="utf-8"))
AY = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
BOLUM = {b["id"]: b for b in DB["bolumler"]}
KAT = {k["id"]: k["ad"] for k in DB["kategoriler"]}
DIS = 'target="_blank" rel="noopener"'
ABONE = f'<a class="dugme bos" {DIS} href="https://www.youtube.com/@Hegemontr?sub_confirmation=1">Kanala abone ol</a>'


def esc(s):
    return html.escape(str(s or ""), quote=True)


def surum(ad):
    return ad + "?v=" + hashlib.md5((KOK / ad).read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:8]


def sn(t):
    s = 0
    for p in str(t).split(":"):
        s = s * 60 + int(p)
    return s


def yt(b, t=None):
    return f"https://www.youtube.com/watch?v={b['youtube']}" + (f"&amp;t={sn(t)}s" if t else "")


def git(b, t=None):
    """Videoya giden bağlantının öznitelikleri; video kimliği henüz yoksa boş kalır, yazı bağlantısız görünür."""
    return f' {DIS} href="{yt(b, t)}"' if b["youtube"] else ""


def izle(b, sinif):
    return f'<a class="{sinif}"{git(b)}>{"Videoyu izle" if b["youtube"] else "Video yayınlanınca burada"}</a>'


def tarih(i):
    y, a, g = i.split("-")
    return f"{int(g)} {AY[int(a) - 1]} {y}"


class Temiz(HTMLParser):
    """Kaynakça satırında yalnız i, em, b, strong ve http(s) bağlantısı kalır."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.o, self.y = [], []

    def handle_starttag(self, t, a):
        h = dict(a).get("href") or ""
        if t in ("i", "em", "b", "strong"):
            self.o.append(f"<{t}>")
            self.y.append((t, f"</{t}>"))
        elif t == "a" and re.match(r"https?://", h):
            self.o.append(f'<a href="{esc(h)}" {DIS}>')
            self.y.append((t, "</a>"))
        elif t != "br":
            self.y.append((t, ""))

    def handle_endtag(self, t):
        if any(x[0] == t for x in self.y):
            while self.y:
                ad, son = self.y.pop()
                self.o.append(son)
                if ad == t:
                    break

    def handle_data(self, d):
        self.o.append(html.escape(d, quote=False))


def temiz(x):
    p = Temiz()
    p.feed(x)
    p.close()
    # Görünen adres kısalır, bağlantı aynı kalır.
    return re.sub(r">https?://(?:www\.)?([^<\s]+)</a>", r">\1</a>", "".join(p.o) + "".join(s for _, s in reversed(p.y)))


HARF = {"ç": "c~", "ğ": "g~", "ı": "h~", "ö": "o~", "ş": "s~", "ü": "u~", "â": "a", "é": "e"}


def sirala(s):
    s = re.sub(r"^[^\w]+", "", s).replace("İ", "i").replace("I", "ı").lower()
    return "".join(HARF.get(x, x) for x in s)


def gorsel_kaydi(r):
    yil = re.search(r"\b(?:19|20)\d\d\b", r["alt"])
    for k in (r["baslik"], f"{r['baslik']}#{yil[0] if yil else ''}"):
        if k in GR["kayit"]:
            return GR["kayit"][k]


def baslik(b):
    """Başlıkta " | " varsa ikinci yarı (eserin adı) ayrı satırda, küçük yazılır."""
    a, _, e = b["baslik"].partition(" | ")
    return esc(a) + (f' <span class="eser">{esc(e)}</span>' if e else "")


def yuz(r):
    """Fotoğrafı olmayan kayıt için yazıyla kurulan kart yüzü."""
    m = re.search(r"%\d+", r["baslik"]) or re.search(r"\b1[5-9]\d\d\b|\b20\d\d\b", r["alt"] + " " + r["baslik"])
    if r["kat"] == "isim":
        y = "".join(p[0] for p in re.split(r"[\s-]+", r["baslik"])[:2])
    else:
        y = m[0] if m else re.sub(r"^\W+", "", r["baslik"])[0].upper()
    return f'<div class="yuz" aria-hidden="true"><b>{esc(y)}</b></div>'


def resim(r, buyuk, kok):
    """(kart yüzü, görsel açıklaması, görsel adı)"""
    g = gorsel_kaydi(r)
    if not g:
        return yuz(r), "", None
    m = GR["gorsel"][g["g"]]
    y = f'{kok}gorsel/{g["g"]}'
    if "k2w" not in m:  # ara boyu üretilmemiş görsel
        ek, w, h = ("", m["w"], m["h"]) if buyuk else ("-k", m["kw"], m["kh"])
        kaynak = f'src="{y}{ek}.webp" width="{w}" height="{h}"'
    elif buyuk:
        kaynak = f'src="{y}.webp" srcset="{y}-k2.webp {m["k2w"]}w, {y}.webp {m["w"]}w" sizes="(max-width:520px) 92vw, 260px" width="{m["w"]}" height="{m["h"]}"'
    else:
        kaynak = f'src="{y}-k.webp" srcset="{y}-k.webp {m["kw"]}w, {y}-k2.webp {m["k2w"]}w" sizes="104px" width="{m["kw"]}" height="{m["kh"]}"'
    i = f'<img {kaynak} loading="lazy" decoding="async" alt="{esc(g["alt"])}">'
    ayni = g["alt"].split(",")[0] == r["baslik"]
    return i, "" if ayni else f'<p class="gor">Görsel: {esc(g["alt"])}</p>', g["g"]


def ref(r, kok, aktif=None, buyuk=False):
    img, aciklama, _ = resim(r, buyuk, kok)
    g = {}
    for b in r["bolumler"]:
        if b["id"] in BOLUM and (not aktif or b["id"] == aktif):
            g.setdefault(b["id"], set())
            if b.get("t"):
                g[b["id"]].add(b["t"])
    z = ""
    for i, ts in g.items():
        b = BOLUM[i]
        if not aktif:
            z += f'<a class="et" href="{kok}{i}/" title="{esc(b["baslik"])}">Bölüm {b["no"]:02d}</a>'
        for t in sorted(ts, key=sn):
            z += f'<a class="et z"{git(b, t)} title="Videoda {t}">{t}</a>'
    ad = f'<a href="{esc(r["link"])}" {DIS}>{esc(r["baslik"])}</a>' if r.get("link") else esc(r["baslik"])
    ozn = "" if aktif else f' data-k="{r["kat"]}" data-b="{" ".join(g)}"'
    H = "h4" if aktif else "h2"
    return (f'<li class="ref{" buyuk" if buyuk else ""}"{ozn}><div class="res">{img}</div><div class="met">'
            + (f'<p class="kat">{esc(KAT[r["kat"]])}</p>' if not aktif else "")
            + f'<{H} class="ad">{ad}</{H}>'
            + (f'<p class="alt">{esc(r["alt"])}</p>' if r["alt"] else "")
            + (f'<p>{esc(r["aciklama"])}</p>' if r.get("aciklama") else "")
            + (f'<p class="alt">{esc(r["etiket"])}</p>' if r.get("etiket") else "")
            + aciklama + f'<div class="ets">{z}</div></div></li>\n')


def kapak_atif(b):
    """Bölüm kapağındaki fotoğrafın atıf satırı; gorseller.json > bolum > kapak_atif doluysa o yazılır."""
    k = GR["bolum"].get(b["id"], {})
    if k.get("g"):
        a = foto_atif(k) + " · kırpıldı"
    elif k.get("kapak_atif"):
        a = esc(k["kapak_atif"])
    else:
        return ""  # kaynağı bulunmamış kapak; uydurma atıf yazılmaz
    return f'<li>Kapak görseli: Bölüm {b["no"]:02d}, {esc(b["baslik"])} · {a}</li>'


def foto_atif(k):
    m = GR["gorsel"][k["g"]]
    return (f'<a href="{esc(m["kaynak"])}" {DIS}>{esc(k["alt"])}</a> · {esc(m["yazar"])} · '
            f'<a href="{esc(m["lisans_url"])}" {DIS}>{esc(m["lisans"])}</a>')


def ust_atif(b):
    """Üst görsel video kapağı değil de lisanslı bir fotoğrafsa atfı açıkta durur."""
    k = GR["bolum"].get(b["id"], {})
    return f'<p class="gor">Görsel: {foto_atif(k)}</p>' if k.get("g") else ""


def atiflar(adlar):
    adlar = sorted(set(adlar), key=lambda x: sirala(GR["gorsel"][x]["dosya"]))
    o = ""
    for a in adlar:
        m = GR["gorsel"][a]
        li = f'<a href="{esc(m["lisans_url"])}" {DIS}>{esc(m["lisans"])}</a>' if m["lisans_url"] else esc(m["lisans"])
        ad = re.sub(r"[.][A-Za-z]+$", "", m["dosya"])
        o += f'<li><a href="{esc(m["kaynak"])}" {DIS}>{esc(ad)}</a> · {esc(m["yazar"])} · {li}</li>'
    return ('<section class="bant ince" id="gorseller"><details class="kay"><summary>Görsel atıfları'
            f'<span>{len(adlar)}</span></summary><div class="ic"><p>Görseller Wikimedia Commons’tan ve kurumların açık lisanslı sayfalarından alındı, '
            'küçültüldü ve kartlarda kırpılarak gösterildi. CC BY-SA görsellerin bu halleri de aynı lisansla paylaşılır. '
            'Bölüm kapakları Hegemon’un YouTube kapaklarıdır.</p>'
            f'<ol>{o}</ol><h3>Bölüm kapakları</h3><ol>{"".join(kapak_atif(b) for b in DB["bolumler"])}</ol></div></details></section>')


def kapak(b, kok, ilk=False):
    """Bölümün 16:9 kapağı; kırpılmadan, üç boyda."""
    k = GR["bolum"].get(b["id"])
    if not k:
        return f'<div class="yuz" aria-hidden="true"><b>{b["no"]:02d}</b></div>'
    y = f'{kok}gorsel/kapak-{b["id"]}'
    boy = "(max-width:760px) 100vw, 50vw" if ilk else "(max-width:760px) 90vw, 400px"
    return (f'<img src="{y}.webp" srcset="{y}-k.webp 640w, {y}-o.webp 960w, {y}.webp {k["w"]}w" sizes="{boy}" width="{k["w"]}" height="{k["h"]}" alt="{esc(k["alt"])}" '
            + ('fetchpriority="high">' if ilk else 'loading="lazy" decoding="async">'))


def oynatici(b, kok):
    """Bölüm sayfasının kapağı. Tıklanınca app.js yerine YouTube oynatıcısını koyar; betik yoksa YouTube'a gider."""
    g = kapak(b, kok, True)
    if not (b["youtube"] and b["id"] in GR["bolum"]):
        return g
    return (f'<a class="oynat"{git(b)} data-video="{esc(b["youtube"])}" aria-label="Videoyu bu sayfada oynat: {esc(b["baslik"])}">'
            f'{g}<span aria-hidden="true"></span></a>')


def kart(b, kok):
    n = sum(any(x["id"] == b["id"] for x in r["bolumler"]) for r in DB["referanslar"])
    return (f'<article class="kart"><div class="kres">{kapak(b, kok)}</div><p class="no">{b["no"]:02d}</p><div>'
            f'<h3><a href="{kok}{b["id"]}/">{baslik(b)}</a></h3><p class="tez">{esc(b["kesit"]["cevap"])}</p>'
            f'<p class="kun">{tarih(b["tarih"])} · {b["sure"]} · {n} kayıt</p></div></article>')


KESIK = ('<svg class="kesik" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">'
         '<g class="dik"><path d="M16 0L0 100"/><path d="M16 0L0 100"/></g>'
         '<g class="yat"><path d="M0 88L100 12"/><path d="M0 88L100 12"/></g></svg>')


def kapak_g():
    """Video kapağı olmayan bölümlerin üst görselleri; atıf listesine girer."""
    return [k["g"] for k in GR["bolum"].values() if k.get("g")]


def sayfa(yol, baslik, acik, govde, nav="", og="ana", noindex=False, ld=None, betik=""):
    kok = "/Hegemon/" if yol == "404.html" else "../" if "/" in yol else "./"
    url = ADRES + yol.replace("index.html", "")

    def cur(n):
        return ' aria-current="page"' if n == nav else ""

    ldm = json.dumps(ld, ensure_ascii=False).replace("<", "\\u003c") if ld else ""
    h = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(baslik)}</title>
<meta name="description" content="{esc(acik)}">
{'<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="{url}">'}
<meta name="theme-color" content="#1a2127">
<meta property="og:site_name" content="HEGEMON">
<meta property="og:locale" content="tr_TR">
<meta property="og:type" content="{'website' if og == 'ana' else 'article'}">
<meta property="og:title" content="{esc(baslik)}">
<meta property="og:description" content="{esc(acik)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{ADRES}gorsel/og-{og}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="{675 if og in GR["bolum"] and not GR["bolum"][og].get("g") else 630}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{kok}gorsel/simge.svg" type="image/svg+xml">
<link rel="preload" href="{kok}yazi/barlow.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{kok}yazi/serif.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{kok}{surum('style.css')}">
<script>try{{if(localStorage.getItem("hegemon-tema")==="light")document.documentElement.dataset.theme="light"}}catch(e){{}}{betik}</script>
{f'<script type="application/ld+json">{ldm}</script>' if ld else ''}
</head>
<body>
<a class="atla" href="#icerik">İçeriğe geç</a>
<header class="ust"><a class="marka" href="{kok}">HEGEMON</a>
<nav aria-label="Ana menü"><a href="{kok}"{cur('ana')}>Bölümler</a><a href="{kok}dizin/"{cur('dizin')}>Dizin</a><a href="https://www.youtube.com/@Hegemontr" {DIS}>YouTube</a>
<button type="button" id="tema">Açık zemin</button></nav></header>
<main id="icerik">
{govde}
</main>
<footer class="dip"><p><strong>HEGEMON</strong> Yüzeyin altında, kurumun içinde, altyapıda.</p>
<p>Fark ettiğiniz bir hata varsa videonun altına yazın; düzeltmeler sabit yorumda ve açıklamada tarihiyle yer alır.</p>
<p class="dgm">{ABONE}</p></footer>
<script src="{kok}{surum('app.js')}" defer></script>
</body>
</html>
"""
    p = KOK / yol
    p.parent.mkdir(exist_ok=True)
    p.write_text(h, encoding="utf-8", newline="\n")


def ana():
    son, *diger = DB["bolumler"]
    say = {k: sum(r["kat"] == k for r in DB["referanslar"]) for k in KAT}
    g = (f'<section class="acilis"><div class="yazi"><p class="kun"><b class="no">{son["no"]:02d}</b>Son bölüm · {tarih(son["tarih"])}</p>'
         f'<h1>{baslik(son)}</h1><p class="tez">{esc(son["kesit"]["cevap"])}</p>'
         f'<p class="dgm"><a class="dugme" href="{son["id"]}/">Bölüm dosyasını aç</a>{izle(son, "dugme bos")}{ABONE}</p>{ust_atif(son)}</div>'
         f'<div class="foto">{kapak(son, "./", True)}{KESIK}</div></section>'
         f'<section class="bant"><h2>Önceki bölümler</h2><p class="giris">{esc(DB["kanal"]["aciklama"])}</p>'
         f'<div class="kartlar">{"".join(kart(b, "./") for b in diger)}</div></section>'
         '<section class="bant koyu"><h2>Kaynak ve isim dizini</h2><p class="giris">Videolarda geçen kitaplar, kişiler, filmler, arşiv kayıtları ve veriler; her biri videodaki anına bağlı.</p><div class="katlar">'
         + "".join(f'<a href="dizin/?kat={k}"><b>{say[k]}</b>{esc(a)}</a>' for k, a in KAT.items()) + "</div></section>" + atiflar(kapak_g()))
    # Eski adresler (?bolum=..., ?dizin&...) yeni sayfalara gider.
    eski = ('var q=new URLSearchParams(location.search),b=q.get("bolum");if(b&&/^[a-z0-9-]+$/.test(b))location.replace(b+"/"+location.hash);'
            'else if(q.has("dizin")){q.delete("dizin");location.replace("dizin/?"+q)}')
    sayfa("index.html", "HEGEMON · Bölüm dosyaları ve kaynak dizini",
          "Hegemon bölümlerinin özetleri, tezleri, zaman damgaları ve videolarda geçen bütün kitaplar, isimler, filmler, arşiv kayıtları ve veriler.", g, "ana", betik=eski)


def bolum(b):
    k, kok = b["kesit"], "../"
    refs = [r for r in DB["referanslar"] if any(x["id"] == b["id"] for x in r["bolumler"])]

    def ilk(r):
        return min([sn(x["t"]) for x in r["bolumler"] if x["id"] == b["id"] and x.get("t")] or [10 ** 9])

    def li(t, m):
        return f'<li><a{git(b, t)}><span>{t}</span>{esc(m)}</a></li>'

    g = (f'<section class="acilis"><div class="yazi"><p class="kun"><b class="no">{b["no"]:02d}</b>{tarih(b["tarih"])} · {b["sure"]}</p>'
         f'<h1>{baslik(b)}</h1><p class="oz">{esc(b["ozet"])}</p>'
         f'<p class="dgm">{izle(b, "dugme")}<a class="dugme bos" href="#kaynakca">Tam kaynakça</a>{ABONE}</p>{ust_atif(b)}</div>'
         f'<div class="foto">{oynatici(b, kok)}{KESIK}</div></section>'
         '<nav class="ara-nav" aria-label="Bu sayfada"><a href="#tam-kesit">Kesit</a><a href="#zaman">Zaman damgaları</a><a href="#kaynaklar">Geçenler</a><a href="#kaynakca">Kaynakça</a><a href="#gorseller">Görseller</a></nav>'
         '<section class="kesit" id="tam-kesit"><h2 class="gizli">Tam kesit</h2>')
    if k.get("tez"):
        g += f'<p class="anatez">{esc(k["tez"])}</p>'
    if k.get("yuzey"):
        g += "<dl>" + "".join(f'<div class="k{i}"><dt>{a}</dt><dd>{esc(k[x])}</dd></div>' for i, (x, a) in enumerate(
            (("yuzey", "Yüzey"), ("kurum", "Kurum"), ("altyapi", "Altyapı")), 1)) + "</dl>"
    g += f'<div class="cevap"><p>{esc(k["cevap"])}</p>' + (f'<p class="soru">Açık soru: {esc(k["soru"])}</p>' if k.get("soru") else "") + "</div></section>"
    if b.get("itiraz"):
        g += f'<section class="bant koyu karsi"><p class="etk">Karşı kesit</p><h2>{esc(b["itiraz"]["baslik"])}</h2><p>{esc(b["itiraz"]["metin"])}</p></section>'
    if b.get("senaryolar"):
        g += '<section class="bant"><h2>Olası senaryolar</h2><ol class="sen">' + "".join(f"<li>{esc(s)}</li>" for s in b["senaryolar"]) + "</ol></section>"
    g += '<section class="bant iki" id="zaman"><div><h2>Bölümler</h2><ul class="zmn">' + "".join(li(x["t"], x["baslik"]) for x in b["bolumler"]) + "</ul></div>"
    if b.get("anlar"):
        g += '<div><h2>Önemli anlar</h2><ul class="zmn">' + "".join(li(x["t"], x["metin"]) for x in b["anlar"]) + "</ul></div>"
    g += (f'</section><section class="bant koyu" id="kaynaklar"><h2>Bu bölümde geçenler</h2><p class="giris">{len(refs)} kayıt. '
          'Zaman etiketi videoda o ana gider; başlık varsa kaynağına bağlanır.</p>')
    for kat in ("isim", "medya", "kitap", "arsiv", "turkiye"):
        gr = sorted((r for r in refs if r["kat"] == kat), key=ilk)
        if gr:
            by = kat in ("isim", "medya")
            g += f'<h3 class="gb">{esc(KAT[kat])}<span>{len(gr)}</span></h3><ul class="refler{" portre" if by else ""}">' + "".join(ref(r, kok, b["id"], by) for r in gr) + "</ul>"
    g += '</section><section class="bant" id="kaynakca"><h2>Tam kaynakça</h2><p class="giris">Veriler, kayıtlar, görseller ve müzik.</p>'
    for i, s in enumerate(b["kaynakca"]["bolumler"]):
        g += (f'<details class="kay"{" open" if i == 0 else ""}><summary>{esc(s["baslik"])}<span>{sum(len(x["ogeler"]) for x in s["gruplar"])}</span></summary><div class="ic">'
              + (f'<p>{esc(s["not"])}</p>' if s.get("not") else "")
              + "".join((f'<h3>{esc(x["baslik"])}</h3>' if x["baslik"] else "") + "<ol>" + "".join(f"<li>{temiz(o)}</li>" for o in x["ogeler"]) + "</ol>" for x in s["gruplar"])
              + "</div></details>")
    if b["kaynakca"].get("dipnot"):
        g += f'<p class="alt">{esc(b["kaynakca"]["dipnot"])}</p>'
    g += '</section><section class="bant koyu"><h2>Diğer bölümler</h2><div class="kartlar">' + "".join(kart(x, kok) for x in DB["bolumler"] if x is not b) + "</div></section>"
    g += atiflar([a for a in (resim(r, True, kok)[2] for r in refs) if a] + kapak_g())
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": b["baslik"], "datePublished": b["tarih"], "inLanguage": "tr",
          "image": f"{ADRES}gorsel/og-{b['id']}.jpg", "author": {"@type": "Organization", "name": "HEGEMON", "url": ADRES}}
    acik = b["ozet"] if len(b["ozet"]) < 160 else b["ozet"][:155].rsplit(" ", 1)[0] + "…"
    sayfa(f"{b['id']}/index.html", f"{b['baslik']} · HEGEMON", acik, g, og=b["id"], ld=ld)


def dizin():
    R = sorted(DB["referanslar"], key=lambda r: sirala(r["baslik"]))
    f = ('<fieldset><legend class="gizli">Tür</legend><button type="button" data-kat="" aria-pressed="true">Tümü</button>'
         + "".join(f'<button type="button" data-kat="{k}" aria-pressed="false">{esc(a)}</button>' for k, a in KAT.items()) + "</fieldset>"
         '<label class="sec">Bölüm <select id="b"><option value="">Bütün bölümler</option>'
         + "".join(f'<option value="{b["id"]}">{b["no"]:02d} · {esc(b["baslik"])}</option>' for b in DB["bolumler"]) + "</select></label>")
    g = ('<section class="bant"><h1>Kaynak ve isim dizini</h1><p class="giris">Bütün bölümlerde geçen kitaplar, makaleler, kişiler, filmler, oyunlar, arşiv kayıtları ve veriler. Zaman etiketi videoyu o andan açar.</p>'
         f'<form class="arac" id="arac" role="search"><label for="ara">Dizinde ara</label><input id="ara" type="search" placeholder="Hayek, Sulukule, Tetris…" autocomplete="off">{f}</form>'
         f'<p class="kun" id="say" aria-live="polite">{len(R)} kayıt</p><ul class="refler" id="liste">' + "".join(ref(r, "../") for r in R)
         + '</ul><p class="dgm"><button type="button" class="dugme bos" id="daha" hidden>Daha fazla göster</button></p><p id="yok" hidden>Bu aramaya uyan kayıt yok.</p></section>' + atiflar([a for a in (resim(r, False, "../")[2] for r in R) if a]))
    sayfa("dizin/index.html", "Kaynak ve isim dizini · HEGEMON",
          "Hegemon videolarında geçen bütün kitaplar, kişiler, filmler, arşiv kayıtları ve veriler; her biri videodaki anına bağlı.", g, "dizin")


def derle():
    ana()
    dizin()
    for b in DB["bolumler"]:
        bolum(b)
    sayfa("404.html", "Sayfa bulunamadı · HEGEMON", "Aradığınız sayfa bulunamadı.",
          '<section class="bant"><h1>Bu sayfa bulunamadı</h1><p class="giris">Adres değişmiş ya da sayfa henüz yayımlanmamış olabilir.</p>'
          '<p class="dgm"><a class="dugme" href="/Hegemon/">Bütün bölümler</a><a class="dugme bos" href="/Hegemon/dizin/">Dizin</a></p></section>', noindex=True)
    yollar = ["", "dizin/"] + [b["id"] + "/" for b in DB["bolumler"]]
    (KOK / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + "".join(f"<url><loc>{ADRES}{y}</loc></url>\n" for y in yollar) + "</urlset>\n", encoding="utf-8", newline="\n")
    n = sum(bool(gorsel_kaydi(r)) for r in DB["referanslar"])
    print(f"Derlendi: {len(DB['bolumler'])} bölüm, {len(DB['referanslar'])} kayıt ({n} fotoğraflı, {len(DB['referanslar']) - n} yazı kartlı)")


if __name__ == "__main__":
    derle()
