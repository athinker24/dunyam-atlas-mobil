# -*- coding: utf-8 -*-
"""Tarım katmanı, ekin modeli (gerçek Dünya, 5 Aralık): en uygun üç ekin ve verimlilik, 0-100.

    python gercek/uret/tarim_ekin.py           # ~15-25 dk (4 çekirdek), ~8 GB bellek
    python gercek/uret/tarim_ekin.py --ciz     # hesap önbellekten, yalnız döşemeler ve tarim_ekin.json

Dünyam'daki ekin modelinin (uretim/tarim/tarim.py, uretim/tarim/ekin.py, uretim/tarim/README.md) gerçek veriyle karşılığı: aynı 22 ekin, aynı
hesap, aynı sınıf eşikleri (GAEZ uygunluk sınıfları), aynı kart verisi. Sahibi: "Gerçek dünyaya da uygula bunu".
Önceki dört etkenli model (tarim.py) yalnız toprak türü döşemesini (tara) ve toprak payları için tarim.json'u
yazmaya devam eder; puan döşemeleri (tar, tary, tarv) kullanılmıyor.

Girdiler (hepsi döşemelerden, ham veri gerekmez):
  sıcaklık, yağış  WorldClim 2.1 aylık (veri/t0-t3, p0-p3, z3); kıyıda verisi olmayan kara pikseline en yakın değer
  kara, buz        Köppen döşemesi (veri/kop, z3; EF buz)
  toprak türü      SoilGrids 2.0 WRB (veri/tara z4, G = tür + 1), z3'e 2 x 2 çoğunlukla; 30 türün özellikleri TOPRAK_OZ'da.
                   Sulamalı seçenekte kurak bölgede (yağış < 500 mm) nehir koridorunda ~10 km içindeki en verimli tür
                   (dar vadide alüvyon şeridi; Nil, Asyut: Leptosol yerine)
  yükseklik, eğim  ETOPO 2022 (veri/yuk z4); eğim tarim.py egim_olc (Dünyam ölçeği: 9,7 km'lik hücre başına metre),
                   EGIM_OLCEK ile çarpılır
  sulama           Natural Earth nehir ve gölleri (veri/su.json), tarim.py nehir_gol_agirligi
  kıyıya uzaklık   kara maskesinden (göller de su sayılır; enlemle daralan boylam payı yok, kaba)
  gezegen          Dünya: 24 saat, 23,44°, 365,25 gün

Çözünürlük z3 (~4,9 km): iklim verisi zaten o ölçekte; z4 hesabı dört katı sürer, ayrıntı kazancı yalnız toprak ve
eğimde olurdu.

Çıktı (veri/):
  tep/z, tepy/z  paletli puan, indeks = round(puan) + 1 (1-101), 102 buz, 0 yok; z0-z3 (tepy: yalnız yağmur)
  te/z, tey/z    paletli en uygun ekin, indeks = ekin + 1, 23 ekilmez (puan < 10), 24 buz; üst seviyelerde çoğunluk
  tev/3, tevy/3  kart verisi: 512 x 2560 RGB, dikey 5 bölüm, Dünyam'ın tarim_veri.png'siyle aynı kodlama
                 (0 R sınıf | sulanan<<3 | zayıf etken<<4, G puan*2,5, B 1. ekin+1; 1 ısı, su, ıslaklık; 2 toprak,
                 arazi, yılda ürün*50; 3 2. ekin+1, 3. ekin+1, ekim dekadı (255 çok yıllık); 4 2. puan*2,5,
                 3. puan*2,5, nadas %)
  tarim_ekin.json  sınıflar, ekinler, paylar (alan ağırlıklı), rampa
"""
import importlib.util
import json
import os
import sys
import time
from multiprocessing import Pool

import numpy as np
from PIL import Image
from scipy import ndimage

import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "uretim", "ortak")); import yollar as _Y  # noqa: E401,E402 (uretim/ortak/yollar.py)
BURASI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(BURASI))
sys.path.insert(0, BURASI)
import ortak as O  # noqa: E402


