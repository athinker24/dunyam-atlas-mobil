"""Yer şekli eşiklerini gerçek Dünya'da ayarla (CLAUDE.md §7.2: eşikler çözünürlüğe duyarlı).

Referans: Copernicus GLO-90 (3″, ~90 m) yüksekliği 3x3 blokla ~270 m'ye indirilir (Karagulle vd. 2017'nin
250 m'sine yakın) ve Hammond'un kendi ölçütüyle (eğim < %8, Dikau vd. 1991'in ~9,8 km'lik penceresi)
sınıflanır; sonra ~30 km'lik çoğunluk süzgeci (Karagulle'nin "bölge"lerine yakın). Deneme: aynı kutular 40x40 blok ortalamasıyla Dünyam'ın ince ızgarasına (0,0333°, ~3,7 km)
indirilir; hafif eğim eşiği, yükseklik farkı çarpanı ve pencere boyu referansa en çok uyacak biçimde taranır.
Ölçüt: dört yer şekli (ova, masa, tepe, dağ) isabeti + 10 sınıf isabeti - sınıf payı sapması.

Copernicus karoları: https://copernicus-dem-90m.s3.amazonaws.com (1°x1°, açık erişim; © DLR e.V. 2010-2014
ve © Airbus Defence and Space GmbH 2014-2018, Copernicus programı, AB ve ESA). Önbellek: COP_DIR ortam değişkeni.
"""
import os, sys, json, subprocess
import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yersekli as Y

COP = os.environ.get("COP_DIR", "cop")
R_M = 6371000.0
N = 3                                      # kutu: N x N karo (derece)
COG = 9                                    # çoğunluk süzgeci, Dünyam pikseli (~30 km); 5, 9, 13 denendi:
                                           # 4 sınıf isabeti 0,82 / 0,84 / 0,85 (büyüdükçe ikisi de sadeleşir)
# (ad, güneybatı karo enlemi, boylamı)
BOLGE = [
    ("Alpler", 45, 7), ("Appalaşlar", 37, -82), ("Ozark", 36, -93), ("Büyük Ovalar", 37, -101),
    ("Colorado Platosu", 36, -112), ("Himalaya", 28, 84), ("Tibet Platosu", 32, 88), ("Orta And", -24, -68),
    ("Hoggar", 22, 5), ("Amazon", -8, -64), ("İskandinavya", 61, 7), ("Dekkan", 18, 75),
    ("Zagros", 29, 51), ("Etiyopya", 9, 38), ("Orta Avustralya", -25, 131), ("Orta Sibirya Platosu", 63, 100),
    ("İç Anadolu", 38, 32), ("Kanada Kalkanı", 48, -80), ("Rus Ovası", 52, 36), ("Kazak bozkırı", 47, 68),
    ("Karoo", -32, 21), ("Doğu Anadolu", 38, 40), ("Fransa ovası", 47, 1), ("Japonya Alpleri", 35, 136),
]


def karo_ad(la, lo):
    ns = "N" if la >= 0 else "S"; ew = "E" if lo >= 0 else "W"
    return "Copernicus_DSM_COG_30_%s%02d_00_%s%03d_00_DEM" % (ns, abs(la), ew, abs(lo))


def karo(la, lo):
    ad = karo_ad(la, lo); yol = os.path.join(COP, ad + ".tif")
    if not os.path.exists(yol) and not os.path.exists(yol + ".yok"):
        r = subprocess.run(["curl", "-s", "-f", "-o", yol, "https://copernicus-dem-90m.s3.amazonaws.com/%s/%s.tif" % (ad, ad)])
        if r.returncode != 0:
            open(yol + ".yok", "w").close()
    if os.path.exists(yol):
        a = np.array(Image.open(yol)).astype(np.float32)
        if a.shape[1] != 1200:                       # yüksek enlemde karo dar: 1200 sütuna
            a = ndimage.zoom(a, (1200 / a.shape[0], 1200 / a.shape[1]), order=1)
        return a
    return np.zeros((1200, 1200), np.float32)        # deniz


def kutu(la0, lo0):
    satirlar = []
    for la in range(la0 + N - 1, la0 - 1, -1):       # kuzeyden güneye
        satirlar.append(np.concatenate([karo(la, lo) for lo in range(lo0, lo0 + N)], axis=1))
    z = np.concatenate(satirlar, axis=0)
    lat = la0 + N - (np.arange(z.shape[0]) + 0.5) / 1200
    return z, lat


