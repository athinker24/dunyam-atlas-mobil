"""Kayalık ve sığ toprak modelini gerçek Dünya'da kur (toprak_kalinlik.py).

Veri (GERCEK_HAM, gercek/uret/indir.sh): ETOPO 2022 60″ (yükseklik, 2x2 blokla 0,0333°), HWSD 2.0 (hwsd/HWSD2.bil,
smu.csv), WorldClim 2.1 2,5′ (wc/), GLiM 0,5° (GLIM_DIR; PANGAEA 788537). Son buzul çağı buz örtüsü KABA bir elle çizim (aşağıda BUZ_LGM): Laurentide,
Kordiller, Grönland, İskandinav-Britanya-Barents örtüleri; dağ buzulları yok. ICE-6G verisi parolalı, kullanılamadı.
Çıktı: uretim/gorunum/toprak_kalinlik_ayar.json (katsayılar, çapraz doğrulama).
"""
import os, sys, csv, json
import numpy as np
import h5py
from PIL import Image
from scipy import ndimage

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
import yersekli as Y
import toprak_kalinlik as TK

HAM = os.environ.get("GERCEK_HAM", "")
R_M = 6371000.0
ADIM = 1 / 30.0                     # 0,0333°
ORNEK = 16                          # her ORNEK. kara pikseli (rastgele)


def buz_lgm(lat, lon):
    """Son buzul maksimumunda kıta buz örtüsü, kaba (Ehlers ve Gibbard 2007 haritalarının gözle sadeleştirilmesi)."""
    b = np.zeros(np.broadcast(lat, lon).shape, bool)
    # Kuzey Amerika: güney sınırı batıdan doğuya ~49 -> 45 -> 41 -> 40.5°K; Alaska'nın içi buzsuz
    na = (lon > -141) & (lon < -52)
    sinir = np.interp(lon, [-141, -125, -110, -100, -95, -88, -80, -72, -52], [60, 48, 49, 47, 43, 39, 41, 41, 45])
    b |= na & (lat > sinir)
    b |= (lon >= -170) & (lon <= -141) & (lat > 58) & (lat < 61)                         # Alaska güney kıyısı
    b |= (lon > -75) & (lon < -10) & (lat > 59)                                           # Grönland, İzlanda
    # Avrupa: İrlanda ve Britanya ~51.5°K, kıta ~52.5°K, doğuda Barents-Kara
    av = (lon >= -11) & (lon < 100)
    sinir = np.interp(lon, [-11, -5, 2, 10, 20, 30, 40, 50, 60, 70, 100], [51.5, 51.5, 52.5, 52.5, 52.0, 54.0, 60.0, 64.0, 66.0, 68.0, 72.0])
    b |= av & (lat > sinir)
    return b


def smu_tablo():
    K, S, T = {}, {}, {}
    for r in csv.DictReader(open(os.path.join(HAM, "hwsd", "smu.csv"))):
        i = int(r["HWSD2_SMU_ID"]); pay = float(r["SHARE"] or 0)
        if r["WRB2"] in ("GG", "WR", "IS", "ND", ""):
            continue
        rd = int(r["ROOT_DEPTH"] or 1)
        T[i] = T.get(i, 0) + pay
        K[i] = K.get(i, 0) + pay * (rd == 4)
        S[i] = S.get(i, 0) + pay * (rd >= 3)
    n = 65536
    k = np.full(n, np.nan, np.float32); s = np.full(n, np.nan, np.float32); t = np.zeros(n, np.float32)
    for i, v in T.items():
        if v >= 50:
            k[i] = K[i] / v; s[i] = S[i] / v; t[i] = v
    return k, s


