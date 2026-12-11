# -*- coding: utf-8 -*-
"""Gerçek Dünya'nın nehirleri debiyle: HydroRIVERS v1.0'dan Dünyam'ın su.json biçiminde kollar (su tasarımı 6. aşama).

    python gercek/uret/nehir_debi.py      # ~2 dk; HAM/hydrorivers/HydroRIVERS_v10_shp/ (shp, shx, dbf) ister

Sahibi (10 Aralık, belge/arastirma/SU_TASARIMI.md 6. madde): "aynı çizim gerçek veriyle, karşılaştırma için"; 11 Aralık:
"gerçek dünya kısmına eklemediğimiz şeyleri ekle". Kaynak Lehner ve Grill 2013 (HydroSHEDS), HydroRIVERS v1.0: 8,5 milyon
akarsu parçası, her birinde uzun dönem ortalama debi (DIS_AV_CMS, WaterGAP'tan indirgenmiş, m³/s) ve aşağı parça (NEXT_DOWN).

Dünyam'ın kuralları (uretim/su/ince_ag.py): yalnız debisi >= 50 m³/s olan parçalar; kol = bir kaynaktan, büyük kola katıldığı
yere kadar (her birleşmede debisi büyük olan kol sürer); kademe Dünyam'ın eşikleriyle (k1 Q >= 2000 ya da boy >= 1500 km,
k2 >= 600 / 600 km, k3 >= 200 / 250 km, k4 >= 50), debi ve boy kolun ağzında. Çizgi Ramer-Douglas-Peucker ile 0,01°'ye
sadeleşir; her noktada debi (10·log10 Q) tutulur, uygulama kalınlığı Dünyam'daki gibi debinin kökünden çizer.

Çıktı: veri/nehir.json  {olcek: 100, nehirler: [{k, Q, L, p: [x0, y0, dx, dy...] (0,01°), q: [...]}]}
"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O  # noqa: E402

ESIK = 50.0
KADEME = [(2000, 1500), (600, 600), (200, 250), (50, 0)]
TOL = 0.01


def dbf_oku(yol, alanlar):
    """dBASE dosyasından istenen sayısal sütunlar (numpy, bellek eşlemli; pyshp'den çok hızlı)."""
    with open(yol, "rb") as f:
        bas = f.read(32)
        n = int.from_bytes(bas[4:8], "little"); hl = int.from_bytes(bas[8:10], "little"); rl = int.from_bytes(bas[10:12], "little")
        tanim = {}; ofs = 1
        while True:
            d = f.read(32)
            if d[0] == 0x0D:
                break
            ad = d[:11].split(b"\0")[0].decode(); uz = d[16]
            tanim[ad] = (ofs, uz); ofs += uz
    m = np.memmap(yol, np.uint8, "r", offset=hl, shape=(n, rl))
    out = {}
    for a in alanlar:
        o, u = tanim[a]
        s = np.ascontiguousarray(m[:, o:o + u]).view("S%d" % u).ravel()
        out[a] = np.char.strip(s).astype(np.float64)
    return out, n


def rdp(p, tol):
    if len(p) < 3:
        return p
    keep = np.zeros(len(p), bool); keep[0] = keep[-1] = True
    yigin = [(0, len(p) - 1)]
    while yigin:
        a, b = yigin.pop()
        if b <= a + 1:
            continue
        d = p[b] - p[a]; n = np.hypot(*d)
        seg = p[a + 1:b] - p[a]
        dist = np.abs(seg[:, 0] * d[1] - seg[:, 1] * d[0]) / n if n > 0 else np.hypot(seg[:, 0], seg[:, 1])
        i = int(np.argmax(dist))
        if dist[i] > tol:
            keep[a + 1 + i] = True; yigin += [(a, a + 1 + i), (a + 1 + i, b)]
    return p[keep]


def main():
    t0 = time.time()
    kok = os.path.join(O.HAM, "hydrorivers", "HydroRIVERS_v10_shp", "HydroRIVERS_v10")
    A, n = dbf_oku(kok + ".dbf", ["HYRIV_ID", "NEXT_DOWN", "LENGTH_KM", "DIS_AV_CMS"])
    print("%d parça, dbf %.0f s" % (n, time.time() - t0), flush=True)
    sec = np.nonzero(A["DIS_AV_CMS"] >= ESIK)[0]
    kim = A["HYRIV_ID"][sec].astype(np.int64); asagi = A["NEXT_DOWN"][sec].astype(np.int64)
    Q = A["DIS_AV_CMS"][sec]; L = A["LENGTH_KM"][sec]
    print("Q >= %g: %d parça" % (ESIK, len(sec)), flush=True)
    sira = {int(h): i for i, h in enumerate(kim)}
    dn = np.array([sira.get(int(a), -1) for a in asagi])
    # her parçanın en büyük debili yukarı parçası (kol sürer); öteki yukarılar orada biter
    ana = np.full(len(sec), -1)
    for i in np.argsort(Q):              # küçükten büyüğe: en büyük en son yazar
        if dn[i] >= 0:
            ana[dn[i]] = i
    # geometri: shx'ten ofset, shp'den nokta (PolyLine, tek parça)
    shx = np.fromfile(kok + ".shx", dtype=">i4", offset=100).reshape(-1, 2)
    ofs = shx[sec, 0].astype(np.int64) * 2
    geo = [None] * len(sec)
    with open(kok + ".shp", "rb") as f:
        for j in np.argsort(ofs):
            f.seek(int(ofs[j]) + 8)
            b = f.read(44)
            npart, npt = np.frombuffer(b[36:44], "<i4")
            f.seek(int(ofs[j]) + 8 + 44 + 4 * int(npart))
            geo[j] = np.frombuffer(f.read(16 * int(npt)), "<f8").reshape(-1, 2)
    print("geometri %.0f s" % (time.time() - t0), flush=True)
    # boy: kaynağa en uzak yol (Dünyam'daki gibi ağızda boy); yukarıdan aşağı toplanarak
    boy = L.copy()
    ust_say = np.bincount(dn[dn >= 0], minlength=len(sec))
    kuyruk = list(np.nonzero(ust_say == 0)[0]); bekle = ust_say.copy(); enuzun = np.zeros(len(sec))
    while kuyruk:
        i = kuyruk.pop()
        boy[i] = enuzun[i] + L[i]
        d = dn[i]
        if d >= 0:
            enuzun[d] = max(enuzun[d], boy[i]); bekle[d] -= 1
            if bekle[d] == 0:
                kuyruk.append(d)
    # kollar: başı ya hiç yukarısı olmayan ya da ana olmayan yukarısı olan değil; baş = ana[dn] != kendisi olan zincirin tepesi
    bas = [i for i in range(len(sec)) if ana[i] == -1]
    kollar = []
    for b0 in bas:
        zincir = [b0]; i = b0
        while dn[i] >= 0 and ana[dn[i]] == i:
            i = dn[i]; zincir.append(i)
        son = zincir[-1]
        pts = [geo[z] for z in zincir]; qs = [np.full(len(g), Q[z]) for z, g in zip(zincir, pts)]
        if dn[son] >= 0:                         # büyük kola katılım noktası
            pts.append(geo[dn[son]][:1]); qs.append(np.array([Q[son]]))
        p = np.concatenate(pts); q = np.concatenate(qs)
        kollar.append((p, q, Q[son], boy[son]))
    print("%d kol, %.0f s" % (len(kollar), time.time() - t0), flush=True)
    out = []; say = [0, 0, 0, 0]; nokta = 0
    for p, q, Qa, B in kollar:
        k = next(i + 1 for i, (qe, be) in enumerate(KADEME) if Qa >= qe or (be and B >= be))
        keep = rdp(p, TOL)
        idx = np.nonzero(np.isin(p[:, 0], keep[:, 0]) & np.isin(p[:, 1], keep[:, 1]))[0]
        if len(idx) < 2:
            idx = np.array([0, len(p) - 1])
        pp = np.round(p[idx] * 100).astype(np.int64)
        kod = np.concatenate([pp[:1], np.diff(pp, axis=0)])
        ok = np.ones(len(kod), bool); ok[1:] = np.any(kod[1:] != 0, axis=1)
        kod = kod[ok]; qq = q[idx][ok]
        if len(kod) < 2:
            continue
        out.append(dict(k=k, Q=int(round(Qa)), L=int(round(B)), p=kod.ravel().tolist(),
                        q=np.round(10 * np.log10(np.maximum(qq, 1))).astype(int).tolist()))
        say[k - 1] += 1; nokta += len(kod)
    out.sort(key=lambda o: (o["k"], -o["Q"]))
    veri = dict(ne="Gerçek Dünya'nın nehirleri debiyle (gercek/uret/nehir_debi.py; HydroRIVERS v1.0, Lehner ve Grill 2013)",
                olcek=100, kademe_esikleri=dict(k1="Q>=2000 m3/s ya da boy>=1500 km", k2="Q>=600 ya da >=600 km",
                                                k3="Q>=200 ya da >=250 km", k4="Q>=50"), nehirler=out)
    yol = os.path.join(O.VERI, "nehir.json")
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, separators=(",", ":"))
    print("nehir.json: %d kol %s, %d nokta, %.0f KB; %.0f s" % (len(out), say, nokta, os.path.getsize(yol) / 1024, time.time() - t0))
    en = sorted(out, key=lambda o: -o["Q"])[:5]
    print("en büyük debiler:", [(o["Q"], o["L"]) for o in en])


if __name__ == "__main__":
    main()
