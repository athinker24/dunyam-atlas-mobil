"""Tarım ve hayvanın ortak su erişimi fonksiyonları.

Kaldırılan Yaşanabilirlik katmanından (2 Aralık; belgesi `belge/gecmis/GUNLUK.md` §4) kalanlar: nehir sınıfı
(`nehir_sinifi`), nehir ve göl kıyısına uzaklıktan su erişimi ağırlığı (`su_agirligi`; tarımın "nehirle sulamalı"
varyantı ve hayvanların sulak alanı) ve pürüzsüz basamak (`ss`). Katmanın kendisi (endeks, sınıflar, görseller) silindi.
"""
import json, os
import numpy as np
from scipy import ndimage
import sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)))); import yollar as _Y  # noqa: E402

KOK = _Y.KOK


def ss(x, a, b):
    """0 (x <= a) .. 1 (x >= b), pürüzsüz; a > b ise ters yönde."""
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def nehir_sinifi(lat, lon, shape):
    """data/su.json'daki çizilen nehirler (0.01° fark kodlu, tepe başına
    10·log10 debi) ızgaraya işlenir; hücreden geçen en büyük debi sınıfı:
    1 < 200 m³/s, 2 < 2000, 3 >= 2000 (0 = nehir yok)."""
    j = json.load(open(os.path.join(KOK, "data", "su.json"), encoding="utf-8"))
    dl, dn = lat[1] - lat[0], lon[1] - lon[0]
    sinif = np.zeros(shape, np.uint8)
    for n in j["nehirler"]:
        kod = np.asarray(n["p"], float).reshape(-1, 2)
        xy = np.cumsum(kod, axis=0) / 100.0
        Q = 10 ** (np.asarray(n["q"], float) / 10.0)
        for i in range(len(xy) - 1):
            (x0, y0), (x1, y1) = xy[i], xy[i + 1]
            adim = max(2, int(np.hypot(x1 - x0, y1 - y0) / (0.4 * abs(dn))) + 1)
            t = np.linspace(0, 1, adim)
            qa = max(Q[i], Q[min(i + 1, len(Q) - 1)])
            c = 1 if qa < 200 else 2 if qa < 2000 else 3
            r = np.round((lat[0] - (y0 + t * (y1 - y0))) / -dl).astype(int)
            k = np.round(((x0 + t * (x1 - x0)) - lon[0]) / dn).astype(int)
            ok = (r >= 0) & (r < shape[0]) & (k >= 0) & (k < shape[1])
            sinif[r[ok], k[ok]] = np.maximum(sinif[r[ok], k[ok]], c)
    return sinif


# koridor yarıçapı (hücre, ~9.7 km): dar = nehrin hemen yanı, tam etki;
# geniş = debiye göre daha büyük alan, etki kosinüsle yumuşakça söner
DAR_R = {1: 1, 2: 2, 3: 3}
GENIS_R = {1: 2.5, 2: 5, 3: 8}
GOL_DAR, GOL_GENIS = 1, 3


def _profil(dist, r, genis):
    if not genis:
        return (dist <= r).astype(np.float32)
    return np.where(dist < r, 0.5 * (1 + np.cos(np.pi * dist / r)), 0).astype(np.float32)


def su_agirligi(sinif, gol, genis, olcek=1.0):
    """0..1 su erişimi ağırlığı: nehir ve göl kıyısına uzaklığa göre. olcek: kaba hücre başına
    ızgara hücresi (ince ızgarada ~2,67; yarıçaplar kaba hücreyle tanımlı, uretim/ortak/ince.py)."""
    R = GENIS_R if genis else DAR_R
    w = np.zeros(sinif.shape, np.float32)
    for c in (1, 2, 3):
        if (sinif >= c).any():
            w = np.maximum(w, _profil(ndimage.distance_transform_edt(~(sinif >= c)), R[c] * olcek, genis))
    dg = ndimage.distance_transform_edt(~gol)
    return np.maximum(w, _profil(dg, (GOL_GENIS if genis else GOL_DAR) * olcek, genis))
