# -*- coding: utf-8 -*-
"""Dünyam'ın bitki ve hayvan modelleri gerçek Dünya'da, z3 (~4,9 km).

    python gercek/uret/yasam_model.py       # ~5 dk, ~8 GB bellek; kop, iklim, yuk döşemelerinden sonra

Sahibi (8 Aralık): "... uygulamaya koy. Sonra bizimkini koş. Sonra karşılaştırma yapalım". Kurallar Dünyam'dakinin
kendisi, kod oradan yüklenir (değişirse burası da değişir):
  biyom      uretim/bitki/bitki.py siniflandir (BIOME1 eşikleri ve Köppen düzeltmeleri) ve yangın kuralı (yangin_maske)
  topluluk   uretim/hayvan/hayvan.py BIYOM_TOPLULUK, dağ (>= 2200 m ve eğim >= 120), sulak alan (büyük nehir ve göl kıyısı,
             < 1200 m, eğim < 20; ya da eğim < 5 ve < 100 m ova)
  zenginlik  uretim/hayvan/hayvan.py zenginlik(AET, yıllık sıcaklık, yerel yükseklik std, sulak)

Girdiler, Dünyam'daki karşılıklarıyla:
  sıcaklık, yağış   WorldClim 2.1 aylık (veri/t0-t3, p0-p3); Dünyam'da motorun iklimi araziye indirilmiş (uretim/su/akim.py)
  PE, AET, buzul    uretim/su/akim.py ile aynı kova (150 mm, kar -2..+4 °C, erime 75 mm/°C/ay, dört yıl dönülür, Oudin PE);
                    atmosfer üstü ışınım Dünya yörüngesiyle (tarim.py atmosfer_ustu_isinim). Buzul = yıl boyunca biriken kar
  Köppen            uretim/iklim/motor/koppen.py, aynı WorldClim'den (Beck'in gözlenen haritası değil: model kendi iklim sınıfını kullanır)
  yükseklik, eğim   ETOPO 2022 (veri/yuk z4, z3'e ortalama); eğim tarim.py egim_olc (Dünyam ölçeği) × EGIM_OLCEK
  yerel rölyef      yangın kuralının penceresi ve zenginlikteki yükseklik std Dünyam'ın kaba ızgarasına yakın 9,8 km'de
                    (z3'ün 2 x 2'si) hesaplanır, z3'e büyütülür
  nehir, göl        Natural Earth (veri/su.json): kademe (scalerank) <= NEHIR_KADEME nehirler ve bütün göller. Dünyam'da
                    debisi >= 200 m³/s olan kollar; Natural Earth'te debi yok, kademe vekil
  kara              Beck vd. Köppen döşemesi (veri/kop) > 0

Eğim ölçeği: ETOPO arazisi Dünyam'ın arazisinden aynı ölçekte daha pürüzlü; tarım modelinde bölgesel çapraz doğrulama ~0,4
buldu (tarim_ekin.py EGIM_OLCEK). Aynı çarpan burada da uygulanır.

Çıktı (veri/):
  bm/z, hm/z, zm/z  paletli biyom, topluluk, zenginlik sınıfı (yasam_gozlem.py ile aynı paletler), z0-z3
  ym/3              RGB: R biyom, G topluluk, B zenginlik × 250
  yasam_model.json  alan ağırlıklı paylar
  uret/_yasam_model.npz  karşılaştırma önbelleği (git'te değil)
"""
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
import yasam_gozlem as YG  # noqa: E402  (GT, BK, HY, piramit, palet, paylar)

GT, BK, HY = YG.GT, YG.BK, YG.HY
_Y.ekle("iklim")
from motor import koppen  # noqa: E402

Z = 3
EGIM_OLCEK = 0.4
NEHIR_KADEME = 6
ONBELLEK = os.path.join(BURASI, "_yasam_model.npz")
AY = 365.25 / 12


def iklim():
    H, W = O.seviye_boyu(Z)
    kop = GT.birlestir_doseme("kop", Z, kanal=1)
    kara = kop > 0; del kop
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
    print("iklim: verisiz kara payı %.4f" % (eksik.sum() / kara.sum()), flush=True)
    return T, P, kara


