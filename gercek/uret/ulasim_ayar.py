# -*- coding: utf-8 -*-
"""Ulaşım kurallarının gerçek Dünya'da ayarı ve sınaması (20 Aralık; belge/arastirma/ULASIM.md, uretim/ulasim/README.md).

    python -I gercek/uret/ulasim_ayar.py           # ~10 dk; çıktı uretim/ulasim/ayar.json ("deniz" ve "sinama")

Girdiler (gercek/README.md'deki indirme komutları):
  CLIWOC 2.1   _ham/cliwoc/cliwoc21.gpkg (historicalclimatology.com/downloads/cliwoc21-data.zip; 1750-1854 İngiliz,
               Hollanda, İspanyol, Fransız savaş ve ticaret gemilerinin seyir defterleri, 282.322 kayıt; CC BY)
  ORBIS v2     _ham/orbis/orbis_edges_0514.csv, orbis_nodes_0514.csv (Meeks, Scheidel, Weiland ve Arcenas 2014,
               purl.stanford.edu/mn425tz9757; CC BY 3.0)
  rüzgâr       veri/ruzgar.png (NCEP/NCAR 1991-2020 aylık 10 m rüzgâr, 1°), akıntı veri/akinti.png (NOAA şamandıra
               iklimsel ortalaması, 0,5°), deniz ve buz veri/deniz.png (OISST, 0,5°): deniz_hava.py çıktıları

Yelkenli kutbu: aynı geminin art arda iki gününün öğle konumları arasındaki yol (km/gün, rotada kazanılan yol; volta
dahil) o ay ve o yerdeki iklimsel ortalama rüzgârla eşlenir. Dünyam'da da yalnız aylık ortalama rüzgâr vardır: kutup
günlük rüzgârla değil, ortalama rüzgârla uydurulur ki aynı girdiyle aynı anlamı taşısın. Akıntının rota bileşeni
çıkarılır, kalan 1 m/s x 15° hücrelerin ortancasına k0 + k1 W + k2 W cos t + k3 W cos 2t + k4 W² uydurulur.

Sınama 1 (sefer): defterdeki en az 8 gün kesintisiz denizde geçen parçaların başından sonuna ızgarada en hızlı yol;
öngörülen gün ile defterdeki gün karşılaştırılır. Kıyas: aynı parçaların büyük daire uzaklığı / ortanca hız.
Sınama 2 (ORBIS): ORBIS'in açık deniz kenarları (Roma gemileri, kendi rüzgâr modeli) ile aynı uçlar arasında bu
modelin süresi; gemi tipi farklı olduğu için yalnız büyüklük denetimi.
"""
import csv
import datetime as dt
import json
import os
import sqlite3
import sys
import time

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O  # noqa: E402
sys.path.insert(0, os.path.join(O.KOK, "..", "uretim", "ulasim"))
import kural as KR  # noqa: E402

AYAR = os.path.join(O.KOK, "..", "uretim", "ulasim", "ayar.json")
ADIM = 0.5
W_UST = 9.0          # uydurmada 9 m/s üstü iklimsel rüzgâr seyrek (%1'den az); kutup burada kırpılır
HIZ_ALT = 24.0       # km/gün; VARSAYIM: rüzgârsız ve akıntı karşıda da gemi sürüklenerek/kürekle bu kadar alır


def gunler():
    """CLIWOC: aynı seferin (gemi kimliği, adı, sefer başlangıcı) art arda günleri. Demirli günler atlanır."""
    c = sqlite3.connect(os.path.join(O.HAM, "cliwoc", "cliwoc21.gpkg"))
    q = ("select ID, ShipName, VoyageIni, YR, MO, DY, latitude, longitude, Anchored from CLIWOC21 "
         "where latitude is not null and longitude is not null")
    from collections import defaultdict
    g = defaultdict(list)
    for r in c.execute(q):
        try:
            d = dt.date(int(r[3]), int(r[4]), int(r[5])).toordinal()
        except (TypeError, ValueError):
            continue
        g[(r[0], r[1], r[2])].append((d, r[6], r[7], r[8]))
    out = []
    for n, L in enumerate(g.values()):
        L.sort(key=lambda x: x[0])
        for a, b in zip(L, L[1:]):
            if b[0] - a[0] == 1 and not a[3] and not b[3]:
                out.append((n, a[0], a[1], a[2], b[1], b[2]))
    A = np.array(out, float)
    return A


