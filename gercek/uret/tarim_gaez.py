# -*- coding: utf-8 -*-
"""FAO/IIASA GAEZ v4 ekin uygunluk indeksi (karşılaştırma katmanı), yağmurla ve sulamalı.

    GERCEK_HAM=... python gercek/uret/tarim_gaez.py    # HAM/gaez/*.tif okur; kop döşemelerinden sonra

GAEZ v4 (Fischer vd. 2021; FAO ve IIASA), Tema 4 "Suitability Index": hücrenin bütün arazisi için 0-10000 uygunluk indeksi
(sxH?_ekin), 1981-2010 CRU TS 3.2 iklimi, yüksek girdi düzeyi, CO2 gübrelemesi dahil, 5 yay dakikası (~9 km). GAEZ ekin
başına hesaplanır, tek "bütün ekinler" dosyası yok; burada her hücre için 15 ana ekinin (buğday, arpa, mısır, pirinç,
sorgum, inci darı, soya, patates, manyok, şeker kamışı, şeker pancarı, pamuk, ayçiçeği, yerfıstığı, kolza) en yüksek
uygunluğu alınır (en uygun ekin). Yağmurla: sxHr_*; sulamalı: sxHi_* (mısır, pirinç, sorgum, inci darı için GAEZ
yalnız yerçekimi sulaması yayımlıyor, sxHg_*). Ağaç ve çok yıllık ekinler (zeytin, çay, yağ palmiyesi, kahve...) yok.
İndirme adresleri: https://s3.eu-west-1.amazonaws.com/data.gaezdev.aws.fao.org/res05/CRUTS32/Hist/8110H/<dosya>.tif
(katalog: gaez-services.fao.org/server/rest/services/res05/ImageServer). Lisans: FAO/IIASA, kaynak gösterilerek kullanım.

Çıktı: veri/gz, gzi (paletli, indeks = round(SI/100) + 1, z0-z4, Tarım katmanıyla aynı viridis), veri/gzv/4 (R = yağmurla, G =
sulamalı uygunluk 0-255, B = en uygun ekin: yüksek 4 bit yağmurla, alçak 4 bit sulamalı; 0 yok), gaez.json
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O  # noqa: E402
import tarim as T  # noqa: E402

EKIN = [("whe", "Buğday"), ("brl", "Arpa"), ("mze", "Mısır"), ("rcw", "Pirinç"), ("srg", "Sorgum"), ("pml", "İnci darı"),
        ("soy", "Soya"), ("wpo", "Patates"), ("csv", "Manyok"), ("suc", "Şeker kamışı"), ("sub", "Şeker pancarı"),
        ("cot", "Pamuk"), ("sfl", "Ayçiçeği"), ("grd", "Yerfıstığı"), ("rsd", "Kolza")]


def oku(ad):
    import rasterio
    with rasterio.open(os.path.join(O.HAM, "gaez", ad + ".tif")) as r:
        return r.read(1).astype(np.float32)


def en_uygun(w):
    S = np.full((2160, 4320), -1.0, np.float32); K = np.zeros((2160, 4320), np.uint8)
    for i, (k, _) in enumerate(EKIN):
        a = oku("sxH%s_%s" % (w, k))
        gec = a >= 0
        yeni = gec & (a > S)
        S[yeni] = a[yeni]; K[yeni] = i + 1
    gecerli = S >= 0
    return np.where(gecerli, S, 0) / 100.0, K, gecerli       # 0-100


def hedefe(S, K, gecerli, kara):
    """5' ızgarasını z4 ızgarasına bilineer örnekler; kıyıda GAEZ'in boş bıraktığı kara pikseline en yakın dolu hücre
    (en çok 3 hücre = ~27 km), ötesi 0."""
    H, W = kara.shape
    d, (ii, jj) = ndimage.distance_transform_edt(~gecerli, return_indices=True)
    Sd = np.where(gecerli, S, np.where(d <= 3, S[ii, jj], 0)).astype(np.float32)
    Kd = np.where(gecerli, K, np.where(d <= 3, K[ii, jj], 0))
    out = np.zeros((H, W), np.float32); kout = np.zeros((H, W), np.uint8)
    xs = ((np.arange(W) + 0.5) / W * 4320 - 0.5)
    for i0 in range(0, H, 1024):
        ys = ((np.arange(i0, min(H, i0 + 1024)) + 0.5) / H * 2160 - 0.5)
        yy, xx = np.meshgrid(ys, xs, indexing="ij")
        out[i0:i0 + len(ys)] = ndimage.map_coordinates(Sd, [yy, xx], order=1, mode="nearest")
        kout[i0:i0 + len(ys)] = Kd[np.clip(np.round(yy).astype(int), 0, 2159), np.clip(np.round(xx).astype(int), 0, 4319) % 4320]
    out[~kara] = 0; kout[~kara] = 0
    return out, kout


def main():
    Image.MAX_IMAGE_PIXELS = None
    H, W = O.seviye_boyu(4)
    kop = T.birlestir_doseme("kop", 4, kanal=1)
    kara = kop > 0; buzul = kop == 30
    lat = 90 - (np.arange(H) + 0.5) * 180 / H
    wgt = np.cos(np.radians(lat))[:, None] * np.ones((1, W))
    sonuc = {}
    for ad, w in (("gz", "r"), ("gzi", "i")):
        S, K, g = en_uygun(w)
        sonuc[ad] = hedefe(S, K, g, kara)
        s_ = sonuc[ad][0]
        print(ad, "alan ağırlıklı kara ortalaması %.1f (buz hariç)" % ((s_ * wgt)[kara & ~buzul].sum() / wgt[kara & ~buzul].sum()), flush=True)
    pal = T.paletli()
    ort = {}
    for ad in ("gz", "gzi"):
        S = sonuc[ad][0]
        ort[ad] = float((S * wgt)[kara & ~buzul].sum() / wgt[kara & ~buzul].sum())
        for z in range(4, -1, -1):
            k = 2 ** (4 - z)
            if z == 4:
                im = np.clip(np.round(S), 0, 100).astype(np.uint8) + 1; im[buzul] = 102; im[~kara] = 0
            else:
                gec = kara & ~buzul
                m, v = T.blok_ort(np.where(gec, S, 0), k, gec)
                bz = T.blok_ort(buzul.astype(np.float32), k, np.ones_like(buzul))[0] > 0.5
                kr = T.blok_ort(kara.astype(np.float32), k, np.ones_like(kara))[0] > 0.5
                im = np.where(v, np.clip(np.round(m), 0, 100) + 1, 0).astype(np.uint8); im[bz & kr] = 102; im[~kr] = 0
            n = T.doseme_yaz(im, ad, z, pal)
        print(ad, "döşemeler tamam", flush=True)
    sr, kr_ = sonuc["gz"]; si, ki = sonuc["gzi"]
    v = np.stack([np.clip(np.round(sr * 2.55), 0, 255), np.clip(np.round(si * 2.55), 0, 255), (kr_ << 4) | ki], -1).astype(np.uint8)
    v[~kara] = 0
    T.doseme_yaz(v, "gzv", 4)
    with open(os.path.join(O.VERI, "gaez.json"), "w", encoding="utf-8") as f:
        json.dump({"ekinler": [e[1] for e in EKIN], "ortalama": round(ort["gz"], 1), "ortalama_sulamali": round(ort["gzi"], 1),
                   "kaynak": "FAO ve IIASA, GAEZ v4 (Fischer vd. 2021), Suitability Index, 1981-2010, yüksek girdi, 5 yay dakikası"},
                  f, ensure_ascii=False, separators=(",", ":"))
    # Tarım katmanıyla sayısal karşılaştırma
    for ad, mod, n in (("gz", "tary", "yağmurla"), ("gzi", "tar", "sulamalı")):
        A = T.birlestir_doseme(mod, 4, kanal=1).astype(float) - 1
        m = kara & ~buzul & (A >= 0) & (A < 101)
        a, b, ww = A[m], sonuc[ad][0][m], wgt[m]
        mu = lambda x: (x * ww).sum() / ww.sum()
        r = (mu(a * b) - mu(a) * mu(b)) / np.sqrt((mu(a * a) - mu(a) ** 2) * (mu(b * b) - mu(b) ** 2))
        print("%s: model ortalaması %.1f, GAEZ ortalaması %.1f, alan ağırlıklı Pearson r = %.2f" % (n, mu(a), mu(b), r))


if __name__ == "__main__":
    main()
