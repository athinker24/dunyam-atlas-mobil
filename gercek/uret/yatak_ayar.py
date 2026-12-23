# -*- coding: utf-8 -*-
"""Nehir yatağı değiştirme kuralının gerçek Dünya ayarı (23 Aralık; uretim/tehlike/README.md, "Yatak değiştirme").

    python gercek/uret/yatak_ayar.py      # ~1,5 dk; çıktı uretim/tehlike/ayar.json "yatak" (öbür bölümler korunur)

Gözlem: Gearon vd. 2024 (Nature, "Rules of river avulsion change downstream"), Ek Tablo 1: Landsat'ta görülen 174 yatak
değişimi. Nehirler: HydroRIVERS v1.0 (Lehner ve Grill 2013), ortalama debi >= 10 m³/s. Yükseklik ETOPO 2022, sıcaklık WorldClim.
Ham dosyalar _ham/hydrorivers/HydroRIVERS_v10_shp/ (data.hydrosheds.org) ve _ham/yatak/olay.xlsx (makalenin
41586_2024_7964_MOESM2_ESM.xlsx dosyası). Ek kütüphane: openpyxl.
"""
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nehir_debi as ND  # noqa: E402
import ortak as O  # noqa: E402
import tarim as TR  # noqa: E402
import tehlike_ayar as TA  # noqa: E402  (uretim/tehlike'yi arama yoluna ekler)
import yatak_kural as YK  # noqa: E402

DEBI = 10.0


def nehirler():
    kok = os.path.join(O.HAM, "hydrorivers", "HydroRIVERS_v10_shp", "HydroRIVERS_v10")
    A, _ = ND.dbf_oku(kok + ".dbf", ["HYRIV_ID", "NEXT_DOWN", "LENGTH_KM", "UPLAND_SKM", "DIS_AV_CMS"])
    s = np.nonzero(A["DIS_AV_CMS"] >= DEBI)[0]; A = {k: v[s] for k, v in A.items()}
    b = np.fromfile(kok + ".shx", dtype=">i4", offset=100).reshape(-1, 2)[s, 0].astype(np.int64) * 2
    m = np.memmap(kok + ".shp", np.uint8, "r")         # kutunun ortası yeter: kollar ~4 km
    kutu = np.array([np.frombuffer(m[i + 12:i + 44].tobytes(), "<f8") for i in b])
    kim = A["HYRIV_ID"].astype(np.int64); o = np.argsort(kim); ad = A["NEXT_DOWN"].astype(np.int64)
    p = np.clip(np.searchsorted(kim[o], ad), 0, len(o) - 1)
    A["dn"] = np.where(kim[o][p] == ad, o[p], -1)
    return A, (kutu[:, 0] + kutu[:, 2]) / 2, (kutu[:, 1] + kutu[:, 3]) / 2


def olaylar(x, y, Q):
    """Olay noktası -> 6 km içindeki en büyük nehir kesimi (tekil)."""
    import openpyxl
    from scipy.spatial import cKDTree
    R = list(openpyxl.load_workbook(os.path.join(O.HAM, "yatak", "olay.xlsx"), read_only=True).worksheets[0].iter_rows(values_only=True))[1:]
    P = np.array([[float(v) for v in re.findall(r"-?\d+\.?\d*", r[1])] for r in R])

    def xyz(a, b):
        a, b = np.radians(a), np.radians(b)
        return np.c_[np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)] * 6371
    d, i = cKDTree(xyz(x, y)).query(xyz(P[:, 0], P[:, 1]), k=6)
    s = [max((j for u, j in zip(a, b) if u < 6), key=lambda j: Q[j], default=-1) for a, b in zip(d, i)]
    return np.unique([j for j in s if j >= 0]), len(R)


def uydur(X, y, w, ceza=0.02):
    """Dengeli ağırlıklı lojistik bağlanım (L2)."""
    from scipy.optimize import minimize
    w = w * np.where(y == 1, 0.5 / w[y == 1].sum(), 0.5 / w[y == 0].sum()); g = 2 * y - 1

    def f(b):
        t = g * (X @ b[1:] + b[0]); p = 1 / (1 + np.exp(np.clip(t, -50, 50)))
        return (w * np.logaddexp(0, -t)).sum() + ceza * (b[1:] ** 2).sum(), np.r_[-(w * g * p).sum(), -X.T @ (w * g * p) + 2 * ceza * b[1:]]
    return minimize(f, np.zeros(X.shape[1] + 1), jac=True, method="L-BFGS-B").x


