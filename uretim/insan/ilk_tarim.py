"""Halkların yurdu, ilk tarım ve orman kaybı: İnsan katmanının "Halklar", "İlk tarım" ve "Orman kaybı" görünümleri. ~15 sn.

    python uretim/insan/insan.py && python uretim/insan/ilk_tarim.py
    python uretim/insan/ilk_tarim.py --kaynak ../goc-ve-evrim-simulasyonu      # yalnız tür reposundaki hesap değişince

Hesap sahibin `goc-ve-evrim-simulasyonu` reposunda (`tarim-01..07`, `son2000-01-baslangic.md`; `tools/atlas/atlas_ilk_tarim.py`), 22 km ızgarada.
`--kaynak` onu `kaynak_tarim.npz` ve `kaynak_tarim.json`'a alır. Son an 2.000 yıl öncesi: sonrasının simülasyonu sürüyor. Çıktı:
- `data/insan_halk.png`, `data/insan_tarim.png`, `data/insan_orman.png`: sınıflı ve paletli (`insan.png` ile aynı kesit ve kıyı)
- `data/insan_tarim_veri.png`: R varış (yıl / 50; 0 tarım yok), G halk × 16 + sürü × 8 + merkez (1-5), B açılan orman % + 1 (0 orman değil) + burada doğan merkez × 32
- `data/ilk_tarim.json`: sınıflar, beş merkez, yayılma, orman
Halkların sayıları (nüfus, kış, yaz, varış) `insan.py`'ye buradan gider: halk.py `HALK` yalnız görünüş ve merkez.
"""
import argparse, json, os, shutil, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak"))
import yollar as _Y  # noqa: E402
_Y.ekle("hayvan")
from iz import iz  # noqa: E402
from halk import HALK  # noqa: E402

BURASI = os.path.dirname(os.path.abspath(__file__))
# Üç renk yeter: komşu iki halk hiç aynı renkte değil (main sınar). Aynı renkliler son basamakta bir ayrılır: süzgeç halkı renginden tanıyor.
UC = [(187, 163, 111), (75, 122, 156), (141, 79, 85)]
GRUP = [0, 1, 2, 0, 0, 1, 1, 0, 1, 0, 2, 2]      # halk 1..12
YURT = [tuple(v + (GRUP[:i].count(g) if k == 2 else 0) for k, v in enumerate(UC[g])) for i, g in enumerate(GRUP)]
# merkez: ad, ekinleri. Yıl ve sayılar kaynaktan
MERKEZ = {"KB": ("Buğday", "Buğday, arpa, çavdar, yulaf"), "GB": ("Mısır", "Mısır, manyok"), "GO": ("Çeltik", "Çeltik, yam, tatlı patates"),
          "GD": ("Sorgum", "Sorgum, patates"), "KD": ("Kum darısı", "Kum darısı")}
# sınıf: en geç varış (yıl önce), ad, renk
TARIM = [(None, "Avcı toplayıcı", (44, 46, 54), "yok"), (None, "İlk tarım yeri", (250, 243, 205), "ilk yerler"), (6000, "6.000 yıldan önce", (219, 173, 63), "6+ bin"),
         (4000, "6.000 ile 4.000 yıl önce", (155, 119, 46), "6 ile 4 bin"), (2000, "4.000 ile 2.000 yıl önce", (94, 73, 37), "4 ile 2 bin")]
ORMAN = [(None, "Orman değil", (44, 46, 54), "orman değil"), (0, "%1'den az", (36, 83, 51), "%1'den az"), (1, "%1 ile 10", (102, 149, 85), "%1 ile 10"), (10, "%10 ile 15", (202, 219, 135), "%10 ile 15")]


def al(kaynak):
    for u in ("npz", "json"):
        shutil.copyfile(os.path.join(kaynak, "veri-donem", "insan", "ilk-tarim." + u), os.path.join(BURASI, "kaynak_tarim." + u))
    yol = os.path.join(BURASI, "kaynak_tarim.json"); J = json.load(open(yol, encoding="utf-8")); J["iz"] = iz()
    json.dump(J, open(yol, "w", encoding="utf-8"), ensure_ascii=False, indent=0)


def yaz(ad, s, sinif):
    im = Image.fromarray(s, "P"); pal = [12, 24, 34] * 256
    for c, r in enumerate(sinif, 1):
        pal[3 * c:3 * c + 3] = r
    im.putpalette(pal); im.save(os.path.join(_Y.DATA, ad), optimize=True, transparency=0)
    return os.path.getsize(os.path.join(_Y.DATA, ad)) / 1024


