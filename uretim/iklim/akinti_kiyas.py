# -*- coding: utf-8 -*-
"""akinti_alan.py'nin katsayılarını gerçek Dünya'da sınar.

NCEP 10 m rüzgârından (gercek/veri/ruzgar.png) hesaplanan yüzey akıntısını
Küresel Sürüklenen Şamandıra Programı'nın aylık iklimsel akıntısıyla
(gercek/veri/akinti.png) 1 derecede karşılaştırır. Kara maskesi OISST'nin
veri olmayan hücreleri (gercek/veri/deniz.png).

    python uretim/iklim/akinti_kiyas.py [ekman=0.02 derinlik=400 kiyi=0 ...]
    python uretim/iklim/akinti_kiyas.py girdap     (girdap kuralının ölçümü)

Ölçüler (yıllık ortalama, alan ağırlıklı, 60°G-60°K arası şamandıra verisi olan deniz):
  yön uyumu: iki vektör arasındaki açının kosinüsünün hız ağırlıklı ortalaması
  vektör ilişkisi: u ve v birlikte Pearson
  hız oranı: model ortalama hızı / gözlem ortalama hızı
  kuşaklar: enlem kuşağına göre ortalama hız (model / gözlem)
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import akinti_alan as A  # noqa: E402

KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
VERI = os.path.join(KOK, "gercek", "veri")


def oku():
    r = np.asarray(Image.open(os.path.join(VERI, "ruzgar.png")), float).reshape(12, 180, 360, 3)
    u, v = r[..., 0] / 4 - 32, r[..., 1] / 4 - 32
    d = np.asarray(Image.open(os.path.join(VERI, "deniz.png"))).reshape(12, 360, 720, 3)
    deniz05 = (d[..., 2] == 255).any(0)
    kara = deniz05.reshape(180, 2, 360, 2).mean(axis=(1, 3)) < 0.5
    a = np.asarray(Image.open(os.path.join(VERI, "akinti.png")), float).reshape(12, 316, 720, 3)
    var = a[..., 2] == 255
    au = np.where(var, a[..., 0] / 50 - 2.5, np.nan); av = np.where(var, a[..., 1] / 50 - 2.5, np.nan)
    # 0.5° (85°K - 73°G) -> 1° global ızgara (90°K - 90°G)
    gu = np.full((12, 180, 360), np.nan); gv = gu.copy()
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        bu = np.nanmean(au.reshape(12, 158, 2, 360, 2), axis=(2, 4))
        bv = np.nanmean(av.reshape(12, 158, 2, 360, 2), axis=(2, 4))
    gu[:, 5:163] = bu; gv[:, 5:163] = bv
    return u, v, kara, gu, gv


def olc(us, vs, gu, gv, kara, lat):
    mu, mv = us.mean(0), vs.mean(0)
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        ou, ov = np.nanmean(gu, 0), np.nanmean(gv, 0)
    w = np.cos(np.radians(lat))[:, None] * np.ones_like(mu)
    m = np.isfinite(ou) & ~kara & (np.abs(lat)[:, None] < 60)
    W = w[m]
    a1, b1, a2, b2 = mu[m], mv[m], ou[m], ov[m]
    hm, ho = np.hypot(a1, b1), np.hypot(a2, b2)
    cosa = (a1 * a2 + b1 * b2) / np.maximum(hm * ho, 1e-9)
    yon = float((cosa * ho * W).sum() / (ho * W).sum())
    x = np.r_[a1, b1]; y = np.r_[a2, b2]; ww = np.r_[W, W]
    xm, ym = (x * ww).sum() / ww.sum(), (y * ww).sum() / ww.sum()
    kor = float(((x - xm) * (y - ym) * ww).sum() / np.sqrt(((x - xm) ** 2 * ww).sum() * ((y - ym) ** 2 * ww).sum()))
    oran = float((hm * W).sum() / (ho * W).sum())
    kus = []
    for a, b in ((-60, -30), (-30, -10), (-10, 10), (10, 30), (30, 60)):
        k = m & (lat[:, None] >= a) & (lat[:, None] < b)
        kus.append((a, b, float(np.hypot(mu, mv)[k].mean() * 100), float(np.hypot(ou, ov)[k].mean() * 100)))
    # en hızlı %1 (batı kenarı akıntıları): model ve gözlem 99. yüzdelik
    p99 = (float(np.percentile(hm, 99) * 100), float(np.percentile(ho, 99) * 100))
    return {"yon": yon, "kor": kor, "oran": oran, "kus": kus, "p99": p99}


def girdap_olc():
    """Şamandıra akıntısının 2°'den küçük ölçekli kalıntısı (girdaplar, kıyı ayrıntısı) büyük ölçekli
    hıza göre: akinti_alan.GIRDAP kuralı (taban + egim·L) buradan."""
    from scipy import ndimage
    a = np.asarray(Image.open(os.path.join(VERI, "akinti.png")), float).reshape(12, 316, 720, 3)
    var = a[..., 2] == 255
    m = var.all(0); d = m.astype(float)
    U = np.where(var, a[..., 0] / 50 - 2.5, 0).mean(0); V = np.where(var, a[..., 1] / 50 - 2.5, 0).mean(0)
    lat = 85 - (np.arange(316) + .5) * 0.5
    g = lambda x: np.where(m, ndimage.gaussian_filter(x * d, 4, mode=("nearest", "wrap"))
                           / np.maximum(ndimage.gaussian_filter(d, 4, mode=("nearest", "wrap")), 1e-6), 0)
    Ul, Vl = g(U), g(V); e = np.hypot(U - Ul, V - Vl); L = np.hypot(Ul, Vl)
    k = m & (np.abs(lat)[:, None] < 60)
    for lo, hi in ((0, .05), (.05, .1), (.1, .2), (.2, .4), (.4, 2)):
        kk = k & (L >= lo) & (L < hi)
        print("  L %2.0f-%2.0f cm/s  ortalama L %4.1f  kalinti %4.1f cm/s  (kural %4.1f)" % (
            lo * 100, hi * 100, L[kk].mean() * 100, np.sqrt((e[kk] ** 2).mean()) * 100,
            (A.GIRDAP["taban"] + A.GIRDAP["egim"] * L[kk].mean()) * 100))


def main():
    if sys.argv[1:] == ["girdap"]:
        return girdap_olc()
    u, v, kara, gu, gv = oku()
    lat = 90 - (np.arange(180) + 0.5); lon = -180 + (np.arange(360) + 0.5)
    prm = {}
    for a in sys.argv[1:]:
        k, d = a.split("="); prm[k] = float(d)
    om = 2 * np.pi / (23.934 * 3600)
    kiyi = prm.pop("kiyi", 1.0)
    us, vs = A.yuzey_akinti(u, v, kara, lat, lon, om, 6.371e6, True, 1, prm)
    if kiyi:   # uret.py'deki gibi: yumusat, sonra kıyıya uydur (girdapsız: rastgele konum ölçüyü bozar)
        us, vs = A.yumusat(us, vs, kara)
        us, vs = A.kiyiya_uydur(us, vs, kara, lat, np.radians(1.0), np.radians(1.0), True)
    o = olc(us, vs, gu, gv, kara, lat)
    print("katsayi", dict(A.VARSAYILAN, **prm))
    print("yon uyumu %.3f  vektor iliskisi %.3f  hiz orani %.2f  en hizli %%1: model %.0f / gozlem %.0f cm/s"
          % (o["yon"], o["kor"], o["oran"], *o["p99"]))
    for a, b, hm, ho in o["kus"]:
        print("  %4d..%4d  model %5.1f  gozlem %5.1f cm/s" % (a, b, hm, ho))
    if os.environ.get("AKINTI_NPZ"):
        np.savez_compressed(os.environ["AKINTI_NPZ"], us=us, vs=vs, gu=gu, gv=gv, kara=kara)


if __name__ == "__main__":
    main()
