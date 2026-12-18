# -*- coding: utf-8 -*-
"""Doğal tehlike kurallarının gerçek Dünya'da ayarı: deprem ve volkan (18 Aralık; sahibi: "Evet, kurallar orada ayarlansın").

    python -I gercek/uret/tehlike_ayar.py      # ~20 dk; çıktı uretim/tehlike/ayar.json

Kurallar uretim/tehlike/kural.py'de, Dünyam ile ortak. Girdiler:
  sınırlar   Bird (2003) PB2002 adımları (veri/levha.json: sınıf, hız mm/yıl, üst levha yanı)
  deprem     GEM Küresel Deprem Tehlike Haritası v2023.1, 475 yıl, kaya zemin PGA (g), 3 dakika
             (_ham/gem/v2023_1_pga_475_rock_3min.tif; Zenodo 10.5281/zenodo.8409647; CC BY-NC-SA 4.0). 0,25°'ye ortalanır;
             GEM'in kapsadığı kara (değeri olan, > 0) ayar alanıdır.
  volkan     Smithsonian GVP Holosen volkanları (veri/levha.json volkanlar)
Deprem: kural.deprem_ham'ın günlük katsayıları, log(PGA) ile log(gösterge) arasındaki doğrusal bağın alan ağırlıklı
kalanını en aza indiren Powell aramasıyla. Volkan: volkanlar bir Poisson nokta süreci sayılır; yay şekli (mu, sigma, hız
üssü) ve üstel menziller ızgarada taranır, her şekilde katsayılar negatif olmayan EM ile (en büyük olabilirlik).
Sınıf eşikleri: model gözlemin alan ağırlıklı sınıf paylarına getirilir; aynı eşikler Dünyam'da kullanılır.
"""
import itertools
import json
import os
import sys
import time

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O  # noqa: E402
sys.path.insert(0, os.path.join(O.KOK, "..", "uretim", "tehlike"))
import kural as KR  # noqa: E402

AYAR = os.path.join(O.KOK, "..", "uretim", "tehlike", "ayar.json")
ADIM = 0.25


def gem_oku(kara_maske=False):
    import tifffile
    a = tifffile.imread(os.path.join(O.HAM, "gem", "v2023_1_pga_475_rock_3min.tif"))[:3000, :7200]
    # 0,05° piksel; üst kenar 89,99°K, 3000 satır ~60°G'ye iner: 5 x 5 blok = 0,25°
    if kara_maske:
        k = np.zeros((720, 1440), bool)
        k[:600] = np.isfinite(a).reshape(600, 5, 1440, 5).sum((1, 3)) >= 13
        return k
    ok = np.isfinite(a) & (a > 0)
    s = np.where(ok, a, 0).reshape(600, 5, 1440, 5).sum((1, 3)); n = ok.reshape(600, 5, 1440, 5).sum((1, 3))
    g = np.full((720, 1440), np.nan, np.float32)
    g[:600] = np.where(n >= 13, s / np.maximum(n, 1), np.nan)
    return g


