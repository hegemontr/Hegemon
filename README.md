# HEGEMON · Bölüm Dosyaları ve Referans Dizini

Canlı adres: https://hegemontr.github.io/Hegemon/

Saf HTML + CSS + JavaScript; dış kütüphane, yazı tipi servisi ya da izleme kodu yok. GitHub Pages `main` dalının kökünden yayınlanır.

## Dosyalar
- `index.html`, `style.css`, `app.js`: Site. İki görünüm: **Bölüm Dosyaları** (ana sayfa ve `?bolum=<id>`) ve **Referans Dizini** (`?dizin`).
- `data.json`: Tek kaynak. Bütün bölümler (özet, Tam Kesit, itiraz, zaman damgaları, tam kaynakça) ve bütün referanslar (kategori, künye, açıklama, geçtiği bölüm ve saniye).
- `sovyet-interneti/`, `kira-neden-dusmuyor/`, `cyberpunk-teknofeodalizm/`, `yeni-yalta/`: YouTube açıklamaları için kısa link yönlendirmeleri.
- `yeni_bolum_ekle.py`: Yeni bölüm ekleme aracı.

## Yeni bölüm eklemek
```
python yeni_bolum_ekle.py --sablon yeni_bolum.json
# yeni_bolum.json dosyasını doldur
python yeni_bolum_ekle.py yeni_bolum.json --srt EP06_tr.srt --kaynakca KAYNAKCA_EP06.html
git add -A
git commit -m "Bölüm 06"
git push
```
Zaman alanına `"?Hayek'ten"` gibi soru işaretiyle başlayan bir anahtar kelime yazılırsa, araç altyazıda o kelimenin geçtiği ilk satırın zamanını kendisi bulur.

Referans kategorileri: `kitap` (Kitap & Makale), `isim` (İsimler), `medya` (Film & Oyun), `arsiv` (Arşiv, Ses & Veri), `turkiye` (Türkiye Kesiti).

## Yerelde denemek
```
python -m http.server 8000
```
Sonra http://localhost:8000/ adresini açın.
