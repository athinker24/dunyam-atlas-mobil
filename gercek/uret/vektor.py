# -*- coding: utf-8 -*-
"""Çizgi ve çokgen katmanları, Natural Earth 1:10 milyon (kamu malı).

    python gercek/uret/vektor.py

  su.json      nehirler (ne_10m_rivers_lake_centerlines: ad, kademe = scalerank)
               ve göller (ne_10m_lakes: ad, kademe)
  buz.json     buzullar (ne_10m_glaciated_areas) ve Antarktika buz sahanlıkları
  sinir.json   ülke sınırları: kara sınırı çizgileri (ne_10m_admin_0_boundary_lines_land),
               t = 1 tartışmalı (…_disputed_areas); koordinat 0.001°, "olcek": 1000
Koordinatlar 0.01 dereceye yuvarlanır ve fark kodlanır: [x0, y0, dx1, dy1, ...]
(tamsayı, 0.01°). Çizgiler 0.01°'lik Douglas-Peucker ile seyreltilir.
"""
import io
import json
import os
import sys
import zipfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O  # noqa: E402


def oku(zipad):
    import shapefile
    z = zipfile.ZipFile(os.path.join(O.HAM, zipad))
    ad = [n for n in z.namelist() if n.endswith(".shp")][0][:-4]
    r = shapefile.Reader(shp=io.BytesIO(z.read(ad + ".shp")), dbf=io.BytesIO(z.read(ad + ".dbf")),
                         shx=io.BytesIO(z.read(ad + ".shx")), encoding="utf-8", encodingErrors="replace")
    alan = [f[0] for f in r.fields[1:]]
    for s in r.iterShapeRecords():
        rec = dict(zip(alan, s.record))
        pts = s.shape.points
        parts = list(s.shape.parts) + [len(pts)]
        yield rec, [pts[parts[i]:parts[i + 1]] for i in range(len(parts) - 1)]


def dp(a, eps):
    """Douglas-Peucker (yinelemeli değil, yığınla)."""
    if len(a) < 3:
        return a
    keep = np.zeros(len(a), bool); keep[0] = keep[-1] = True
    st = [(0, len(a) - 1)]
    while st:
        i, j = st.pop()
        if j <= i + 1:
            continue
        p, q = a[i], a[j]
        d = q - p
        n = np.hypot(*d)
        seg = a[i + 1:j]
        if n == 0:
            dist = np.hypot(*(seg - p).T)
        else:
            dist = np.abs(d[0] * (seg[:, 1] - p[1]) - d[1] * (seg[:, 0] - p[0])) / n
        k = int(np.argmax(dist))
        if dist[k] > eps:
            m = i + 1 + k
            keep[m] = True
            st += [(i, m), (m, j)]
    return a[keep]


def kodla(h, eps=0.01, olcek=100):
    a = dp(np.asarray(h, float), eps)
    q = np.round(a * olcek).astype(np.int64)
    if len(q) < 2:
        return None
    d = np.vstack([q[:1], np.diff(q, axis=0)])
    d = d[(d != 0).any(1) | (np.arange(len(d)) == 0)]
    return d.ravel().tolist()


def ad_al(rec):
    for k in ("name_tr", "NAME_TR", "name", "NAME", "name_en", "NAME_EN"):
        if rec.get(k):
            return str(rec[k]).strip()
    return ""


def main():
    nehir = []
    for rec, hs in oku("ne_10m_rivers_lake_centerlines.zip"):
        if str(rec.get("featurecla", "")).startswith("Lake Centerline"):
            continue
        k = int(rec.get("scalerank") or 10)
        for h in hs:
            c = kodla(h, 0.008)
            if c:
                nehir.append({"a": ad_al(rec), "k": k, "p": c})
    gol = []
    for rec, hs in oku("ne_10m_lakes.zip"):
        k = int(rec.get("scalerank") or 10)
        for h in hs:
            c = kodla(h, 0.008)
            if c:
                gol.append({"a": ad_al(rec), "k": k, "p": c})
    buz = []
    for zad in ("ne_10m_glaciated_areas.zip", "ne_10m_antarctic_ice_shelves_polys.zip"):
        for rec, hs in oku(zad):
            for h in hs:
                c = kodla(h, 0.01)
                if c:
                    buz.append({"a": ad_al(rec), "s": 1 if "shelves" in zad else 0, "p": c})
    # ülke sınırları: yalnız kara sınırı çizgileri (kıyı çizgisi değil), 0.001° ve 0.002° seyreltme;
    # tartışmalı sınırlar ayrı (kesik çizilir)
    sinir = []
    for zad, t in (("ne_10m_admin_0_boundary_lines_land.zip", 0), ("ne_10m_admin_0_boundary_lines_disputed_areas.zip", 1)):
        for rec, hs in oku(zad):
            for h in hs:
                c = kodla(h, 0.002, 1000)
                if c:
                    sinir.append({"a": ad_al(rec), "t": t, "p": c})
    for ad, v in (("su", {"nehirler": nehir, "goller": gol}), ("buz", {"buz": buz}), ("sinir", {"olcek": 1000, "sinir": sinir})):
        yol = os.path.join(O.VERI, ad + ".json")
        with open(yol, "w", encoding="utf-8") as f:
            json.dump(v, f, ensure_ascii=False, separators=(",", ":"))
        print(ad, os.path.getsize(yol) // 1024, "KB")
    print("nehir", len(nehir), "göl", len(gol), "buz", len(buz), "sınır", len(sinir))


if __name__ == "__main__":
    main()