def alanlar():
    V = O.VERI
    R = np.asarray(Image.open(os.path.join(V, "ruzgar.png"))).astype(float).reshape(12, 180, 360, 3)
    u1 = R[..., 0] / 4 - 32; v1 = R[..., 1] / 4 - 32
    K = np.asarray(Image.open(os.path.join(V, "akinti.png"))).astype(float).reshape(12, 316, 720, 3)
    cu = np.zeros((12, 360, 720)); cv = np.zeros((12, 360, 720))
    r0 = int((90 - 85) / ADIM)          # akıntı ızgarası 85°K'den başlar
    var = K[..., 2] > 0
    cu[:, r0:r0 + 316] = np.where(var, K[..., 0] / 50 - 2.5, 0); cv[:, r0:r0 + 316] = np.where(var, K[..., 1] / 50 - 2.5, 0)
    S = np.asarray(Image.open(os.path.join(V, "deniz.png"))).astype(float).reshape(12, 360, 720, 3)
    deniz = S[0, ..., 2] > 0
    buz = (S[..., 1] / 2.5 >= 50) & deniz[None]       # VARSAYIM: buz yoğunluğu %50 ve üstü kapalı
    u = np.repeat(np.repeat(u1, 2, 1), 2, 2); v = np.repeat(np.repeat(v1, 2, 1), 2, 2)
    lat = 90 - (np.arange(360) + 0.5) * ADIM; lon = -180 + (np.arange(720) + 0.5) * ADIM
    return dict(u=u, v=v, cu=cu, cv=cv, deniz=deniz, buz=buz, lat=lat, lon=lon)


def yol(la1, lo1, la2, lo2):
    a1, o1, a2, o2 = map(np.radians, (la1, lo1, la2, lo2))
    dl = o2 - o1
    s = np.sin((a2 - a1) / 2) ** 2 + np.cos(a1) * np.cos(a2) * np.sin(dl / 2) ** 2
    km = 2 * KR.R_KM * np.arcsin(np.sqrt(np.clip(s, 0, 1)))
    yon = np.arctan2(np.sin(dl) * np.cos(a2), np.cos(a1) * np.sin(a2) - np.sin(a1) * np.cos(a2) * np.cos(dl))
    return km, yon % (2 * np.pi)


def kutup_uydur(A, F):
    km, yon = yol(A[:, 2], A[:, 3], A[:, 4], A[:, 5])
    ay = np.array([dt.date.fromordinal(int(g)).month for g in A[:, 1]]) - 1
    dlo = ((A[:, 5] - A[:, 3] + 180) % 360) - 180
    la = (A[:, 2] + A[:, 4]) / 2; lo = ((A[:, 3] + dlo / 2 + 180) % 360) - 180
    i = np.clip(((90 - la) / ADIM).astype(int), 0, 359); j = np.clip(((lo + 180) / ADIM).astype(int), 0, 719)
    u = F["u"][ay, i, j]; v = F["v"][ay, i, j]
    akin = (F["cu"][ay, i, j] * np.sin(yon) + F["cv"][ay, i, j] * np.cos(yon)) * 86.4
    W = np.hypot(u, v)
    teta = np.abs(((np.arctan2(u, v) + np.pi - yon + np.pi) % (2 * np.pi)) - np.pi)
    ok = (km < 500) & (np.abs(la) < 70)
    x = (km - akin)[ok]; W = W[ok]; td = np.degrees(teta[ok])
    X, Y, N = [], [], []
    for w0 in np.arange(0, 10, 1.0):
        for a0 in range(0, 180, 15):
            q = (W >= w0) & (W < w0 + 1) & (td >= a0) & (td < a0 + 15)
            if q.sum() < 80:
                continue
            X.append((w0 + .5, np.radians(a0 + 7.5))); Y.append(np.median(x[q])); N.append(q.sum())
    X = np.array(X); Y = np.array(Y); N = np.array(N)
    M = np.stack([np.ones(len(X)), X[:, 0], X[:, 0] * np.cos(X[:, 1]), X[:, 0] * np.cos(2 * X[:, 1]), X[:, 0] ** 2], -1)
    s = np.sqrt(N)
    k, *_ = np.linalg.lstsq(M * s[:, None], Y * s, rcond=None)
    P = M @ k
    r2 = 1 - np.sum(N * (Y - P) ** 2) / np.sum(N * (Y - np.average(Y, weights=N)) ** 2)
    c = {"k": [round(float(a), 4) for a in k], "w_ust": W_UST, "hiz_alt": HIZ_ALT}
    tablo = {"W": [0, 2, 4, 6, 8], "aci": [0, 45, 90, 135, 180],
             "km_gun": [[round(float(KR.kutup(np.array(w * 1.), np.radians(a), c))) for a in [0, 45, 90, 135, 180]]
                        for w in [0, 2, 4, 6, 8]]}
    print("kutup", c["k"], "R2 %.3f" % r2, "gün %d, hücre %d" % (ok.sum(), len(Y)), flush=True)
    return c, {"r2": round(float(r2), 3), "gun": int(ok.sum()), "hucre": int(len(Y)), "ortanca_km_gun": round(float(np.median(km[ok]))),
               "tablo": tablo}


