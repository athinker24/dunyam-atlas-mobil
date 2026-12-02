# -*- coding: utf-8 -*-
"""Gerçek Dünya için Dünyam'ın yaşanabilirlik endeksi (yasam/yasam.py, YASAM.md).

    python gercek/uret/yasanabilirlik.py        # ~15 dk, ~10 GB bellek; pyogrio ve shapely ister

Etkenler, ağırlıklar, eşikler ve birleşim Dünyam'ınkiyle AYNI: yasam/yasam.py'nin
etkenler(), birlestir(), hastalik_aylari() fonksiyonları doğrudan çağrılır. Değişen
yalnız girdiler; her biri Dünyam'daki karşılığının gerçek Dünya ölçümüdür:

  girdi                  Dünyam                          burada
  aylık sıcaklık, yağış  iklim motoru                    WorldClim 2.1, 1970-2000, 2.5′
  yükseklik, eğim        sahibin haritası                ETOPO 2022 30″, 2.5′'ye ortalama
  PE, AET, buzul         su/akim.py (Oudin, 150 mm kova) aynı yöntem, Dünya'nın yörüngesiyle
  toprak                 toprak/toprak.py (14 WRB türü)  HWSD v2 (FAO 2023), birimin bileşenlerinin
                                                         paylarıyla ağırlıklı verimlilik
  nehirler ve debi       su/ akış modeli                 HydroRIVERS v1.0, ortalama debi >= 10 m³/s
  göller                 su/                             Natural Earth 10m
  deprem                 tektonik/ levha sınırları       Bird 2003 PB2002 (aynı sınır türleri)
  volkan                 tektonik/ yay kuşakları         Smithsonian GVP Holocene volkanları, 30 km

Ölçek: ızgara 2.5′ (~4.6 km). Dünyam'ın hücre cinsinden yarıçapları (~9.7 km hücre) km'ye
çevrildi; uzaklıklar en yakın hücreye büyük daire uzaklığıyla ölçülür (Dünyam boylamı
0.8 sabit çarpanla düzeltiyordu). Eğim Dünyam'ın birimiyle (m / 9.7 km), boylam yönünde
cos(enlem) düzeltmesiyle.

Çıktı (gercek/veri/):
  yasam/z/x_y.png, yasamd/...    paletli sınıf döşemeleri z0-z3 (geniş ve dar nehir çevresi)
  yv/z/x_y.png, yvd/...          kart verisi z2: dikey 5 bölüm değil, ayrı döşeme kümeleri
                                 yp (z3): R sınıf + 16 × su erişimli, G puan × 2.5 (kartın sınıf ve puanı)
                                 yv0: R sınıf + 16 × su erişimli, G puan × 2.5, B etken 0
                                 yv1..yv3: etken 1-9 (RGB), yv4: R alan etkeni
  yasam.json                     sınıflar, etkenler, alan ağırlıklı paylar, sağlama noktaları
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

BURASI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(BURASI))
sys.path.insert(0, BURASI)
import ortak as O  # noqa: E402

sys.path.insert(0, os.path.join(REPO, "yasam")); sys.path.insert(0, REPO)
import yasam as Y  # noqa: E402  (Dünyam'ın modeli)

H, W = 4320, 8640                     # 2.5′
DLAT = 180.0 / H
LAT = (90 - (np.arange(H) + 0.5) * DLAT).astype(np.float32)
LON = (-180 + (np.arange(W) + 0.5) * DLAT).astype(np.float32)
KM = 111.195 * DLAT                   # enlem yönünde hücre, km
DUNYAM_HUCRE = 9.7                    # Dünyam yarıçapları bu hücreyle verilmiş
AY_GUN = 365.2422 / 12
UST = 3                               # sınıf döşemeleri z0-z3; kart z2
# Arazi etkeninin eğim eğrisi. Dünyam: 40 → 1, 300 → 0 (m / 9.7 km; Dünyam'ın arazisi düzgün, 90.
# yüzdelik 142, eğri neredeyse hiç devreye girmiyordu). Gerçek Dünya'da GHS-POP 2020 ile ölçüldü (iklimi
# uygun karada, 500-2500 mm, en soğuk ay > −15, en sıcak > 10 °C, < 2000 m): yoğunluk eğim 0-100'de 105,
# 100-300'de 107, 300-500'de 87, 500-700'de 98 kişi/km²; düşüş görülmüyor, 700 üstünde örnek yok
# denecek kadar az. Dünyam eğrisi 1.2 milyar kişinin yaşadığı hücreyi "yaşanmaz" yapıyordu (723
# milyonunda en zayıf etken arazi). Eğri veriye göre: 500 → 1, 1500 → 0 (1500 seçim). Yükseklik
# eğrisi (2000 → 1, 5000 → 0) veriyle uyumlu (yoğunluk ~3000 m üstünde düşüyor), değişmedi.
EGIM_ESIK = (float(os.environ.get("EGIM_ALT", "500")), float(os.environ.get("EGIM_UST", "1500")))
EGIM_SIGMA = float(os.environ.get("EGIM_SIGMA", "2"))   # eğim yumuşatması, Dünyam hücresi (Dünyam: 2)
YAZMA = os.environ.get("YAZMA") == "1"                  # yalnız ölç, döşeme yazma

# HWSD v2 WRB2 kodu -> verimlilik 0-1. Dünyam'ın 14 türü yasam.TOPRAK_VERIM'den aynen
# (toprak/toprak.py kodları); Dünyam'da olmayanlar aynı ölçekte yargı (WRB 2014 tanımları):
# Phaeozem Chernozem'e yakın, Nitisol ve Vertisol verimli ama işlemesi zor, Gleysol ve
# Stagnosol ıslak, Histosol turba, Arenosol kum, Gypsisol ve Solonetz tuzlu/alçılı.
_D = Y.TOPRAK_VERIM
HWSD_VERIM = {"FR": _D[1], "LX": _D[2], "AC": _D[3], "LV": _D[4], "CM": _D[5], "PZ": _D[6], "CH": _D[7],
              "KS": _D[8], "CR": _D[9], "CL": _D[10], "LP": _D[11], "AN": _D[12], "SC": _D[13], "FL": _D[14],
              "GG": 0.0, "AL": 0.40, "AR": 0.30, "AT": 0.85, "GL": 0.50, "GY": 0.20, "HS": 0.30, "NT": 0.80,
              "PH": 0.95, "PL": 0.40, "PT": 0.30, "RG": 0.40, "RT": 0.50, "SN": 0.20, "ST": 0.50,
              "UM": 0.50, "VR": 0.70}
# Technosol (kent, yapay yüzey) toprağın kendisi değil, üstünü örten yapı: o hücreler en yakın
# doğal toprakla doldurulur (şehirler çoğunlukla verimli ovada kurulur; 0.30 saymak kenti cezalandırırdı)

# Dünyam'ın sağlama bölgeleri (YASAM.md) ve birkaç ek: gerçek ızgaradan okunur
NOKTALAR = {"Po ovası (Bologna)": (11.34, 44.49), "Kuzey Çin ovası (Zhengzhou)": (113.6, 34.75),
            "Paris havzası": (2.35, 48.86), "Ukrayna bozkırı (Harkov)": (36.23, 49.99),
            "Etiyopya yaylası (Addis Ababa)": (38.75, 9.0), "Ganj ovası (Lucknow)": (80.95, 26.85),
            "Yunnan yaylası (Kunming)": (102.7, 25.04), "Amazon ormanı (Manaus)": (-60.02, -3.1),
            "Nil vadisi (Kahire)": (31.23, 30.04), "Mezopotamya (Bağdat)": (44.37, 33.31),
            "Kanada kalkanı (Thompson)": (-97.86, 55.74), "Sibirya taygası (Yakutsk)": (129.73, 62.03),
            "Sahra içi": (10.0, 23.0), "Tibet platosu (Nagqu)": (92.05, 31.48),
            "Orta Anadolu (Kayseri)": (35.49, 38.73), "Bengal deltası (Dakka)": (90.41, 23.81),
            "Java (Yogyakarta)": (110.37, -7.8), "Kongo havzası (Mbandaka)": (18.26, 0.05),
            "ABD Ortabatı (Iowa)": (-93.6, 41.6), "Pampa (Buenos Aires batısı)": (-60.5, -35.0),
            "Konya ovası": (32.8, 37.75), "İç Anadolu (Polatlı)": (32.15, 39.58), "İran platosu (İsfahan)": (51.67, 32.65),
            "Meksika yaylası (Bajío)": (-101.2, 20.6)}


def log(*a):
    print(*a, flush=True)


def blok_ort(a, f):
    h, w = a.shape
    return a.reshape(h // f, f, w // f, f).mean(axis=(1, 3))


# ---------------------------------------------------------------- girdiler
def iklim():
    import tifffile
    T = np.empty((12, H, W), np.float32); P = np.empty((12, H, W), np.float32)
    for m in range(12):
        for dizi, ad in ((T, "tavg"), (P, "prec")):
            a = tifffile.imread(os.path.join(O.HAM, "wc", "wc2.1_2.5m_%s_%02d.tif" % (ad, m + 1))).astype(np.float32)
            a[(a < -1e4) | ~np.isfinite(a)] = np.nan
            dizi[m] = a
    return T, P


def yukseklik():
    import netCDF4
    d = netCDF4.Dataset(os.path.join(O.HAM, "etopo30s.nc"))
    v = d["z"]; h = v.shape[0]
    z = np.empty((H, W), np.float32)
    for i in range(0, H, 432):                       # kuzeyden güneye şeritler (dosya güneyden)
        a = np.asarray(v[h - (i + 432) * 5:h - i * 5, :], np.float32)[::-1]
        z[i:i + 432] = blok_ort(a, 5)
    return z


def toprak_verim():
    import csv
    smu = {}
    with open(os.path.join(O.HAM, "hwsd", "smu.csv"), encoding="utf-8", errors="replace") as f:
        for r in csv.DictReader(f):
            try:
                sid, pay = int(r["HWSD2_SMU_ID"]), float(r["SHARE"] or 0)
            except ValueError:
                continue
            v = HWSD_VERIM.get((r["WRB2"] or "").strip())
            if v is None or pay <= 0:
                continue
            a = smu.setdefault(sid, [0.0, 0.0]); a[0] += v * pay; a[1] += pay
    lut = np.full(65536, np.nan, np.float32)
    for sid, (s, p) in smu.items():
        if p > 0 and sid < 65536:
            lut[sid] = s / p
    ham = np.memmap(os.path.join(O.HAM, "hwsd", "HWSD2.bil"), dtype="<u2", mode="r", shape=(21600, 43200))
    out = np.empty((H, W), np.float32)
    for i in range(0, H, 240):
        a = lut[np.asarray(ham[i * 5:(i + 240) * 5])]
        ok = np.isfinite(a)
        s = blok_ort(np.where(ok, a, 0), 5); n = blok_ort(ok.astype(np.float32), 5)
        out[i:i + 240] = np.where(n > 0, s / np.maximum(n, 1e-6), np.nan)
    return out


def cizgi_raster(cizgiler, siniflar=None):
    """[(x[], y[]), ...] boylam/enlem çizgileri ızgaraya; sınıf verilirse en büyüğü."""
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
    for k, (x, y) in enumerate(cizgiler):
        px = (np.asarray(x) + 180) / DLAT; py = (90 - np.asarray(y)) / DLAT
        if np.ptp(px) > W / 2:                      # boylam dikişi
            continue
        c = 1 if siniflar is None else int(siniflar[k])
        d.line(list(zip(px.tolist(), py.tolist())), fill=c, width=1)
    return np.asarray(im)


def nehirler():
    import pyogrio
    import shapely
    _, _, geom, fa = pyogrio.raw.read("/vsizip/" + os.path.join(O.HAM, "HydroRIVERS.zip") + "/HydroRIVERS_v10_shp/HydroRIVERS_v10.shp",
                                      columns=["DIS_AV_CMS"], where="DIS_AV_CMS >= 10")
    q = fa[0]
    sinif = np.where(q < 200, 1, np.where(q < 2000, 2, 3))
    g = shapely.from_wkb(geom)
    cz = []
    for s in g:
        c = shapely.get_coordinates(s)
        cz.append((c[:, 0], c[:, 1]))
    sira = np.argsort(sinif)                         # büyükler en son, üstte
    log("nehir kolu", len(cz), "sınıf payı", np.bincount(sinif)[1:])
    return cizgi_raster([cz[i] for i in sira], sinif[sira])


def levha_ve_volkan():
    d = json.load(open(os.path.join(O.HAM, "PB2002_steps.json"), encoding="utf-8"))
    cz = []
    for f in d["features"]:
        if f["properties"]["STEPCLASS"] in ("SUB", "CCB", "OCB", "OTF", "CTF"):
            c = np.asarray(f["geometry"]["coordinates"])
            cz.append((c[:, 0], c[:, 1]))
    sis = cizgi_raster(cz) > 0
    v = json.load(open(os.path.join(O.HAM, "volkan.json"), encoding="utf-8"))
    nok = np.zeros((H, W), bool)
    for f in v["features"]:
        x, y = f["geometry"]["coordinates"][:2]
        i = int((90 - y) / DLAT); j = int((x + 180) / DLAT)
        if 0 <= i < H and 0 <= j < W:
            nok[i, j] = True
    log("levha sınırı hücresi", int(sis.sum()), "volkan", len(v["features"]))
    return sis, nok


def nufus():
    """GHS-POP 2020 (JRC, 30″) 2.5′ ızgaraya toplanmış kişi sayısı; yalnız sağlama için (yoksa None)."""
    import glob
    onb = os.path.join(O.HAM, "nufus25.npy")
    if os.path.exists(onb):
        return np.load(onb)
    t = glob.glob(os.path.join(O.HAM, "ghspop", "*.tif"))
    if not t:
        return None
    import tifffile
    tf = tifffile.TiffFile(t[0]); pg = tf.pages[0]
    _, _, _, x0, y0, _ = pg.tags["ModelTiepointTag"].value
    dx, dy, _ = pg.tags["ModelPixelScaleTag"].value
    a = tifffile.imread(t[0], out="memmap"); sh, sw = a.shape
    cols = np.clip(((x0 + (np.arange(sw) + 0.5) * dx + 180) / DLAT).astype(np.int64), 0, W - 1)
    pop = np.zeros(H * W)
    for r0 in range(0, sh, 1200):
        b = np.asarray(a[r0:r0 + 1200], np.float64); b[b < 0] = 0
        rows = np.clip(((90 - (y0 - (np.arange(r0, r0 + b.shape[0]) + 0.5) * dy)) / DLAT).astype(np.int64), 0, H - 1)
        pop += np.bincount((rows[:, None] * W + cols[None, :]).ravel(), weights=b.ravel(), minlength=H * W)
    pop = pop.reshape(H, W).astype(np.float32)
    np.save(onb, pop)
    return pop


def km_uzaklik(maske):
    """Her hücreden maskenin en yakın hücresine büyük daire uzaklığı (km) ve o hücrenin indisleri.
    En yakın hücre ızgara (EDT) ile bulunur, uzaklık gerçek küre üstünde ölçülür."""
    if not maske.any():
        return np.full((H, W), 1e5, np.float32), None
    _, (yi, xi) = ndimage.distance_transform_edt(~maske, return_indices=True)
    la1 = np.radians(LAT)[:, None]; la2 = np.radians(LAT[yi]); dl = np.radians(LON[xi] - LON[None, :])
    a = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin(dl / 2) ** 2
    return (2 * 6371.0 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))).astype(np.float32), (yi, xi)


def disk(r_km):
    r = max(1, int(round(r_km / KM)))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    return yy * yy + xx * xx <= r * r


# ---------------------------------------------------------------- hesap
def main():
    T, P = iklim()
    veri = np.isfinite(T[0]) & np.isfinite(P[0])
    T = np.where(veri, T, 0); P = np.where(veri, P, 0)
    log("WorldClim", T.shape)
    from zemin import cokgenler, maske_cizim
    gol = maske_cizim(list(cokgenler("ne_10m_lakes.zip")), H, W)
    kara = veri & ~gol
    ocean = ~veri & ~gol
    z = yukseklik(); log("ETOPO", float(z[kara].min()), float(z[kara].max()))
    # --- su dengesi (su/akim.py ile aynı): Oudin PE, kar kovası, 150 mm toprak kovası
    ay_orta = (np.arange(12) + 0.5) * 365.2422 / 12
    fi = np.radians(LAT)[:, None]
    Re = np.empty((12, H, 1), np.float32)
    for m, J in enumerate(ay_orta):                  # FAO-56 denk. 21, atmosfer üstü ışınım MJ/m²/gün
        dr = 1 + 0.033 * math.cos(2 * math.pi * J / 365); de = 0.409 * math.sin(2 * math.pi * J / 365 - 1.39)
        ws = np.arccos(np.clip(-np.tan(fi) * math.tan(de), -1, 1))
        Re[m] = 24 * 60 / math.pi * 0.0820 * dr * (ws * np.sin(fi) * math.sin(de) + np.cos(fi) * math.cos(de) * np.sin(ws))
    def pe(m):                                       # ay ay (12 aylık geçici dizi belleği aşıyordu)
        return np.where(T[m] > -5, Re[m] / 2.45 * (T[m] + 5) / 100, 0).astype(np.float32) * AY_GUN
    TOPRAK = 150.0
    kar = np.zeros((H, W), np.float32); top = np.full((H, W), TOPRAK, np.float32)
    AET = np.zeros((H, W), np.float32); PE = np.zeros((H, W), np.float32)
    for tur in range(4):
        if tur == 3:
            kar0 = kar.copy()
        for m in range(12):
            pm = pe(m)
            frac = np.clip((4.0 - T[m]) / 6.0, 0, 1)
            yk = P[m] * frac
            kar += yk
            er = np.minimum(kar, 75.0 * np.maximum(T[m], 0)); kar -= er
            su = P[m] - yk + er
            fazla = su - pm
            et = np.where(fazla >= 0, pm, su + top * (1 - np.exp(fazla / TOPRAK)))
            top = np.where(fazla >= 0, top + fazla, top * np.exp(fazla / TOPRAK))
            top -= np.maximum(top - TOPRAK, 0)
            if tur == 3:
                AET += et; PE += pm
            del pm, frac, yk, er, su, fazla, et
    buzul = ((kar - kar0) > 0) & kara
    del kar, kar0, top
    alfa = np.clip(np.where(PE > 1, AET / np.maximum(PE, 1), 1.0), 0, 1).astype(np.float32)
    Tc, Tw = T.min(0), T.max(0)
    Tyil = np.zeros((H, W), np.float32); Pyil = np.zeros((H, W), np.float32); gdd5 = np.zeros((H, W), np.float32)
    kuru_ay = np.zeros((H, W), np.float32); hastalik_ay = np.zeros((H, W), np.float32); en3 = np.zeros((H, W), np.float32)
    for m in range(12):
        Tyil += T[m] / 12; Pyil += P[m]; gdd5 += np.maximum(T[m] - 5, 0) * AY_GUN
        kuru_ay += (P[m] < 25) & (T[m] > 5)
        hastalik_ay += Y.hastalik_aylari(T[m:m + 1], P[m:m + 1]).astype(np.float32)   # aylar toplanabilir
        en3 = np.maximum(en3, P[m] + P[m - 1] + P[m - 2])
    pay3 = en3 / np.maximum(Pyil, 1e-6); del en3
    del T, P
    log("iklim türevleri tamam; buzul hücresi", int(buzul.sum()))
    # --- eğim, Dünyam birimiyle: m / 9.7 km; önce ~9.7 km'lik ortalama, boylamda cos(enlem)
    zs = ndimage.gaussian_filter(np.maximum(z, 0), 1.0)
    gy, gx = np.gradient(zs)
    gx = gx / np.maximum(np.cos(np.radians(LAT)), 0.05)[:, None]
    egim = ndimage.gaussian_filter(np.hypot(gx, gy) * (DUNYAM_HUCRE / KM), EGIM_SIGMA * DUNYAM_HUCRE / KM)
    log("eğim yumuşatması %.1f Dünyam hücresi (%.0f km)" % (EGIM_SIGMA, EGIM_SIGMA * DUNYAM_HUCRE))
    del zs, gx, gy
    # --- toprak
    tf = toprak_verim()
    yok = ~np.isfinite(tf)
    if yok.any() and (~yok).any():
        _, (yi, xi) = ndimage.distance_transform_edt(yok, return_indices=True)
        tf = tf[yi, xi]; del yi, xi
    tf = np.where(np.isfinite(tf), tf, 0.4)
    tf[buzul] = 0
    # --- kıyı uzaklığı
    kiyi_km, _ = km_uzaklik(ocean)
    # --- tehlike: levha sınırı ~29 km (Dünyam 3 hücre), Gauss 1.5 hücre; volkan 30 km
    sis, nok = levha_ve_volkan()
    sg = DUNYAM_HUCRE * 1.5 / KM
    deprem = ndimage.gaussian_filter(ndimage.binary_dilation(sis, disk(3 * DUNYAM_HUCRE)).astype(np.float32), sg)
    volkan = ndimage.gaussian_filter(ndimage.binary_dilation(nok, disk(30)).astype(np.float32), sg)
    tehlike = np.clip(1 - 0.15 * deprem - 0.30 * volkan, 0.6, 1)
    del deprem, volkan, sis, nok
    # --- nehirler ve taşkın
    sinif = nehirler() * kara
    G = dict(T=Tyil, Tc=Tc, Tw=Tw, gdd5=gdd5, alfa=alfa, P=Pyil, aet=AET, pe=PE, kuru_ay=kuru_ay, pay3=pay3,
             egim=egim, z=z, toprak_f=tf, kiyi_km=kiyi_km, tehlike=tehlike, hastalik_ay=hastalik_ay)
    # taşkın (yasam.taskin_riski, hücre yarıçapları km'ye): ova genişliği 3/6/12 Dünyam hücresi
    r = np.zeros((H, W), np.float32)
    nehir_uz = {}
    for c, (gen, agr) in {1: (3, 0.4), 2: (6, 0.7), 3: (12, 1.0)}.items():
        dkm, ind = km_uzaklik(sinif >= c)
        nehir_uz[c] = dkm
        if ind is None:
            continue
        hand = np.maximum(z - z[ind[0], ind[1]], 0)
        gkm = gen * DUNYAM_HUCRE
        ova = np.where(dkm < gkm, 0.5 * (1 + np.cos(np.pi * dkm / gkm)), 0)
        r = np.maximum(r, agr * ova * (1 - Y.ss(hand, 3, 25)) * (1 - Y.ss(egim, 40, 150)))
        del hand, ova, ind
    r = r * (0.6 + 0.4 * Y.ss(pay3, 0.35, 0.70))
    r = np.maximum(r, 0.6 * (kiyi_km <= 2 * DUNYAM_HUCRE) * (1 - Y.ss(z, 2, 15)))
    G["taskin"] = np.clip(r, 0, 1) * kara
    del r
    gol_uz, _ = km_uzaklik(gol)
    wgt = np.cos(np.radians(LAT))[:, None] * kara
    sonuc = {}
    for ad, genis in (("", True), ("d", False)):
        # su erişimi (yasam.su_agirligi, yarıçaplar km'ye): geniş 2.5/5/8, dar 1/2/3 hücre; göl 3 ya da 1
        R = Y.GENIS_R if genis else Y.DAR_R
        w = np.zeros((H, W), np.float32)
        for c in (1, 2, 3):
            w = np.maximum(w, Y._profil(nehir_uz[c] / DUNYAM_HUCRE, R[c], genis))
        w = np.maximum(w, Y._profil(gol_uz / DUNYAM_HUCRE, Y.GOL_GENIS if genis else Y.GOL_DAR, genis)) * kara
        # Dünyam'ın etkenler() eğimi 40-300 aralığıyla okur; aynı fonksiyon değişmeden kalsın diye eğim
        # o aralığa doğrusal eşlenir: ss(eşlenmiş, 40, 300) == ss(eğim, EGIM_ESIK)
        a0, a1 = EGIM_ESIK
        egim_e = np.maximum(40 + (G["egim"] - a0) * (260.0 / (a1 - a0)), 0)
        f = Y.etkenler(G["T"], G["Tc"], G["Tw"], G["gdd5"], G["alfa"], G["P"], G["aet"], G["pe"], G["kuru_ay"], G["pay3"],
                       egim_e, G["z"], G["toprak_f"], G["kiyi_km"], G["tehlike"], w, G["hastalik_ay"], G["taskin"])
        S0 = Y.birlestir(f)
        # alan etkeni: ~50 km'de elverişli kara payı (Dünyam Gauss 5 hücre)
        sg = 5 * DUNYAM_HUCRE / KM
        iyi = ndimage.gaussian_filter(((S0 >= 0.5) & kara).astype(np.float32), sg)
        var = ndimage.gaussian_filter(kara.astype(np.float32), sg)
        pay = np.where(var > 0.05, iyi / np.maximum(var, 0.05), 0)
        alan = 0.7 + 0.3 * Y.ss(pay, 0.10, 0.60)
        S = (100 * S0 * alan).astype(np.float32)
        f = [np.asarray(x, np.float32) for x in f] + [alan.astype(np.float32)]
        k = np.clip(np.digitize(S, Y.ESIKLER), 1, 6).astype(np.uint8)
        k[buzul] = 7
        k[~kara] = 0
        sulak = (w >= 0.25) & kara
        pay_c = {c: float(wgt[k == c].sum() / wgt.sum()) for c in Y.SINIF}
        ort = float((S * wgt).sum() / wgt.sum())
        log("== nehir çevresi", "geniş" if genis else "dar", "kara ortalaması %.1f" % ort,
            " ".join("%s %.1f" % (Y.SINIF[c][0], 100 * pay_c[c]) for c in Y.SINIF))
        if genis:
            pop = nufus()
            if pop is not None:
                tp = float(pop[kara].sum())
                log("nüfus (GHS-POP 2020) sınıflarda: " + " ".join("%s %.1f%%" % (Y.SINIF[c][0], 100 * pop[kara & (k == c)].sum() / tp) for c in range(1, 8)))
                yas = kara & (k == 1)
                en = np.argmin(np.stack([f[0], f[1], f[2], f[4]]), 0)
                log("yaşanmaz sınıfta %.0f milyon kişi; en zayıf kritik etken: " % (pop[yas].sum() / 1e6)
                    + " ".join("%s %.0f" % (n, pop[yas & (en == i)].sum() / 1e6) for i, n in enumerate(["sıcaklık", "su", "gıda", "arazi"])))
                del en, pop
            et_ort = {n: round(float((x * wgt).sum() / wgt.sum()), 3) for n, x in zip([e[0] for e in Y.ETKEN] + ["Alan"], f)}
            log("etken ortalamaları", et_ort)
            nokta = {}
            for n, (x, y) in NOKTALAR.items():
                i, j = int((90 - y) / DLAT), int((x + 180) / DLAT)
                nokta[n] = {"puan": round(float(S[i, j]), 1), "sinif": Y.SINIF[int(k[i, j])][0] if k[i, j] else "deniz",
                            "etken": [round(float(e[i, j]), 2) for e in f]}
                log("  %-32s %5.1f %-14s %s  eğim %.0f z %.0f" % (n, S[i, j], nokta[n]["sinif"], " ".join("%.2f" % v for v in nokta[n]["etken"]), egim[i, j], z[i, j]))
        if not YAZMA:
            yaz(ad, k, S, sulak, f)
        elif not genis:
            return
        sonuc[ad] = (pay_c, ort)
        del w, f, S0, S, k, alan, iyi, pay
    js = dict(ne="Dünyam'ın yaşanabilirlik endeksi gerçek Dünya verisiyle (gercek/uret/yasanabilirlik.py; yöntem YASAM.md)",
              ortalama=round(sonuc[""][1], 1), ortalama_dar=round(sonuc["d"][1], 1), ust=UST, kart_z=2, puan_z=UST,
              etkenler=[dict(ad=a, ne=n, agirlik=wt) for a, n, wt in Y.ETKEN] + [dict(ad="Alan", ne="çevredeki elverişli kara genişliği", agirlik=0)],
              siniflar={str(c): dict(ad=a, ne=nn, ornek=o, renk=list(rr), alt=e, pay=round(sonuc[""][0][c], 4), pay_dar=round(sonuc["d"][0][c], 4))
                        for c, (a, nn, o, rr, e) in Y.SINIF.items()},
              noktalar=nokta,
              kaynak="WorldClim 2.1; ETOPO 2022; HWSD v2 (FAO/IIASA 2023); HydroRIVERS v1.0 (Lehner ve Grill 2013); "
                     "PB2002 (Bird 2003); Smithsonian GVP Holocene; Natural Earth")
    with open(os.path.join(O.VERI, "yasam.json"), "w", encoding="utf-8") as fh:
        json.dump(js, fh, ensure_ascii=False, indent=1)


def yaz(ad, k, S, sulak, f):
    pal = [0, 0, 0] * 256
    for c, (_a, _n, _o, rr, _e) in Y.SINIF.items():
        pal[3 * c:3 * c + 3] = list(rr)

    def yaz_p(p, yol):
        im = Image.fromarray(p, "P"); im.putpalette(pal); im.save(yol + ".png", optimize=True, transparency=0)

    def yaz_rgb(p, yol):
        Image.fromarray(p, "RGB").save(yol + ".png", optimize=True)
    bos = lambda p: not p.any()
    for z in range(UST + 1):
        hh, ww = O.seviye_boyu(z)
        O.dosemele(O.yeniden_ornekle(k, hh, ww), z, "yasam" + ad, yaz_p, bos)
    # kart: sınıf ve puan haritayla aynı seviyede (z3, ~4.9 km; kart ile harita çelişmesin), etkenler z2
    # (~9.8 km); etken değerleri 1/50 adıma (dosya küçülsün; kartta yüzde zaten tamsayı)
    hh, ww = O.seviye_boyu(UST)
    k3 = O.yeniden_ornekle(k, hh, ww)
    b0 = np.dstack([k3 + 16 * O.yeniden_ornekle(sulak, hh, ww).astype(np.uint8),
                    np.clip(np.round(O.yeniden_ornekle(S, hh, ww) * 2.5), 0, 250).astype(np.uint8), np.zeros_like(k3)])
    b0[k3 == 0] = 0
    O.dosemele(b0, UST, "yp%s" % ad, yaz_rgb, bos)
    del b0, k3
    hh, ww = O.seviye_boyu(2)
    q = lambda x: (np.round(np.clip(x, 0, 1) * 50) * 5).astype(np.uint8)
    kk = O.yeniden_ornekle(k, hh, ww)
    ins = lambda x: O.yeniden_ornekle(x, hh, ww)
    kume = [np.dstack([kk + 16 * ins(sulak).astype(np.uint8), np.clip(np.round(ins(S) * 2.5), 0, 250).astype(np.uint8), q(ins(f[0]))])]
    for m in range(3):
        kume.append(np.dstack([q(ins(f[1 + 3 * m + i])) for i in range(3)]))
    kume.append(np.dstack([q(ins(f[10])), np.zeros_like(kk), np.zeros_like(kk)]))
    for i, p in enumerate(kume):
        p[kk == 0] = 0
        O.dosemele(p, 2, "yv%s%d" % (ad, i), yaz_rgb, bos)


if __name__ == "__main__":
    main()
