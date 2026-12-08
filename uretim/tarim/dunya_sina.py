"""Ekin modelini gerçek Dünya'da sınar (5 Aralık): WorldClim 2.1 10' aylık sıcaklık ve yağış, aynı uretim/tarim/ekin.py.

    python uretim/tarim/dunya_sina.py /yol/worldclim     # içinde tavg/, prec/, elev/ (wc2.1_10m_*.tif)
    python uretim/tarim/dunya_sina.py /yol/worldclim --harita cikti.png

Noktalar: 16-17. yüzyılda o bölgenin bilinen ana ekinleri (genel tarih bilgisi; her nokta için "beklenen" listesi
en uygun üç ekinden birinin içinde olmalı). Toprak bilinmediği için hepsinde Luvisol (orta verimli, nötr), eğim
yükseklik farkından. Sulamalı noktalar (Nil, Mezopotamya, Pencap) ayrıca sulamayla.
"""
import os, sys, argparse
import numpy as np
from PIL import Image
BURASI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BURASI)
import ekin as M
import ekinler as EK

NOKTA = [
    ("Ukrayna, Poltava", 49.6, 34.5, ["bugday", "cavdar", "arpa"], 0),
    ("Paris havzası", 48.6, 2.4, ["bugday", "arpa", "yulaf"], 0),
    ("Polonya, Łódź", 51.8, 19.5, ["cavdar", "arpa", "yulaf", "bugday"], 0),
    ("Moskova", 55.7, 37.6, ["cavdar", "arpa", "yulaf"], 0),
    ("Güney Finlandiya", 61.0, 25.0, ["cavdar", "arpa", "yulaf"], 0),
    ("İskoçya", 56.4, -3.4, ["yulaf", "arpa", "bezelye"], 0),
    ("Orta Anadolu, Konya", 37.9, 32.5, ["bugday", "arpa", "nohut"], 0),
    ("Endülüs, Sevilla", 37.4, -5.9, ["bugday", "zeytin", "uzum", "arpa"], 0),
    ("Po ovası", 45.1, 10.0, ["bugday", "misir", "celtik"], 0),
    ("Nil vadisi, Asyut (sulamalı)", 27.2, 31.2, ["bugday", "arpa", "hurma", "pamuk"], 1),
    ("Mezopotamya, Bağdat (sulamalı)", 33.3, 44.4, ["arpa", "bugday", "hurma"], 1),
    ("Pencap, Lahor (sulamalı)", 31.5, 74.3, ["bugday", "pamuk", "celtik"], 1),
    ("Sahel, Niamey", 13.5, 2.1, ["dari", "sorgum", "borulce"], 0),
    ("Hausa ülkesi, Kano", 12.0, 8.5, ["sorgum", "dari", "borulce"], 0),
    ("Yoruba ülkesi, İbadan", 7.4, 3.9, ["yam", "manyok", "misir"], 0),
    ("Kongo havzası", -0.5, 20.0, ["manyok", "muz", "yam"], 0),
    ("Etiyopya yaylası", 9.0, 38.7, ["arpa", "bugday", "nohut"], 0),
    ("Bengal, Dakka", 23.7, 90.4, ["celtik"], 0),
    ("Kuzey Çin ovası", 36.0, 116.0, ["bugday", "dari", "sorgum", "misir"], 0),
    ("Yangtze, Wuhan", 30.6, 114.3, ["celtik"], 0),
    ("Cava", -7.6, 110.5, ["celtik", "manyok"], 0),
    ("Japonya, Nagoya", 35.2, 136.9, ["celtik"], 0),
    ("Dekkan, Haydarabad", 17.4, 78.5, ["sorgum", "dari", "borulce", "pamuk"], 0),
    ("And yaylası, Titikaka", -15.8, -69.9, ["patates", "arpa"], 0),
    ("Meksika yaylası", 19.4, -98.9, ["misir", "bezelye", "nohut"], 0),
    ("Amazon, Manaus", -3.1, -60.0, ["manyok", "muz"], 0),
    ("Kenya yaylası", -0.4, 36.9, ["misir", "patates", "bugday"], 0),
    ("Kansas", 38.5, -98.5, ["bugday", "sorgum"], 0),
    ("Iowa (yerli mısır tarımı)", 42.0, -93.5, ["misir", "bugday"], 0),
    ("Pampa", -34.6, -60.5, ["bugday", "misir"], 0),
    ("Batı Avustralya buğday kuşağı", -31.6, 117.5, ["bugday", "arpa", "nohut"], 0),
    ("Yakutsk", 62.0, 129.7, [], 0),
    ("Sahra, Tassili", 25.0, 9.0, [], 0),
]