class Deniz:
    """0,5° dünya deniz ızgarası, ay başına graf (gün)."""

    def __init__(self, F, c):
        self.F = F; self.c = c; self.G = {}
        self.H, self.W = F["deniz"].shape

    def graf(self, ay):
        if ay not in self.G:
            F = self.F
            gecer = F["deniz"] & ~F["buz"][ay]
            s, t, km, yon, _ = KR.kenarlar(gecer, F["lat"], F["lon"], sar=True)
            f = lambda a: a[ay].ravel()
            sure = KR.deniz_sure(s, t, km, yon, f(F["u"]), f(F["v"]), f(F["cu"]), f(F["cv"]), self.c)
            self.G[ay] = (KR.graf(s, t, sure, self.H * self.W), gecer)
        return self.G[ay]

    def hucre(self, la, lo, ay):
        """En yakın geçilebilir deniz hücresi (düz indis)."""
        from scipy import ndimage
        _, gecer = self.graf(ay)
        if not hasattr(self, "_yakin"):
            self._yakin = {}
        if ay not in self._yakin:
            self._yakin[ay] = ndimage.distance_transform_edt(~gecer, return_indices=True)[1]
        i = int(np.clip((90 - la) / ADIM, 0, self.H - 1)); j = int(np.clip((lo + 180) / ADIM, 0, self.W - 1))
        pi, pj = self._yakin[ay]
        return int(pi[i, j] * self.W + pj[i, j])


def seferler(A, en_az=8, en_az_km=500):
    """Kesintisiz parçalar: aynı sefer, art arda günler; (sefer, ilk gün, gün sayısı, baş enlem/boylam, son)."""
    out = []
    bas = 0
    for k in range(1, len(A) + 1):
        if k == len(A) or A[k, 0] != A[k - 1, 0] or A[k, 1] != A[k - 1, 1] + 1:
            n = k - bas
            if n >= en_az:
                km, _ = yol(A[bas, 2], A[bas, 3], A[k - 1, 4], A[k - 1, 5])
                if km >= en_az_km:
                    out.append((A[bas, 0], A[bas, 1], n, A[bas, 2], A[bas, 3], A[k - 1, 4], A[k - 1, 5], km))
            bas = k
    return np.array(out)