def tsunami(P, gem, J):
    """Kıyı hücreleri (0,25°, GEM'in karası denize komşu): NOAA NCEI tarihsel tsunami tırmanmaları (1900 ve sonrası,
    deprem kaynaklı, geçerlilik >= 3, tırmanma >= 1 m; _ham/tsunami/r_*.json, hazard-service API). Gözlem: 50 km içinde
    ayrı olay sayısı. Model kural.tsunami_ham; r ve b Spearman ile taranır."""
    import glob
    from scipy import ndimage
    from scipy.spatial import cKDTree
    from scipy.stats import spearmanr
    kara = gem_oku(kara_maske=True)      # GEM'in kapsadığı her hücre (değeri 0 olanlar da) kara
    deniz = ~kara
    kiyi = kara & ndimage.binary_dilation(deniz, np.ones((3, 3)))
    ii, jj = np.where(kiyi)
    lat = 90 - (ii + 0.5) * ADIM; lon = -180 + (jj + 0.5) * ADIM; w = np.cos(np.radians(lat))
    R = []
    for f in sorted(glob.glob(os.path.join(O.HAM, "tsunami", "r_*.json"))):
        R += json.load(open(f, encoding="utf-8"))["items"]
    E = np.array([(r["latitude"], r["longitude"], r["tsunamiEventId"]) for r in R
                  if r.get("sourceCauseCode") in (1, 3) and r.get("sourceEventValidity", 0) >= 3 and r.get("year", 0) >= 1900
                  and (r.get("runupHt") or 0) >= 1 and r.get("latitude") is not None and r.get("longitude") is not None], float)
    S = cKDTree(KR.xyz(lat, lon)).sparse_distance_matrix(cKDTree(KR.xyz(E[:, 0], E[:, 1])), KR.kiris(50), output_type="coo_matrix")
    ob = np.zeros(len(ii))
    for c_, _ in set(zip(S.row.tolist(), E[S.col, 2].astype(int).tolist())):
        ob[c_] += 1
    def kara_mi(la, lo):
        r_ = np.clip(((90 - la) / ADIM).astype(int), 0, 719); q_ = np.clip(((lo + 180) / ADIM).astype(int), 0, 1439)
        return kara[r_, q_]
    T = KR.TsunamiCiftler(lat, lon, KR.tsunami_kaynak(P), kara_mi)
    en = None
    for r_ in (40, 60, 100, 150, 250):
        for b in (1, 2, 3, 4):
            s_ = spearmanr(KR.tsunami_ham(T, dict(r_km=r_, b=b)), ob)[0]
            if en is None or s_ > en[0]:
                en = (s_, r_, b)
    A = dict(r_km=en[1], b=en[2])
    m = KR.tsunami_ham(T, A)
    oc = np.digitize(ob, KR.TSUNAMI_OLAY_ESIK)
    pay = [float(np.average(oc == k, weights=w)) for k in range(6)]
    e = KR.esik_pay(m, w, pay); mc = np.digitize(m, e)
    J["tsunami"] = dict(A, esik=e, gozlem_pay=[round(p, 4) for p in pay], uyum=KR.uyum(mc, oc, w),
                        uyum_olayli=KR.uyum(mc[oc > 0], oc[oc > 0], w[oc > 0]), spearman=round(float(en[0]), 3),
                        kiyi_hucre=int(len(ii)), olay=int(len(set(E[:, 2]))), kayit=int(len(E)))
    print("tsunami", json.dumps(J["tsunami"], ensure_ascii=False), flush=True)


