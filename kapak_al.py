"""Yayındaki videonun YouTube kapağını bölümün görseli yapar ve siteyi derler.

  python kapak_al.py dune-mesih            (video kimliği data.json'dan okunur; Pillow gerekir)
  python kapak_al.py dune-mesih "ALT YAZI" (kapakta yazan söz, ekran okuyucu için)
"""
import io, json, sys, urllib.request
from pathlib import Path
from PIL import Image

K = Path(__file__).resolve().parent


def al(bolum, yazi=""):
    b = next(x for x in json.loads((K / "data.json").read_text(encoding="utf-8"))["bolumler"] if x["id"] == bolum)
    u = f"https://i.ytimg.com/vi/{b['youtube']}/maxresdefault.jpg"  # video gizliyse 404 verir
    im = Image.open(io.BytesIO(urllib.request.urlopen(u, timeout=40).read())).convert("RGB")
    if im.size != (1280, 720):
        sys.exit(f"Beklenmeyen kapak boyu: {im.size}")
    im.save(K / f"gorsel/kapak-{bolum}.webp", quality=80, method=6)
    im.resize((960, 540), Image.LANCZOS).save(K / f"gorsel/kapak-{bolum}-o.webp", quality=78, method=6)
    im.resize((640, 360), Image.LANCZOS).save(K / f"gorsel/kapak-{bolum}-k.webp", quality=78, method=6)
    im.resize((1200, 675), Image.LANCZOS).save(K / f"gorsel/og-{bolum}.jpg", quality=84, optimize=True)
    p = K / "gorseller.json"
    g = json.loads(p.read_text(encoding="utf-8"))
    g["bolum"][bolum] = {"alt": f"Video kapağı: {yazi or b['baslik']}", "w": 1280, "h": 720, "video": b["youtube"]}
    p.write_text(json.dumps(g, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    al(*sys.argv[1:3])
    import derle
    derle.derle()
