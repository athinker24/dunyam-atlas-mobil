# -*- coding: utf-8 -*-
"""Bitki ve hayvan modeli gözleme karşı (gerçek Dünya, z3): sayılar ve görseller.

    python gercek/uret/yasam_kiyas.py       # yasam_gozlem.py ve yasam_model.py önbelleklerinden; ~2 dk

Çıktı: gercek/kiyas/yasam_kiyas.json (sayılar), gercek/kiyas/*.png (haritalar, karışıklık çizelgeleri). Yayınlanmaz.

Ölçüler (hepsi alan ağırlıklı, cos enlem; buzsuz kara, iki tarafta da sınıf olan pikseller):
  uyum       aynı sınıfın düştüğü alan payı
  kappa      Cohen kappası (şans uyumu düşülmüş)
  geniş      sınıflar geniş gruplara toplanınca uyum (GRUP)
  tarımsız   RF'nin tarım alanı %50'yi geçen hücreleri model (BIOME3) ile doldurduğu yerler çıkarılınca; vekil olarak
             Potapov vd. 2021 tarım payı (veri/tgv) > %50 olan pikseller atılır (RF 1992 dolaylarının tarımını kullandı)
  gözlem-gözlem  RF'den türetilen topluluk (BIYOM_TOPLULUK) ile RESOLVE topluluğu: iki gözlemin kendi arasındaki uyum,
             modelin ulaşabileceği tavanın kaba ölçüsü
  zenginlik  Spearman sıra korelasyonu (model indeksi ile gözlenen tür sayıları), z3'te ve ~1,4°'lik bloklarda
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
import ortak as O  # noqa: E402
import yasam_gozlem as YG  # noqa: E402

GT, BK, HY = YG.GT, YG.BK, YG.HY
CIKTI = os.path.join(O.KOK, "kiyas")
# geniş gruplar (biyom): tropik orman, ılıman orman, kuzey ormanı, savan ve kurak çalılık, otlak, çöl, tundra, maki
GRUP_B = {1: 1, 2: 1, 4: 2, 5: 2, 6: 2, 7: 3, 8: 3, 3: 4, 10: 4, 16: 4, 11: 5, 13: 6, 14: 6, 12: 7, 9: 8, 15: 0}
GRUP_B_AD = {1: "Tropik orman", 2: "Ilıman orman", 3: "Kuzey ormanı", 4: "Savan, kurak çalılık", 5: "Bozkır", 6: "Çöl",
             7: "Tundra", 8: "Maki"}


def kappa(M):
    n = M.sum(); po = np.trace(M) / n; pe = (M.sum(0) * M.sum(1)).sum() / n ** 2
    return float((po - pe) / (1 - pe))


def karisiklik(g, m, w, siniflar):
    """satır gözlem, sütun model; alan ağırlıklı."""
    idx = {c: i for i, c in enumerate(siniflar)}
    lut = np.full(256, -1, np.int64)
    for c, i in idx.items():
        lut[c] = i
    a, b = lut[g], lut[m]
    ok = (a >= 0) & (b >= 0) & (w > 0)
    n = len(siniflar)
    return np.bincount(a[ok] * n + b[ok], weights=w[ok], minlength=n * n).reshape(n, n)


def ozet(M, siniflar, adlar):
    t = M.sum()
    sat = {}
    for i, c in enumerate(siniflar):
        g, m = M[i].sum(), M[:, i].sum()
        sat[adlar[c]] = dict(gozlem=round(100 * g / t, 1), model=round(100 * m / t, 1),
                             yakalanan=round(100 * M[i, i] / g, 1) if g else None,       # üretici doğruluğu
                             dogru=round(100 * M[i, i] / m, 1) if m else None)            # kullanıcı doğruluğu
    return dict(uyum=round(100 * np.trace(M) / t, 1), kappa=round(kappa(M), 3), siniflar=sat)


def topla(k, grup):
    lut = np.zeros(256, np.uint8)
    for c, g in grup.items():
        lut[c] = g
    return lut[k]


def spearman(a, b, w=None):
    from scipy.stats import rankdata
    ra, rb = rankdata(a), rankdata(b)
    if w is None:
        return float(np.corrcoef(ra, rb)[0, 1])
    w = w / w.sum(); ma, mb = (w * ra).sum(), (w * rb).sum()
    return float((w * (ra - ma) * (rb - mb)).sum() / np.sqrt((w * (ra - ma) ** 2).sum() * (w * (rb - mb) ** 2).sum()))


def blok(a, k, gec):
    H, W = a.shape
    s = np.where(gec, a, 0).reshape(H // k, k, W // k, k).sum((1, 3)); n = gec.reshape(H // k, k, W // k, k).sum((1, 3))
    return s / np.maximum(n, 1), n >= k * k // 2


# ------------------------------------------------------------------ görseller
def renkli(k, renkler, olcek=4):
    H, W = k.shape
    k = k[olcek // 2::olcek, olcek // 2::olcek]
    lut = np.zeros((256, 3), np.uint8); lut[0] = (18, 26, 34)
    for c, r in renkler.items():
        lut[c] = r
    return lut[k]


def yazi():
    for y in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf"):
        if os.path.exists(y):
            return lambda n: ImageFont.truetype(y, n)
    return lambda n: ImageFont.load_default()


def panel(goruntuler, basliklar, yol, kirp=(0.06, 0.83)):
    F = yazi()
    ims = []
    for g, b in zip(goruntuler, basliklar):
        H = g.shape[0]; g = g[int(kirp[0] * H):int(kirp[1] * H)]                 # Antarktika ve en kuzey kırpılır
        im = Image.fromarray(g); c = Image.new("RGB", (im.width, im.height + 44), (14, 20, 28))
        c.paste(im, (0, 44)); ImageDraw.Draw(c).text((12, 8), b, fill=(230, 232, 236), font=F(28))
        ims.append(c)
    out = Image.new("RGB", (ims[0].width, sum(i.height for i in ims)), (14, 20, 28))
    y = 0
    for i in ims:
        out.paste(i, (0, y)); y += i.height
    out.save(yol, optimize=True)


def lejant(renkler, adlar, yol, pay_g=None, pay_m=None):
    F = yazi(); n = len(renkler)
    im = Image.new("RGB", (900, 40 + 34 * n), (14, 20, 28)); d = ImageDraw.Draw(im)
    if pay_g:
        d.text((560, 8), "gözlem   model", fill=(200, 204, 210), font=F(20))
    for i, (c, r) in enumerate(renkler.items()):
        y = 40 + 34 * i
        d.rectangle([12, y, 40, y + 24], fill=tuple(r)); d.text((52, y), adlar[c], fill=(230, 232, 236), font=F(20))
        if pay_g:
            d.text((560, y), "%%%4.1f    %%%4.1f" % (pay_g.get(adlar[c], 0), pay_m.get(adlar[c], 0)), fill=(230, 232, 236), font=F(20))
    im.save(yol, optimize=True)


def karisiklik_ciz(M, siniflar, adlar, yol, baslik):
    F = yazi(); n = len(siniflar); h = 34; sol = 330; ust = 260
    im = Image.new("RGB", (sol + n * h + 20, ust + n * h + 60), (14, 20, 28)); d = ImageDraw.Draw(im)
    d.text((12, 8), baslik, fill=(230, 232, 236), font=F(22))
    satir = M / np.maximum(M.sum(1, keepdims=True), 1e-12)           # satır: gözlenen sınıfın modelde nereye düştüğü
    for i, c in enumerate(siniflar):
        d.text((12, ust + i * h + 6), adlar[c][:30], fill=(220, 222, 226), font=F(17))
        t = Image.new("RGBA", (240, 22), (0, 0, 0, 0)); ImageDraw.Draw(t).text((0, 0), adlar[c][:24], fill=(220, 222, 226), font=F(17))
        t = t.rotate(60, expand=True); im.paste(t, (sol + i * h, ust - t.height - 4), t)
        for j in range(n):
            v = satir[i, j]; r = int(20 + 230 * v ** 0.6)
            d.rectangle([sol + j * h, ust + i * h, sol + (j + 1) * h - 2, ust + (i + 1) * h - 2],
                        fill=(r, int(30 + 150 * v ** 0.6), int(60 + 40 * v)) if i != j else (int(30 + 40 * v), int(60 + 190 * v ** 0.6), int(60 + 60 * v)))
            if v >= 0.05:
                d.text((sol + j * h + 3, ust + i * h + 8), "%d" % round(100 * v), fill=(255, 255, 255), font=F(14))
    d.text((12, ust + n * h + 16), "satır: gözlem, sütun: model; hücre = gözlenen sınıfın modelde düştüğü pay (%), yeşil köşegen",
           fill=(180, 184, 190), font=F(16))
    im.save(yol, optimize=True)


GLWD_SULAK = (8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 28, 29, 30, 31)   # taşkın ovası, göl kıyısı, bataklık, mangrov, tuzlu bataklık, delta


def glwd_z3(H, W):
    """GLWD v2 (Lehner vd. 2025) ana sınıfından z3 pikseli başına sulak yaşam alanı payı (turbalık, geçici sulak alan,
    tuz düzlüğü, çeltik ve açık su hariç) ve kapsam. 15", 84°K-56°G. Önbellek uret/_glwd_z3.npz."""
    onb = os.path.join(BURASI, "_glwd_z3.npz")
    if os.path.exists(onb):
        d = np.load(onb); return d["pay"], d["kapsam"]
    yol = os.path.join(O.HAM, "glwd", "GLWD_v2_0_main_class.tif")
    if not os.path.exists(yol):
        return None, None
    import rasterio
    from rasterio.windows import Window
    lut = np.isin(np.arange(256), GLWD_SULAK)
    top = np.zeros(H * W); say = np.zeros(H * W)
    with rasterio.open(yol) as r:
        t = r.transform; h, w = r.shape
        xi = ((t.c + (np.arange(w) + 0.5) * t.a + 180) / 360 * W).astype(np.int64).clip(0, W - 1)
        for y0 in range(0, h, 480):
            a = r.read(1, window=Window(0, y0, w, min(480, h - y0)))
            yi = ((90 - (t.f + (y0 + np.arange(a.shape[0]) + 0.5) * t.e)) / 180 * H).astype(np.int64).clip(0, H - 1)
            idx = (yi[:, None] * W + xi[None, :]).ravel(); v = a.ravel(); g = v != 255
            say += np.bincount(idx[g], minlength=H * W); top += np.bincount(idx[g], weights=lut[v[g]], minlength=H * W)
    pay = (top / np.maximum(say, 1)).reshape(H, W).astype(np.float32); kapsam = (say > 0).reshape(H, W)
    np.savez_compressed(onb, pay=pay, kapsam=kapsam)
    return pay, kapsam


