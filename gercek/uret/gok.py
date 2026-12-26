# -*- coding: utf-8 -*-
"""Gerçek Dünya atlası: "Buradan bak" ekranının (gercek/bak.js) göğü ve saati.

Çıktı:
  veri/gok.json   çıplak gözle görülen yıldızlar (kadir <= 5), parlakların adları, takımyıldız çizgileri ve Türkçe adları
  veri/saat.png   0,1 derecelik ızgarada saat dilimi numarası (8 bit gri; denizde boylama göre Etc/GMT)
  veri/saat.json  numaraya karşılık gelen IANA adı (telefonda Intl yaz saatini kendisi hesaplar)

Ham veri gercek/_ham/gok/ (izlenmez):
  hygdata_v41.csv            github.com/astronexus/HYG-Database (CC BY-SA 4.0)
  constellations.json, constellations.lines.json   github.com/ofrohn/d3-celestial data/ (BSD 3)
Saat dilimleri `pip install timezonefinder` (sınırlar timezone-boundary-builder, © OpenStreetMap katkıcıları, ODbL).
2026-2028'de saati hep aynı olan dilimler tek numarada birleşir; daha eski tarihlerin saat kuralları bu yüzden kaymış olabilir.

    python3 gercek/uret/gok.py
"""
import csv
import datetime as dt
import json
import os
from zoneinfo import ZoneInfo

import numpy as np
from PIL import Image

from ortak import HAM, VERI

G = os.path.join(HAM, "gok")
AD = {"Polaris": "Kutup Yıldızı", "Rigil Kentaurus": "Alfa Centauri"}
EN_SONUK, AD_SINIR = 5.0, 1.8


def yildizlar():
    L, ad = [], []
    with open(os.path.join(G, "hygdata_v41.csv"), encoding="utf-8") as f:
        for s in csv.DictReader(f):
            if s["proper"] == "Sol" or not s["mag"] or float(s["mag"]) > EN_SONUK:
                continue
            m = float(s["mag"])
            L.append((m, round(float(s["ra"]) * 15, 3), round(float(s["dec"]), 3), round(float(s["ci"] or 0.6), 2), s["proper"]))
    L.sort()
    for i, q in enumerate(L):
        if q[4] and (q[0] <= AD_SINIR or q[4] == "Polaris"):
            ad.append([i, AD.get(q[4], q[4])])
    return [x for q in L for x in (q[1], q[2], round(q[0], 2), q[3])], ad


def takim():
    ad = {f["id"]: f for f in json.load(open(os.path.join(G, "constellations.json"), encoding="utf-8"))["features"]}
    O = []
    for f in json.load(open(os.path.join(G, "constellations.lines.json"), encoding="utf-8"))["features"]:
        a = ad.get(f["id"])
        c = a["geometry"]["coordinates"] if a else None
        O.append({"ad": (a["properties"].get("tr") or a["properties"]["la"]).replace("\u2005", " "), "yer": [round(c[0] % 360, 2), round(c[1], 2)], "sira": int(a["properties"]["rank"]),
                  "c": [[round(v, 2) for p in l for v in (p[0] % 360, p[1])] for l in f["geometry"]["coordinates"]]})
    return O


def saatler():
    from timezonefinder import TimezoneFinder
    t = TimezoneFinder()
    gun = [dt.datetime(2026, 1, 1, h, tzinfo=dt.timezone.utc) + dt.timedelta(days=d) for d in range(3 * 365) for h in (0, 12)]
    no, imza, adlar, gri = {}, {}, [], np.zeros((1800, 3600), np.uint8)
    for j in range(1800):
        for i in range(3600):
            a = t.timezone_at(lng=-179.95 + i * .1, lat=89.95 - j * .1)
            if a not in no:
                k = tuple(g.astimezone(ZoneInfo(a)).utcoffset().total_seconds() for g in gun)
                if k not in imza:
                    imza[k] = len(adlar)
                    adlar.append(a)
                no[a] = imza[k]
            gri[j, i] = no[a]
    assert len(adlar) < 256
    return gri, adlar


if __name__ == "__main__":
    y, ad = yildizlar()
    json.dump({"yildiz": y, "ad": ad, "takim": takim()}, open(os.path.join(VERI, "gok.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    gri, adlar = saatler()
    Image.fromarray(gri).save(os.path.join(VERI, "saat.png"), optimize=True)
    json.dump(adlar, open(os.path.join(VERI, "saat.json"), "w", encoding="utf-8"), separators=(",", ":"))
    print(len(y) // 4, "yıldız", ad[:60], len(adlar), "saat kuralı", [os.path.getsize(os.path.join(VERI, a)) // 1024 for a in ("gok.json", "saat.png", "saat.json")], "KB")