def main():
    onb = os.path.join(os.environ.get("TK_ONBELLEK", "/tmp"), "tk_ornek.npz")
    if os.path.exists(onb) and not os.environ.get("TK_YENIDEN"):
        D = dict(np.load(onb))
        return modelle(D)
    rng = np.random.default_rng(3)
    kt, st = smu_tablo()
    hw = np.memmap(os.path.join(HAM, "hwsd", "HWSD2.bil"), dtype="<u2", mode="r", shape=(21600, 43200))
    P = sum(np.array(Image.open(os.path.join(HAM, "wc", "wc2.1_2.5m_prec_%02d.tif" % m))) for m in range(1, 13))
    Tm = np.stack([np.array(Image.open(os.path.join(HAM, "wc", "wc2.1_2.5m_tavg_%02d.tif" % m))) for m in range(1, 13)])
    Tm[Tm < -1e30] = np.nan
    T = np.nanmean(Tm, 0); Tc = np.nanmin(Tm, 0); del Tm
    f = h5py.File(os.path.join(HAM, "etopo60s.nc"), "r")
    lat60 = f["lat"][:]                                  # güneyden kuzeye
    ayar = json.load(open(os.path.join(BURASI, "yersekli_ayar.json"), encoding="utf-8"))
    parca = []
    # enlem bantları, 10° (+1° pay), -56..72
    for la0 in range(-56, 72, 10):
        la1 = min(la0 + 10, 72)
        i0 = int(np.searchsorted(lat60, la0 - 1)); i1 = int(np.searchsorted(lat60, la1 + 1))
        i0 -= i0 % 2; i1 -= i1 % 2
        z = f["z"][i0:i1, :].astype(np.float32)
        z = z.reshape(z.shape[0] // 2, 2, z.shape[1] // 2, 2).mean((1, 3))[::-1]   # kuzeyden güneye, 0,0333°
        lat = (lat60[i0:i1].reshape(-1, 2).mean(1))[::-1]
        lon = -180 + (np.arange(z.shape[1]) + 0.5) * ADIM
        kara = z > 0
        dy = np.radians(ADIM) * R_M; dx = dy * np.cos(np.radians(lat))
        s = Y.siniflandir(z, kara, dy, dx, ayar["pencere"], ayar["esik"], ayar["fark_carpan"], ayar.get("cogunluk", 0))
        e = Y.egim(np.where(kara, z, 0), dy, dx)
        fark = ndimage.maximum_filter(np.where(kara, z, -1e9), 5) - ndimage.minimum_filter(np.where(kara, z, 1e9), 5)
        bant = (lat >= la0) & (lat < la1)
        sec = kara & bant[:, None] & (rng.random(z.shape) < 1.0 / ORNEK)
        ii, jj = np.nonzero(sec)
        la_, lo_ = lat[ii], lon[jj]
        hi = np.clip(((90 - la_) * 120).astype(int), 0, 21599); hj = np.clip(((lo_ + 180) * 120).astype(int), 0, 43199)
        smu = np.asarray(hw[hi, hj]).astype(int)
        wi = np.clip(((90 - la_) * 24).astype(int), 0, 4319); wj = np.clip(((lo_ + 180) * 24).astype(int), 0, 8639)
        parca.append(dict(lat=la_, lon=lo_, egim=e[ii, jj], fark=fark[ii, jj], s4=Y.dortlu(s)[ii, jj], z=z[ii, jj],
                          P=P[wi, wj], T=T[wi, wj], Tc=Tc[wi, wj], K=kt[np.minimum(smu, 65535)], S=st[np.minimum(smu, 65535)]))
        print("bant %d..%d: %d örnek" % (la0, la1, len(ii)), flush=True)
    D = {k: np.concatenate([p[k] for p in parca]) for k in parca[0]}
    D["buz"] = buz_lgm(D["lat"], D["lon"])
    ok = np.isfinite(D["K"]) & np.isfinite(D["S"]) & np.isfinite(D["T"]) & (D["P"] >= 0) & ~((D["lon"] > -75) & (D["lon"] < -10) & (D["lat"] > 59))
    D = {k: v[ok] for k, v in D.items()}
    np.savez_compressed(onb, **D)
    modelle(D)


def glim(lat, lon):
    """GLiM 0,5° (GLIM_DIR/glim_wgs84_0point5deg.txt.asc, Classnames.txt): LIT küme numarası, bilinmiyorsa -1."""
    yol = os.environ.get("GLIM_DIR", "")
    ad = {}
    for r in csv.reader(open(os.path.join(yol, "Classnames.txt")), delimiter=";"):
        if r[0] != "OBJECTID":
            ad[int(r[1])] = r[3].strip('"')
    a = np.loadtxt(os.path.join(yol, "glim_wgs84_0point5deg.txt.asc"), skiprows=6).astype(int)
    i = np.clip(((90 - lat) / 0.5).astype(int), 0, 359); j = np.clip(((lon + 180) / 0.5).astype(int), 0, 719)
    v = a[i, j]
    lut = np.full(max(ad) + 2, -1, int)
    for k, c in ad.items():
        if c in TK.GLIM_LIT:
            lut[k] = TK.LIT.index(TK.GLIM_LIT[c])
    return np.where(v > 0, lut[np.clip(v, 0, len(lut) - 1)], -1)


def modelle(D):
    D["lit"] = glim(D["lat"], D["lon"])
    ok = D["lit"] >= 0
    print("GLiM sınıfı olan örnek: %%%.1f" % (100 * ok.mean()))
    D = {k: v[ok] for k, v in D.items()}
    X = TK.ozellik(D["egim"], D["fark"], D["s4"], D["z"], D["P"], D["T"], D["Tc"], D["buz"], D["lit"])
    w = np.cos(np.radians(D["lat"]))
    blok = ((np.floor((D["lat"] + 90) / 20) + np.floor((D["lon"] + 180) / 20)) % 2).astype(int)
    sonuc = {"ornek": int(len(w))}
    for hedef in ("K", "S"):
        y = D[hedef]
        cv = np.zeros_like(y)
        for b in (0, 1):
            k, mu, sd = TK.lojistik_kur(X[blok == b], y[blok == b], w[blok == b])
            cv[blok != b] = TK.tahmin(k, mu, sd, X[blok != b])
        r = np.corrcoef(cv, y)[0, 1]
        ort = np.average(y, weights=w)
        r2 = 1 - np.average((y - cv) ** 2, weights=w) / np.average((y - ort) ** 2, weights=w)
        k, mu, sd = TK.lojistik_kur(X, y, w)
        sonuc[hedef] = {"b": k.tolist(), "mu": mu.tolist(), "sd": sd.tolist(), "r_cv": round(float(r), 3), "r2_cv": round(float(r2), 3),
                        "ortalama": round(float(ort), 4), "tahmin_ort": round(float(np.average(TK.tahmin(k, mu, sd, X), weights=w)), 4)}
        print("%s: ortalama %.3f, çapraz doğrulama r %.3f, R² %.3f" % (hedef, ort, r, r2))
        for g, c in zip(["sabit"] + TK.GIRDI, k):
            print("   %-11s %+.3f" % (g, c))
        # yer şekline ve buza göre gözlenen / tahmin
        for ad, m in [("ova", D["s4"] == 1), ("masa", D["s4"] == 2), ("tepe", D["s4"] == 3), ("dağ", D["s4"] == 4), ("buzlu", D["buz"])] + [(l, D["lit"] == i) for i, l in enumerate(TK.LIT)]:
            print("   %-6s gözlenen %.3f  tahmin %.3f" % (ad, np.average(y[m], weights=w[m]), np.average(cv[m], weights=w[m])))
    # yaygınlık eşleme: beklenen payın eşiği, sınıfın alanı gözlenenle eşit olacak biçimde
    pK = TK.tahmin(np.array(sonuc["K"]["b"]), np.array(sonuc["K"]["mu"]), np.array(sonuc["K"]["sd"]), X)
    pS = np.maximum(TK.tahmin(np.array(sonuc["S"]["b"]), np.array(sonuc["S"]["mu"]), np.array(sonuc["S"]["sd"]), X), pK)

    def esik(p, hedef_pay):
        o = np.argsort(-p); cw = np.cumsum(w[o]) / w.sum()
        return float(p[o][np.searchsorted(cw, hedef_pay)])
    gK = float(np.average(D["K"] >= 0.5, weights=w)); gS = float(np.average(np.maximum(D["S"], D["K"]) >= 0.5, weights=w))
    sonuc["esik_K"] = esik(pK, gK); sonuc["esik_S"] = esik(pS, gS)
    cg = TK.sinifla(D["K"], np.maximum(D["S"], D["K"]), 0.5, 0.5); ct = TK.sinifla(pK, pS, sonuc["esik_K"], sonuc["esik_S"])
    sonuc["sinif_dunya_gozlenen"] = [round(float(np.average(cg == k, weights=w)), 4) for k in range(3)]
    sonuc["sinif_dunya_model"] = [round(float(np.average(ct == k, weights=w)), 4) for k in range(3)]
    sonuc["sinif_isabet"] = round(float(np.average(cg == ct, weights=w)), 3)
    sonuc["sinif_isabet_hep_derin"] = round(float(np.average(cg == 2, weights=w)), 3)
    print("eşikler K %.3f S %.3f; sınıf payları gözlenen %s, model %s; isabet %.3f (hepsine derin demek %.3f)" % (
        sonuc["esik_K"], sonuc["esik_S"], sonuc["sinif_dunya_gozlenen"], sonuc["sinif_dunya_model"], sonuc["sinif_isabet"], sonuc["sinif_isabet_hep_derin"]))
    for ad, mm in [("ova", D["s4"] == 1), ("masa", D["s4"] == 2), ("tepe", D["s4"] == 3), ("dağ", D["s4"] == 4)] + [(l, D["lit"] == i) for i, l in enumerate(TK.LIT)]:
        print("   %-9s sığ+kayalık baskın: gözlenen %.2f, model %.2f" % (ad, np.average(cg[mm] < 2, weights=w[mm]), np.average(ct[mm] < 2, weights=w[mm])))
    json.dump(sonuc, open(os.path.join(BURASI, "toprak_kalinlik_ayar.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