def main():
    os.makedirs(COP, exist_ok=True)
    veri = []
    for ad, la0, lo0 in BOLGE:
        z, lat = kutu(la0, lo0)
        kara = z > 0.5
        # referans ~270 m
        zr = z.reshape(-1, 3, z.shape[1] // 3, 3).mean((1, 3)); kr = kara.reshape(-1, 3, z.shape[1] // 3, 3).mean((1, 3)) >= 0.5
        lr = lat.reshape(-1, 3).mean(1)
        d = np.radians(3 / 1200) * R_M
        ref = Y.siniflandir(zr, kr, d, d * np.cos(np.radians(lr)), 37, cogunluk=COG * 40 // 3 | 1)   # 37 x 270 m ~ 9,9 km; çoğunluk ~30 km
        # Dünyam ızgarası: 40x40 karo pikseli (= 0,0333°); referansın çoğunluk sınıfı
        b = 40 // 3 + 0                                                      # 270 m pikselden kaba piksele: 40/3 ≈ 13,3
        zk = z.reshape(-1, 40, z.shape[1] // 40, 40).mean((1, 3))
        kk = kara.reshape(-1, 40, z.shape[1] // 40, 40).mean((1, 3)) >= 0.5
        lk = lat.reshape(-1, 40).mean(1)
        ri = (np.arange(zk.shape[0])[:, None] * 40 + 20) // 3; rj = (np.arange(zk.shape[1])[None, :] * 40 + 20) // 3
        sayi = np.zeros((11,) + zk.shape)
        for di in range(-6, 7):
            for dj in range(-6, 7):
                v = ref[np.clip(ri + di, 0, ref.shape[0] - 1), np.clip(rj + dj, 0, ref.shape[1] - 1)]
                for k in range(11):
                    sayi[k] += v == k
        refk = sayi.argmax(0).astype(np.uint8)
        aw = np.cos(np.radians(lk))[:, None] * np.ones_like(zk)
        payr = {Y.SINIF[k - 1][1]: round(float((aw * (refk == k) * kk).sum() / max((aw * kk).sum(), 1)), 3) for k in range(1, 11)}
        veri.append((ad, zk, kk, lk, refk, aw))
        print("okundu %-22s kara %%%3.0f; referans dört: %s" % (ad, 100 * kk.mean(), {d_: round(float(sum(v for (kk_, a_, dd, _), v in zip(Y.SINIF, payr.values()) if dd == d_)), 2) for d_ in ("ova", "masa", "tepe", "dag")}), flush=True)

    def kos(esik, carp, pen, cog=None):
        cog = cog or COG
        top = dogru = dogru4 = 0.0
        payr = np.zeros(11); payd = np.zeros(11); bolge = {}
        for ad, zk, kk, lk, refk, aw in veri:
            d = np.radians(1 / 30) * R_M
            s = Y.siniflandir(zk, kk, d, d * np.cos(np.radians(lk)), pen, esik, carp, cog)
            w = aw * (kk & (refk > 0))
            top += w.sum(); dogru += (w * (s == refk)).sum(); dogru4 += (w * (Y.dortlu(s) == Y.dortlu(refk))).sum()
            bolge[ad] = (w * (Y.dortlu(s) == Y.dortlu(refk))).sum() / max(w.sum(), 1e-9)
            for k in range(1, 11):
                payr[k] += (w * (refk == k)).sum(); payd[k] += (w * (s == k)).sum()
        return dogru / top, dogru4 / top, payr[1:] / payr.sum(), payd[1:] / payd.sum(), bolge

    sonuc = []
    for pen in (3, 5):
        for esik in (0.015, 0.02, 0.025, 0.03, 0.04):
            for carp in (1.0, 1.15, 1.3, 1.5, 1.75):
                a, a4, pr, pd, _ = kos(esik, carp, pen)
                sap = 0.5 * np.abs(pr - pd).sum()
                sonuc.append((a4 + a - sap, a4, a, sap, pen, esik, carp))
    sonuc.sort(reverse=True)
    for t in sonuc[:8]:
        print("pencere %d eşik %.3f çarpan %.2f: 4 sınıf %.3f, 10 sınıf %.3f, pay sapması %.3f" % (t[4], t[5], t[6], t[1], t[2], t[3]))
    a, a4, pr, pd, _ = kos(0.08, 1.0, 3)
    print("Hammond'un kendi eşiği (%%8, çarpan 1, 3x3): 4 sınıf %.3f, 10 sınıf %.3f, pay sapması %.3f" % (a4, a, 0.5 * np.abs(pr - pd).sum()))
    en = sonuc[0]
    a, a4, pr, pd, bolge = kos(en[5], en[6], en[4])
    print("\nen iyi: pencere %d, eşik %.3f, çarpan %.2f" % (en[4], en[5], en[6]))
    for (k, ad, _, _), x, y in zip(Y.SINIF, pr, pd):
        print("  %-16s referans %%%5.1f  Dünyam ızgarası %%%5.1f" % (ad, 100 * x, 100 * y))
    for ad, v in bolge.items():
        print("  %-22s dört sınıf isabeti %.2f" % (ad, v))
    json.dump({"pencere": en[4], "cogunluk": COG, "esik": en[5], "fark_carpan": en[6], "dogru4": round(en[1], 3), "dogru10": round(en[2], 3),
               "pay_sapmasi": round(en[3], 3), "referans_pay": {Y.SINIF[i][1]: round(float(x), 3) for i, x in enumerate(pr)},
               "kaba_pay": {Y.SINIF[i][1]: round(float(x), 3) for i, x in enumerate(pd)},
               "bolge_isabet4": {k: round(float(v), 3) for k, v in bolge.items()}},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "yersekli_ayar.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