def su_dengesi(T, P, lat):
    """uretim/su/akim.py hesapla ile aynı kova. Dönüş: aylık PE, yıllık AET, buzul (yıl boyunca biriken kar)."""
    TOP, KA, KU, ER = 150.0, -2.0, 4.0, 75.0
    Re = GT.atmosfer_ustu_isinim(lat, (np.arange(12) + 0.5) * AY)[:, :, None].astype(np.float32)
    PE = np.where(T > -5, Re / 2.45 * (T + 5) / 100, 0).astype(np.float32) * AY
    h, w = T.shape[1:]
    kar = np.zeros((h, w), np.float32); top = np.full((h, w), TOP, np.float32); AET = np.zeros((h, w), np.float32)
    for tur in range(4):
        if tur == 3:
            AET[:] = 0; kar0 = kar.copy()
        for m in range(12):
            fr = np.clip((KU - T[m]) / (KU - KA), 0, 1)
            kar += P[m] * fr
            er = np.minimum(kar, ER * np.maximum(T[m], 0)); kar -= er
            su = P[m] * (1 - fr) + er
            fazla = su - PE[m]
            et = np.where(fazla >= 0, PE[m], su + top * (1 - np.exp(fazla / TOP)))
            top = np.where(fazla >= 0, top + fazla, top * np.exp(fazla / TOP))
            top = np.minimum(top, TOP)
            if tur == 3:
                AET += et
    return PE, AET, kar - kar0 > 0


def su_maskeleri(H, W):
    """Natural Earth nehirleri (kademe <= NEHIR_KADEME) ve göller, z3 ızgarasında."""
    d = json.load(open(os.path.join(O.VERI, "su.json")))
    olc = d.get("olcek", 100)

    def coz(p):
        x = np.cumsum(p[0::2]) / olc; y = np.cumsum(p[1::2]) / olc
        return [((a + 180) / 360 * W, (90 - b) / 180 * H) for a, b in zip(x, y)]
    nh = Image.new("L", (W, H), 0); gl = Image.new("L", (W, H), 0)
    dn, dg = ImageDraw.Draw(nh), ImageDraw.Draw(gl)
    for n in d["nehirler"]:
        if n["k"] <= NEHIR_KADEME:
            pts = coz(n["p"])
            if len(pts) > 1:
                dn.line(pts, fill=255, width=1)
    for g in d["goller"]:
        pts = coz(g["p"])
        if len(pts) > 2:
            dg.polygon(pts, fill=255)
    return np.asarray(nh) > 0, np.asarray(gl) > 0


