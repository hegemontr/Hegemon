"""Hegemon sitesine yeni bölüm ekler.

Kullanım:
  python yeni_bolum_ekle.py --sablon yeni_bolum.json
      Doldurulacak boş bir şablon yazar.

  python yeni_bolum_ekle.py yeni_bolum.json [--srt EP06_tr.srt] [--kaynakca KAYNAKCA_EP06.html]
      Şablondaki bölümü data.json'a ekler, kısa link klasörünü (<id>/index.html) açar.
      --srt verilirse "t" alanı "?anahtar kelime" biçimindeki her zaman, altyazıda o
      kelimenin geçtiği ilk satırın saniyesiyle doldurulur.
      --kaynakca verilirse açıklamadaki kaynakça HTML'i bölümün "kaynakca" alanına aktarılır.

Aynı başlıklı bir referans dizinde zaten varsa yenisi açılmaz; yalnızca bu bölüm eklenir.
Ekledikten sonra: git add -A && git commit -m "Bölüm ekle" && git push
"""
import argparse, html, json, re, sys
from pathlib import Path

KOK = Path(__file__).resolve().parent
VERI = KOK / "data.json"
KATEGORILER = {"kitap", "isim", "medya", "arsiv", "turkiye"}

SABLON = {
    "bolum": {
        "id": "kisa-link-adi",
        "no": 6,
        "baslik": "Bölüm başlığı",
        "tarih": "2026-12-20",
        "sure": "25:00",
        "youtube": "VIDEO_ID",
        "ozet": "Bir paragraf özet.",
        "kesit": {
            "yuzey": "Yüzeyde görünen.",
            "kurum": "Kurumda bulunan.",
            "altyapi": "Altyapıdaki.",
            "cevap": "Baştaki soruya tek cümlelik cevap.",
            "soru": "Açık kalan soru."
        },
        "itiraz": {"baslik": "En güçlü itiraz: ...", "metin": "İtiraz ve sınanması."},
        "senaryolar": [],
        "bolumler": [{"t": "0:00", "baslik": "Giriş"}],
        "anlar": [{"t": "?anahtar kelime", "metin": "Önemli an."}],
        "kaynakca": {"bolumler": [], "dipnot": ""}
    },
    "referanslar": [
        {"kat": "kitap", "baslik": "Eser adı", "alt": "Yazar · Yayınevi, yıl",
         "aciklama": "Bölümdeki rolü.", "t": "?anahtar kelime", "link": "", "etiket": ""}
    ]
}


def low(s):
    return s.replace("İ", "i").replace("I", "ı").lower()


def srt_oku(yol):
    t = Path(yol).read_text(encoding="utf-8-sig")
    out = []
    for b in re.split(r"\n\s*\n", t.strip()):
        L = b.strip().splitlines()
        if len(L) < 3:
            continue
        m = re.match(r"(\d+):(\d+):(\d+)", L[1])
        if m:
            out.append((int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]), " ".join(L[2:])))
    return out


def zaman(t, cues):
    t = str(t).strip()
    if re.fullmatch(r"\d+:\d\d(:\d\d)?", t):
        return t
    if t.startswith("?"):
        if not cues:
            sys.exit(f"'{t}' için --srt gerekli.")
        k = low(t[1:])
        for i, (s, txt) in enumerate(cues):
            yan = txt + " " + (cues[i + 1][1] if i + 1 < len(cues) else "")
            if k in low(txt) or k in low(yan):
                return f"{s // 60}:{s % 60:02d}" if s < 3600 else f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}"
        sys.exit(f"Altyazıda bulunamadı: {t[1:]}")
    sys.exit(f"Geçersiz zaman: {t}")


def kaynakca_oku(yol):
    t = Path(yol).read_text(encoding="utf-8")
    temiz = lambda s: re.sub(r"\s+", " ", s).strip()
    secs = []
    for m in re.finditer(r'<section id="([^"]+)">(.*?)</section>', t, re.S):
        body = m[2]
        h2 = re.search(r"<h2>(.*?)</h2>", body, re.S)
        if not h2:
            continue
        baslik = temiz(html.unescape(re.sub("<.*?>", "", re.sub(r"<span>.*?</span>", "", h2[1]))))
        pn = re.search(r'<p class="n">(.*?)</p>', body, re.S)
        gruplar, cur = [], {"baslik": "", "ogeler": []}
        for tok in re.finditer(r"<h3>(.*?)</h3>|<li>(.*?)</li>", body, re.S):
            if tok[1] is not None:
                if cur["ogeler"] or cur["baslik"]:
                    gruplar.append(cur)
                cur = {"baslik": temiz(html.unescape(re.sub("<.*?>", "", tok[1]))), "ogeler": []}
            else:
                cur["ogeler"].append(temiz(tok[2]))
        gruplar.append(cur)
        secs.append({"id": m[1], "baslik": baslik,
                     "not": temiz(html.unescape(re.sub("<.*?>", "", pn[1]))) if pn else "", "gruplar": gruplar})
    foot = re.search(r"<footer>(.*?)</footer>", t, re.S)
    return {"bolumler": secs, "dipnot": temiz(html.unescape(re.sub("<.*?>", "", foot[1]))) if foot else ""}


