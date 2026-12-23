# -*- coding: utf-8 -*-
"""Nehir yatağı değiştirme riski, Dünyam (23 Aralık; sahibi: "Yatak değiştirme riski olayına bakalım", "Tehlike katmanında").

    python uretim/tehlike/yatak.py      # ~1 dk; su zincirinden (ince_ag.py) ve buzul/iklim_kos'tan sonra

Kural yatak_kural.py, katsayılar ayar.json "yatak" (gerçek Dünya: gercek/uret/yatak_ayar.py). Nehir ağı su/ince_ag.py'nin
yönlendirmesi, 3 m³/s üstü. Göller çökel tutar (TE, su/delta.py gibi).

Çıktı: data/tehlike_yatak.json  su.json'daki her nehir noktası için sınıf ve neden (kod aşağıda), deltalar, lejant
       data/tehlike_yatak.png   bu görünümün boş zemini (kara gri, deniz saydam)
Kod: nokta başına bir harf, KOD[sınıf·16 + neden]; neden biti 1 çamur, 2 ova, 4 etek/eğim, 8 ağız. Sınıf 0'da bitler etkenin
düşük olduğunu, öbürlerinde yüksek olduğunu söyler.
"""
import json
import os
import sys
import time

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak"))
import yollar as _Y  # noqa: E402
BURASI = os.path.dirname(os.path.abspath(__file__))
_Y.ekle("tehlike", "su", "buzul", "iklim", "ortak")
import ince_ag  # noqa: E402
import nehir  # noqa: E402
import yatak_kural as YK  # noqa: E402

KOD = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
DEBI = 3.0
NEDEN = 0.35                       # etkenin puana katkısı bunu geçince neden sayılır (VARSAYIM)
AD = ["Kararlı", "Seyrek", "Yüksek", "Çok yüksek"]
RENK = [(92, 132, 158), (232, 190, 70), (226, 112, 36), (178, 20, 30)]


