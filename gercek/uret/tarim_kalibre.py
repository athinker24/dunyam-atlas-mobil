# -*- coding: utf-8 -*-
"""Tarım modelini gözlem ve GAEZ ile sınamak ve ayarlamak için girdi önbelleği (HAM/kalibre.npz).

    python gercek/uret/tarim_kalibre.py hazirla     # z4'ün her 4. pikseli (~8 milyon), ~8 dk, ~8 GB bellek
    python gercek/uret/tarim_kalibre.py olc         # bugünkü tarim.py'nin ölçütleri

Hedefler: Potapov vd. 2021 tarım alanı payı (gözlem) ve GAEZ v4 uygunluğu (model). İkisi de tam doğru değildir: tarım alanı
nüfus, sulama ve tarihe de bağlı, GAEZ de bir modeldir. Bu yüzden ayar yalnız birkaç sayıyı oynatır, formül yapısını değil,
ve her ayar bölgesel bloklara ayrılmış doğrulamada (yarısında ayarla, öbür yarısında sına) denenir.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O  # noqa: E402
import tarim as T  # noqa: E402

YOL = os.path.join(O.HAM, "kalibre.npz")
ADIM = 4


def hazirla():
    import rasterio
    import tarim_gaez as G
    H, W = O.seviye_boyu(T.Z)
    kop = T.birlestir_doseme("kop", T.Z, kanal=1)
    kara = kop > 0; buzul = kop == 30
    A, _ = T.iklim_alanlari()
    z, gol = T.yukseklik_z4()
    egim = T.egim_olc(z)
    top = T.toprak_z4(kara)
    w = T.nehir_gol_agirligi(kara)
    s = (slice(None, None, ADIM), slice(None, None, ADIM))
    up = lambda a: np.repeat(np.repeat(a, 2, axis=0), 2, axis=1)[s]
    c = dict(T=up(A["T"]), Tw=up(A["Tw"]), gdd5=up(A["gdd5"]), alfa=up(A["alfa"]), P=up(A["P"]), kuru=up(A["kuru_ay"]),
             egim=egim[s], z=z[s], top=top[s].astype(np.int8), w=w[s], kara=kara[s], buzul=buzul[s])
    del A, egim
    lat = (90 - (np.arange(H) + 0.5) * 180 / H)[::ADIM]; lon = (-180 + (np.arange(W) + 0.5) * 360 / W)[::ADIM]
    c["lat"] = np.repeat(lat[:, None], len(lon), 1).astype(np.float32); c["lon"] = np.repeat(lon[None, :], len(lat), 0).astype(np.float32)
    # gözlenen tarım alanı
    with rasterio.open(os.path.join(O.HAM, "Global_cropland_3km_2019.tif")) as r:
        a = r.read(1); sol, ust, adim = r.bounds.left, r.bounds.top, r.transform.a
    yi = np.floor((ust - lat) / adim).astype(int); xi = np.floor((lon - sol) / adim).astype(int)
    kap = ((yi >= 0) & (yi < a.shape[0]))[:, None] & ((xi >= 0) & (xi < a.shape[1]))[None, :]
    c["tarim_alani"] = np.where(kap, a[np.clip(yi, 0, a.shape[0] - 1)][:, np.clip(xi, 0, a.shape[1] - 1)], 0).astype(np.uint8)
    c["kapsam"] = kap
    # GAEZ
    for ad, wv in (("gaez_r", "r"), ("gaez_i", "i")):
        S, K, g = G.en_uygun(wv)
        out, _ = G.hedefe(S, K, g, kara)
        c[ad] = out[s].astype(np.float32)
    np.savez_compressed(YOL, **c)
    print("yazıldı", YOL, c["T"].shape)


def yukle():
    d = np.load(YOL)
    return {k: d[k] for k in d.files}


def sirala(x):
    o = np.argsort(x, kind="stable"); r = np.empty(len(x)); r[o] = np.arange(len(x)); return r


def agirlikli_spearman(a, b, w):
    ra, rb = sirala(a), sirala(b)
    ma, mb = (ra * w).sum() / w.sum(), (rb * w).sum() / w.sum()
    return float(((ra - ma) * (rb - mb) * w).sum() / np.sqrt(((ra - ma) ** 2 * w).sum() * ((rb - mb) ** 2 * w).sum()))


def auc(skor, olay, w):
    """Alan ağırlıklı ROC eğrisi altındaki alan: olay (tarım alanı >= %20) olan piksellerin skoru olmayanlardan yüksek mi."""
    o = np.argsort(skor, kind="stable"); olay = olay[o]; w = w[o]
    pos = w * olay; neg = w * ~olay
    cn = np.cumsum(neg)
    return float((pos * (cn - neg / 2)).sum() / (pos.sum() * neg.sum()))


def puan(c, toprak_f, **kw):
    f = T.etkenler(c["T"], c["Tw"], c["gdd5"], c["alfa"], c["P"], c["kuru"], c["egim"], c["z"], toprak_f, c["w"])
    return 100 * T.birlestir(f), f


def olc(c, S, ad=""):
    m = c["kara"] & ~c["buzul"] & c["kapsam"]
    w = np.cos(np.radians(c["lat"]))[m].astype(np.float64)
    ta = c["tarim_alani"][m].astype(float); s = S[m]
    r = {"sp_tarim": agirlikli_spearman(s, ta, w), "auc20": auc(s, ta >= 20, w),
         "sp_gaez_r": agirlikli_spearman(s, c["gaez_r"][m], w)}
    return r


def donusum_uret(adim=48):
    """Ham puanı GAEZ'in yağmurla uygunluk dağılımına tekdüze (sıralamayı koruyan) bir dönüşümle kalibre eden bilgi çizelgesi:
    ham puanın alan ağırlıklı dağılım noktaları → GAEZ yağmurla uygunluğunun aynı dağılım noktaları (buz hariç kara).
    Çıktı tarim_donusum.json: [[ham, kalibre], ...]; tarim.py üretimde, app.js kartta uygular."""
    import json
    c = yukle()
    tv = np.zeros(32, np.float32)
    for i, (_, v, _) in enumerate(T.TOPRAK):
        tv[i] = v
    S, _ = puan(dict(c, w=np.zeros_like(c["w"])), tv[np.clip(c["top"], 0, 31)])
    m = c["kara"] & ~c["buzul"]
    w = np.cos(np.radians(c["lat"]))[m].astype(np.float64)
    a, g = S[m], c["gaez_r"][m]
    oa, og = np.argsort(a, kind="stable"), np.argsort(g, kind="stable")
    ca, cg = np.cumsum(w[oa]) / w.sum(), np.cumsum(w[og]) / w.sum()
    q = np.linspace(0.0, 1.0, adim + 1)
    ham = np.interp(q, ca, a[oa]); kal = np.interp(q, cg, g[og])
    nokta = []
    for h, k in zip(ham, kal):                    # aynı ham değer birden çok kez çıkarsa (tavan) bir noktada tut
        h, k = round(float(h), 2), round(float(k), 2)
        if nokta and h <= nokta[-1][0]:
            nokta[-1][1] = k
        else:
            nokta.append([h, k])
    nokta[0] = [0.0, 0.0]
    if nokta[-1][0] < 100:
        nokta.append([100.0, 100.0])
    nokta[-1][1] = 100.0
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tarim_donusum.json"), "w") as f:
        json.dump(nokta, f, separators=(",", ":"))
    print(len(nokta), "nokta", nokta[:3], "...", nokta[-3:])


if __name__ == "__main__":
    kom = sys.argv[1] if len(sys.argv) > 1 else "olc"
    if kom == "hazirla":
        hazirla()
    elif kom == "donusum":
        donusum_uret()
    else:
        c = yukle()
        tv = np.zeros(32, np.float32)
        for i, (_, v, _) in enumerate(T.TOPRAK):
            tv[i] = v
        S, f = puan(c, tv[np.clip(c["top"], 0, 31)])
        print("bugünkü model (sulamalı):", {k: round(v, 3) for k, v in olc(c, S).items()})
