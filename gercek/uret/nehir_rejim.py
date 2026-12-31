# -*- coding: utf-8 -*-
"""Gerçek nehirlerin aylık akış rejimi (29 Aralık; ulaşım katmanı için: nehir hangi ay tekneye elverir).

    python -I gercek/uret/nehir_rejim.py      # ~2 dk, ~8 GB bellek; çıktı _ham/hydrorivers/rejim50.npz (git'te değil)

HydroRIVERS yalnız yıllık ortalama debi verir. Aylık pay GRUN'dan (Ghiggi, Humphrey, Seneviratne ve Gudmundsson 2019, Earth
System Science Data 11; figshare 9228176, CC BY 4.0): akım ölçümlerine öğretilmiş aylık akış derinliği, 0,5°, 1902-2014.
Her HydroRIVERS parçasının kendi havzası (CATCH_SKM) bulunduğu GRUN hücresinin aylık akışını üretir; akışlar NEXT_DOWN ile
aşağı toplanır. Yol gecikmesi doğrusal hazne (uretim/su/rejim.py gibi), zaman sabiti (ay)
0,1 + boy/8000 km + yukarıdaki göl payına göre 4 aya kadar. Dünyam'daki 0,5 + boy/2000 burada ölçümü bozuyordu: Mekong (Kratie,
Vientiane; 1960-2004) ve Orinoco (Ciudad Bolívar; 1926-2023) aylık paylarında kök ortalama kare hata 0,65, 0,42 ve 0,34'ten 0,21,
0,11 ve 0,26'ya indi (ölçümler Wikipedia'nın Mekong ve Orinoco maddelerindeki istasyon tabloları; yalnız iki havza). Göller Natural Earth'ün doğal gölleri: baraj gölleri sayılmaz,
rejim barajsız nehrinkidir (HydroRIVERS debisi de öyle). Bu yüzden bugünkü ölçümle (örnek Nil, Colorado) uyuşması beklenmez.

Çıktı: parça başına (debisi >= 50 m³/s) lon, lat, Q (yıllık, m³/s), r (12 ay, yıllık ortalamaya oran)
"""
import os
import sys
import time

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O  # noqa: E402
import nehir_debi as ND  # noqa: E402
import vektor as VK  # noqa: E402

ESIK = 50.0


def grun_ay():
    """(12, 360, 720) mm/gün, satır kuzeyden; boş hücre en yakın dolu hücreyle."""
    import netCDF4
    from scipy import ndimage
    d = netCDF4.Dataset(os.path.join(O.HAM, "grun", "GRUN_v1_GSWP3_WGS84_05_1902_2014.nc"))
    R = d["Runoff"]; n = R.shape[0]
    T = np.zeros((12, 360, 720)); S = np.zeros((12, 360, 720))
    for a in range(0, n, 120):
        b = np.ma.filled(R[a:a + 120].astype(np.float32), np.nan)
        for m in range(12):
            k = b[(m - a) % 12::12]
            T[m] += np.nansum(k, 0); S[m] += np.isfinite(k).sum(0)
    A = np.where(S > 0, T / np.maximum(S, 1), np.nan)
    if d["Y"][0] < d["Y"][1]:
        A = A[:, ::-1]
    bos = ~np.isfinite(A).all(0)
    ii, jj = ndimage.distance_transform_edt(bos, return_distances=False, return_indices=True)
    return np.maximum(A[:, ii, jj], 0)


def hazne(Q, tau):
    """Q (12, n), tau (n,) ay: dönemsel kararlı doğrusal hazne (uretim/su/rejim.py hazne, dizi hâli)."""
    a = np.exp(-1.0 / tau); S = Q.mean(0); out = np.zeros_like(Q)
    for _ in range(int(np.ceil(6 * tau.max() / 12)) + 2):
        for m in range(12):
            S = a * S + (1 - a) * Q[m]; out[m] = S
    return out


