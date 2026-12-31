"""Panoramanın uzak çevresi: Gaea karesinin dışında kalan ufuk, atlasın kendi arazisi ve bitkisi (yeni ayrıntı uydurulmaz).

    python3 uretim/arazi/cevre.py kaynak_sirasi        (önce renk.py; <yer>/blender/renk.jpg'den sınıf renklerini okur)

Yazdığı: <yer>/blender/cevre_yukseklik.png (16 bit, 0-6500 m) ve cevre_renk.jpg; ikisi de KM km'lik kare, kuzey yukarıda.
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BURASI, "..", "ortak"))
import yollar as _Y  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
KM, N, UST, KM_DERECE = 360, 1800, 6500, 111.2
SINIF = ((1, 2, 4, 5, 6, 7, 8), (11,), (12,), (13, 14), (15,))     # orman, otlak, tundra, yarı çöl, kar (paket.py ile aynı)


def main(kod):
    with open(os.path.join(BURASI, "yerler.json"), encoding="utf-8") as f:
        yer = json.load(f)[kod]
    hedef = os.path.join(BURASI, kod, "blender")
    lo0, la0, cos = yer["lon"], yer["lat"], np.cos(np.radians(yer["lat"]))

    def kare(km, n):
        u = (np.arange(n) + .5) * km / n - km / 2
        return np.meshgrid(lo0 + u / KM_DERECE / cos, la0 - u / KM_DERECE)

    lon, lat = kare(KM, N)
    with open(os.path.join(_Y.GIRDI, "tektonik", "kayit.json"), encoding="utf-8") as f:
        k = json.load(f)
    e = k["egri_16k"]
    X, Y = ((lon + 180) / 360 * 4096 - k["ox"]) / k["sx"] - .5, ((90 - lat) / 180 * 2048 - k["oy"]) / k["sy"] - .5
    x0, y0 = int(X.min()) - 12, int(Y.min()) - 12
    g = np.asarray(Image.open(os.path.join(_Y.GIRDI, "dunyam_ana_16k.png")).crop((x0, y0, int(X.max()) + 13, int(Y.max()) + 13))).astype(np.float64)
    m = e["ust_m"] * (np.clip(g - e["deniz"], 0, None) / (e["ust_gri"] - e["deniz"])) ** e["us"]
    z = np.clip(nd.map_coordinates(nd.median_filter(m, 3), [Y - y0, X - x0], order=3, mode="nearest"), 0, UST)
    Image.fromarray(np.round(z / UST * 65535).astype(np.uint16)).save(os.path.join(hedef, "cevre_yukseklik.png"))

    def ac(ad):
        with open(os.path.join(_Y.DATA, ad + ".json"), encoding="utf-8") as f:
            return Image.open(os.path.join(_Y.DATA, ad + ".png")), json.load(f)["kesit"]

    def ornek(a, B, lon, lat):
        h, w = a.shape
        return nd.map_coordinates(a.astype(np.float32), [(B[3] - lat) / (B[3] - B[1]) * h - .5, (lon - B[0]) / (B[2] - B[0]) * w - .5], order=1, mode="nearest")

    b, B = ac("bitki")
    b = np.asarray(b)
    r, Br = ac("gorunum")
    r = np.asarray(r.convert("RGB"))
    renk = np.stack([ornek(r[..., i], Br, lon, lat) for i in range(3)], -1)
    # karenin içindeki sınıf renkleri: çevre, Gaea karesinin renginden kopmasın
    ic = np.asarray(Image.open(os.path.join(hedef, "renk.jpg")).resize((512, 512), Image.BOX)).astype(np.float32)
    li, la = kare(yer["km"], 512)
    pay = np.zeros((N, N), np.float32)
    top = np.zeros((N, N, 3), np.float32)
    for s in SINIF:
        w = ornek(np.isin(b, s), B, li, la) > .9
        if s != (15,) and w.sum() < 50:
            continue
        p = nd.gaussian_filter(ornek(np.isin(b, s), B, lon, lat), 1.2 * N / KM)
        top += p[..., None] * (np.array([238, 241, 245.]) if s == (15,) else np.median(ic[w], 0))      # kar: en sıcak ay 0 °C altında
        pay += p
    renk = np.where(pay[..., None] > .02, top + renk * .85 * np.clip(1 - pay, 0, 1)[..., None], renk * .85)
    renk[z < 1] = (38, 66, 88)
    Image.fromarray(np.clip(renk, 0, 255).astype(np.uint8)).save(os.path.join(hedef, "cevre_renk.jpg"), quality=90)
    print("yükseklik %.0f-%.0f m, sınıflı pay %.2f, deniz %.2f" % (z.min(), z.max(), (pay > .5).mean(), (z < 1).mean()))


if __name__ == "__main__":
    main(sys.argv[1])