def sefer_sinama(D, S, ortanca):
    """Parçaların yarısında (tek sıradakiler) rota verimi ayarlanır: modelin süresi / defterin süresi ortancası. Model
    rüzgârı ve en iyi rotayı önceden bilir, gerçek sefer bilmez; fark tek bir çarpanla düzeltilir. Öbür yarıda sınama."""
    rng = np.random.default_rng(1)
    _, ilk = np.unique(S[:, 0], return_index=True)        # bir seferden en çok bir parça
    S = S[ilk]
    S = S[rng.permutation(len(S))[:800]]
    ong, goz, buyuk = [], [], []
    for r in S:
        ay = dt.date.fromordinal(int(r[1])).month - 1
        G, _ = D.graf(ay)
        a = D.hucre(r[3], r[4], ay); b = D.hucre(r[5], r[6], ay)
        d, _ = KR.en_kisa(G, a)
        if not np.isfinite(d[b]):
            continue
        ong.append(d[b]); goz.append(r[2]); buyuk.append(r[7] / ortanca)
    ong = np.array(ong); goz = np.array(goz); buyuk = np.array(buyuk)
    ay_ = np.arange(len(goz)) % 2 == 0
    verim = float(np.exp(np.median(np.log(ong[ay_] / goz[ay_]))))
    ong = ong[~ay_] / verim; goz = goz[~ay_]; buyuk = buyuk[~ay_]
    kv = float(np.exp(np.median(np.log(buyuk / goz))))
    buyuk = buyuk / kv                                     # kıyas da aynı biçimde ölçeklenir
    from scipy.stats import spearmanr
    e1 = np.log(ong / goz); e0 = np.log(buyuk / goz)
    sonuc = {"ayar_parca": int(ay_.sum()), "sinama_parca": int(len(goz)), "gun_ortanca": float(np.median(goz)),
             "verim": round(verim, 3),
             "model_oran_ortanca": round(float(np.exp(np.median(e1))), 3),
             "model_log_hata_ortanca_mutlak": round(float(np.median(np.abs(e1))), 3),
             "model_spearman": round(float(spearmanr(ong, goz)[0]), 3),
             "model_icinde_yuzde25": round(float(np.mean(np.abs(ong / goz - 1) <= 0.25)), 3),
             "kiyas_log_hata_ortanca_mutlak": round(float(np.median(np.abs(e0))), 3),
             "kiyas_spearman": round(float(spearmanr(buyuk, goz)[0]), 3),
             "kiyas_icinde_yuzde25": round(float(np.mean(np.abs(buyuk / goz - 1) <= 0.25)), 3)}
    print("sefer", sonuc, flush=True)
    return sonuc


def orbis_sinama(D):
    H = os.path.join(O.HAM, "orbis")
    N = {r["id"]: (float(r["x"]), float(r["y"])) for r in csv.DictReader(open(os.path.join(H, "orbis_nodes_0514.csv"))) if r["x"] and r["y"] and (float(r["x"]), float(r["y"])) != (0.0, 0.0)}
    E = [r for r in csv.DictReader(open(os.path.join(H, "orbis_edges_0514.csv"))) if r["type"] == "overseas"]
    sonuc = {}
    for ay in (0, 3, 6, 9):
        G, _ = D.graf(ay)
        oran = []
        for e in E:
            if e["source"] not in N or e["target"] not in N:
                continue
            (la1, lo1), (la2, lo2) = N[e["source"]], N[e["target"]]
            a = D.hucre(la1, lo1, ay); b = D.hucre(la2, lo2, ay)
            d, _ = KR.en_kisa(G, a)
            if np.isfinite(d[b]) and float(e["days"]) > 0:
                oran.append(d[b] / float(e["days"]))
        oran = np.array(oran)
        sonuc["ay%02d" % (ay + 1)] = {"kenar": int(len(oran)), "oran_ortanca": round(float(np.median(oran)), 3),
                                      "oran_p25_p75": [round(float(x), 3) for x in np.percentile(oran, [25, 75])]}
    print("orbis", sonuc, flush=True)
    return sonuc


def buz_esik():
    """Dünyam'da deniz buzu verisi yok, aylık deniz yüzeyi sıcaklığı var. Gerçek Dünya'da OISST'nin aylık sıcaklığı ile
    buz yoğunluğu (>= %50 kapalı sayılır) karşılaştırılır; alan ağırlıklı yanlış sınıflanan alanı en aza indiren eşik."""
    S = np.asarray(Image.open(os.path.join(O.VERI, "deniz.png"))).astype(float).reshape(12, 360, 720, 3)
    var = S[..., 2] > 0; sst = S[..., 0] / 7 - 3; buz = (S[..., 1] / 2.5 >= 50) & var
    w = np.broadcast_to(np.cos(np.radians(90 - (np.arange(360) + .5) * ADIM))[None, :, None], sst.shape)
    en = None
    for t in np.arange(-1.8, 0.61, 0.1):
        p = (sst < t) & var
        e = float((w * (p != buz) * var).sum() / (w * buz).sum())
        if en is None or e < en[1]:
            en = (round(float(t), 1), e, float((w * p).sum() / (w * buz).sum()))
    print("buz eşiği", en, flush=True)
    return {"sst_esik": en[0], "hata_buz_alanina_oran": round(en[1], 3), "ongorulen_gercek_alan": round(en[2], 3)}