def _yukle(ad, yol):
    s = importlib.util.spec_from_file_location(ad, yol); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


GT = _yukle("gercek_tarim", os.path.join(BURASI, "tarim.py"))          # eski model: girdi yardımcıları, toprak adları
DT = _yukle("dunyam_tarim", os.path.join(_Y.U("tarim"), "tarim.py"))    # Dünyam: sınıflar, etkenler, paletler
import ekin as M  # noqa: E402  (DT yolu ekledi)
import ekinler as EK  # noqa: E402

Z = 3
KM_PX = 40075.0 / (1024 * 2 ** Z)              # ekvatorda z3 pikseli, ~4,9 km
DUNYA = M.Gezegen(eksen_deg=23.44, yil_gun=365.25, ekinoks_gun=79.0, gun_saat=24.0)
ONBELLEK = os.path.join(BURASI, "_tarim_ekin.npz")
# Eğim: ekinler.EGIM eşikleri Dünyam'ın kurgusal arazisinde seçildi (tahıl 60-300). Gerçek ETOPO arazisi aynı ölçekte
# daha pürüzlü; eski modelin bölgesel çapraz doğrulaması (tarim_kalibre.py, 3 Aralık) 60-300 yerine 150-800'ü buldu.
# Aynı oranla (~0,4) ölçeklenir.
EGIM_OLCEK = 0.4
YOK = 31                                        # tara G: 1-30 tür + 1, 31 veri yok (kaya, buz, kent)

