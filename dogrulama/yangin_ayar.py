"""Bitki katmanının yangınla ayakta kalan otlak kuralını gerçek Dünya'da ölç (6 Aralık).

bitki/bitki.py yangin_otlagi: orman hücresi (5, 6, 16) otlak olur, eğer nem oranı (AET/PE) < YANGIN_ALFA (0,90; çıkarım,
ölçülmüş değil), en az bir büyüme ayı kurak (P < PE/2) ve ~50 km'de rölyef < 300 m, kışı soğuk (Tc < 5).

Burada aynı kurallar gerçek Dünya'nın GÖZLENEN iklimiyle (WorldClim 2.1, 1970-2000) ve su/akim.py'nin su dengesiyle
(Oudin PE, kar ve 150 mm toprak kovası) 0,25°'de koşulur ve RESOLVE Ecoregions 2017 biyomlarıyla (Dinerstein vd. 2017;
uzman çizimi, model değil) karşılaştırılır: kuralın alanında (yangın kuralının uygulanabildiği orman hücreleri) RESOLVE
"ılıman otlak, savan ve çalılık" (8) mi, orman (4, 5, 6) mı. Eşik ve kurak ay koşulu taranır.

Veri: GERCEK_HAM (wc/, etopo60s.nc), RESOLVE_DIR (Ecoregions2017.shp). Sonuç DOGRULAMA_IS/yangin_ayar.json.
"""
import os, sys, json
import numpy as np
import h5py
from PIL import Image, ImageDraw
from scipy import ndimage

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK); sys.path.insert(0, os.path.join(KOK, "bitki")); sys.path.insert(0, os.path.join(KOK, "su"))
import uret
from motor import temperature, koppen
import bitki as BT

HAM = os.environ.get("GERCEK_HAM", ""); RES = os.environ.get("RESOLVE_DIR", ""); IS = os.environ.get("DOGRULAMA_IS", "/tmp/dogrulama")
D = 0.25
NY, NX = int(180 / D), int(360 / D)
LAT = 90 - (np.arange(NY) + 0.5) * D; LON = -180 + (np.arange(NX) + 0.5) * D
BOLGE = {"Büyük Ovalar": (36, 49, -104, -94), "Pontus-Kazak": (44, 54, 28, 80), "Macar Ovası": (45.5, 48.5, 19, 22.5),
         "Songnen ve Moğol": (42, 50, 110, 127), "Patagonya": (-52, -38, -72, -64), "Orta Avrupa (orman)": (47, 54, 5, 20),
         "Doğu ABD (orman)": (35, 45, -88, -75)}