def main():
    os.makedirs(CIKTI, exist_ok=True)
    G = np.load(os.path.join(BURASI, "_yasam_gozlem.npz")); M = np.load(os.path.join(BURASI, "_yasam_model.npz"))
    H, W, lat, lon = YG.izgara()
    kop = GT.birlestir_doseme("kop", 3, kanal=1)
    kara = kop > 0; buz_g = kop == 30
    w = (np.cos(np.radians(lat))[:, None] * np.ones((1, W))).astype(np.float64)
    tg = GT.birlestir_doseme("tgv", 4)                                   # Potapov tarım payı, z4 -> z3
    tgp = tg[..., 0].astype(np.float32).reshape(H, 2, W, 2).mean((1, 3)); tgk = tg[..., 1].reshape(H, 2, W, 2).max((1, 3)) > 0
    del tg
    tarim = tgk & (tgp > 50)
    bg, bm, hg, hm = G["bg"], M["bm"], G["hg"], M["hm"]
    buzsuz = kara & ~buz_g & (bg != 15) & (bm != 15) & (bg > 0) & (bm > 0)
    S = {}
    bsin = [c for c in BK.BIYOM if c != 15]
    badl = {c: v[0] for c, v in BK.BIYOM.items()}
    ww = np.where(buzsuz, w, 0)
    Mb = karisiklik(bg, bm, ww, bsin)
    S["biyom"] = ozet(Mb, bsin, badl)
    S["biyom"]["tarimsiz"] = ozet(karisiklik(bg, bm, np.where(buzsuz & ~tarim, w, 0), bsin), bsin, badl)["uyum"]
    S["biyom"]["tarim_payi"] = round(100 * float(ww[tarim].sum() / ww.sum()), 1)
    gs = sorted(GRUP_B_AD)
    Mg = karisiklik(topla(bg, GRUP_B), topla(bm, GRUP_B), ww, gs)
    S["biyom_genis"] = ozet(Mg, gs, GRUP_B_AD)
    # en kaba: orman (tropik, ılıman, kuzey), açık (savan, çalılık, otlak, maki), çöl, tundra
    ka = {1: 1, 2: 1, 3: 1, 4: 2, 5: 2, 8: 2, 6: 3, 7: 4}
    Mk = karisiklik(topla(topla(bg, GRUP_B), ka), topla(topla(bm, GRUP_B), ka), ww, [1, 2, 3, 4])
    S["biyom_orman_acik"] = ozet(Mk, [1, 2, 3, 4], {1: "Orman", 2: "Açık (savan, çalılık, otlak)", 3: "Çöl", 4: "Tundra"})
    # buz: gözlenen EF (Beck) ile modelin buzul kuralı
    wk = np.where(kara, w, 0)
    bz_m = bm == 15
    S["buz"] = dict(gozlem=round(100 * float(wk[buz_g].sum() / wk.sum()), 1), model=round(100 * float(wk[bz_m].sum() / wk.sum()), 1),
                    ortak=round(100 * float(wk[buz_g & bz_m].sum() / wk[buz_g | bz_m].sum()), 1))

    tsin = [c for c in HY.TOPLULUK if c != 11]
    tadl = {c: v[0] for c, v in HY.TOPLULUK.items()}
    buzsuz_t = kara & (hg != 11) & (hm != 11) & (hg > 0) & (hm > 0)
    wt = np.where(buzsuz_t, w, 0)
    Mt = karisiklik(hg, hm, wt, tsin)
    S["topluluk"] = ozet(Mt, tsin, tadl)
    # gözlem-gözlem: RF biyomundan topluluk (dağ ve sulak alan katmanı yok) ile RESOLVE
    lut = np.zeros(256, np.uint8)
    for c, bs in HY.BIYOM_TOPLULUK.items():
        for b in bs:
            lut[b] = c
    hrf, hm0 = lut[bg], lut[bm]
    t8 = [c for c in tsin if c not in (9, 10)]
    w8 = np.where(buzsuz_t & (hg != 9) & (hg != 10) & (hrf > 0) & (hrf != 11), w, 0)
    S["topluluk_dag_sulak_disi"] = dict(model_resolve=ozet(karisiklik(hg, hm0, w8, t8), t8, tadl)["uyum"],
                                        rf_resolve=ozet(karisiklik(hg, hrf, w8, t8), t8, tadl)["uyum"],
                                        model_rf=ozet(karisiklik(hrf, hm0, w8, t8), t8, tadl)["uyum"])
    # dağ ve sulak alan: modelin kuralı RESOLVE'un dağ otlağı / sel basan otlak + mangrov biyomlarıyla
    for c, ad in ((9, "dag"), (10, "sulak")):
        g_, m_ = (hg == c) & buzsuz_t, (hm == c) & buzsuz_t
        S["topluluk_" + ad] = dict(gozlem=round(100 * float(wt[g_].sum() / wt.sum()), 1), model=round(100 * float(wt[m_].sum() / wt.sum()), 1),
                                   ortak_iou=round(100 * float(wt[g_ & m_].sum() / max(wt[g_ | m_].sum(), 1e-9)), 1))

    # zenginlik
    gec = G["gec"] & kara & (M["zm"] != 6) & (G["zg"] != 6) & (np.abs(lat) < 70)[:, None]
    R = M["R"]
    Z = {}
    rng = np.random.default_rng(0)
    ii = np.flatnonzero(gec.ravel()); sec = rng.choice(ii, min(400000, len(ii)), replace=False)
    wf = w.ravel()[sec]
    for ad, v in (("bilesik", G["Ri"]), ("memeli", G["memeli"]), ("kus", G["kus"]), ("kurbaga", G["kurbaga"])):
        Z[ad] = dict(z3=round(spearman(R.ravel()[sec], v.ravel()[sec].astype(np.float64), wf), 3))
    k = 32                                                                # ~1,4°
    Rb, gb = blok(R, k, gec); wb = np.cos(np.radians(lat.reshape(-1, k).mean(1)))[:, None] * np.ones((1, W // k))
    for ad, v in (("bilesik", G["Ri"]), ("memeli", G["memeli"]), ("kus", G["kus"]), ("kurbaga", G["kurbaga"])):
        vb, _ = blok(v.astype(np.float64), k, gec)
        Z[ad]["blok14"] = round(spearman(Rb[gb], vb[gb], wb[gb]), 3)
    # sınıf uyumu (aynı eşikler) ve yalnız AET ile (model formülünün ilk çarpanı) karşılaştırma
    Z["aet_yalniz_bilesik_z3"] = round(spearman(M["AET"].ravel()[sec], G["Ri"].ravel()[sec], wf), 3)
    wz = np.where(gec, w, 0)
    Z["sinif"] = ozet(karisiklik(G["zg"], M["zm"], wz, [1, 2, 3, 4, 5]), [1, 2, 3, 4, 5], {c: v[0] for c, v in HY.ZENGIN.items()})
    S["zenginlik"] = Z
    # sulak alan: modelin sulak alan maskesi GLWD'ye karşı (RESOLVE'un sel basan otlağı sulak alan haritası değil)
    gp, gk = glwd_z3(H, W)
    if gp is not None:
        km = kara & gk & (M["hm"] != 11); ob = (gp >= 0.5) & km; sm = M["sulak"] & km; wk_ = np.where(km, w, 0)
        S["sulak_glwd"] = dict(gozlem=round(100 * float(wk_[ob].sum() / wk_.sum()), 1), model=round(100 * float(wk_[sm].sum() / wk_.sum()), 1),
                               iou=round(100 * float(wk_[ob & sm].sum() / wk_[ob | sm].sum()), 1),
                               yakalama=round(100 * float(wk_[ob & sm].sum() / wk_[ob].sum()), 1), dogruluk=round(100 * float(wk_[ob & sm].sum() / max(wk_[sm].sum(), 1e-9)), 1))
    with open(os.path.join(CIKTI, "yasam_kiyas.json"), "w", encoding="utf-8") as f:
        json.dump(S, f, ensure_ascii=False, indent=1)
    # uygulamanın lejantı için kısa özet (veri/yasam_kiyas.json)
    with open(os.path.join(O.VERI, "yasam_kiyas.json"), "w", encoding="utf-8") as f:
        json.dump(dict(biyom=S["biyom"]["uyum"], biyom_kappa=S["biyom"]["kappa"], biyom_genis=S["biyom_genis"]["uyum"],
                       orman_acik=S["biyom_orman_acik"]["uyum"], topluluk=S["topluluk"]["uyum"], topluluk_kappa=S["topluluk"]["kappa"],
                       rf_resolve=S["topluluk_dag_sulak_disi"]["rf_resolve"], model_resolve=S["topluluk_dag_sulak_disi"]["model_resolve"],
                       zenginlik_spearman=Z["bilesik"]["z3"], zenginlik_spearman_blok=Z["bilesik"]["blok14"],
                       sulak_iou=S.get("sulak_glwd", {}).get("iou")), f, ensure_ascii=False, separators=(",", ":"))
    print(json.dumps({k_: (v if not isinstance(v, dict) or "siniflar" not in v else {a: b for a, b in v.items() if a != "siniflar"})
                      for k_, v in S.items()}, ensure_ascii=False, indent=1))

    # görseller (1/4 çözünürlük: 2048 x 1024)
    bren = {c: v[3] for c, v in BK.BIYOM.items()}; tren = {c: v[4] for c, v in HY.TOPLULUK.items()}
    zren = {c: v[1] for c, v in HY.ZENGIN.items()}
    uy = np.zeros((H, W), np.uint8); uy[kara] = 1; uy[buzsuz & (bg == bm)] = 2
    uy[buzsuz & (bg != bm) & (topla(bg, GRUP_B) == topla(bm, GRUP_B))] = 3; uy[kara & (buz_g | (bm == 15))] = 4
    uren = {1: (190, 70, 60), 2: (70, 170, 90), 3: (200, 180, 70), 4: (220, 224, 230)}
    S_ = S["biyom"]
    panel([renkli(bg, bren), renkli(bm, bren), renkli(uy, uren)],
          ["Gözlem: Ramankutty ve Foley 1999 (Dünyam biyomlarına çevrildi)",
           "Model: Dünyam bitki kuralları, WorldClim + ETOPO",
           "Uyum %%%.0f (yeşil aynı biyom, sarı aynı geniş grup, kırmızı farklı)" % S_["uyum"]], os.path.join(CIKTI, "bitki.png"))
    ut = np.zeros((H, W), np.uint8); ut[kara] = 1; ut[buzsuz_t & (hg == hm)] = 2; ut[kara & ((hg == 11) | (hm == 11))] = 4
    panel([renkli(hg, tren), renkli(hm, tren), renkli(ut, uren)],
          ["Gözlem: RESOLVE Ekobölgeleri 2017 biyomları (Dünyam topluluklarına çevrildi)",
           "Model: Dünyam hayvan toplulukları kuralı",
           "Uyum %%%.0f (yeşil aynı topluluk, kırmızı farklı)" % S["topluluk"]["uyum"]], os.path.join(CIKTI, "topluluk.png"))
    zgo = np.where(gec | (G["zg"] == 6), G["zg"], 0); zmo = np.where(gec | (M["zm"] == 6), M["zm"], 0)
    panel([renkli(zgo, zren), renkli(zmo, zren)],
          ["Gözlem: Jenkins vd. 2013, memeli + kuş + kurbağa (bileşik indeks, aynı sınıf eşikleri)",
           "Model: Dünyam tür zenginliği; Spearman %.2f (z3), %.2f (1,4°)" % (Z["bilesik"]["z3"], Z["bilesik"]["blok14"])],
          os.path.join(CIKTI, "zenginlik.png"))
    pg = {a: v["gozlem"] for a, v in S["biyom"]["siniflar"].items()}; pm = {a: v["model"] for a, v in S["biyom"]["siniflar"].items()}
    lejant({c: bren[c] for c in bsin}, badl, os.path.join(CIKTI, "bitki_lejant.png"), pg, pm)
    pg = {a: v["gozlem"] for a, v in S["topluluk"]["siniflar"].items()}; pm = {a: v["model"] for a, v in S["topluluk"]["siniflar"].items()}
    lejant({c: tren[c] for c in tsin}, tadl, os.path.join(CIKTI, "topluluk_lejant.png"), pg, pm)
    karisiklik_ciz(Mb, bsin, badl, os.path.join(CIKTI, "bitki_karisiklik.png"), "Biyom: gözlem (RF 1999) satırda, model sütunda")
    karisiklik_ciz(Mt, tsin, tadl, os.path.join(CIKTI, "topluluk_karisiklik.png"), "Topluluk: gözlem (RESOLVE) satırda, model sütunda")


if __name__ == "__main__":
    main()
