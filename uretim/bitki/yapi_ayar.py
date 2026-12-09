"""Bitki yapısı eşiklerini gerçek Dünya'da ayarlar (9 Aralık): WorldClim 2.1 10' iklimi üstünde Dünyam'ın biyom kuralları
(bitki.py siniflandir ve yangın), sonra yapi.py'nin eşikleri Ramankutty ve Foley 1999'un yapısal sınıflarına en çok uyacak
biçimde koordinat taramasıyla seçilir. Ölçüt alan ağırlıklı uyum (buzsuz kara, RF'nin tanımlı olduğu yer).

    python uretim/bitki/yapi_ayar.py gercek/_ham/yapi      # ~2 dk; içinde wc/ (wc2.1_10m_*.tif), vegtype_5min.nc

İndirme: SAGE potveg_nc.tar.gz (gercek/README.md), WorldClim 2.1 10' tavg, prec, elev. Çıktı yapi_ayar.json.
"""
import json, os, sys, time
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y  # noqa: E402
_Y.ekle("bitki", "ortak", "su", "iklim")
import bitki as BK  # noqa: E402
import yapi as YP  # noqa: E402
import ince  # noqa: E402
import uret  # noqa: E402
from motor import koppen  # noqa: E402

RF_YAPI = {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 1, 9: 2, 10: 4, 11: 3, 12: 6, 13: 5, 14: 7, 15: 7}


def tif(yol):
    Image.MAX_IMAGE_PIXELS = None
    return np.asarray(Image.open(yol), np.float32)


def gercek_girdi(ham, rf_oku=True):
    """WorldClim 2.1 10' iklimi üstünde Dünyam'ın biyom kuralları (bitki.py siniflandir ve yangın). toprak_ayar.py de kullanır."""
    T = np.stack([tif(os.path.join(ham, "wc", "wc2.1_10m_tavg_%02d.tif" % m)) for m in range(1, 13)])
    P = np.stack([tif(os.path.join(ham, "wc", "wc2.1_10m_prec_%02d.tif" % m)) for m in range(1, 13)])
    z = tif(os.path.join(ham, "wc", "wc2.1_10m_elev.tif"))
    kara = (T[0] > -1e3) & (P[0] >= 0)
    T = np.where(kara, T, 0); P = np.where(kara, P, 0); z = np.where(kara, z, 0)
    H, W = z.shape
    lat = 90 - (np.arange(H) + 0.5) * 180 / H
    rf = None
    if rf_oku:
        import netCDF4
        with netCDF4.Dataset(os.path.join(ham, "vegtype_5min.nc")) as d:
            rf = np.asarray(d["vegtype"][0, 0]).astype(np.float32)
        rf = np.where(rf > 100, 0, rf).astype(np.int16)
        # 5' -> 10' çoğunluk (2 x 2)
        r4 = rf.reshape(H, 2, W, 2).transpose(0, 2, 1, 3).reshape(H, W, 4)
        sayi = np.stack([(r4 == c).sum(-1) for c in range(16)], -1); sayi[..., 0] = 0
        rf = np.where(sayi.max(-1) > 0, sayi.argmax(-1), 0)
    w = uret.dunya_yukle()
    PE, AET, buz = ince.su_dengesi(T, P, lat, w)
    PEy = PE.sum(0)
    alfa = np.clip(np.where(PEy > 1, AET / np.maximum(PEy, 1), 1.0), 0, 1)
    ay = np.array([31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])[:, None, None]
    Tc, Tw = T.min(0), T.max(0)
    g5 = (np.maximum(T - 5, 0) * ay).sum(0); g0 = (np.maximum(T, 0) * ay).sum(0)
    K = koppen.classify(T, P)
    kb = BK.siniflandir(Tc, Tw, g5, g0, alfa, buz, K)
    kuru = ((T > 5) & (P < 0.5 * PE)).any(0)
    n = max(3, int(round(BK.YANGIN_PENCERE_KM / (180 / H * 111.0))) | 1)
    zz = np.maximum(z, 0)
    rolyef = ndimage.maximum_filter(zz, n, mode=("nearest", "wrap")) - ndimage.minimum_filter(zz, n, mode=("nearest", "wrap"))
    yo = BK.yangin_maske(kb, alfa, BK.su_acigi(P, PE), PEy, kuru, rolyef)
    kb[yo] = BK.yangin_hedef(Tc)[yo]
    kb[~kara] = 0
    return dict(T=T, P=P, z=z, kara=kara, lat=lat, rf=rf, alfa=alfa, Tc=Tc, Tw=Tw, g5=g5, kb=kb, PE=PE)