def main():
    p = argparse.ArgumentParser(); p.add_argument("--kaynak"); a = p.parse_args()
    if a.kaynak:
        al(a.kaynak)
    Z = np.load(os.path.join(BURASI, "kaynak_tarim.npz")); J = json.load(open(os.path.join(BURASI, "kaynak_tarim.json"), encoding="utf-8"))
    HJ = json.load(open(os.path.join(_Y.DATA, "hayvan.json"), encoding="utf-8")); k = np.array(Image.open(os.path.join(_Y.DATA, "hayvan_veri.png")))[..., 0] > 0
    K = HJ["kesit"]; H2, W2 = k.shape; la, lo = Z["la"], Z["lo"]
    lon = K[0] + (np.arange(W2) + .5) * (K[2] - K[0]) / W2; lat = K[3] - (np.arange(H2) + .5) * (K[3] - K[1]) / H2
    yx = np.meshgrid((la[0] - lat) / (la[0] - la[-1]) * (len(la) - 1), (lon - lo[0]) / (lo[-1] - lo[0]) * (len(lo) - 1), indexing="ij")
    en = lambda m: tuple(ndimage.distance_transform_edt(~m, return_distances=False, return_indices=True))
    ara = lambda v, m: ndimage.map_coordinates(v.astype(np.float32)[en(m)], yx, order=1, mode="nearest")      # m'nin dışı en yakın hücreden

    def cogul(v, m, degerler):      # sınıflı alan: ara değeri en yüksek olan sınıf; sınır 22 km'lik basamak değil
        b = np.full((H2, W2), -1, np.float32); o = np.zeros((H2, W2), np.uint8)
        for d in degerler:
            g = ara(v == d, m); y = g > b; b[y] = g[y]; o[y] = d
        return o
    kara, yil = Z["kara"], Z["yil"]; var = yil > 0
    halk = cogul(Z["halk"], kara, range(1, len(HALK) + 1)) * k
    vr = (ara(var, kara) >= .5) & k; y = ara(yil, var); ky = (ara(Z["kaynak"] > 0, kara) >= .5) & vr; kn = np.where(ky, cogul(Z["kaynak"], Z["kaynak"] > 0, range(1, 6)), 0)
    merkez = cogul(Z["paket"], var, range(1, 6)); suru = ara(Z["suru"], var) >= .5
    t = np.where(vr, 2 + np.select([y >= s for s, *_ in TARIM[2:]], list(range(1, len(TARIM) - 1)), len(TARIM) - 2), 1).astype(np.uint8); t[ky] = 2; t[~k] = 0
    acik = Z["acik"]; orm = (ara(acik >= 0, kara) >= .5) & k; yuz = 100 * ara(acik, acik >= 0)
    o = np.where(orm, np.digitize(yuz, [e for e, *_ in ORMAN[2:]]) + 2, 1).astype(np.uint8); o[~k] = 0
    kb = [yaz("insan_halk.png", halk, YURT), yaz("insan_tarim.png", t, [z[2] for z in TARIM]), yaz("insan_orman.png", o, [z[2] for z in ORMAN])]
    v = np.zeros((H2, W2, 3), np.uint8); v[..., 0] = np.where(vr, np.clip(np.round(y / 50), 1, 255), 0)
    v[..., 1] = np.where(k, halk.astype(int) * 16 + np.where(vr, suru * 8 + merkez, 0), 0); v[..., 2] = np.where(orm, np.round(yuz) + 1, 0) + kn * 32; assert yuz[orm].max() < 30
    Image.fromarray(v).save(os.path.join(_Y.DATA, "insan_tarim_veri.png"), optimize=True)
    w = np.cos(np.radians(lat))[:, None] * k; pay = lambda s, c: round(float(w[s == c].sum() / w.sum()), 4)
    s_ = lambda s, l: {str(c): dict(ad=z[1], renk=list(z[2]), pay=pay(s, c), **({"et": z[3]} if len(z) > 3 else {})) for c, z in enumerate(l, 1)}
    json.dump(dict(ne="Halkların yurdu, ilk tarım, orman kaybı (uretim/insan/ilk_tarim.py)", iz=J["iz"], kesit=K,
                   halk=s_(halk, [(None, h["ad"], YURT[h["n"] - 1]) for h in HALK]), tarim=s_(t, TARIM), orman=s_(o, ORMAN),
                   merkezler=[dict(m, ad=MERKEZ[m["id"]][0], ekin=MERKEZ[m["id"]][1]) for m in J["merkezler"]], yayilma=J["yayilma"], orman_ozet=J["orman"]),
              open(os.path.join(_Y.DATA, "ilk_tarim.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    for a, b in ((halk[:, :-4], halk[:, 4:]), (halk[:-4], halk[4:])):
        m = (a != b) & (a > 0) & (b > 0); c = np.array([0] + GRUP)
        n = {(int(x), int(y)) for x, y in zip(a[m], b[m]) if c[x] == c[y]}; assert not n, ("komşu halklar aynı renkte", n)
    A = Z["A"]; a22 = (A * var).sum() / (A * kara).sum(); ince = w[vr].sum() / w.sum(); oz = (acik * A)[acik >= 0].sum() / A[acik >= 0].sum(); oi = (w * np.where(orm, yuz, 0)).sum() / (w * orm).sum()
    print("tarım yapılan kara: ince %%%.1f, kaynak %%%.1f; açılan orman: ince %%%.2f, kaynak %%%.2f; KB %s, veri %.0f" % (100 * ince, 100 * a22, oi, 100 * oz, ["%.0f" % x for x in kb], os.path.getsize(os.path.join(_Y.DATA, "insan_tarim_veri.png")) / 1024))
    assert abs(ince / a22 - 1) < .03 and abs(oi / 100 / oz - 1) < .05 and set(np.unique(halk)) == set(range(len(HALK) + 1))
    if iz() != J["iz"]:
        print("UYARI: ilk tarım ESKİ bir atlastan; uygulama bunu ekranda yazar")


if __name__ == "__main__":
    main()