# noktanın yaklaşık baskın toprağı (FAO/HWSD genel haritalarından, kaba; kod uretim/toprak/toprak.py): yalnız sınama için
TOPRAK = {"Ukrayna": 7, "Paris": 4, "Polonya": 4, "Moskova": 6, "Finlandiya": 6, "İskoçya": 5, "Konya": 10,
          "Sevilla": 4, "Po ": 14, "Nil": 14, "Mezopotamya": 14, "Pencap": 5, "Sahel": 2, "Kano": 2, "İbadan": 2,
          "Kongo": 1, "Etiyopya": 4, "Bengal": 14, "Kuzey Çin": 14, "Yangtze": 14, "Cava": 12, "Japonya": 14,
          "Dekkan": 4, "And": 5, "Meksika": 12, "Amazon": 1, "Kenya": 12, "Kansas": 7, "Iowa": 7, "Pampa": 7, "Avustralya": 2,
          "Yakutsk": 9, "Sahra": 11}


def toprak_al(ad):
    return next((v for k, v in TOPRAK.items() if k in ad), 4)


def oku(kok):
    def tif(p):
        a = np.array(Image.open(p), np.float32); a[a < -1e30] = np.nan; return a
    T = np.stack([tif(os.path.join(kok, "tavg", "wc2.1_10m_tavg_%02d.tif" % m)) for m in range(1, 13)])
    P = np.stack([tif(os.path.join(kok, "prec", "wc2.1_10m_prec_%02d.tif" % m)) for m in range(1, 13)])
    z = tif(os.path.join(kok, "elev", "wc2.1_10m_elev.tif"))
    H, W = z.shape
    lat = 90 - (np.arange(H) + 0.5) * 180 / H; lon = -180 + (np.arange(W) + 0.5) * 360 / W
    return T, P, z, lat, lon


def hazirla(T, P, z, lat):
    from scipy import ndimage
    kara = np.isfinite(z) & np.isfinite(T).all(0)
    km_y = 180 / z.shape[0] * 111.32
    uz = ndimage.distance_transform_edt(kara) * km_y            # kıyıya uzaklık, km (kaba: doğu-batı enlemle değişmez)
    zz = np.where(kara, z, 0)
    gy, gx = np.gradient(zz)
    egim = np.hypot(gy, gx / np.maximum(np.cos(np.radians(lat))[:, None], 0.2)) * (9.8 / km_y)   # m / 9,8 km
    return kara, uz, egim


DUNYA = M.Gezegen(eksen_deg=23.44, yil_gun=365.25, ekinoks_gun=79.0, gun_saat=24.0)


def nokta_hesap(T, P, z, lat, lon, kara, uz, egim, ii, jj, w, tp=None):
    n = len(ii)
    tp = np.full(n, 4) if tp is None else np.asarray(tp)
    # eğim kapalı: 10' (~18 km) ızgaranın eğimi Dünyam'ın eşiğiyle karşılaştırılamaz; sınanan iklim ve toprak
    return M.hesapla(T[:, ii, jj], P[:, ii, jj], lat[ii], uz[ii, jj], z[ii, jj], tp, np.zeros(n, np.float32),
                     np.asarray(w, np.float32), DUNYA)


def main():
    a = argparse.ArgumentParser(); a.add_argument("kok"); a.add_argument("--harita"); A = a.parse_args()
    T, P, z, lat, lon = oku(A.kok)
    kara, uz, egim = hazirla(T, P, z, lat)
    ii, jj, ww = [], [], []
    for ad, la, lo, bek, w in NOKTA:
        i = int(np.argmin(abs(lat - la))); j = int(np.argmin(abs(lon - lo)))
        if not kara[i, j]:                                    # kıyı: en yakın kara hücresi
            from scipy import ndimage
            _, (ri, rj) = ndimage.distance_transform_edt(~kara, return_indices=True)
            i, j = ri[i, j], rj[i, j]
        ii.append(i); jj.append(j); ww.append(w)
    r = nokta_hesap(T, P, z, lat, lon, kara, uz, egim, np.array(ii), np.array(jj), ww, [toprak_al(x[0]) for x in NOKTA])
    pu = r["puan"]; sr = r["sira"]; kod = [e["kod"] for e in EK.EKINLER]; ad_ = {e["kod"]: e["ad"] for e in EK.EKINLER}
    tut = 0; say = 0
    for k, (ad, la, lo, bek, w) in enumerate(NOKTA):
        o = np.argsort(-sr[:, k])[:3]            # sıra: uygunluk x verim x hasat (6 Aralık)
        uc = ["%s %d" % (ad_[kod[c]], round(100 * pu[c, k])) for c in o]
        if bek:
            ok = any(kod[c] in bek for c in o if pu[c, k] > 0.05); tut += ok; say += 1; im = "TAMAM" if ok else "YANLIS"
        else:
            ok = pu[:, k].max() < 0.15; tut += ok; say += 1; im = "TAMAM" if ok else "YANLIS"
        g = r["gosterge"]
        print("%-32s %-6s %-48s LGP %3d urun %.1f | beklenen %s" % (ad, im, ", ".join(uc), g["LGP"][k], g["urun"][k],
              "/".join(ad_[b] for b in bek) or "yok"))
    print("tutan %d / %d" % (tut, say))


if __name__ == "__main__":
    main()