def main(ham):
    t0 = time.time()
    G = gercek_girdi(ham)
    T, P, z, kara, lat, rf, alfa, g5, kb = (G[k] for k in ("T", "P", "z", "kara", "lat", "rf", "alfa", "g5", "kb"))
    H, W = z.shape
    gozlem = np.zeros_like(kb)
    for a, b in RF_YAPI.items():
        gozlem[rf == a] = b
    gec = kara & (gozlem > 0) & (lat[:, None] > -60)
    wgt = np.cos(np.radians(lat))[:, None] * gec
    print("girdiler %.0f s, geçerli kara %d" % (time.time() - t0, gec.sum()), flush=True)

    def uyum(E):
        y = YP.yapi_sinifla(kb, alfa, g5, E)
        return float((wgt * (y == gozlem)).sum() / wgt.sum())

    E = dict(YP.VARSAYILAN)
    once = uyum(E)
    IZGARA = {"orman_acik_alfa": np.arange(0.20, 0.81, 0.05), "orman_acik_gdd5": np.arange(200, 1201, 100.0),
              "savan_otlak_alfa": np.arange(0.0, 0.61, 0.05), "kurak_cali_alfa": np.arange(0.05, 0.61, 0.05),
              "col_seyrek_alfa": np.arange(0.0, 0.31, 0.02), "soguk_otlak_alfa": np.arange(0.10, 0.71, 0.05),
              "soguk_seyrek_alfa": np.arange(0.0, 0.31, 0.02)}
    for tur in range(3):
        for k, aday in IZGARA.items():
            en, eniyi = -1, E[k]
            for v in aday:
                E2 = dict(E); E2[k] = float(v)
                if E2["soguk_seyrek_alfa"] > E2["soguk_otlak_alfa"]:
                    continue
                u = uyum(E2)
                if u > en + 1e-6:
                    en, eniyi = u, float(v)
            E[k] = round(eniyi, 3)
        print("tur %d: uyum %.3f %s" % (tur, uyum(E), E), flush=True)
    y = YP.yapi_sinifla(kb, alfa, g5, E)
    # yalnız biyomdan (eşiksiz eşleme) karşılaştırma için: ormanlar kapalı, kuru kenar bölünmez
    E0 = dict(E, orman_acik_alfa=0.0, orman_acik_gdd5=0.0, savan_otlak_alfa=0.0)
    pay_g = {YP.YAPI_AD[c]: round(float((wgt * (gozlem == c)).sum() / wgt.sum()), 4) for c in YP.YAPI}
    pay_m = {YP.YAPI_AD[c]: round(float((wgt * (y == c)).sum() / wgt.sum()), 4) for c in YP.YAPI}
    kar = {YP.YAPI_AD[c]: {YP.YAPI_AD[d]: round(float((wgt * (gozlem == c) * (y == d)).sum() / max((wgt * (gozlem == c)).sum(), 1e-9)), 3)
                           for d in YP.YAPI} for c in YP.YAPI}
    son = uyum(E)
    print("uyum: varsayılan %.3f, yalnız biyom %.3f, ayarlı %.3f" % (once, uyum(E0), son))
    for c in YP.YAPI:
        print("  %-14s gözlem %%%4.1f  model %%%4.1f  doğru %%%4.1f" % (YP.YAPI_AD[c], 100 * pay_g[YP.YAPI_AD[c]], 100 * pay_m[YP.YAPI_AD[c]],
                                                                    100 * kar[YP.YAPI_AD[c]][YP.YAPI_AD[c]]))
    json.dump(dict(ne="Bitki yapısı eşikleri, gerçek Dünya'da ayarlı (uretim/bitki/yapi_ayar.py)",
                   kaynak="WorldClim 2.1 10'; Ramankutty ve Foley 1999 potansiyel bitki örtüsü (SAGE), 5' -> 10' çoğunluk",
                   esik=E, uyum=round(son, 4), uyum_varsayilan=round(once, 4), uyum_yalniz_biyom=round(uyum(E0), 4),
                   pay_gozlem=pay_g, pay_model=pay_m, karisiklik=kar),
              open(YP.AYAR, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    np.savez_compressed(os.path.join(os.path.dirname(YP.AYAR), "_yapi_ayar.npz"), y=y, gozlem=gozlem, kb=kb)


if __name__ == "__main__":
    main(sys.argv[1])
