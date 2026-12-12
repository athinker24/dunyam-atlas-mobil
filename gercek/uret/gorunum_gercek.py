# -*- coding: utf-8 -*-
"""Gerçek Dünya'nın görünüm türleri: Dünyam'ın Görünüm kuralları (uretim/gorunum/gorunum.py turle) gerçek girdilerle, z3.

    python gercek/uret/gorunum_gercek.py      # ~5 dk, ~10 GB bellek; kop, yuk, t0-t3, yg, hg, og, ky, kyu, nehir.json'dan sonra

Sahibi (12 Aralık): "Görünüm'ü de gerçek dünyaya ekle". Tür listesi, renkler ve sınıflama kuralları Dünyam'ınkinin kendisidir
(kod oradan yüklenir); yalnız girdiler gerçek Dünya'dan:

  biyom          Ramankutty ve Foley 1999 gözlemi, Dünyam biyomlarına çevrilmiş (yg/3 R)
  Tc, Tw         WorldClim 2.1 en soğuk ve en sıcak ay (t0-t3, z3)
  alfa           nem oranı, WorldClim 10' üstünde Dünyam'ın su kovası (uretim/bitki/yapi_ayar.py gercek_girdi)
  yükseklik      ETOPO 2022 (yuk z4, z3'e ortalama)
  yer şekli      Hammond (uretim/gorunum/yersekli.py) gerçek Dünya'da ayarlı eşiklerle (yersekli_ayar.json), z3'te pencere 5,
                 çoğunluk 7 (Dünyam'ın ~18 ve ~33 km'sine yakın)
  örtü yapısı    og/3 (Ramankutty ve Foley'den yedi yapı)
  ana kaya       GLiM (ky/3) Dünyam'ın kaya gruplarına (ANA aşağıda; GLiM yaş vermez, kalkan ile dağ kökü ayrılmaz)
  yüzey çökeli   kyu/3 (GLiM pekişmemiş çökel + GUM türü)
  sulak alan     RESOLVE'dan topluluk gözlemi (hg/3) "Sulak alan, nehir"
  son buzul buzu uretim/kaya/gevsek_ayar.py lgm_kutu (Laurentide, İskandinav, Barents-Kara; kaba)
  buzul izi      VEKİL: dağda bugünkü en sıcak ay - 6 °C < 2 °C (Dünyam'da buzul modelinin sirkleri; gerçek Dünya'da harita yok)
  volkan         Smithsonian GVP Holosen volkanlarının 40 km çevresi (Dünyam'da yay kuşağı)
  nehir          HydroRIVERS (nehir.json) debisi >= 300 m³/s kesimler
  delta          VEKİL: denize dökülen 1. ve 2. kademe nehirlerin ağzında yarıçapı min(120, 1,2 · Q^0,45) km daire (Dünyam'da
                 çökel yükünden; gerçek Dünya'da çökel verisi yok)
  kıyı, rölyef   kop kara maskesi (Hazar gibi kapalı sular okyanus sayılmaz), ~45 km pencerede en yüksek - en alçak
Küçük leke sınırı Dünyam'daki ~1.100 km² (z3'te 46 piksel).

Çıktı (veri/): gt/z paletli, indeks = tür (Dünyam'ın gorunum.json renkleri), z0-z3; gorunum_gercek.json (türler, gerçek ve
Dünyam payı, girdilerin özeti)
"""
import importlib.util
import json
import os
import sys
import time

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "uretim", "ortak")); import yollar as _Y  # noqa: E401,E402 (uretim/ortak/yollar.py)
BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
import ortak as O  # noqa: E402


def _yukle(ad, yol):
    s = importlib.util.spec_from_file_location(ad, yol); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


GT = _yukle("gercek_tarim", os.path.join(BURASI, "tarim.py"))
YG = _yukle("yasam_gozlem", os.path.join(BURASI, "yasam_gozlem.py"))
_Y.ekle("ortak", "toprak", "su", "iklim", "gorunum")
GR = _yukle("gorunum", os.path.join(_Y.U("gorunum"), "gorunum.py"))
YS = _yukle("yersekli", os.path.join(_Y.U("gorunum"), "yersekli.py"))
GV = _yukle("gevsek_ayar", os.path.join(_Y.U("kaya"), "gevsek_ayar.py"))
Z = 3
# GLiM birinci düzey sınıfı (kaya_gozlem.json sırası) -> Dünyam ana kaya grubu (kaya.json kod)
ANA = {1: "aluvyon", 2: "ortu", 3: "ortu", 4: "karbonat", 5: "tuz", 6: "yay", 7: "yay", 8: "yay", 9: "bazalt", 10: "granit",
       11: "granit", 12: "ofiyolit", 13: "kok", 14: ""}
