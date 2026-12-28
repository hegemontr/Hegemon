# HEGEMON · Bölüm dosyaları ve kaynak dizini

Canlı adres: https://hegemontr.github.io/Hegemon/

Durağan HTML + CSS ve küçük bir betik; dış kütüphane, yazı tipi servisi ya da izleme kodu yok. YouTube oynatıcısı (youtube-nocookie.com) yalnız bölüm kapağına tıklanınca yüklenir. GitHub Pages `main` dalının kökünden yayınlanır.

## Dosyalar
- `data.json`: Bölümler ve bütün referanslar (içeriğin tek kaynağı).
- `gorseller.json`: Görseller. `kayit` (referans başlığı → görsel ve açıklaması), `bolum` (bölüm kapağı), `gorsel` (dosya, yazar, lisans, kaynak adresi). Lisans kaydı budur; sayfalardaki atıf listesi buradan üretilir.
- `gorsel/`: Küçültülmüş görseller. Yalnız kamu malı, CC0, CC BY ve CC BY-SA. Film karesi, telifli afiş, kitap kapağı ve yapay zekâ görseli yok.
- Boylar: kayıt görselleri 4:5 kırpılır; `-k` 156 px, `-k2` 312 px, eksiz dosya yalnız isim ve yapım kartlarında (560 px). Bölüm kapakları `-k` 640, `-o` 960, eksiz 1280 px. Tarayıcı ekrana uygun olanı `srcset` ile seçer.
- `yazi/`: Yerel yazı tipleri (SIL OFL; lisans metinleri aynı klasörde).
- `derle.py`: `data.json` ve `gorseller.json`'dan bütün sayfaları üretir.
- `kapak_al.py`: Yayındaki videonun kapağını YouTube'dan alır, sayfaya ve paylaşım görseline koyar, siteyi derler: `python kapak_al.py <bölüm id>` (Pillow gerekir).
- `gorsel_og.py`: Paylaşım görsellerini üretir (Pillow gerekir).
- `yeni_bolum_ekle.py`: Yeni bölüm ekler ve siteyi yeniden derler.

Bölüm adresleri (`/hegemonya/` gibi) YouTube açıklamalarında kullanılır; değiştirilmez. Eski `?bolum=` ve `?dizin` adresleri yeni sayfalara yönlenir.

## Yeni bölüm eklemek
```
python yeni_bolum_ekle.py --sablon yeni_bolum.json
# yeni_bolum.json dosyasını doldur
python yeni_bolum_ekle.py yeni_bolum.json --srt EP07_tr.srt --kaynakca KAYNAKCA_EP07.html
python gorsel_og.py <yazı tipi klasörü>
git add -A
git commit -m "Bölüm 07"
git push
```
Zaman alanına `"?Hayek'ten"` gibi soru işaretiyle başlayan bir anahtar kelime yazılırsa, araç altyazıda o kelimenin geçtiği ilk satırın zamanını kendisi bulur.

Referans kategorileri: `kitap`, `isim`, `medya`, `arsiv`, `turkiye`.

## Yerelde denemek
```
python derle.py
python -m http.server 8000
```
