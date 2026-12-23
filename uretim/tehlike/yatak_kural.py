# -*- coding: utf-8 -*-
"""Nehir yatağı değiştirme (avülsiyon) riski: iki dünyada aynı koşulan kural. Yöntem README.md, "Yatak değiştirme".

Girdi bir nehir ağıdır (her düğüm ~4 km: aşağı komşu, boy, debi, havza alanı) ve 1/30° dolayında yükseklik. Ayar
gercek/uret/yatak_ayar.py (gerçek Dünya, 174 olay), uygulama yatak.py (Dünyam). Yalnız numpy.
"""
import numpy as np

ETKEN = ("camur", "ova", "etek", "egim", "agiz")
SINIF_PAY = (0.60, 0.85, 0.95)     # sınıf sınırları: gerçek Dünya nehir boyunun bu paylarında (VARSAYIM)


def sira(dn):
    """Yukarıdan aşağıya düğüm sırası."""
    n = len(dn); der = np.bincount(dn[dn >= 0], minlength=n); o = np.empty(n, int); k = 0
    y = list(np.where(der == 0)[0])
    while y:
        i = y.pop(); o[k] = i; k += 1; d = dn[i]
        if d >= 0:
            der[d] -= 1
            if der[d] == 0:
                y.append(d)
    if k != n:
        raise ValueError("nehir ağında döngü var")
    return o


def ana_kol(dn, Q):
    """Her düğümün en büyük debili yukarı komşusu (-1: kaynak)."""
    ana = np.full(len(dn), -1)
    for i in np.argsort(Q, kind="stable"):
        if dn[i] >= 0:
            ana[dn[i]] = i
    return ana


def ozellik(dn, L, Q, A, r, c, z, kara, T, lat, en_yuksek=None, uz=25.0):
    """dn aşağı düğüm, L km, Q m³/s, A havza km², r/c ızgara yeri, z m, kara (göl hariç), T °C (z ızgarası)."""
    n = len(dn); H, W = z.shape; o = sira(dn); ana = ana_kol(dn, Q)
    zz = np.where(kara, z, np.inf); m = np.full(n, np.inf)
    for a in (-1, 0, 1):                               # vadi tabanı: 3x3 en alçak kara
        for b in (-1, 0, 1):
            m = np.minimum(m, zz[np.clip(r + a, 0, H - 1), (c + b) % W])
    m = np.maximum(np.where(np.isfinite(m), m, 0), 0)
    for i in o:                                        # yatak akış aşağı yükselmez
        d = dn[i]
        if d >= 0 and ana[d] == i and m[d] > m[i]:
            m[d] = m[i]
    son = np.zeros(n)                                  # suya (deniz, göl) uzaklık, km
    for i in o[::-1]:
        son[i] = L[i] + (son[dn[i]] if dn[i] >= 0 else 0)

    def ilerle(yon, km):
        i = np.arange(n); y = np.zeros(n); ak = np.ones(n, bool)
        while True:
            j = yon[i]; ak &= (j >= 0) & (y < km)
            if not ak.any():
                return m[i], y
            y[ak] += (L[i][ak] + L[j][ak]) / 2; i = np.where(ak, j, i)
    za, ya = ilerle(dn, uz); zu, yu = ilerle(ana, uz); zU, yU = ilerle(ana, 4 * uz)
    S = np.maximum((zu - za) / np.maximum(yu + ya, 3), 0.01)          # ±25 km eğim, m/km
    Su = np.maximum((zU - zu) / np.maximum(yU - yu, 3), 0.01)         # 25-100 km yukarının eğimi
    if en_yuksek is None:                                             # havzanın en yüksek noktası
        en_yuksek = np.zeros(n)
        for a in (-3, 0, 3):
            for b in (-3, 0, 3):
                en_yuksek = np.maximum(en_yuksek, z[np.clip(r + a, 0, H - 1), (c + b) % W])
    au = np.zeros(n); np.add.at(au, dn[dn >= 0], A[dn >= 0])
    Y = np.maximum(A - au, 1.0); TA = T[r, c] * Y; R = np.asarray(en_yuksek, float).copy()
    for i in o:
        d = dn[i]
        if d >= 0:
            R[d] = max(R[d], R[i]); TA[d] += TA[i]; Y[d] += Y[i]
    # BQART (Syvitski ve Milliman 2007), su/delta.py ile aynı; kayaç ve insan etkisi 1
    Qs = 6e-4 * (Q * 0.03156) ** 0.31 * np.sqrt(np.maximum(A, 1)) * R / 1000 * np.maximum(TA / Y, 2)
    C = Qs * 1e9 / (Q * 3.156e7)                                      # kg/m³
    cl = np.maximum(np.cos(np.radians(lat[r])), 0.15); pay = np.zeros(n); say = np.zeros(n)
    for a in range(-4, 5):                                            # ova: ~15 km içinde yataktan en çok 10 m yüksek kara payı
        for u in np.linspace(-1, 1, 9):
            rr = np.clip(r + a, 0, H - 1); cc = (c + np.round(u * np.sqrt(16 - a * a) / cl).astype(int)) % W
            k = kara[rr, cc]; say += k; pay += k & (z[rr, cc] < m + 10)
    return dict(S=S, Su=Su, C=C, ova=pay / np.maximum(say, 1), son=son, ana=ana)


def girdi(F):
    return np.c_[np.log10(np.clip(F["C"], 0.01, 10)), np.sqrt(F["ova"]), np.log10(np.clip(F["Su"], 0.03, 30)),
                 np.log10(np.clip(F["S"], 0.03, 10)), np.exp(-F["son"] / 60)]


def duzle(g, dn, ana, tur=12):
    """Kol boyunca ~±15 km ortalama (12 tur üçlü): sınıf tek düğümde bir gidip gelmesin."""
    for _ in range(tur):
        a = np.where(ana >= 0, g[ana], g); b = np.where(dn >= 0, g[dn], g)
        g = (a + g + b) / 3
    return g


def puan(F, dn, A):
    """(puan, etken katkıları n x 5); A = ayar.json "yatak"."""
    K = (girdi(F) - np.array(A["ort"])) / np.array(A["sapma"]) * np.array(A["katsayi"])
    return duzle(K.sum(1), dn, F["ana"]), K