SULAK = 10                 # hayvan.py TOPLULUK "Sulak alan, nehir"
BUZ_KOP = 30               # Köppen EF


def main():
    t0 = time.time()
    Image.MAX_IMAGE_PIXELS = None
    H, W = O.seviye_boyu(Z)
    lat = 90 - (np.arange(H) + 0.5) * 180 / H; lon = -180 + (np.arange(W) + 0.5) * 360 / W
    km_y = 180 / H * 111.2
    kop = GT.birlestir_doseme("kop", Z, kanal=1)
    kara = kop > 0; buzul = kop == BUZ_KOP
    # biyom (gözlem); boşluk en yakınla
    kb = GT.birlestir_doseme("yg", Z, kanal=3)[..., 0]
    eks = kara & (kb == 0)
    if eks.any():
        _, (ii, jj) = ndimage.distance_transform_edt(kb == 0, return_indices=True); kb = np.where(eks, kb[ii, jj], kb)
    kb = np.where(kara, kb, 0).astype(np.uint8)
    # Tc, Tw: WorldClim aylık (t0-t3, her biri üç ay, değer/2 - 60)
    Tc = np.full((H, W), 99.0, np.float32); Tw = np.full((H, W), -99.0, np.float32)
    for q in range(4):
        a = GT.birlestir_doseme("t%d" % q, Z, kanal=3)
        for c in range(3):
            v = np.where(a[..., c] > 0, a[..., c].astype(np.float32) / 2 - 60, np.nan)
            Tc = np.fmin(Tc, v); Tw = np.fmax(Tw, v)
        del a
    Tc = np.where(Tc > 98, 0, Tc); Tw = np.where(Tw < -98, 0, Tw)
    print("iklim %.0f s" % (time.time() - t0), flush=True)
    # alfa: WorldClim 10' üstünde su kovası
    YA = _yukle("yapi_ayar", os.path.join(_Y.U("bitki"), "yapi_ayar.py"))
    G = YA.gercek_girdi(os.path.join(O.HAM, "yapi"), rf_oku=False)
    A10 = G["alfa"]; del G
    yi = ((np.arange(H) + 0.5) * A10.shape[0] / H).astype(int); xi = ((np.arange(W) + 0.5) * A10.shape[1] / W).astype(int)
    alfa = A10[yi][:, xi].astype(np.float32)
    print("alfa %.0f s" % (time.time() - t0), flush=True)
    # yükseklik ve yer şekli
    z4, _ = GT.yukseklik_z4()
    z = z4.reshape(H, 2, W, 2).mean((1, 3)).astype(np.float32); del z4
    z = np.where(kara, np.maximum(z, 0), 0)
    ayar = json.load(open(os.path.join(_Y.U("gorunum"), "yersekli_ayar.json"), encoding="utf-8"))
    dy = np.radians(180 / H) * 6371000.0; dx = np.radians(360 / W) * 6371000.0 * np.maximum(np.cos(np.radians(lat)), 0.02)
    s = YS.siniflandir(z, kara, dy, dx, ayar["pencere"], ayar["esik"], ayar["fark_carpan"], 7)
    d4 = YS.dortlu(s); del s
    print("yer şekli %.0f s" % (time.time() - t0), flush=True)
    # örtü yapısı, kaya, yüzey çökeli, sulak alan
    yap = GT.birlestir_doseme("og", Z, kanal=1)
    ky = GT.birlestir_doseme("ky", Z, kanal=1)
    ana = np.array([ANA.get(i, "") for i in range(256)], dtype="U10")[ky]
    ortu = ky == 1
    kyu = GT.birlestir_doseme("kyu", Z, kanal=1)
    ot = np.where(kyu >= 21, kyu - 20, 0).astype(np.uint8); del kyu, ky
    sulak = GT.birlestir_doseme("hg", Z, kanal=1) == SULAK
    lgm = GV.lgm_kutu(lat, lon) & kara
    sirk = (d4 == 4) & (Tw - 6.0 < 2.0) & kara
    # volkan: Holosen volkanlarının 40 km çevresi
    LV = json.load(open(os.path.join(O.VERI, "levha.json"), encoding="utf-8"))["volkanlar"]
    vm = np.zeros((H, W), bool)
    for v in LV:
        vm[min(H - 1, int((90 - v[1]) / 180 * H)), min(W - 1, int((v[0] + 180) / 360 * W))] = True
    volkan = ndimage.distance_transform_edt(~vm, sampling=(km_y, km_y)) < 40     # yatayda enlemle küçülür; kaba
    # kıyı: ızgara kenarına değen su
    et_, _ = ndimage.label(~kara)
    kenar = np.unique(np.concatenate([et_[0], et_[-1], et_[:, 0], et_[:, -1]])); kenar = kenar[kenar > 0]
    okyanus = np.isin(et_, kenar); del et_
    d_kiyi = ndimage.distance_transform_edt(~okyanus, sampling=(km_y, km_y * 0.7)).astype(np.float32)
    # nehir ve delta
    N = json.load(open(os.path.join(O.VERI, "nehir.json"), encoding="utf-8"))
    nh = Image.new("1", (W, H), 0); dr = ImageDraw.Draw(nh); dl = Image.new("1", (W, H), 0); dd = ImageDraw.Draw(dl)
    pix = lambda x, y: ((x + 180) / 360 * W, (90 - y) / 180 * H)
    nd = 0
    for kol in N["nehirler"]:
        p = np.cumsum(np.array(kol["p"], float).reshape(-1, 2), 0) / 100.0
        Q = 10 ** (np.asarray(kol["q"], float) / 10.0)
        for a in range(len(p) - 1):
            if max(Q[a], Q[a + 1]) >= 300:
                dr.line([pix(*p[a]), pix(*p[a + 1])], fill=1, width=1)
        if kol["k"] <= 2:
            lo_, la_ = p[-1]; r_ = min(H - 1, int((90 - la_) / 180 * H)); c_ = min(W - 1, int((lo_ + 180) / 360 * W))
            if d_kiyi[r_, c_] < 15:
                rk = min(120.0, 1.2 * kol["Q"] ** 0.45); cx, cy = pix(lo_, la_)
                ry = rk / km_y; rx = rk / (km_y * max(np.cos(np.radians(la_)), 0.1))
                dd.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=1); nd += 1
    nehir = np.array(nh); delta = np.array(dl) & kara
    d_nehir = ndimage.distance_transform_edt(~nehir, sampling=(km_y, km_y * 0.7)).astype(np.float32)
    del nh, dl, nehir
    # yerel rölyef (~45 km: 9 piksel)
    fark = ndimage.maximum_filter(z, 9) - ndimage.minimum_filter(np.where(kara, z, 1e5), 9)
    fark = np.where(kara, np.clip(fark, 0, 1e4), 0).astype(np.float32)
    print("girdiler %.0f s; delta %d" % (time.time() - t0, nd), flush=True)
    t, d4y = GR.turle(kara, kb, Tc, Tw, alfa, z, buzul, yap, ana, ortu, ot, d4, sulak, lgm, sirk, volkan, delta, d_nehir, fark,
                      d_kiyi, km_y, en_kucuk_px=46)
    print("türler %.0f s" % (time.time() - t0), flush=True)
    DJ = json.load(open(os.path.join(_Y.DATA, "gorunum.json"), encoding="utf-8"))["turler"]
    renk = {int(c): tuple(v["renk"]) for c, v in DJ.items()}
    pal = YG.palet(renk)
    YG.Z = Z
    print("gt", YG.piramit("gt", t, kara, renk, pal), flush=True)
    aw = np.cos(np.radians(lat))[:, None] * kara; top = aw.sum()
    say = np.bincount(t.ravel(), weights=aw.ravel(), minlength=len(DJ) + 1)
    pay = {c: float(say[c] / top) for c in renk}
    veri = dict(ne="Gerçek Dünya'nın görünüm türleri (gercek/uret/gorunum_gercek.py): Dünyam'ın Görünüm kuralları gerçek girdilerle",
                turler={c: dict(ad=v["ad"], ne=v["ne"], ornek=v["ornek"], renk=v["renk"], pay=round(pay[int(c)], 4), dpay=v["pay"])
                        for c, v in DJ.items()})
    with open(os.path.join(O.VERI, "gorunum_gercek.json"), "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, separators=(",", ":"))
    print("%d türün %d'i gerçek Dünya'da var (pay > %%0,05); %.0f s" % (len(DJ), sum(v > 0.0005 for v in pay.values()), time.time() - t0))
    for c, v in sorted(pay.items(), key=lambda kv: -kv[1])[:25]:
        print("  %-30s gerçek %%%5.2f  Dünyam %%%5.2f" % (DJ[str(c)]["ad"], 100 * v, 100 * DJ[str(c)]["pay"]))
    np.savez_compressed(os.path.join(BURASI, "_gorunum_gercek.npz"), t=t)


if __name__ == "__main__":
    main()