def yonlendirme(ep):
    d = KOK / ep["id"]
    d.mkdir(exist_ok=True)
    b = html.escape(ep["baslik"])
    u = f"../?bolum={ep['id']}"
    (d / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{b} · HEGEMON</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{u}">
<meta http-equiv="refresh" content="0; url={u}">
<script>location.replace("{u}" + location.hash);</script>
</head>
<body>
<p><a href="{u}">{b} · bölüm dosyasını açın</a></p>
</body>
</html>
""", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="Hegemon sitesine yeni bölüm ekler.")
    ap.add_argument("dosya", nargs="?", help="Doldurulmuş bölüm JSON dosyası")
    ap.add_argument("--sablon", metavar="YOL", help="Boş şablonu bu yola yaz")
    ap.add_argument("--srt", help="Bölümün Türkçe altyazısı (anahtar kelimeyle zaman bulmak için)")
    ap.add_argument("--kaynakca", help="Bölümün kaynakça HTML dosyası")
    ap.add_argument("--guncelle", action="store_true", help="Aynı id'li bölüm varsa üzerine yaz")
    a = ap.parse_args()

    if a.sablon:
        Path(a.sablon).write_text(json.dumps(SABLON, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Şablon yazıldı: {a.sablon}")
        return
    if not a.dosya:
        ap.print_help()
        return

    veri = json.loads(VERI.read_text(encoding="utf-8"))
    girdi = json.loads(Path(a.dosya).read_text(encoding="utf-8"))
    ep, refs = girdi["bolum"], girdi.get("referanslar", [])
    cues = srt_oku(a.srt) if a.srt else None

    if not re.fullmatch(r"[a-z0-9-]+", ep["id"]):
        sys.exit("id yalnız küçük harf, rakam ve tire içermeli (ör. sovyet-interneti).")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", ep["tarih"]):
        sys.exit("tarih YYYY-AA-GG biçiminde olmalı.")
    var = [e for e in veri["bolumler"] if e["id"] == ep["id"]]
    if var and not a.guncelle:
        sys.exit(f"'{ep['id']}' zaten var. Üzerine yazmak için --guncelle ekleyin.")
    if var:
        veri["bolumler"] = [e for e in veri["bolumler"] if e["id"] != ep["id"]]
        for r in veri["referanslar"]:
            r["bolumler"] = [b for b in r["bolumler"] if b["id"] != ep["id"]]
        veri["referanslar"] = [r for r in veri["referanslar"] if r["bolumler"]]

    ep["bolumler"] = [{"t": zaman(b["t"], cues), "baslik": b["baslik"]} for b in ep["bolumler"]]
    ep["anlar"] = [{"t": zaman(x["t"], cues), "metin": x["metin"]} for x in ep.get("anlar", [])]
    if a.kaynakca:
        ep["kaynakca"] = kaynakca_oku(a.kaynakca)
    ep.setdefault("kaynakca", {"bolumler": [], "dipnot": ""})
    veri["bolumler"].append(ep)
    veri["bolumler"].sort(key=lambda e: e["tarih"], reverse=True)

    mevcut = {low(r["baslik"]): r for r in veri["referanslar"]}
    yeni = birlesen = 0
    for r in refs:
        if r["kat"] not in KATEGORILER:
            sys.exit(f"Geçersiz kategori '{r['kat']}' ({r['baslik']}). Seçenekler: {', '.join(sorted(KATEGORILER))}")
        zamanlar = r.get("t") or "0:00"
        zamanlar = zamanlar if isinstance(zamanlar, list) else [zamanlar]
        yer = [{"id": ep["id"], "t": zaman(t, cues)} for t in zamanlar]
        if low(r["baslik"]) in mevcut:
            mevcut[low(r["baslik"])]["bolumler"].extend(yer)
            birlesen += 1
            continue
        kayit = {"kat": r["kat"], "baslik": r["baslik"], "alt": r.get("alt", ""), "aciklama": r.get("aciklama", ""), "bolumler": yer}
        if r.get("link"):
            kayit["link"] = r["link"]
        if r.get("etiket"):
            kayit["etiket"] = r["etiket"]
        veri["referanslar"].append(kayit)
        mevcut[low(r["baslik"])] = kayit
        yeni += 1

    for i, r in enumerate(veri["referanslar"]):
        r["id"] = f"r{i + 1:03d}"
    VERI.write_text(json.dumps(veri, ensure_ascii=False, indent=1), encoding="utf-8")
    yonlendirme(ep)
    print(f"Eklendi: {ep['baslik']} · {len(ep['bolumler'])} zaman damgası · {yeni} yeni referans, {birlesen} mevcut referansa bağlandı.")
    print(f"Kısa link: https://hegemontr.github.io/Hegemon/{ep['id']}/")


if __name__ == "__main__":
    main()
