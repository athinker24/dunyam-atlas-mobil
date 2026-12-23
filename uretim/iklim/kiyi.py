# -*- coding: utf-8 -*-
"""Haritanin kiyi cizgisi: sahibin 16k haritasindan isaretli uzaklik (23 Aralik; sahibi: "uygulamada zoom yapinca
kiyilar cok piksellesiyor/karelesiyor"). Once data/doku.png R tuvalin (0,088 derece, ~10 km) ikili kara maskesiydi:
yakinda 10 km'lik basamaklar gorunuyordu. 16k (~3 km) ayni kiyinin incesi: tuval maskesiyle ortusme 0,999.

R = 128 + 42 x uzaklik (doku pikseli, kara +, deniz -, +-3'te kirpilir); R >= 128 yine "kara" demektir. Isaretli uzaklik
ara degerlenince egri verir, kara orani ise basamak. 3 km'den kucuk girintiyi uygulama uretir (app.js kiyiSd): veri degil.

doku.py cagirir. Tek basina kosunca iklimi yeniden hesaplamadan doku.png'nin R ve G'sini (B'de yalniz kiyidaki
bos pikselleri) ve atlas.json surumunu yeniler (~30 sn):  python uretim/iklim/kiyi.py
"""
import hashlib
import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak"))
import yollar as _Y  # noqa: E402

KAT, UST, KESIM = 4, 42.0, 3.0      # piksel basina ornek, R olcegi, kirpma (doku pikseli)


def uzaklik(B, H, W, CH=2048, CW=4096):
    """Isaretli kiyi uzakligi (doku pikseli, kara +); 16k ya da kaydi yoksa None."""
    yol, ky = os.path.join(_Y.GIRDI, "dunyam_ana_16k.png"), os.path.join(_Y.GIRDI, "tektonik", "kayit.json")
    if not (os.path.exists(yol) and os.path.exists(ky)):
        return None
    with open(ky, encoding="utf-8") as fh:
        k = json.load(fh)
    Image.MAX_IMAGE_PIXELS = None
    with Image.open(yol) as im:
        s = np.asarray(im).astype(np.float32)
    esik = float(k["kara_esigi_16k"])
    # kapali havza kara sayilir (motorun land_mask'i gibi): kenara bagli olmayan su kutlesi okyanus degil
    lbl, _ = ndimage.label(s < esik)
    kenar = np.unique(np.r_[lbl[0], lbl[-1], lbl[:, 0], lbl[:, -1]])
    okyanus = np.zeros(lbl.max() + 1, bool); okyanus[kenar[kenar > 0]] = True
    g = np.clip((s - esik) / 600.0, -1, 1)
    g[(lbl > 0) & ~okyanus[lbl]] = 1.0
    del lbl, s
    g = ndimage.gaussian_filter(g, 0.6)
    lat = B[3] - (np.arange(H * KAT) + 0.5) * (B[3] - B[1]) / (H * KAT)
    lon = B[0] + (np.arange(W * KAT) + 0.5) * (B[2] - B[0]) / (W * KAT)
    Y = (((90 - lat) / 180 * CH - 0.5 - k["oy"]) / k["sy"]).astype(np.float32)
    X = (((lon + 180) / 360 * CW - 0.5 - k["ox"]) / k["sx"]).astype(np.float32)

    def serit(a):
        b = min(H, a + 420); a0, b0 = max(0, a - 8), min(H, b + 8)
        YY, XX = np.meshgrid(Y[a0 * KAT:b0 * KAT], X, indexing="ij")
        z = ndimage.map_coordinates(g, [YY, XX], order=1, cval=-1.0) >= 0
        e = ndimage.distance_transform_edt
        # seritte hic kiyi yoksa EDT tanimsiz: kirpma degeri
        ic = e(z) if (~z).any() else np.full(z.shape, 1e3); dis = e(~z) if z.any() else np.full(z.shape, 1e3)
        sd = np.clip(np.where(z, ic - 0.5, 0.5 - dis) / KAT, -KESIM, KESIM)
        return sd.reshape(b0 - a0, KAT, W, KAT).mean((1, 3))[a - a0:b - a0]
    with ThreadPoolExecutor(3) as ex:
        return np.vstack(list(ex.map(serit, range(0, H, 420)))).astype(np.float32)


def kanallar(sd, olcek):
    """R (isaretli uzaklik) ve G (okyanusta kiyiya uzaklik, karekok)."""
    R = np.clip(np.round(128 + sd * UST), 0, 255).astype(np.uint8)
    u = ndimage.distance_transform_edt(R < 128)
    return R, np.clip(np.round(np.sqrt(np.clip(u / (60.0 * olcek / 4), 0, 1)) * 255), 0, 255).astype(np.uint8)


def sinif_doldur(R, sinif):
    """Yeni kiyida ve ~2,5 piksel acigina kadar (uygulamanin urettigi girinti payi) bos piksele en yakin sinif."""
    bos = (R >= 128 - 2.5 * UST) & (sinif == 0)
    if bos.any():
        ij = ndimage.distance_transform_edt(sinif == 0, return_distances=False, return_indices=True)
        sinif = np.where(bos, sinif[tuple(ij)], sinif)
    return sinif


def surum_hesapla(metin):
    """uret.py'nin surum ozeti, yazilmis atlas.json metninden."""
    facts = json.dumps(json.loads(metin)["facts"], ensure_ascii=False)
    h = hashlib.sha1((metin[metin.index(',"data":') + 8:-1] + facts).encode("utf-8"))
    for ad in ("doku.png", "yukseklik.png", "kabartma.jpg", "kabartma_gri.jpg", "kabartma_bir.jpg", "dolasim.png"):
        with open(os.path.join(_Y.DATA, ad), "rb") as fh:
            h.update(fh.read())
    return h.hexdigest()[:10]


if __name__ == "__main__":
    ay, dy = os.path.join(_Y.DATA, "atlas.json"), os.path.join(_Y.DATA, "doku.png")
    metin = open(ay, encoding="utf-8").read(); J = json.loads(metin); g = J["data"]["regions"]["global"]
    print("surum ozeti yeniden hesaplaninca ayni mi:", surum_hesapla(metin) == J["surum"])
    D = np.asarray(Image.open(dy)).copy(); H, W = D.shape[:2]
    sd = uzaklik(g["bounds"], H, W)
    if sd is None:
        sys.exit("16k harita ya da kayit yok")
    eski = D[..., 0] >= 128
    R, G_ = kanallar(sd, g["doku"]["olcek"])
    Image.fromarray(np.dstack([R, G_, sinif_doldur(R, D[..., 2])])).save(dy, optimize=True)
    y = surum_hesapla(metin)
    open(ay, "w", encoding="utf-8").write(re.sub(r'^\{"surum":"[^"]*"', '{"surum":"%s"' % y, metin))
    print("kara pikseli %d -> %d (yeni kara %d, yeni deniz %d), surum %s" % (eski.sum(), (R >= 128).sum(), ((R >= 128) & ~eski).sum(), (eski & (R < 128)).sum(), y))
