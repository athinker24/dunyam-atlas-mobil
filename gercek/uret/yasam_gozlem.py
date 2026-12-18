# -*- coding: utf-8 -*-
"""Gözlenen bitki örtüsü, hayvan toplulukları ve tür zenginliği (karşılaştırma katmanları), z3 (~4,9 km).

    python gercek/uret/yasam_gozlem.py      # ~3 dk, ~6 GB bellek; kop döşemelerinden sonra

Dünyam'daki Bitki ve Hayvanlar katmanlarının (uretim/bitki/bitki.py, uretim/hayvan/hayvan.py) gerçek Dünya'daki gözlem karşılığı.
Sahibi (8 Aralık): "Bitki ve hayvan katmanını gerçek dünyaya ekleyelim. Önce mümkünse gerçek araştırmalardan bak."
Modelin aynı girdilerle (WorldClim) koşusu yasam_model.py'de; karşılaştırma yasam_kiyas.py.

Kaynaklar (HAM klasöründe; README.md'de indirme adresleri):
  bitki      Ramankutty ve Foley 1999, potansiyel doğal bitki örtüsü, 5' (vegtype_5min.nc; SAGE, Wisconsin Üniversitesi).
             15 sınıf; DISCover uydu örtüsünden, tarım alanı %50'yi geçen hücrelerde Haxeltine ve Prentice'in BIOME3
             modeliyle doldurulmuş (yani o hücreler gözlem değil model). Dünyam'ın biyom kodlarına RF_BIYOM'la çevrilir;
             iklim nitelikli sınıflarda (çalılık, savan, otlak, çöl) ayrım gözlenen Köppen'le (Beck vd. 2023, kop döşemesi).
  topluluk   Dinerstein vd. 2017, RESOLVE Ekobölgeleri (Ecoregions2017.shp; 846 ekobölge, 14 biyom). Biyom Dünyam'ın
             hayvan topluluklarına RESOLVE_TOPLULUK'la çevrilir. Ekobölge adı kartta.
  zenginlik  Jenkins vd. 2013, BiodiversityMapping.org: memeli (Mart 2018), kuş (üreyen, deniz kuşu yok; v7) ve kurbağa
             (Aralık 2017) tür sayısı, 10 km, Eckert IV. Bileşik indeks = üç grubun 99,9. yüzdeliğe bölünmüş sayılarının
             ortalaması (0-1); sınıflar 0,2 adımla (GOZLEM_ESIK; Dünyam modelinin eşikleri 18 Aralık'tan beri bu paylara ayarlı). Spearman karşılaştırması sıraya bakar,
             ölçeğe bağlı değil.

Çıktı (veri/):
  bg/z   paletli, indeks = Dünyam biyom kodu (BIYOM renkleri), z0-z3
  hg/z   paletli, indeks = Dünyam topluluk kodu (TOPLULUK renkleri), z0-z3
  zg/z   paletli, indeks = zenginlik sınıfı 1-5, 6 buz (ZENGIN renkleri), z0-z3
  yg/3   RGB: R biyom (RF'den), G RF sınıfı (1-15), B RESOLVE biyomu (1-14, 15 kaya ve buz)
  ev/3   RGB: R, G ekobölge sırası + 1 (16 bit), B bileşik indeks × 250
  zgv/3  RGB: R memeli, G kurbağa, B kuş / 3 (yuvarlak) tür sayısı; 255 veri yok
  yasam_gozlem.json  sınıf adları, renkler, alan ağırlıklı paylar, ekobölge adları, kaynaklar
  uret/_yasam_gozlem.npz  karşılaştırma önbelleği (git'te değil)
"""
import importlib.util
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "uretim", "ortak")); import yollar as _Y  # noqa: E401,E402 (uretim/ortak/yollar.py)
BURASI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(BURASI))
sys.path.insert(0, BURASI)
import ortak as O  # noqa: E402


def _yukle(ad, yol):
    s = importlib.util.spec_from_file_location(ad, yol); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


GT = _yukle("gercek_tarim", os.path.join(BURASI, "tarim.py"))
sys.path.insert(0, os.path.join(_Y.U("su"))); _Y.ekle("iklim")
BK = _yukle("dunyam_bitki", os.path.join(_Y.U("bitki"), "bitki.py"))       # BIYOM
HY = _yukle("dunyam_hayvan", os.path.join(_Y.U("hayvan"), "hayvan.py"))    # TOPLULUK, ZENGIN, ZENGIN_ESIK

Z = 3
ONBELLEK = os.path.join(BURASI, "_yasam_gozlem.npz")