# SoilGrids WRB türlerinin özellikleri (uretim/tarim/ekin.py toprak_puani girdileri). Dünyam'da olan 14 tür ekinler.TOPRAK_OZ
# ile aynı; ötekiler FAO WRB 2022 tanımlarından ve GAEZ v4 düşük girdi toprak sıralamasından (Ek 6-7), kaba seçim:
# ph, dren (0 iyi, 1 orta, 2 kötü), der (kök derinliği cm), ec (tuzluluk dS/m), awc (mm/m), sq1 (besin), isle
# (işlenebilirlik), nad (düşük girdide nadas payı %).
# asit, kum, kirec (6 Aralık): toprağın asitli-fakir, kumlu, kireçli olma derecesi 0-1 (WRB tanımlarından, vr); ekin
# toleransıyla (ekinler.TOL) besin terimini düzeltir. Dünyam'daki türlerle aynı değerler.
OZ_AD = {
    "Acrisol": dict(ph=4.8, dren=0, der=120, ec=0.3, awc=162, sq1=0.45, isle=1.0, nad=80, asit=1.0),
    "Albeluvisol": dict(ph=5.0, dren=1, der=100, ec=0.2, awc=180, sq1=0.50, isle=0.9, nad=78, asit=0.6),
    "Alisol": dict(ph=4.5, dren=0, der=120, ec=0.3, awc=162, sq1=0.40, isle=0.9, nad=80, asit=1.0),
    "Andosol": dict(ph=5.8, dren=0, der=120, ec=0.2, awc=200, sq1=0.55, isle=1.0, nad=78, asit=0.4),
    "Arenosol": dict(ph=6.0, dren=0, der=150, ec=0.3, awc=60, sq1=0.30, isle=1.0, nad=80, kum=1.0, asit=0.3),
    "Calcisol": dict(ph=8.2, dren=0, der=100, ec=2.0, awc=180, sq1=0.45, isle=0.9, nad=68, kirec=1.0),
    "Cambisol": dict(ph=6.0, dren=0, der=80, ec=0.3, awc=180, sq1=0.70, isle=1.0, nad=68),
    "Chernozem": dict(ph=7.2, dren=0, der=150, ec=0.4, awc=180, sq1=1.00, isle=1.0, nad=68),
    "Cryosol": dict(ph=6.0, dren=2, der=50, ec=0.3, awc=180, sq1=0.50, isle=0.8, nad=80),
    "Durisol": dict(ph=8.0, dren=0, der=50, ec=1.0, awc=120, sq1=0.40, isle=0.6, nad=68, kirec=0.5),
    "Ferralsol": dict(ph=4.8, dren=0, der=150, ec=0.3, awc=162, sq1=0.40, isle=1.0, nad=80, asit=1.0),
    "Fluvisol": dict(ph=7.0, dren=1, der=150, ec=0.4, awc=250, sq1=0.90, isle=1.0, nad=40),
    "Gleysol": dict(ph=6.5, dren=2, der=100, ec=0.5, awc=200, sq1=0.60, isle=0.8, nad=68),
    "Gypsisol": dict(ph=7.8, dren=0, der=80, ec=4.0, awc=120, sq1=0.35, isle=0.8, nad=68, kirec=1.0),
    "Histosol": dict(ph=4.5, dren=2, der=150, ec=0.3, awc=300, sq1=0.40, isle=0.7, nad=78, asit=0.6),
    "Kastanozem": dict(ph=7.8, dren=0, der=120, ec=0.8, awc=180, sq1=0.85, isle=1.0, nad=68, kirec=0.3),
    "Leptosol": dict(ph=6.5, dren=0, der=25, ec=0.3, awc=180, sq1=0.55, isle=0.6, nad=68),
    "Lixisol": dict(ph=6.0, dren=0, der=120, ec=0.3, awc=162, sq1=0.55, isle=1.0, nad=78, asit=0.3, kum=0.3),
    "Luvisol": dict(ph=6.5, dren=0, der=120, ec=0.3, awc=180, sq1=0.80, isle=1.0, nad=68),
    "Nitisol": dict(ph=6.0, dren=0, der=150, ec=0.2, awc=170, sq1=0.85, isle=1.0, nad=75, asit=0.3),
    "Phaeozem": dict(ph=6.5, dren=0, der=150, ec=0.3, awc=190, sq1=0.95, isle=1.0, nad=68),
    "Planosol": dict(ph=6.0, dren=1, der=80, ec=0.5, awc=150, sq1=0.45, isle=0.7, nad=75),
    "Plinthosol": dict(ph=5.0, dren=1, der=60, ec=0.3, awc=120, sq1=0.30, isle=0.6, nad=80, asit=1.0),
    "Podzol": dict(ph=4.8, dren=0, der=80, ec=0.2, awc=180, sq1=0.35, isle=1.0, nad=80, asit=0.8, kum=0.5),
    "Regosol": dict(ph=6.8, dren=0, der=100, ec=0.4, awc=140, sq1=0.50, isle=0.9, nad=75),
    "Solonchak": dict(ph=8.3, dren=1, der=100, ec=15.0, awc=180, sq1=0.45, isle=0.9, nad=68),
    "Solonetz": dict(ph=9.0, dren=1, der=80, ec=6.0, awc=150, sq1=0.40, isle=0.6, nad=68),
    "Stagnosol": dict(ph=5.8, dren=1, der=100, ec=0.3, awc=180, sq1=0.55, isle=0.85, nad=75),
    "Umbrisol": dict(ph=5.0, dren=0, der=100, ec=0.2, awc=180, sq1=0.50, isle=0.9, nad=78, asit=0.6),
    "Vertisol": dict(ph=7.5, dren=1, der=150, ec=0.6, awc=200, sq1=0.75, isle=0.6, nad=68),
}
TOPRAK_OZ = {i + 1: OZ_AD[ad] for i, (ad, _v, _n) in enumerate(GT.TOPRAK)}
TOPRAK_OZ[YOK] = dict(ph=7.0, dren=0, der=0, ec=0.0, awc=0, sq1=0.0, isle=0.0, nad=100)