def auc(a, b):
    o = np.sort(b)
    return float(((np.searchsorted(o, a) + np.searchsorted(o, a, side="right")) / 2 / len(o)).mean())


def main():
    A, x, y = nehirler(); Q, L, dn = A["DIS_AV_CMS"], A["LENGTH_KM"], A["dn"]
    z, kara, gol, lat = TA.dunya30()
    T = sum((TR.birlestir_doseme("t%d" % q, 3)[..., :3].astype(np.float32) / 2 - 60).mean(2) for q in range(4)) / 4
    T = T[(np.arange(5400) * T.shape[0] / 5400).astype(int)][:, (np.arange(10800) * T.shape[1] / 10800).astype(int)]
    r = np.clip(((90 - y) * 30).astype(int), 0, 5399); c = ((x + 180) * 30).astype(int) % 10800
    F = YK.ozellik(dn, L, Q, A["UPLAND_SKM"], r, c, z, kara, T, lat)
    X = YK.girdi(F); s, toplam = olaylar(x, y, Q); v = np.zeros(len(Q)); v[s] = 1
    rng = np.random.default_rng(1); ix = np.r_[s, rng.choice(np.where(v == 0)[0], 60000, replace=False)]
    mu, sd = X[ix].mean(0), X[ix].std(0); Z = (X - mu) / sd; w = np.where(v == 1, 1, L)
    bol = np.floor((x + 180) / 60).astype(int) * 3 + np.digitize(y, [-10, 20])      # 60° dilim x 3 enlem kuşağı
    cv = np.full(len(Q), np.nan)
    for b in np.unique(bol[s]):                          # bölge dışarıda bırakılarak
        tr = ix[bol[ix] != b]; k = uydur(Z[tr], v[tr], w[tr]); te = ix[bol[ix] == b]; cv[te] = Z[te] @ k[1:]  + k[0]
    te = ix[np.isfinite(cv[ix])]
    k = uydur(Z[ix], v[ix], w[ix])
    J = dict(ort=mu.round(4).tolist(), sapma=sd.round(4).tolist(), katsayi=k[1:].round(4).tolist())
    g, _ = YK.puan(F, dn, J)
    o = np.argsort(g); u = L[o].cumsum() / L.sum(); J["esik"] = [round(float(g[o][np.searchsorted(u, p)]), 3) for p in YK.SINIF_PAY]
    sn = np.bincount(np.digitize(g[s], J["esik"]), minlength=4) / len(s)
    J.update(etken=list(YK.ETKEN), sinif_pay=list(YK.SINIF_PAY), olay=toplam, kesim=int(len(s)), olay_pay=sn.round(3).tolist(),
             auc=round(auc(g[s], g[v == 0]), 3), auc_bolge_disi=round(auc(cv[te][v[te] == 1], cv[te][v[te] == 0]), 3))
    for ad, bx, by, q in (("Sarı N. ovası", 114.4, 34.9, 500), ("Sarı N. deltası", 118.7, 37.7, 300), ("Kosi", 87.0, 26.4, 500), ("Nil, Asvan altı", 32.9, 25.0, 1000),
                          ("Nil deltası", 30.5, 31.2, 300), ("Pilcomayo", -62.2, -22.5, 50), ("Mississippi, Memphis", -90.1, 35.1, 5000), ("Ren, Köln", 7.0, 50.9, 1000), ("Tuna, Budapeşte", 19.05, 47.5, 1000), ("Amazon, Manaus", -59, -3.2, 50000)):
        i = np.argmin(np.hypot((x - bx) * np.cos(np.radians(by)), y - by) + np.where(Q >= q, 0, 99))
        print("%-22s sınıf %d  çamur %.2f kg/m³" % (ad, np.digitize(g[i], J["esik"]), F["C"][i]))
    print(json.dumps(J, ensure_ascii=False))
    D = json.load(open(TA.AYAR, encoding="utf-8")); D["yatak"] = J
    with open(TA.AYAR, "w", encoding="utf-8") as fh:
        json.dump(D, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