RF_AD = {1: "Tropik yaprak dökmeyen orman", 2: "Tropik yaprak döken orman", 3: "Ilıman geniş yapraklı yaprak dökmeyen orman",
         4: "Ilıman iğne yapraklı yaprak dökmeyen orman", 5: "Ilıman yaprak döken orman", 6: "Kuzey yaprak dökmeyen orman",
         7: "Kuzey yaprak döken orman", 8: "Karışık orman", 9: "Savan", 10: "Otlak ve bozkır", 11: "Sık çalılık",
         12: "Açık çalılık", 13: "Tundra", 14: "Çöl", 15: "Kutup çölü, kaya ve buz"}
# doğrudan eşleşen sınıflar; 9-12 ve 14 Köppen'le ayrılır (rf_biyom)
RF_BIYOM = {1: 1, 2: 2, 3: 4, 4: 6, 5: 5, 6: 7, 7: 8, 8: 6, 13: 12, 15: 15}

RESOLVE_AD = {1: "Tropik ve subtropik nemli geniş yapraklı orman", 2: "Tropik ve subtropik kuru geniş yapraklı orman",
              3: "Tropik ve subtropik iğne yapraklı orman", 4: "Ilıman geniş yapraklı ve karışık orman", 5: "Ilıman iğne yapraklı orman",
              6: "Kuzey ormanı, tayga", 7: "Tropik ve subtropik otlak, savan ve çalılık", 8: "Ilıman otlak, savan ve çalılık",
              9: "Sel basan otlak ve savan", 10: "Dağ otlağı ve çalılığı", 11: "Tundra", 12: "Akdeniz ormanı ve makisi",
              13: "Çöl ve kurak çalılık", 14: "Mangrov", 15: "Kaya ve buz"}
# RESOLVE biyomu -> Dünyam topluluğu. 2 (kuru geniş yapraklı orman) tropik orman faunası sayıldı (RF'nin tropik yaprak
# döken ormanı da Dünyam biyomu 2'ye, o da topluluk 1'e gidiyor); 3 (Meksika çam-meşe gibi) ılıman orman.
RESOLVE_TOPLULUK = {1: 1, 2: 1, 3: 3, 4: 3, 5: 3, 6: 6, 7: 2, 8: 5, 9: 10, 10: 9, 11: 7, 12: 4, 13: 8, 14: 10, 15: 11}

TAKSON = [("memeli", "Richness_10km_MAMMALS_mar2018_EckertIV", 193.0),
          ("kus", "Richness_10km_Birds_v7_EckertIV_breeding_no_seabirds", 552.0),
          ("kurbaga", "Richness_10km_AMPHIBIANS_dec2017_EckertIV", 118.0)]   # bölen: kara üstünde 99,9. yüzdelik


def izgara():
    H, W = O.seviye_boyu(Z)
    lat = 90 - (np.arange(H) + 0.5) * 180 / H; lon = -180 + (np.arange(W) + 0.5) * 360 / W
    return H, W, lat, lon


def en_yakin_doldur(a, gecerli, hedef, en_cok):
    """hedef & ~gecerli piksellere en çok en_cok piksel uzaktaki geçerli değeri yazar."""
    eksik = hedef & ~gecerli
    if not eksik.any():
        return a, gecerli
    d, (ii, jj) = ndimage.distance_transform_edt(~gecerli, return_indices=True)
    dol = eksik & (d <= en_cok)
    a = a.copy(); a[dol] = a[ii[dol], jj[dol]]
    return a, gecerli | dol


# ------------------------------------------------------------------ bitki: Ramankutty ve Foley 1999
def rf_oku(H, W):
    import netCDF4
    with netCDF4.Dataset(os.path.join(O.HAM, "vegtype_5min.nc")) as d:
        d.set_auto_mask(False)
        v = np.asarray(d.variables["vegtype"][0, 0], np.float32)
        la = np.asarray(d.variables["latitude"][:]); lo = np.asarray(d.variables["longitude"][:])
    assert la[0] > la[-1] and lo[0] < lo[-1], "beklenen düzen: kuzeyden güneye, batıdan doğuya"
    v = np.where((v >= 1) & (v <= 15), np.round(v), 0).astype(np.uint8)
    return O.yeniden_ornekle(v, H, W)