def main():
    t0 = time.time()
    if "--tsunami" in sys.argv:          # yalnız tsunami: ayar.json'un öbür bölümleri korunur
        J = json.load(open(AYAR, encoding="utf-8"))
        L = json.load(open(os.path.join(O.VERI, "levha.json"), encoding="utf-8"))
        par = []
        for s in L["sinirlar"]:
            k = np.array(s["p"]).reshape(-1, 2).cumsum(0) / 100.0
            for (x1, y1), (x2, y2) in zip(k[:-1], k[1:]):
                par.append((x1, y1, x2, y2, s["v"], s["s"], s["u"]))
        tsunami(KR.noktala(par), None, J)
        with open(AYAR, "w", encoding="utf-8") as fh:
            json.dump(J, fh, ensure_ascii=False, indent=1)
        return
    L = json.load(open(os.path.join(O.VERI, "levha.json"), encoding="utf-8"))
    par = []
    for s in L["sinirlar"]:
        k = np.array(s["p"]).reshape(-1, 2).cumsum(0) / 100.0      # levha.py: 0,01° farklar
        for (x1, y1), (x2, y2) in zip(k[:-1], k[1:]):
            par.append((x1, y1, x2, y2, s["v"], s["s"], s["u"]))
    P = KR.noktala(par)
    gem = gem_oku()
    ii, jj = np.where(np.isfinite(gem))
    lat = 90 - (ii + 0.5) * ADIM; lon = -180 + (jj + 0.5) * ADIM
    w = np.cos(np.radians(lat)); y = np.log(gem[ii, jj]); n = len(ii)
    print("kara hücresi %d, sınır noktası %d" % (n, len(P)), flush=True)

    # ---------------------------------------------------------------- deprem
    C = KR.Ciftler(lat, lon, P, KR.DEPREM_MENZIL)

    def A_(x):
        return dict(log_agirlik=dict(zip(KR.SINIF, [0.0] + list(x[0:6]))), r_km=dict(zip(KR.SINIF, np.exp(x[6:13]))),
                    b=float(x[13]), taban=float(np.exp(x[14])))

    def kayip(x):
        h = np.log(KR.deprem_ham(C, A_(x)))
        M = np.c_[np.ones(n), h] * np.sqrt(w)[:, None]
        k = np.linalg.lstsq(M, y * np.sqrt(w), rcond=None)[0]
        e = y - (k[0] + k[1] * h)
        return float((w * e * e).sum() / w.sum())
    x0 = np.r_[np.zeros(6), np.log([150, 250, 150, 100, 80, 40, 30]), 1.0, 0.0]
    r = minimize(kayip, x0, method="Powell", options=dict(maxiter=4000, xtol=1e-2, ftol=1e-4))
    AD = A_(r.x)
    m = KR.deprem_ham(C, AD)
    oc = np.digitize(np.exp(y), KR.DEPREM_PGA_ESIK)
    payD = [float(np.average(oc == k, weights=w)) for k in range(5)]
    eD = KR.esik_pay(m, w, payD)
    mc = np.digitize(m, eD)
    from scipy.stats import spearmanr
    v0 = np.average((y - np.average(y, weights=w)) ** 2, weights=w)
    deprem = dict(AD, r_km={k: round(float(v), 1) for k, v in AD["r_km"].items()},
                  log_agirlik={k: round(float(v), 4) for k, v in AD["log_agirlik"].items()}, esik=eD,
                  gozlem_pay=[round(p, 4) for p in payD], uyum=KR.uyum(mc, oc, w),
                  spearman=round(float(spearmanr(m, y)[0]), 3), R2=round(1 - r.fun / v0, 3))
    print("deprem", json.dumps(deprem, ensure_ascii=False), "%.0f sn" % (time.time() - t0), flush=True)
    del C

    # ---------------------------------------------------------------- volkan
    V = np.array([[v[1], v[0]] for v in L["volkanlar"]])          # enlem, boylam
    Og = KR.volkan_gozlem(lat, lon, V)
    from scipy.spatial import cKDTree
    dd, k = cKDTree(KR.xyz(lat, lon)).query(KR.xyz(V[:, 0], V[:, 1]))
    ok = dd * KR.R_KM < 50
    N = np.bincount(k[ok], minlength=n).astype(float)
    C = KR.Ciftler(lat, lon, P, KR.VOLKAN_MENZIL)

    def em(F, it):
        sc = F.mean(1); F = F / sc[:, None]; Fw = (F * w).sum(1)
        a = np.full(len(F), N.sum() / (w.sum() * len(F)))
        for _ in range(it):
            a = a * (F @ (N / (a @ F + 1e-12))) / Fw
        lam = a @ F + 1e-12
        return float((lam * w).sum() - (N * np.log(lam * w)).sum()), a / sc
    en_iyi = None
    RR = (25, 50, 100, 200)
    UST = {(s_, r_): KR.ustel_bilesen(C, s_, r_) for s_ in ("CCB", "CRB", "OSR") for r_ in RR}
    for mu, sg, b in itertools.product((150, 200, 250, 300, 350), (50, 75, 100), (0.5, 1.0, 1.5, 2.0)):
        u, al = KR.yay_bilesen(C, mu, sg, b)
        for rC, rR, rO in itertools.product(RR, RR, RR):
            nll, a = em(np.vstack([np.ones(n), u, al, UST["CCB", rC], UST["CRB", rR], UST["OSR", rO]]), 150)
            if en_iyi is None or nll < en_iyi[0]:
                en_iyi = (nll, dict(mu_km=mu, sigma_km=sg, b=b, r_km=dict(CCB=rC, CRB=rR, OSR=rO)))
        print("  yay", mu, sg, b, round(en_iyi[0], 1), flush=True)
    AV = en_iyi[1]
    F = KR.volkan_bilesenler(C, AV)
    nll, a = em(F, 1000)
    AV["katsayi"] = [float(v) for v in a]
    lam = a @ F
    ov = np.digitize(Og, KR.VOLKAN_GOZLEM_ESIK)
    payV = [float(np.average(ov == k, weights=w)) for k in range(6)]
    eV = KR.esik_pay(lam, w, payV)
    vc = np.digitize(lam, eV)
    volkan = dict(AV, esik=eV, gozlem_pay=[round(p, 4) for p in payV], uyum=KR.uyum(vc, ov, w),
                  uyum_volkanli=KR.uyum(vc[ov > 0], ov[ov > 0], w[ov > 0]), nll=round(nll, 1),
                  spearman=round(float(spearmanr(lam, Og)[0]), 3), volkan_sayisi=int(len(V)), karada=int(ok.sum()))
    print("volkan", json.dumps(volkan, ensure_ascii=False), "%.0f sn" % (time.time() - t0), flush=True)
    J = dict(ne="Doğal tehlike kurallarının gerçek Dünya ayarı (gercek/uret/tehlike_ayar.py). Elle düzenlenmez.",
             deprem=deprem, volkan=volkan)
    tsunami(P, gem, J)
    with open(AYAR, "w", encoding="utf-8") as fh:
        json.dump(J, fh, ensure_ascii=False, indent=1)
    print("yazıldı", AYAR)


if __name__ == "__main__":
    main()