def main():
    Image.MAX_IMAGE_PIXELS = None
    t0 = time.time()
    H, W, lat, lon = YG.izgara()
    T, P, kara = iklim()
    z4, _ = GT.yukseklik_z4()
    eg4 = GT.egim_olc(z4)
    iki = lambda a: a.reshape(H, 2, W, 2).mean((1, 3)).astype(np.float32)
    z = iki(z4); egim = iki(eg4) * EGIM_OLCEK; del z4, eg4
    print("girdiler %.0f s" % (time.time() - t0), flush=True)

    k = np.zeros((H, W), np.uint8); K = np.zeros((H, W), np.uint8)
    AET = np.zeros((H, W), np.float32); alfa = np.zeros((H, W), np.float32); buz = np.zeros((H, W), bool)
    kuru_ay = np.zeros((H, W), bool); Tc = np.zeros((H, W), np.float32); acik = np.zeros((H, W), np.float32)
    PEy_ = np.zeros((H, W), np.float32)
    for i0 in range(0, H, 256):
        s = slice(i0, i0 + 256)
        Ts, Ps = T[:, s], P[:, s]
        PE, AET[s], buz[s] = su_dengesi(Ts, Ps, lat[s])
        PEy = PE.sum(0)
        alfa[s] = np.clip(np.where(PEy > 1, AET[s] / np.maximum(PEy, 1), 1.0), 0, 1)
        Tc[s], Tw = Ts.min(0), Ts.max(0)
        gdd5 = (np.maximum(Ts - 5, 0) * AY).sum(0); gdd0 = (np.maximum(Ts, 0) * AY).sum(0)
        K[s] = koppen.classify(Ts, Ps)
        k[s] = BK.siniflandir(Tc[s], Tw, gdd5, gdd0, alfa[s], buz[s], K[s])
        kuru_ay[s] = ((Ts > 5) & (Ps < 0.5 * PE)).any(0)
        acik[s] = BK.su_acigi(Ps, PE); PEy_[s] = PEy
    print("biyom %.0f s" % (time.time() - t0), flush=True)

    # yangınla açık kalan orman: bitki.yangin_maske; rölyef 9,8 km'lik hücrede ~50 km pencere (Dünyam'ın
    # kaba ızgarasıyla aynı ölçek), kuru ay z3'te
    h2, w2 = H // 2, W // 2
    z2 = np.maximum(z, 0).reshape(h2, 2, w2, 2).mean((1, 3))
    n = max(3, int(round(BK.YANGIN_PENCERE_KM / (180 / h2 * 111.0))) | 1)
    rolyef = ndimage.maximum_filter(z2, n, mode=("nearest", "wrap")) - ndimage.minimum_filter(z2, n, mode=("nearest", "wrap"))
    rolyef = np.repeat(np.repeat(rolyef, 2, 0), 2, 1)
    yo = BK.yangin_maske(k, alfa, acik, PEy_, kuru_ay, rolyef)          # bitki.py'nin kuralı (8 Aralık'tan beri bütün enlemlerde)
    k[yo] = BK.yangin_hedef(Tc)[yo]
    k[~kara] = 0
    del rolyef, kuru_ay, acik, PEy_
    Tort = T.mean(0); del T, P
    wgt = np.cos(np.radians(lat))[:, None] * kara
    print("yangınla açık kalan orman, kara payı %.3f" % (wgt[yo].sum() / wgt.sum()), flush=True)

    # hayvan: hayvan.py'nin ince ızgara kuralları (sulak koridor ~10 km, göl kıyısı ~15 km, yumuşatma 1,5 kaba hücre)
    nh, gl = su_maskeleri(H, W)
    sulak = ((((ndimage.binary_dilation(nh, iterations=2) | (ndimage.distance_transform_edt(~gl) <= 3)) & (z < 1200) & (egim < HY.SULAK_EGIM_KIYI))
              | ((egim < HY.SULAK_EGIM_OVA) & (z < HY.SULAK_OVA_M))) & kara)          # hayvan.py'nin kuralı (8 Aralık, GLWD v2 ile sınandı)
    zs = np.where(kara, z, 0).astype(np.float64).reshape(h2, 2, w2, 2).mean((1, 3))
    m1 = ndimage.uniform_filter(zs, 7, mode=("nearest", "wrap")); m2 = ndimage.uniform_filter(zs * zs, 7, mode=("nearest", "wrap"))
    het = np.repeat(np.repeat(np.sqrt(np.maximum(m2 - m1 * m1, 0)), 2, 0), 2, 1).astype(np.float32)
    del zs, m1, m2
    R = HY.zenginlik(AET, Tort, het, ndimage.gaussian_filter(sulak.astype(np.float32), 3)).astype(np.float32)
    buzm = ((k == 15) | buz) & kara
    top = np.zeros((H, W), np.uint8)
    for c, bs in HY.BIYOM_TOPLULUK.items():
        for b in bs:
            top[k == b] = c
    top[(z >= 2200) & (egim >= 120) & ~buzm] = 9
    top[sulak & ~buzm] = 10
    top[buzm] = 11
    top[~kara] = 0
    zc = YG.zengin_sinif(R, HY.ZENGIN_ESIK); zc[buzm] = 6; zc[~kara] = 0
    print("hayvan %.0f s" % (time.time() - t0), flush=True)

    pb = YG.paylar(k, wgt, BK.BIYOM); ph = YG.paylar(top, wgt, HY.TOPLULUK); pz = YG.paylar(zc, wgt, HY.ZENGIN)
    print("biyom:", " ".join("%s %%%.1f" % (BK.BIYOM[c][0], 100 * p) for c, p in pb.items()))
    print("topluluk:", " ".join("%s %%%.1f" % (HY.TOPLULUK[c][0], 100 * p) for c, p in ph.items()))
    print("zenginlik:", " ".join("%s %%%.1f" % (HY.ZENGIN[c][0], 100 * p) for c, p in pz.items()), flush=True)
    np.savez_compressed(ONBELLEK, bm=k, hm=top, zm=zc, R=R, K=K, alfa=alfa, AET=AET, Tc=Tc, z=z, egim=egim, sulak=sulak, het=het, yo=yo)

    print("bm", YG.piramit("bm", k, kara, BK.BIYOM, YG.palet({c: v[3] for c, v in BK.BIYOM.items()})), flush=True)
    print("hm", YG.piramit("hm", top, kara, HY.TOPLULUK, YG.palet({c: v[4] for c, v in HY.TOPLULUK.items()})), flush=True)
    print("zm", YG.piramit("zm", zc, kara, HY.ZENGIN, YG.palet({c: v[1] for c, v in HY.ZENGIN.items()})), flush=True)
    GT.doseme_yaz(np.stack([k, top, np.where(kara, np.round(R * 250), 0).astype(np.uint8)], -1), "ym", Z)
    with open(os.path.join(O.VERI, "yasam_model.json"), "w", encoding="utf-8") as f:
        json.dump(dict(ne="Dünyam'ın bitki ve hayvan modelleri, WorldClim ve ETOPO ile (gercek/uret/yasam_model.py)",
                       egim_olcek=EGIM_OLCEK, nehir_kademe=NEHIR_KADEME, zengin_esik=HY.ZENGIN_ESIK,
                       bitki={str(c): round(p, 4) for c, p in pb.items()}, topluluk={str(c): round(p, 4) for c, p in ph.items()},
                       zenginlik={str(c): round(p, 4) for c, p in pz.items()}), f, ensure_ascii=False, separators=(",", ":"))
    print("bitti %.0f s" % (time.time() - t0))


if __name__ == "__main__":
    main()