def blok(a, k):
    H, W = a.shape
    with np.errstate(all="ignore"):
        return np.nanmean(a[: H // k * k, : W // k * k].reshape(H // k, k, W // k, k), axis=(1, 3))


def iklim():
    k = int(round(D * 24))
    T = np.stack([blok(np.where((a := np.array(Image.open(os.path.join(HAM, "wc", "wc2.1_2.5m_tavg_%02d.tif" % m))).astype(np.float32)) < -1e30, np.nan, a), k) for m in range(1, 13)])
    P = np.stack([blok(np.where((a := np.array(Image.open(os.path.join(HAM, "wc", "wc2.1_2.5m_prec_%02d.tif" % m))).astype(np.float32)) < 0, np.nan, a), k) for m in range(1, 13)])
    f = h5py.File(os.path.join(HAM, "etopo60s.nc"), "r")
    z = f["z"][:].astype(np.float32)[::-1]
    z = blok(z, int(round(D * 60)))
    return T, P, z


def su_dengesi(T, P):
    """su/akim.py ile aynı: Oudin PE (atmosfer üstü ışınım), kar kovası, 150 mm toprak kovası; 4 tur ısınma."""
    w = uret.dunya_yukle()                                      # eğiklik 23,44, yıl 365,25: Dünya'nınkiyle aynı
    gunler = (np.arange(12) + 0.5) * w.year_length_days / 12; ay_gun = w.year_length_days / 12
    Re = temperature.daily_insolation(LAT, gunler, w) * 0.0864
    PE = np.where(T > -5, Re[:, :, None] / 2.45 * (T + 5) / 100, 0.0) * ay_gun
    kar = np.zeros(T.shape[1:]); top = np.full(T.shape[1:], 150.0); AET = np.zeros(T.shape[1:])
    for tur in range(4):
        if tur == 3:
            AET[:] = 0; kar0 = kar.copy()
        for m in range(12):
            fr = np.clip((4.0 - T[m]) / 6.0, 0, 1); yk = P[m] * fr
            kar += yk; er = np.minimum(kar, 75.0 * np.maximum(T[m], 0)); kar -= er
            su = P[m] - yk + er; fazla = su - PE[m]
            et = np.where(fazla >= 0, PE[m], su + top * (1 - np.exp(fazla / 150.0)))
            top = np.where(fazla >= 0, top + fazla, top * np.exp(fazla / 150.0)); top = np.minimum(top, 150.0)
            if tur == 3:
                AET += et
    return PE, AET, np.maximum(kar - kar0, 0) > 0


def resolve():
    import shapefile
    r = shapefile.Reader(os.path.join(RES, "Ecoregions2017.shp"), encoding="latin-1")
    S = 4                                                       # alt örnekleme: 0,0625°'de çiz, 0,25°'ye çoğunluk
    im = Image.new("L", (NX * S, NY * S), 0); dr = ImageDraw.Draw(im)
    for sr in r.iterShapeRecords():
        b = int(sr.record["BIOME_NUM"] or 0)
        if b <= 0:
            continue
        pts = sr.shape.points; parts = list(sr.shape.parts) + [len(pts)]
        for a, e in zip(parts[:-1], parts[1:]):
            ring = pts[a:e]
            if len(ring) < 3:
                continue
            # yalnız dış halkalar (saat yönü); delikler atlanır
            x = np.array([p[0] for p in ring]); y = np.array([p[1] for p in ring])
            alan = 0.5 * np.sum(x[:-1] * y[1:] - x[1:] * y[:-1])
            if alan > 0:
                continue
            dr.polygon([((px + 180) / D * S, (90 - py) / D * S) for px, py in ring], fill=b)
    a = np.array(im)
    a4 = a.reshape(NY, S, NX, S).transpose(0, 2, 1, 3).reshape(NY, NX, S * S)
    out = np.zeros((NY, NX), np.uint8)
    for b in range(1, 15):
        c = (a4 == b).sum(-1); m = c > (out_c := getattr(resolve, "_c", np.zeros((NY, NX))))
        out[m] = b; resolve._c = np.where(m, c, out_c)
    return out


def main():
    onb = os.path.join(IS, "yangin_veri.npz")
    if os.path.exists(onb):
        Z = dict(np.load(onb)); T, P, z, PE, AET, buz, R = Z["T"], Z["P"], Z["z"], Z["PE"], Z["AET"], Z["buz"], Z["R"]
    else:
        T, P, z = iklim(); PE, AET, buz = su_dengesi(np.nan_to_num(T), np.nan_to_num(P)); R = resolve()
        np.savez_compressed(onb, T=T, P=P, z=z, PE=PE, AET=AET, buz=buz, R=R)
    kara = np.isfinite(T).all(0) & np.isfinite(P).all(0) & (LAT[:, None] > -60)
    Tn, Pn = np.nan_to_num(T), np.nan_to_num(P)
    Tc, Tw = Tn.min(0), Tn.max(0)
    ay_gun = 365.25 / 12
    gdd5 = (np.maximum(Tn - 5, 0) * ay_gun).sum(0); gdd0 = (np.maximum(Tn, 0) * ay_gun).sum(0)
    PEy = PE.sum(0); alfa = np.clip(np.where(PEy > 1, AET / np.maximum(PEy, 1), 1.0), 0, 1)
    K = koppen.classify(Tn, Pn)
    k = BT.siniflandir(Tc, Tw, gdd5, gdd0, alfa, buz, K)
    d = dict(z=np.maximum(z, 0), lat=LAT, Tay=Tn, Pay=Pn, PEay=PE)
    # kuralın alanı (eşiksiz): orman, Tc < 5, düz
    hucre_km = D * 111.0; n = max(3, int(round(BT.YANGIN_PENCERE_KM / hucre_km)) | 1)
    rolyef = ndimage.maximum_filter(d["z"], n) - ndimage.minimum_filter(d["z"], n)
    kuru_ay = ((Tn > 5) & (Pn < 0.5 * PE)).any(axis=0)
    alan = kara & np.isin(k, (5, 6, 16)) & (Tc < 5) & (rolyef < BT.YANGIN_ROLYEF)
    otlak = R == 8; orman = np.isin(R, (4, 5, 6))
    aw = np.cos(np.radians(LAT))[:, None] * np.ones((NY, NX))
    m = alan & (otlak | orman)
    print("kuralın alanında RESOLVE: otlak %%%.0f, orman %%%.0f (alanın %.1f milyon km²'si)" % (
        100 * (aw * (alan & otlak)).sum() / (aw * m).sum(), 100 * (aw * (alan & orman)).sum() / (aw * m).sum(), (aw * m).sum() * (hucre_km ** 2) / 1e6))
    sonuc = {"tarama": []}
    for kuru in (True, False):
        for esik in (0.80, 0.85, 0.90, 0.95, 1.00, 1.01):
            tah = alan & (alfa < esik) & (kuru_ay if kuru else True)
            tp = (aw * (tah & otlak)).sum(); fp = (aw * (tah & orman)).sum()
            fn = (aw * (~tah & alan & otlak)).sum(); tn = (aw * (~tah & alan & orman)).sum()
            dengeli = 0.5 * (tp / max(tp + fn, 1e-9) + tn / max(tn + fp, 1e-9))
            sonuc["tarama"].append(dict(kuru_ay=kuru, esik=esik, otlak_yakalama=round(tp / (tp + fn), 3), orman_dogru=round(tn / (tn + fp), 3), dengeli=round(dengeli, 3)))
            print("kurak ay %s, eşik %.2f: otlak yakalanan %%%.0f, orman doğru %%%.0f, dengeli isabet %.3f" % (
                "şart" if kuru else "yok ", esik, 100 * tp / (tp + fn), 100 * tn / (tn + fp), dengeli))
    # bölgeler: gözlenen nem oranı, kurak ay ve RESOLVE
    for ad, (la0, la1, lo0, lo1) in BOLGE.items():
        r = kara & (LAT[:, None] >= la0) & (LAT[:, None] <= la1) & (LON[None] >= lo0) & (LON[None] <= lo1)
        if not r.any():
            continue
        pr = {b: (aw * (r & (R == b))).sum() / (aw * r).sum() for b in (4, 5, 6, 8)}
        print("%-20s yağış %4.0f mm, nem oranı medyanı %.2f, kurak ay payı %%%.0f, RESOLVE otlak %%%.0f / orman %%%.0f, bizim bozkır %%%.0f" % (
            ad, np.median(Pn.sum(0)[r]), np.median(alfa[r]), 100 * kuru_ay[r].mean(), 100 * pr[8], 100 * (pr[4] + pr[5] + pr[6]),
            100 * (aw * (r & ((k == 11) | (alan & (alfa < BT.YANGIN_ALFA) & kuru_ay)))).sum() / (aw * r).sum()))
    json.dump(sonuc, open(os.path.join(IS, "yangin_ayar.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