def rf_biyom(rf, kop):
    """RF sınıfı -> Dünyam biyom kodu. Köppen (Beck) kodları: 1-3 A, 4 BWh, 5 BWk, 6 BSh, 7 BSk, 8-10 Cs, 29-30 E."""
    A = np.isin(kop, (1, 2, 3)); sicak_kurak = np.isin(kop, (4, 6)); soguk_kurak = np.isin(kop, (5, 7))
    Cs = np.isin(kop, (8, 9, 10)); E = np.isin(kop, (29, 30))
    b = np.zeros(rf.shape, np.uint8)
    for r, k in RF_BIYOM.items():
        b[rf == r] = k
    # savan: tropikte (A) tropik kuru orman ve savan, sıcak kurakta dikenli savan, kışı soğuk ya da serinde (C, D)
    # açık orman; Dünyam'ın biyom tanımlarıyla aynı ayrım (3 Tc >= 18, 10 Köppen h, 16 iklimi kurak olmayan açık orman)
    s = rf == 9
    b[s] = 16; b[s & A] = 3; b[s & sicak_kurak] = 10; b[s & soguk_kurak] = 11
    # otlak ve bozkır: tropikte savan, sıcak kurakta dikenli savan, gerisi serin otlak (bozkır)
    s = rf == 10
    b[s] = 11; b[s & A] = 3; b[s & sicak_kurak] = 10
    # çalılık (sık ve açık): Akdeniz ikliminde maki, sıcakta kurak çalılık, soğuk kurakta yarı çöl, kutupta tundra,
    # gerisi (C, D nemli) açık orman
    s = (rf == 11) | (rf == 12)
    b[s] = 16; b[s & (A | sicak_kurak)] = 10; b[s & soguk_kurak] = 14; b[s & Cs] = 9; b[s & E] = 12
    # çöl: sıcak ya da soğuk
    s = rf == 14
    b[s] = 14; b[s & (A | sicak_kurak)] = 13
    return b


# ------------------------------------------------------------------ topluluk: RESOLVE 2017
def resolve_oku(H, W):
    import shapefile
    r = shapefile.Reader(os.path.join(O.HAM, "resolve", "Ecoregions2017"), encoding="latin1")
    kay = []
    for i, (sh, rec) in enumerate(zip(r.iterShapes(), r.iterRecords())):
        bi = int(rec["BIOME_NUM"] or 0)
        if rec["BIOME_NAME"] == "N/A" or rec["ECO_NAME"] == "Rock and Ice":
            bi = 15
        kay.append(dict(sira=i, ad=rec["ECO_NAME"].strip(), biyom=bi, alem=rec["REALM"].strip(), alan=float(rec["SHAPE_AREA"] or 0), sh=sh))
    im = Image.new("I", (W, H), 0); dr = ImageDraw.Draw(im)
    for k in sorted(kay, key=lambda k: -k["alan"]):            # büyükten küçüğe: küçük ekobölge büyüğün deliğine oturur
        pts = np.asarray(k["sh"].points, float)
        if not len(pts):
            continue
        parca = list(k["sh"].parts) + [len(pts)]
        for a, b in zip(parca[:-1], parca[1:]):
            p = pts[a:b]
            if len(p) < 3:
                continue
            x, y = p[:, 0], p[:, 1]
            if 0.5 * np.sum(x[:-1] * y[1:] - x[1:] * y[:-1]) > 0:   # saat yönünün tersi: delik
                continue
            dr.polygon(list(zip((x + 180) / 360 * W, (90 - y) / 180 * H)), fill=k["sira"] + 1)
    eco = np.asarray(im, np.int32)
    for k in kay:
        del k["sh"]
    return eco, kay


# ------------------------------------------------------------------ zenginlik: Jenkins vd. 2013 (Eckert IV)
def eckert4_ileri(lat, lon):
    """Küre Eckert IV, R = 6378137 (ESRI:54012). lat (H,), lon (W,) derece -> x (H, W), y (H,) metre."""
    R = 6378137.0
    f = np.radians(lat); hedef = (2 + np.pi / 2) * np.sin(f)
    t = f / 2
    for _ in range(30):
        g = t + np.sin(t) * np.cos(t) + 2 * np.sin(t) - hedef
        t = t - g / (1 + np.cos(2 * t) + 2 * np.cos(t))
    x = 2 / np.sqrt(np.pi * (4 + np.pi)) * R * np.radians(lon)[None, :] * (1 + np.cos(t))[:, None]
    y = 2 * np.sqrt(np.pi / (4 + np.pi)) * R * np.sin(t)
    return x, y