def ag():
    k, G, zf, deniz, gm, sev, kap, _, _ = ince_ag.yuzey()
    al, sr = nehir.yonlendir(zf, deniz, sev, kap); al = np.asarray(al); nx = zf.shape[1]
    dy = 6371 * np.radians(abs(G.dl)); dx = 6371 * np.radians(abs(G.dn)) * np.cos(np.radians(G.lat))
    alan = (dy * dx)[:, None] * np.ones(zf.shape)
    kay = np.where(gm, G.ara(k["P"]) - G.ara(k["Egol"], doldur=False), G.ara(k["R"])) * alan * 1000; kay[deniz] = 0
    q = np.asarray(nehir.debi(al, sr, kay, gm)).ravel() / nehir.SANIYE_YIL
    A = np.where(deniz, 0, alan).ravel(); R = np.maximum(zf, 0).ravel().copy(); TA = np.zeros(zf.size); gf = gm.ravel()
    for c in np.asarray(sr)[::-1]:                     # yukarıdan aşağı: havza alanı, en yüksek nokta, göl arkası alan
        d = al[c]
        if d >= 0:
            A[d] += A[c]; R[d] = max(R[d], R[c]); TA[d] += A[c] if gf[c] else TA[c]
    n = np.where((q >= DEBI) & ~gf & ~deniz.ravel())[0]; yeni = np.full(zf.size, -1); yeni[n] = np.arange(len(n))
    a = np.maximum(al[n], 0); dn = np.where(al[n] >= 0, yeni[a], -1); r, c = n // nx, n % nx
    L = np.clip(np.hypot((a // nx - r) * dy, (a % nx - c) * dx[r]) * ince_ag.BOY_DUZ, 1, 8)
    I = np.load(_Y.U("buzul", "_iklim_bugun025.npz")); T = I["T"].mean(0)
    T = T[np.abs(I["lat"][None] - G.lat[:, None]).argmin(1)][:, np.abs(I["lon"][None] - G.lon[:, None]).argmin(1)]
    F = YK.ozellik(dn, L, q[n], A[n], r, c, zf, ~deniz & ~gm, T, G.lat, en_yuksek=R[n])
    F["C"] = F["C"] * (1 - np.clip(TA[n] / np.maximum(A[n], 1), 0, 1))
    return F, dn, q[n], G.lon[c], G.lat[r]


def main():
    t0 = time.time()
    P = json.load(open(os.path.join(BURASI, "ayar.json"), encoding="utf-8"))["yatak"]
    F, dn, q, x, y = ag(); g, K = YK.puan(F, dn, P); s = np.digitize(g, P["esik"])
    K = np.c_[K[:, 0], K[:, 1], K[:, 2] + K[:, 3], K[:, 4]]
    neden = ((np.where(s[:, None] == 0, -K, K) > NEDEN) * np.array([1, 2, 4, 8])).sum(1)
    # su.json noktaları: yakın ve debisi yakın düğüm (birleşmede öbür kolun düğümü seçilmesin)
    kx = np.cos(np.radians(40)); ag_ = cKDTree(np.c_[x * kx, y, 0.03 * np.log(q)])
    S = json.load(open(os.path.join(_Y.DATA, "su.json"), encoding="utf-8"))

    def bul(xy, qq):
        return ag_.query(np.c_[xy[:, 0] * kx, xy[:, 1], 0.03 * np.log(np.maximum(qq, 1))])
    kod, boy, uzak = [], np.zeros(4), []
    for n in S["nehirler"]:
        xy = np.cumsum(np.asarray(n["p"], float).reshape(-1, 2), 0) / 100
        d, i = bul(xy, 10 ** (np.asarray(n["q"], float) / 10)); uzak.append(d)
        kod.append("".join(KOD[s[j] * 16 + neden[j]] for j in i))
        km = np.hypot(np.diff(xy[:, 0]) * np.cos(np.radians(xy[1:, 1])), np.diff(xy[:, 1])) * 111.2
        boy += np.bincount(s[i][1:], weights=km, minlength=4)
    uzak = np.concatenate(uzak); print("nokta-düğüm uzaklığı (°) %%50 %.3f %%99 %.3f" % tuple(np.percentile(uzak, [50, 99])))
    delta = "".join(KOD[s[int(bul(np.array([d["agiz"][::-1]], float), np.array([float(d["q"])]))[1][0])] * 16] for d in S["deltalar"])
    o = P["olay_pay"]; yz = lambda v: "%" + ("%.0f" % (100 * v))
    J = dict(ne="Nehir yatağı değiştirme riski (uretim/tehlike/yatak.py); n: su.json nehirleriyle aynı sırada, nokta başına bir harf",
             kod=KOD, n=kod, delta=delta,
             tehlike=dict(ad="Yatak değiştirme", kisa="Yatak", renk=list(RENK[3]), sinif_ad=AD, tonlar=[list(r) for r in RENK],
                          pay=(boy / boy.sum()).round(4).tolist(),
                          ne="Nehrin yatağını doldurup taşkında ovada yeni bir yatağa atlama eğilimi (Sarı Nehir gibi).",
                          kaynak="Çamur yoğunluğu, ova genişliği, dağ eteğine ve ağza yakınlık, eğim; gerçek Dünya'da uydudan görülen 174 yatak değişimine ayarlı.",
                          olcut="gerçek Dünya nehir boyunun en riskli %%5'i çok yüksek (olayların %s'si), sonraki %%10'u yüksek (%s), sonraki %%25'i seyrek (%s), kalanı kararlı (%s)" % tuple(yz(v) for v in o[::-1])))
    with open(os.path.join(_Y.DATA, "tehlike_yatak.json"), "w", encoding="utf-8") as fh:
        json.dump(J, fh, ensure_ascii=False, separators=(",", ":"))
    # boş zemin: tehlike haritalarıyla aynı ızgara ve kara maskesi
    im = Image.open(os.path.join(_Y.DATA, "tehlike_taskin.png")); bos = json.load(open(os.path.join(_Y.DATA, "tehlike.json"), encoding="utf-8"))["bos"]
    z = Image.fromarray((np.asarray(im) > 0).astype(np.uint8), "P"); z.putpalette([0, 0, 0] + bos + [0, 0, 0] * 254)
    z.save(os.path.join(_Y.DATA, "tehlike_yatak.png"), optimize=True, transparency=0)
    print("boy payı", dict(zip(AD, (boy / boy.sum()).round(3))), "%.0f sn" % (time.time() - t0))


if __name__ == "__main__":
    main()