def main():
    t0 = time.time()
    G = grun_ay(); print("GRUN %.0f s" % (time.time() - t0), flush=True)
    kok = os.path.join(O.HAM, "hydrorivers", "HydroRIVERS_v10_shp", "HydroRIVERS_v10")
    A, n = ND.dbf_oku(kok + ".dbf", ["HYRIV_ID", "NEXT_DOWN", "CATCH_SKM", "UPLAND_SKM", "DIST_UP_KM", "DIS_AV_CMS"])
    shx = np.fromfile(kok + ".shx", dtype=">i4", offset=100).reshape(-1, 2)
    ofs = shx[:, 0].astype(np.int64) * 2 + 8 + 48          # ilk nokta (tek parçalı PolyLine)
    m = np.memmap(kok + ".shp", np.uint8, "r")
    xy = np.empty((n, 2))
    for a in range(0, n, 500000):
        o = ofs[a:a + 500000]
        xy[a:a + 500000] = np.ascontiguousarray(m[o[:, None] + np.arange(16)]).view("<f8")
    print("%d parça %.0f s" % (n, time.time() - t0), flush=True)
    kim = A["HYRIV_ID"].astype(np.int64); asagi = A["NEXT_DOWN"].astype(np.int64)
    sira = np.argsort(kim); yer = np.searchsorted(kim[sira], asagi); yer = np.minimum(yer, n - 1)
    dn = np.where((asagi > 0) & (kim[sira[yer]] == asagi), sira[yer], -1)
    buyuk = A["DIS_AV_CMS"] >= ESIK
    # doğal göller: her gölün alanı içindeki en geniş havzalı parçaya
    F = 60
    im = Image.new("I", (360 * F, 180 * F), 0); dr = ImageDraw.Draw(im); alan = [0.0]
    for rec, halkalar in VK.oku("ne_10m_lakes.zip"):
        if "eservoir" in str(rec.get("featurecla", "")):
            continue
        h = np.asarray(halkalar[0], float)
        x = h[:, 0] * 111.32 * np.cos(np.radians(h[:, 1].mean())); y = h[:, 1] * 111.2
        alan.append(abs(np.sum(x * np.roll(y, -1) - y * np.roll(x, -1))) / 2)
        dr.polygon([((a + 180) * F, (90 - b) * F) for a, b in h], fill=len(alan) - 1)
    L = np.asarray(im)
    gl = L[np.clip(((90 - xy[:, 1]) * F).astype(int), 0, 180 * F - 1), np.clip(((xy[:, 0] + 180) * F).astype(int), 0, 360 * F - 1)]
    gkm = np.zeros(n); ic = np.flatnonzero(gl); o = ic[np.lexsort((-A["UPLAND_SKM"][ic], gl[ic]))]
    ilk = np.r_[True, gl[o][1:] != gl[o][:-1]]; gkm[o[ilk]] = np.asarray(alan)[gl[o[ilk]]]
    print("göl %d, parçaya bağlanan %d" % (len(alan) - 1, ilk.sum()), flush=True)
    # küçük parçayı ilk büyük aşağı parçaya: işaretçi atlama
    hedef = np.where(buyuk, np.arange(n), dn)
    for _ in range(40):
        ok = (hedef >= 0) & ~buyuk[np.maximum(hedef, 0)]
        if not ok.any():
            break
        hedef[ok] = hedef[hedef[ok]]
    B = np.flatnonzero(buyuk); no = np.full(n, -1); no[B] = np.arange(len(B))
    k = np.flatnonzero(hedef >= 0); hb = no[hedef[k]]
    gi = np.clip(((90 - xy[k, 1]) * 2).astype(int), 0, 359); gj = np.clip(((xy[k, 0] + 180) * 2).astype(int), 0, 719)
    ca = A["CATCH_SKM"][k]
    Q = np.stack([np.bincount(hb, weights=ca * G[m_][gi, gj], minlength=len(B)) for m_ in range(12)]) * 1000 / 86400
    gol = np.bincount(hb, weights=gkm[k], minlength=len(B))
    # büyük parçalar arasında yukarıdan aşağı
    # her parçada toplam HydroRIVERS'ın yıllık debisine ölçeklenir: kurak yatakta ve bataklıkta buharlaşan su (Beyaz Nil'in Sudd'u
    # gibi) aşağı taşınmasın; aylık biçim GRUN'dan, yıllık su dengesi HydroRIVERS'tan
    db = np.where(dn[B] >= 0, no[np.maximum(dn[B], 0)], -1); dis = A["DIS_AV_CMS"][B]; ham = np.zeros(len(B))
    for i in np.argsort(A["UPLAND_SKM"][B], kind="stable"):
        ham[i] = Q[:, i].mean()
        if ham[i] > 0:
            Q[:, i] *= dis[i] / ham[i]
        d = db[i]
        if d >= 0:
            Q[:, d] += Q[:, i]; gol[d] += gol[i]
    t = np.clip((gol / np.maximum(A["UPLAND_SKM"][B], 1) - 0.005) / 0.045, 0, 1)
    tau = 0.1 + A["DIST_UP_KM"][B] / 8000.0 + 4 * t * t * (3 - 2 * t)
    ort = np.maximum(ham, 1e-9); ham_ay = Q / np.maximum(Q.mean(0), 1e-9)
    r = hazne(Q, tau); r /= np.maximum(r.mean(0), 1e-9)
    np.savez_compressed(os.path.join(O.HAM, "hydrorivers", "rejim50.npz"), lon=xy[B, 0], lat=xy[B, 1], Q=A["DIS_AV_CMS"][B],
                        r=r.astype(np.float32), ham=ham_ay.astype(np.float32), boy=A["DIST_UP_KM"][B], golpay=(gol / np.maximum(A["UPLAND_SKM"][B], 1)).astype(np.float32), grun=ort.astype(np.float32), tau=tau.astype(np.float32), alan=A["UPLAND_SKM"][B])
    print("%d büyük parça; GRUN/HydroRIVERS yıllık debi oranı ortanca %.2f (%%10-90: %.2f-%.2f); %.0f s" % (
        (len(B), np.median(ort / A["DIS_AV_CMS"][B])) + tuple(np.percentile(ort / A["DIS_AV_CMS"][B], [10, 90])) + (time.time() - t0,)))


if __name__ == "__main__":
    main()