# ------------------------------------------------------------------ girdiler
def ss_(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def girdiler():
    H, W = O.seviye_boyu(Z)
    kop = GT.birlestir_doseme("kop", Z, kanal=1)
    kara = kop > 0; buz = kop == 30; del kop
    T = np.zeros((12, H, W), np.float32); P = np.zeros((12, H, W), np.float32); var = np.zeros((H, W), bool)
    for q in range(4):
        t = GT.birlestir_doseme("t%d" % q, Z); p = GT.birlestir_doseme("p%d" % q, Z)
        for i in range(3):
            T[3 * q + i] = t[..., i].astype(np.float32) / 2 - 60
            P[3 * q + i] = np.where(p[..., i] > 0, ((p[..., i].astype(np.float32) - 1) / 5.68) ** 2, 0)
        var |= t[..., 0] > 0
    _, (ii, jj) = ndimage.distance_transform_edt(~var, return_indices=True)
    eksik = kara & ~var
    for m in range(12):
        T[m][eksik] = T[m][ii[eksik], jj[eksik]]; P[m][eksik] = P[m][ii[eksik], jj[eksik]]
    del ii, jj
    print("iklim: kara %.3f, verisiz kara %.4f" % (kara.mean(), eksik.sum() / max(kara.sum(), 1)), flush=True)
    # z4 girdileri: yükseklik, eğim, toprak, nehir; z3'e
    z4, _gol = GT.yukseklik_z4()
    eg4 = GT.egim_olc(z4)
    iki = lambda a: a.reshape(H, 2, W, 2).mean((1, 3)).astype(np.float32)
    z = iki(z4); egim = iki(eg4) * EGIM_OLCEK; del eg4
    kara4 = np.repeat(np.repeat(kara, 2, 0), 2, 1)
    w = iki(GT.nehir_gol_agirligi(kara4)); del kara4, z4
    # Tarihsel sulama (6 Aralık): Natural Earth'te kanal, delta ve kehriz yok (Nil Deltası 0, Pencap yağmurla 6;
    # belge/arastirma/TARIM_GERCEK_EKSIKLER.md madde 5). Siebert vd. 2015 Tarihsel Sulama Verisi (HID), 1900, sulamaya donatılmış alan
    # payı, 5' (Zenodo 6886564, G_AEI_1900; uret/sulama1900.png, 255 = hücrenin tamamı). 1900 1600'den geniş ama modern
    # sulamadan çok dar (63 milyon ha). Payı %2'den %20'ye çıkan hücre tam sulanabilir sayılır.
    hid = np.asarray(Image.open(os.path.join(BURASI, "sulama1900.png")), np.float32) / 255
    yi = ((np.arange(H) + 0.5) * 2160 / H).astype(int); xi = ((np.arange(W) + 0.5) * 4320 / W).astype(int)
    w_nehir = w.copy()
    w = np.maximum(w, ss_(hid[yi][:, xi], 0.02, 0.20) * kara).astype(np.float32)
    tp4 = GT.birlestir_doseme("tara", 4)[..., 1]
    # z3 pikseli: 2 x 2 z4 pikselinin çoğunluğu (sol üst pikseli almak Nil Deltası'nda 169 pikselin 2'si olan Solonchak'ı seçti)
    say = np.zeros((H, W), np.int8); tp = np.zeros((H, W), np.int16)
    for c in range(1, YOK + 1):
        n = (tp4 == c).reshape(H, 2, W, 2).sum((1, 3), dtype=np.int8)
        daha = n > say; tp[daha] = c; say[daha] = n[daha]
    del say
    # Sulamalı seçenekte nehir koridorunda (w >= 0,5) ~10 km içindeki (z4'te 4 x 4) en verimli tür: dar vadide 4,9 km'lik piksel
    # platonun toprağını alıyor (Nil, Asyut: Leptosol), sulanan kısım ise alüvyon şerididir. Sıra eski modelin TOPRAK verimi.
    verim = np.array([0] + [t[1] for t in GT.TOPRAK] + [0] * (YOK - len(GT.TOPRAK)))
    kod = (np.round(verim[np.clip(tp4, 0, YOK)] * 100).astype(np.int16) * 32 + tp4); del tp4
    en_iyi = ndimage.maximum_filter(kod, size=4, origin=-1, mode="nearest")[0::2, 0::2] % 32; del kod
    # Yalnız kurakta (yıllık yağış < 500 mm): nemli bölgede kural Moskova'yı 41'den 94'e çıkardı (taşkın ovası toprağı bütün
    # piksele yayılıyordu); sulamanın tarımı mümkün kıldığı yer kurak vadidir.
    kurak = P.sum(0) < 500
    tp_s = np.where((w_nehir >= 0.5) & (en_iyi > 0) & kurak, en_iyi, tp).astype(np.int16)
    for t_ in (tp, tp_s):
        bos = (t_ == 0) & kara
        if bos.any():                                   # z3 kara pikselinde toprak yoksa en yakın türü (en çok ~50 km)
            d, (ii, jj) = ndimage.distance_transform_edt(t_ == 0, return_indices=True)
            dol = bos & (d <= 10); t_[dol] = t_[ii[dol], jj[dol]]
        t_[(t_ == 0) & kara] = YOK
    print("sulamalıda toprağı değişen kara payı %.3f" % (((tp_s != tp) & kara).sum() / max(kara.sum(), 1)), flush=True)
    m = kara & ~buz
    print("toprak verisi yok payı (buzsuz kara) %.3f" % (((tp == YOK) & m).sum() / max(m.sum(), 1)), flush=True)
    km_y = 180 / H * 111.32
    kiyi = (ndimage.distance_transform_edt(kara) * km_y).astype(np.float32)
    lat = (90 - (np.arange(H) + 0.5) * 180 / H).astype(np.float32)
    wgt = np.cos(np.radians(lat))[:, None] * kara
    return dict(T=T, P=P, kara=kara, buz=buz, z=z, egim=egim, w=w, toprak=tp, toprak_s=tp_s, kiyi=kiyi, lat=lat, wgt=wgt)


# ------------------------------------------------------------------ hesap (paralel)
G = None
TUR = np.array([e["tur"] == "cok" for e in EK.EKINLER])


def _parca(ab):
    a, b = ab
    r_, c_ = G["ii"][a:b], G["jj"][a:b]
    out = {}
    for ad, sul in (("", True), ("y", False)):
        w = G["w"][r_, c_] if sul else np.zeros(b - a, np.float32)
        r = M.hesapla(G["T"][:, r_, c_], G["P"][:, r_, c_], G["lat"][r_], G["kiyi"][r_, c_], G["z"][r_, c_],
                      G["toprak_s" if sul else "toprak"][r_, c_], G["egim"][r_, c_], w, DUNYA, toprak_oz=TOPRAK_OZ, bos=YOK)
        pu = r["puan"]; n = pu.shape[1]; ar = np.arange(n)
        k = np.argsort(-r["sira"], axis=0)[:3]          # sıra: uygunluk x değer x yılda hasat (6 Aralık)
        out[ad] = dict(k=k.astype(np.uint8), p=np.stack([pu[k[i], ar] for i in range(3)]).astype(np.float32),
                       et=r["etken"][k[0], :, ar].astype(np.float32), ekim=r["ekim"][k[0], ar].astype(np.uint8),
                       urun=r["gosterge"]["urun"].astype(np.float32))
    return a, b, out


def hesapla(Gi, parca=40000, isci=4):
    global G
    G = Gi
    m = G["kara"] & ~G["buz"]
    G["ii"], G["jj"] = np.where(m); n = len(G["ii"])
    C = {ad: dict(k=np.zeros((3, n), np.uint8), p=np.zeros((3, n), np.float32), et=np.zeros((n, 6), np.float32),
                  ekim=np.zeros(n, np.uint8), urun=np.zeros(n, np.float32)) for ad in ("", "y")}
    t0 = time.time(); bitti = 0
    with Pool(isci) as havuz:
        for a, b, out in havuz.imap_unordered(_parca, [(a, min(n, a + parca)) for a in range(0, n, parca)]):
            for ad, o in out.items():
                C[ad]["k"][:, a:b] = o["k"]; C[ad]["p"][:, a:b] = o["p"]; C[ad]["et"][a:b] = o["et"]
                C[ad]["ekim"][a:b] = o["ekim"]; C[ad]["urun"][a:b] = o["urun"]
            bitti += b - a
            if bitti // 400000 != (bitti - (b - a)) // 400000 or bitti == n:
                print("  %d / %d hücre, %.0f s" % (bitti, n, time.time() - t0), flush=True)
    np.savez_compressed(ONBELLEK, ii=G["ii"], jj=G["jj"], **{"%s_%s" % (k, ad or "s"): v for ad, o in C.items() for k, v in o.items()})
    return C


# ------------------------------------------------------------------ döşemeler
def blok_ort(a, k, gecerli):
    H, W = a.shape
    s = (a * gecerli).reshape(H // k, k, W // k, k).sum((1, 3)); n = gecerli.reshape(H // k, k, W // k, k).sum((1, 3))
    return np.where(n > 0, s / np.maximum(n, 1), 0), n > 0


def blok_cogunluk(ind, k, siniflar):
    H, W = ind.shape
    en = np.zeros((H // k, W // k), np.int32); ec = np.zeros((H // k, W // k), np.int32)
    for c in siniflar:
        say = (ind == c).reshape(H // k, k, W // k, k).sum((1, 3))
        daha = say > ec; en[daha] = c; ec[daha] = say[daha]
    return en.astype(np.uint8)


def piramit(ad, ust, kara, buz, pal, tur):
    """ust: z3 paletli dizi. tur 'puan' (ortalama) ya da 'ekin' (çoğunluk)."""
    n = {}
    for zz in range(Z, -1, -1):
        k = 2 ** (Z - zz)
        if zz == Z:
            im = ust
        else:
            kr = blok_ort(kara.astype(np.float32), k, np.ones_like(kara))[0] > 0.5
            bz = blok_ort(buz.astype(np.float32), k, np.ones_like(buz))[0] > 0.5
            if tur == "puan":
                gec = (ust >= 1) & (ust <= 101)
                m, v = blok_ort(np.where(gec, ust.astype(np.float32) - 1, 0), k, gec)
                im = np.where(v, np.clip(np.round(m), 0, 100) + 1, 0).astype(np.uint8)
                im[bz & kr] = 102
            else:
                gec = (ust >= 1) & (ust <= DT.EKILMEZ)
                im = blok_cogunluk(np.where(gec, ust, 0), k, range(1, DT.EKILMEZ + 1))
                im[bz & kr] = DT.BUZ_E
            im[~kr] = 0
        n[zz] = len(GT.doseme_yaz(im, ad, zz, pal))
    return n


def veri_yaz(ad, bol):
    """bol: 5 adet (H, W, 3) uint8; her döşeme 512 x 2560."""
    def yaz(p, yol):
        Image.fromarray(np.concatenate([b for b in p], 0), "RGB").save(yol + ".png", optimize=True)
    nx, ny = O.doseme_sayisi(Z)
    os.makedirs(os.path.join(O.VERI, ad, str(Z)), exist_ok=True)
    say = 0
    for y in range(ny):
        for x in range(nx):
            sl = (slice(y * 512, (y + 1) * 512), slice(x * 512, (x + 1) * 512))
            p = [b[sl] for b in bol]
            if not p[0].any():
                continue
            yaz(p, os.path.join(O.VERI, ad, str(Z), "%d_%d" % (x, y))); say += 1
    return say


def yaz(ad, Gi, C):
    kara, buz, wgt = Gi["kara"], Gi["buz"], Gi["wgt"]
    ii, jj = Gi["ii"], Gi["jj"]; H, W = kara.shape
    k1, k2, k3 = C["k"].astype(np.int32); p1, p2, p3 = C["p"]; et = C["et"]

    def alan(v, dt=np.uint8):
        A = np.zeros((H, W), dt); A[ii, jj] = v; return A
    S = alan(100 * p1, np.float32)
    sn = np.clip(np.digitize(S, DT.ESIKLER), 1, 6).astype(np.uint8); sn[buz] = 7; sn[~kara] = 0
    top = wgt.sum()
    pay = {c: float(wgt[sn == c].sum() / top) for c in DT.SINIF}
    gec = kara & ~buz
    ort = float((S * wgt)[gec].sum() / wgt[gec].sum())
    wk = wgt[ii, jj]
    ekin_pay = {e["kod"]: float(wk[(k1 == c) & (p1 >= 0.10)].sum() / top) for c, e in enumerate(EK.EKINLER)}
    print("== %s" % ("sulamalı" if ad == "" else "yalnız yağmur"))
    for c, (a_, *_r) in DT.SINIF.items():
        print("%d %-12s %%%5.1f" % (c, a_, 100 * pay[c]))
    print("kara ortalaması puan %.1f (buz hariç)" % ort)
    print("en uygun ekin payı:", ", ".join("%s %%%.1f" % (e["ad"], 100 * ekin_pay[e["kod"]]) for e in EK.EKINLER
                                           if ekin_pay[e["kod"]] >= 0.002), flush=True)
    ind = np.clip(np.round(S), 0, 100).astype(np.uint8) + 1; ind[buz] = 102; ind[~kara] = 0
    n1 = piramit("tep" + ad, ind, kara, buz, DT.rampa_paleti(), "puan")
    ek = alan(np.where(p1 >= 0.10, k1 + 1, DT.EKILMEZ)); ek[buz] = DT.BUZ_E; ek[~kara] = 0
    n2 = piramit("te" + ad, ek, kara, buz, DT.ekin_paleti(), "ekin")
    zayif = np.argmin(et[:, :5], axis=1).astype(np.uint8)
    sulanan = ((Gi["w"][ii, jj] >= 0.25) & (ad == "")).astype(np.uint8)
    ekim = np.where(TUR[k1], 255, C["ekim"]).astype(np.uint8)
    nad_e = np.array([e["nadas"] for e in EK.EKINLER])
    nadas = np.where(TUR[k1] & (nad_e[k1] == 0), 0, np.round(100 * (1 - et[:, 5])))
    q = lambda v: np.clip(np.round(v * 255), 0, 255)
    b0 = [alan(sn[ii, jj] | (sulanan << 3) | (zayif << 4)), alan(np.clip(np.round(250 * p1), 0, 250)), alan(k1 + 1)]
    b0[0][~gec] = sn[~gec]
    b1 = [alan(q(et[:, 0])), alan(q(et[:, 1])), alan(q(et[:, 2]))]
    b2 = [alan(q(et[:, 3])), alan(q(et[:, 4])), alan(np.round(C["urun"] * 50))]
    b3 = [alan(k2 + 1), alan(k3 + 1), alan(ekim)]
    b4 = [alan(np.clip(np.round(250 * p2), 0, 250)), alan(np.clip(np.round(250 * p3), 0, 250)), alan(nadas)]
    n3 = veri_yaz("tev" + ad, [np.stack(b, -1) for b in (b0, b1, b2, b3, b4)])
    print("döşemeler: puan %s, ekin %s, kart %d" % (n1, n2, n3), flush=True)
    return pay, ort, ekin_pay, S


SINAMA = [("Po Ovası", 45.0, 11.0), ("Ukrayna (çernozem)", 49.0, 31.0), ("Paris Havzası", 48.5, 2.5),
          ("Kuzey Çin Ovası", 36.0, 115.0), ("Ganj Ovası", 26.0, 83.0), ("Nil Deltası", 30.8, 31.0), ("Nil, Asyut", 27.2, 31.2),
          ("Orta Anadolu", 39.0, 33.0), ("Kuzeydoğu ABD", 42.0, -75.0), ("Iowa", 42.0, -93.5),
          ("Pampalar", -34.0, -61.0), ("Murray Havzası", -34.5, 144.0), ("Amazon", -3.0, -60.0),
          ("Kongo Havzası", 0.5, 23.0), ("Sahel (Niger)", 14.0, 4.0), ("Sahra", 23.0, 10.0),
          ("Arabistan", 24.0, 45.0), ("Tibet Platosu", 33.0, 88.0), ("Orta Sibirya", 64.0, 100.0),
          ("Kanada Kalkanı", 50.0, -85.0), ("Patagonya", -45.0, -70.0), ("Gobi", 43.0, 105.0),
          ("Etiyopya Yaylası", 9.0, 39.0), ("Cerrado", -15.0, -47.0), ("Bengal", 23.7, 90.4), ("Cava", -7.6, 110.5),
          ("Moskova", 55.7, 37.6), ("Endülüs", 37.4, -5.9), ("Yangtze", 30.6, 114.3)]


def main():
    t0 = time.time()
    Gi = girdiler()
    print("girdiler %.0f s" % (time.time() - t0), flush=True)
    if "--ciz" in sys.argv and os.path.exists(ONBELLEK):
        D = np.load(ONBELLEK); Gi["ii"], Gi["jj"] = D["ii"], D["jj"]
        C = {ad: {k: D["%s_%s" % (k, ad or "s")] for k in ("k", "p", "et", "ekim", "urun")} for ad in ("", "y")}
    else:
        C = hesapla(Gi)
    pay, ort, ep, S = yaz("", Gi, C[""])
    pay_y, ort_y, ep_y, S_y = yaz("y", Gi, C["y"])
    veri = dict(ne="Gerçek Dünya tarımsal verimlilik ve en uygun ekinler (gercek/uret/tarim_ekin.py; model tarim/ekin.py)",
                ust=Z, ortalama=round(ort, 1), ortalama_yagmur=round(ort_y, 1), esikler=DT.ESIKLER,
                rampa=[[v, list(c)] for v, c in DT.RAMPA], buz_indeks=102,
                etkenler=[dict(ad=a, ne=n) for a, n in DT.ETKEN],
                ekilmez=dict(indeks=DT.EKILMEZ, ad="Ekilmez", ne="Hiçbir ekin için uygunluk 10 puanın altında: çok kurak, çok soğuk ya da çok dik.",
                             renk=list(DT.EKILMEZ_RENK)), buz_ekin=DT.BUZ_E,
                ekinler=[dict(kod=e["kod"], ad=e["ad"], grup=e["grup"], cok_yillik=e["tur"] == "cok", renk=list(e["renk"]), deger=e["deger"],
                              pay=round(ep[e["kod"]], 4), pay_yagmur=round(ep_y[e["kod"]], 4)) for e in EK.EKINLER],
                aylar=DT.AYLAR,
                siniflar={str(c): dict(ad=a, ne=nn, ornek=o, renk=list(rr), alt=e, pay=round(pay[c], 4), pay_yagmur=round(pay_y[c], 4))
                          for c, (a, nn, o, rr, e) in DT.SINIF.items()},
                kaynak="Sıcaklık ve yağış: WorldClim 2.1 (1970-2000); toprak: SoilGrids 2.0 WRB; arazi: ETOPO 2022; "
                       "nehir ve göl: Natural Earth 1:10 milyon; ekinler: FAO EcoCrop, GAEZ v4. Yöntem gercek/uret/tarim_ekin.py")
    with open(os.path.join(O.VERI, "tarim_ekin.json"), "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, separators=(",", ":"))
    H, W = Gi["kara"].shape
    ad_ = [e["ad"] for e in EK.EKINLER]
    print("Sağlama (en uygun üç ekin, sulamalı; yalnız yağmur puanı):")
    sira = np.full((H, W), -1, np.int64); sira[Gi["ii"], Gi["jj"]] = np.arange(len(Gi["ii"]))
    for ad, la, lo in SINAMA:
        y = int((90 - la) / 180 * H); x = int((lo + 180) / 360 * W)
        s = sira[y, x]
        if s < 0:
            print("  %-20s kara değil ya da buz" % ad); continue
        o = C[""]
        uc = ", ".join("%s %d" % (ad_[o["k"][i, s]], round(100 * o["p"][i, s])) for i in range(3))
        print("  %-20s %-50s | yağmur %d" % (ad, uc, round(100 * C["y"]["p"][0, s])))
    print("toplam %.0f s" % (time.time() - t0))


if __name__ == "__main__":
    main()