def jenkins_oku(lat, lon, kara):
    import rasterio
    x, y = eckert4_ileri(lat, lon)
    sonuc = {}
    for ad, dosya, _ in TAKSON:
        with rasterio.open(os.path.join(O.HAM, "biyocesitlilik", dosya + ".tif")) as r:
            a = r.read(1); tr = r.transform; bos = r.nodata
        c = np.floor((x - tr.c) / tr.a).astype(np.int64); s = np.floor((y - tr.f) / tr.e).astype(np.int64)
        ic = (c >= 0) & (c < a.shape[1]) & (s >= 0)[:, None] & (s < a.shape[0])[:, None]
        v = a[np.clip(s, 0, a.shape[0] - 1)[:, None], np.clip(c, 0, a.shape[1] - 1)]
        gec = ic & (v != bos)
        v = np.where(gec, v, 0).astype(np.float32)
        v, gec = en_yakin_doldur(v, gec, kara, 3)                   # kıyıda 10 km'lik hücre dışında kalan kara
        # raster sıfır türü "veri yok" (255) yazıyor: kurbağa Sahra'da, Tibet'te, kutupta yok. 60°G kuzeyindeki karada boş = 0
        gec = gec | (kara & (lat > -60)[:, None])
        sonuc[ad] = (v, gec)
        print("%s: kara kapsamı %.3f, en çok %d" % (ad, (gec & kara).sum() / kara.sum(), v.max()), flush=True)
    return sonuc


# Gözlenen bileşik indeks 0,2 adımla sınıflanır (gözlemin kendi ölçeği); modelin eşikleri HY.ZENGIN_ESIK (18 Aralık'tan beri
# gözlenen sınıf paylarına ayarlı, yasam_model.py).
GOZLEM_ESIK = [0.2, 0.4, 0.6, 0.8]


def zengin_sinif(R, esik=GOZLEM_ESIK):
    return np.clip(np.digitize(R, esik) + 1, 1, 5).astype(np.uint8)


# ------------------------------------------------------------------ döşemeler
def palet(renkler):
    pal = [12, 24, 34] * 256
    for c, r in renkler.items():
        pal[3 * c:3 * c + 3] = list(r)
    return pal


