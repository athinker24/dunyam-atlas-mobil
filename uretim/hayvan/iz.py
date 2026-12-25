"""Hayvan yerlerinin hesaplandığı atlasın parmak izi (25 Aralık).

Türlerin yeri öbür repoda (goc-ve-evrim-simulasyonu) bu atlasın iklimi, biyomu ve arazisinden hesaplanır; atlas değişince
kendiliğinden yenilenmez. İz, yerler alınırken yazılır (tur_al.py -> tur/turler.json -> data/tur.json). Uygulama aynı izi
açık olan atlastan hesaplar (hayvan.js `iz`); tutmuyorsa hayvan ekranlarında "yerler eski" yazar. İki kod AYNI kalmalı.

    python uretim/hayvan/iz.py        # bugünkü iz ile hayvanlarınki; tutmuyorsa çıkış kodu 1

İz: yükseklik, aylık sıcaklık ve yağış (atlas.json) ile biyom payları (bitki.json); FNV-1a, 32 bit. Kıyı ve doku çizimi,
renkler, üretim saati girmez.
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak"))
import yollar as _Y  # noqa: E402

TURLER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tur", "turler.json")


def iz():
    ac = lambda ad: json.load(open(os.path.join(_Y.DATA, ad), encoding="utf-8"))
    g = ac("atlas.json")["data"]["regions"]["global"]; b = ac("bitki.json")["biyomlar"]
    m = "".join("%d,%d,%s;" % (round(a["lo"] * 100), round(a["hi"] * 100), a["data"]) for a in (g["elev"], g["aylik"]["T"], g["aylik"]["P"]))
    m += "".join("%s:%d;" % (k, round(b[k]["pay"] * 1e4)) for k in sorted(b, key=int))
    h = 0x811C9DC5
    for c in m.encode("ascii"):
        h = (h ^ c) * 0x01000193 & 0xFFFFFFFF
    return "%08x" % h


if __name__ == "__main__":
    a, b = iz(), json.load(open(TURLER, encoding="utf-8")).get("iz")
    print("atlas", a, "| hayvanların yeri", b, "| " + ("güncel" if a == b else "ESKİ: tür reposundaki hesap yeniden koşulmalı (README)"))
    sys.exit(a != b)