def egim_olcek():
    """Dünyam'ın eğimi ~1/30° (3,7 km) ızgarada ölçülür; Tobler ise patika eğimi ister ve kaba ızgarada dağlar düz
    görünür. Gerçek Dünya'da rastgele 80 kara döşemesinde (Mapzen/AWS terrarium z8, ~0,6 km piksel, çoğunlukla SRTM;
    _ham/terrarium/8_x_y.png) iki ölçek karşılaştırılır: ince piksellerin iki yönlü Tobler çarpanının ~3,7 km blok
    ortalaması (Weiss vd. 2018'deki gibi ~1 km'de eğim) ile blok ortalamalı yükseltinin eğimi. Tek bir ölçek a uydurulur:
    tobler_cift(a x kaba eğim) ~ ince ortalama. Alan ağırlıklı (enlem)."""
    import glob
    from scipy.optimize import minimize_scalar
    X, Y, Wt = [], [], []
    for f in sorted(glob.glob(os.path.join(O.HAM, "terrarium", "8_*_*.png"))):
        _, x, y = os.path.basename(f)[:-4].split("_")
        n = 2 ** 8
        lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (int(y) + .5) / n))))
        a = np.asarray(Image.open(f).convert("RGB")).astype(float)
        z = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
        res = 156543.03 * np.cos(np.radians(lat)) / n
        gy, gx = np.gradient(z, res)
        fi = KR.tobler_cift(np.hypot(gx, gy))
        k = max(2, int(round(3700 / res)))
        m = 256 // k
        zb = z[:m * k, :m * k].reshape(m, k, m, k).mean((1, 3))
        fb = fi[:m * k, :m * k].reshape(m, k, m, k).mean((1, 3))
        kara = (z[:m * k, :m * k].reshape(m, k, m, k) > 0).mean((1, 3)) > 0.9
        by, bx = np.gradient(zb, res * k)
        sb = np.hypot(bx, by)
        X.append(sb[kara]); Y.append(fb[kara]); Wt.append(np.full(kara.sum(), np.cos(np.radians(lat))))
    X = np.concatenate(X); Y = np.concatenate(Y); Wt = np.concatenate(Wt)
    hata = lambda a: float(np.sum(Wt * (Y - np.minimum(KR.tobler_cift(a * X), 1.0)) ** 2))
    r = minimize_scalar(hata, bounds=(1, 20), method="bounded")
    a = float(r.x)
    t0 = float(np.sum(Wt * (Y - np.minimum(KR.tobler_cift(X), 1.0)) ** 2))
    print("eğim ölçeği %.2f (blok %d; kalan kare hata %.4f, ölçeksiz %.4f)" % (a, len(X), r.fun / Wt.sum(), t0 / Wt.sum()), flush=True)
    return {"olcek": round(a, 2), "blok": int(len(X)), "karo": 80,
            "ince_ortalama_carpan": round(float(np.average(Y, weights=Wt)), 3),
            "kaba_olcekli_carpan": round(float(np.average(np.minimum(KR.tobler_cift(a * X), 1), weights=Wt)), 3),
            "kaba_olceksiz_carpan": round(float(np.average(np.minimum(KR.tobler_cift(X), 1), weights=Wt)), 3)}


def main():
    t0 = time.time()
    A = gunler()
    print("gün çifti %d (%.0f sn)" % (len(A), time.time() - t0), flush=True)
    F = alanlar()
    c, ku = kutup_uydur(A, F)
    D = Deniz(F, c)
    S = seferler(A)
    sefer = sefer_sinama(D, S, ku["ortanca_km_gun"])
    c["verim"] = sefer["verim"]
    D = Deniz(F, c)
    orb = orbis_sinama(D)
    AY = json.load(open(AYAR, encoding="utf-8")) if os.path.exists(AYAR) else {}
    AY["deniz"] = c
    eg = egim_olcek()
    AY["egim_olcek"] = eg["olcek"]; AY.setdefault("sinama", {})["egim"] = eg
    bz = buz_esik()
    AY["deniz"]["buz_sst"] = bz["sst_esik"]; AY["sinama"] = AY.get("sinama", {}); AY["sinama"]["deniz_buzu"] = bz
    AY.setdefault("sinama", {})
    AY["sinama"]["kutup"] = ku; AY["sinama"]["sefer"] = sefer; AY["sinama"]["orbis_acik_deniz"] = orb
    json.dump(AY, open(AYAR, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("bitti %.0f sn" % (time.time() - t0))


if __name__ == "__main__":
    main()