def piramit(ad, ust, kara, siniflar, pal):
    """ust: z3 paletli dizi (0 boş); alt seviyelerde çoğunluk."""
    n = {}
    for zz in range(Z, -1, -1):
        k = 2 ** (Z - zz)
        if zz == Z:
            im = ust
        else:
            H, W = ust.shape
            en = np.zeros((H // k, W // k), np.uint8); ec = np.zeros((H // k, W // k), np.int32)
            for c in siniflar:
                say = (ust == c).reshape(H // k, k, W // k, k).sum((1, 3))
                daha = say > ec; en[daha] = c; ec[daha] = say[daha]
            kr = kara.reshape(H // k, k, W // k, k).mean((1, 3)) > 0.5
            im = np.where(kr, en, 0).astype(np.uint8)
        n[zz] = len(GT.doseme_yaz(im, ad, zz, pal))
    return n


def paylar(k, wgt, siniflar):
    t = wgt[k > 0].sum()
    return {c: float(wgt[k == c].sum() / t) for c in siniflar}


def main():
    Image.MAX_IMAGE_PIXELS = None
    H, W, lat, lon = izgara()
    kop = GT.birlestir_doseme("kop", Z, kanal=1)
    kara = kop > 0; buz = kop == 30
    wgt = np.cos(np.radians(lat))[:, None] * kara
    print("kara payı (piksel) %.3f" % kara.mean(), flush=True)

    # bitki
    rf = rf_oku(H, W)
    rf, gec = en_yakin_doldur(rf, rf > 0, kara, 6)                  # kıyıda 5' hücresi dışında kalan kara (~30 km)
    rf[~kara] = 0
    bg = rf_biyom(rf, kop)
    bg[buz] = 15
    print("bitki: RF'siz kara payı %.4f (Antarktika dahil)" % (wgt[kara & (bg == 0)].sum() / wgt.sum()), flush=True)

    # topluluk
    eco, kay = resolve_oku(H, W)
    eco, _ = en_yakin_doldur(eco, eco > 0, kara, 6)
    eco[~kara] = 0
    rb = np.zeros(len(kay) + 1, np.uint8)
    for k in kay:
        rb[k["sira"] + 1] = k["biyom"]
    rbio = rb[eco]
    tl = np.zeros(16, np.uint8)
    for b, t in RESOLVE_TOPLULUK.items():
        tl[b] = t
    hg = tl[rbio]
    hg[buz] = 11
    print("topluluk: RESOLVE'siz kara payı %.4f" % (wgt[kara & (hg == 0)].sum() / wgt.sum()), flush=True)

    # zenginlik
    J = jenkins_oku(lat, lon, kara)
    gec = J["memeli"][1] & J["kus"][1] & J["kurbaga"][1] & kara
    Ri = np.mean([np.clip(J[ad][0] / bol, 0, 1) for ad, _, bol in TAKSON], 0).astype(np.float32)
    zg = np.where(gec, zengin_sinif(Ri), 0).astype(np.uint8)
    zg[buz] = 6

    pb = paylar(bg, wgt, BK.BIYOM); ph = paylar(hg, wgt, HY.TOPLULUK); pz = paylar(zg, wgt, HY.ZENGIN)
    print("biyom:", " ".join("%s %%%.1f" % (BK.BIYOM[c][0], 100 * p) for c, p in pb.items()))
    print("topluluk:", " ".join("%s %%%.1f" % (HY.TOPLULUK[c][0], 100 * p) for c, p in ph.items()))
    print("zenginlik:", " ".join("%s %%%.1f" % (HY.ZENGIN[c][0], 100 * p) for c, p in pz.items()), flush=True)

    np.savez_compressed(ONBELLEK, bg=bg, rf=rf, hg=hg, rbio=rbio, eco=eco.astype(np.int16), zg=zg, Ri=Ri, gec=gec,
                        memeli=J["memeli"][0].astype(np.int16), kus=J["kus"][0].astype(np.int16), kurbaga=J["kurbaga"][0].astype(np.int16))

    print("bg", piramit("bg", bg, kara, BK.BIYOM, palet({c: v[3] for c, v in BK.BIYOM.items()})), flush=True)
    print("hg", piramit("hg", hg, kara, HY.TOPLULUK, palet({c: v[4] for c, v in HY.TOPLULUK.items()})), flush=True)
    print("zg", piramit("zg", zg, kara, HY.ZENGIN, palet({c: v[1] for c, v in HY.ZENGIN.items()})), flush=True)
    GT.doseme_yaz(np.stack([bg, rf, rbio], -1), "yg", Z)
    e1 = np.where(kara, eco, 0)
    GT.doseme_yaz(np.stack([(e1 >> 8).astype(np.uint8), (e1 & 255).astype(np.uint8),
                            np.where(gec, np.round(Ri * 250), 0).astype(np.uint8)], -1), "ev", Z)
    sayi = lambda ad, b=1: np.where(J[ad][1] & kara, np.clip(np.round(J[ad][0] / b), 0, 254), 255).astype(np.uint8)
    GT.doseme_yaz(np.stack([sayi("memeli"), sayi("kurbaga"), sayi("kus", 3)], -1), "zgv", Z, bos=lambda p: not (p != 255).any())
    veri = dict(
        ne="Gözlenen bitki örtüsü, hayvan toplulukları ve tür zenginliği (gercek/uret/yasam_gozlem.py)",
        # Dünyam'ın sınıf tabloları (uretim/bitki/bitki.py BIYOM, uretim/hayvan/hayvan.py TOPLULUK, ZENGIN): uygulama ad ve renkleri buradan okur
        biyomlar={str(c): dict(ad=a, ne=n, ornek=o, renk=list(r)) for c, (a, n, o, r) in BK.BIYOM.items()},
        topluluklar={str(c): dict(ad=a, kisa=HY.KISA.get(c, a), ne=n, hayvanlar=h, ornek=o, renk=list(r)) for c, (a, n, h, o, r) in HY.TOPLULUK.items()},
        zengin={str(c): dict(ad=a, renk=list(r)) for c, (a, r) in HY.ZENGIN.items()}, zengin_esik=GOZLEM_ESIK,
        bitki=dict(rf={str(c): a for c, a in RF_AD.items()}, paylar={str(c): round(p, 4) for c, p in pb.items()},
                   kaynak="Ramankutty ve Foley 1999, Global Biogeochemical Cycles 13, 997-1027; 5', potansiyel doğal bitki örtüsü"),
        topluluk=dict(resolve={str(c): a for c, a in RESOLVE_AD.items()}, esle={str(b): t for b, t in RESOLVE_TOPLULUK.items()},
                      paylar={str(c): round(p, 4) for c, p in ph.items()},
                      ekobolgeler=[[k["ad"], k["biyom"], k["alem"]] for k in kay],
                      kaynak="Dinerstein vd. 2017, BioScience 67, 534-545; RESOLVE Ekobölgeleri 2017"),
        zenginlik=dict(bolen={ad: b for ad, _, b in TAKSON}, paylar={str(c): round(p, 4) for c, p in pz.items()},
                       kaynak="Jenkins vd. 2013, PNAS 110, E2602-E2610; BiodiversityMapping.org, 10 km (memeli 2018, kuş v7, kurbağa 2017)"))
    with open(os.path.join(O.VERI, "yasam_gozlem.json"), "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
