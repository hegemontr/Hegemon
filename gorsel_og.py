"""Paylaşım görselleri: gorsel/og-*.jpg (1200x630). Pillow gerekir.

  python gorsel_og.py <BarlowCondensed-SemiBold.ttf ve BebasNeue-Regular.ttf klasörü>
"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

K = Path(__file__).resolve().parent
F = Path(sys.argv[1])
D = json.loads((K / "data.json").read_text(encoding="utf-8"))["bolumler"]


def barlow(n):
    return ImageFont.truetype(str(F / "BarlowCondensed-SemiBold.ttf"), n)


def ciz(ad, foto, alt, baslik):
    im = Image.new("RGB", (1200, 630), "#252e36")
    p = ImageOps.fit(Image.open(foto).convert("RGB"), (560, 630), centering=(.5, .2))
    m = Image.new("L", (560, 630), 0)
    ImageDraw.Draw(m).polygon([(100, 0), (560, 0), (560, 630), (0, 630)], fill=255)
    im.paste(p, (640, 0), m)
    d = ImageDraw.Draw(im)
    d.line([(742, -5), (638, 635)], fill="#f5f2ec", width=16)
    d.line([(742, -5), (638, 635)], fill="#d92b2b", width=10)
    n = 76
    while True:
        f, L = barlow(n), [""]
        for w in baslik.split():
            if d.textlength((L[-1] + " " + w).strip(), font=f) > 555:
                L.append(w)
            else:
                L[-1] = (L[-1] + " " + w).strip()
        if len(L) * n * 1.08 < 380:
            break
        n -= 4
    d.text((60, 48), "HEGEMON", font=ImageFont.truetype(str(F / "BebasNeue-Regular.ttf"), 52), fill="#f5f2ec")
    d.text((60, 552), alt, font=barlow(32), fill="#e5d3b3")
    for i, s in enumerate(L):
        d.text((60, 135 + i * n * 1.08), s, font=f, fill="#f5f2ec")
    im.save(K / f"gorsel/og-{ad}.jpg", quality=82, optimize=True)


G = json.loads((K / "gorseller.json").read_text(encoding="utf-8"))["bolum"]
for e in D:
    if not G[e["id"]].get("g"):  # video kapağı varsa paylaşım görseli odur (kapak_al.py yazar)
        continue
    ciz(e["id"], K / f"gorsel/kapak-{e['id']}.webp", f"Bölüm {e['no']:02d}", e["baslik"])
ciz("ana", K / "gorsel/ana-yalta.webp", "Özetler, tezler, kaynaklar", "Bölüm dosyaları ve kaynak dizini")
