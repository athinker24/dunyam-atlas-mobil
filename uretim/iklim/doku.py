# -*- coding: utf-8 -*-
"""Uygulamanin harita dokulari. uret.py cagirir; tek basina da kosar.

Veri 0.26 derecelik hucrelerde; telefonda o cozunurlukte cizmek kiyilari
basamakli, sinif sinirlarini kare kare gosterir. Bu modul atlas kirpiminin
OLCEK kati cozunurlukte dokular yazar (uret.py ~0.033 derece ister; 2 Aralik'a
kadar 0.066'ydi, sahibi telefonda "goruntu blurlu" dedi):

  data/doku.png       RGB, kayipsiz
                      R = kiyiya isaretli uzaklik, 128 = kiyi, >= 128 kara (sahibin
                          16k haritasindan, ~3 km; kiyi.py)
                      G = okyanusta kiyiya uzaklik (sig/derin tonu icin)
                      B = yumusatilmis Koppen sinif kodu (0 = yok)
  data/yukseklik.png  L, kara yuksekligi, karekok olcekte 0..en yuksek
                      (Arazi katmani). Tuvalin (0.088 derece) ara degerlenmis
                      yuksekligi + sahibin 16k Merak haritasinin (~0.028
                      derece, girdi/) tuval olceginden ince ayrintisi
                      (_ince_metre). Kiyi ve kara maskesi tuvalden: tuvaldeki
                      duzenlemeler (kanal, girintiler) korunur.
  data/kabartma.jpg   L, kabartma golgesi, 128 = notr. Sahibin editor
                      gorselinden (girdi/kabartma_kaynak.jpg) renk tonu
                      ayrilarak cikarilir; gorsel yoksa yukseklikten
                      hesaplanan golgeye duser.
  data/kabartma_gri.jpg L, ince yukseklikten (yukaridaki) tepe golgesi.
  data/yagis_yil.png, data/yagis_01..12.png  L, yarim cozunurluk, ince yagis (_yagis_carpan: hucre icinde ruzgar
                      yonune gore yamac ve yukseklik etkisi, hucre ortalamasi korunur); atlas.json'daki
                      yagis kodlamasiyla ayni bayt (kok olcek). Koppen ve kar dokulari da bu yagisla.
  data/kar_yil.png, data/kar_01..12.png  L, kar ortusu doku cozunurlugunde
                      (iklim verilirse): sicaklik deniz seviyesine indirilip
                      ince yukseklikle kaldirilir, yagis ara degerlenir,
                      uygulamanin karHesapla'siyla ayni kova. Deger uygulamanin
                      kar lejantiyla ayni: yil = ortu ay / 12 * 255, ay =
                      kok(min(1, ay ortasi su esdegeri / 300 mm)) * 255.
  data/kabartma_bir.jpg L, birlesik (uygulamada varsayilan): buyuk bicim gri
                      golgeden, ince doku editor gorselinden. Uygulamada uc
                      kaynak arasinda secilir.

Yumusak Koppen: iklim verilirse sinif piksel basina indirilmis iklimden
(_ince_koppen); yoksa her sinifin tek-sicak maskesi yuksek cozunurlukte Gauss ile
bulaniklastirilip en buyugu secilir. Sinirlar hucre kosesinden degil egriden
gecer; hucrenin kendi sinifi degismez (uygulama hucre kartinda ham sinifi
gosterir, piksel gorunumu de ham veridir).
"""
from __future__ import annotations

import os

import numpy as np
from PIL import Image
from scipy import ndimage

import sys as _s; _s.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y  # noqa: E402

from motor import grid as G
import kiyi as _K

OLCEK = 4
ANA_16K = "girdi/dunyam_ana_16k.png"          # repo kökünden (uretim/ortak/yollar.py KOK)
KAYIT_16K = "girdi/tektonik/kayit.json"
# uygulamanin karHesapla'siyla ayni (app.js)
KAR_ALT, KAR_UST, ERIME, ORTU_ESIK, KAR_UST_MM = -2.0, 4.0, 75.0, 10.0, 300.0


def _tuval(w):
    hm = w.heightmap
    with Image.open(hm["file"]) as im:
        can = np.asarray(im).astype(np.float64)
    kara = G.land_mask(can, float(hm["sea_level_value"]), wraps=True)
    # tuval degeri -> metre, grid.from_heightmap ile ayni esleme
    sea, vmax = float(hm["sea_level_value"]), float(can.max())
    oran = np.clip((can - sea) / (vmax - sea), 0.0, 1.0)
    if hm.get("elev_curve") is not None:
        e = np.asarray(hm["elev_curve"], dtype=np.float64)
        metre = np.interp(oran, e[:, 0], e[:, 1])
    else:
        metre = oran ** float(hm.get("elev_gamma", 1.0)) * float(hm["max_elev_m"])
    return can, kara, metre


def _esleme_16k(s, metre, kay, esik):
    """16k gri değerinden metreye eşleme (13 Aralık, `ince-16k`; sahibi: "İnce yüksekliği 16k'dan alma düzeltmesini ayrı dalda
    uygula"). 16k'nın gri ölçeği metreye DOĞRUSAL değil (dışbükey; yüksekte metre/gri oranı alçağın birkaç katı): 2 Aralık'taki
    tek doğrusal eğim (1,0702 x max/(65535 - deniz)) ova ayrıntısını büyütüyor, dağ ayrıntısını ~%37 küçültüyordu. Eşleme her
    koşuda tuvalden öğrenilir: iki görüntü ~50 km'ye (5 tuval pikseli) yumuşatılır, iç karada (kıyıdan 5 piksel içeride) 16k
    grisinin 60 kantil kutusunda tuval metresinin ortancası alınır, artan yapılır, üst uç son 6 kutunun doğrusuyla uzatılır.
    Ölçüldü (v33): bu eşlemeyle tuval 16k'nın 10 km alan ortalamasından karada ortalama 14 m, std 50 m farklı.
    Döner: f (16k gri -> m, dizi alır)."""
    H, W = metre.shape
    rr, cc = np.mgrid[0:H, 0:W]
    Y = (rr + 0.5 - kay["oy"]) / kay["sy"] - 0.5; X = (cc + 0.5 - kay["ox"]) / kay["sx"] - 0.5
    ic = (Y >= 0) & (X >= 0) & (Y <= s.shape[0] - 1) & (X <= s.shape[1] - 1)
    sk = ndimage.map_coordinates(ndimage.uniform_filter(s, 3), [Y, X], order=1, cval=0.0)
    kara = ic & (metre > 0) & (sk >= esik)
    kf = kara.astype(np.float64)
    w = ndimage.gaussian_filter(kf, 5)
    ts = ndimage.gaussian_filter(np.where(kara, metre, 0.0), 5) / np.maximum(w, 1e-6)
    cs = ndimage.gaussian_filter(np.where(kara, sk, 0.0), 5) / np.maximum(w, 1e-6)
    ici = ndimage.binary_erosion(kara, iterations=5)
    x, y = cs[ici], ts[ici]
    b = np.percentile(x, np.linspace(0, 100, 61))
    xm, ym = [], []
    for i in range(60):
        k = (x >= b[i]) & (x <= b[i + 1])
        if k.sum() > 30:
            xm.append(float(np.median(x[k]))); ym.append(float(np.median(y[k])))
    xm = np.array(xm); ym = np.maximum.accumulate(np.array(ym))
    # alt uç kara eşiğine (kıyı, ~0 m) doğrusal bağlanır: ilk kutunun altında sabit kalırsa (v33'te 15.000-17.300 gri hep
    # 26 m) karanın %4,7'si tam düz bir tabana iner ve D8 nehirleri orada 45 derecelik düz çizgiler çizer
    if xm[0] > esik:
        xm = np.r_[esik, xm]; ym = np.r_[min(0.5, ym[0]), ym]
    egim = float(np.polyfit(xm[-6:], ym[-6:], 1)[0])
    def f(g):
        return np.where(g <= xm[-1], np.interp(g, xm, ym), ym[-1] + egim * (g - xm[-1]))
    print("16k eşlemesi: %d kutu, 16k %.0f gri -> %.0f m, üst eğim %.4f m/gri" % (len(xm), xm[-1], ym[-1], egim), flush=True)
    return f


def _egri_16k(e):
    """Sahibin 16k gri -> metre eğrisi (14 Aralık, atlas_ana_paket_6 EGRI.md; girdi/tektonik/kayit.json egri_16k). Kara
    (g >= deniz): m = ust_m x ((g - deniz) / (ust_gri - deniz))^us. Varsa tuvalden öğrenilen eşlemenin (_esleme_16k) yerini alır:
    tuval artık 16k'nın bu eğriyle metreye çevrilmiş alan ortalaması, ikisi aynı ölçekte."""
    deniz, ust, um, us = float(e["deniz"]), float(e["ust_gri"]), float(e["ust_m"]), float(e["us"])
    def f(g):
        return um * np.clip((np.asarray(g, np.float64) - deniz) / (ust - deniz), 0.0, None) ** us
    print("16k eğrisi (sahibin): deniz %.0f gri, %.0f gri = %.0f m, üs %.2f" % (deniz, ust, um, us), flush=True)
    return f


def _ince_metre(w, metre, cy, cx):
    """Doku pikselinde yukseklik (m). Karada (tuval ve 16k birlikte kara) 16k haritanin kendisinden: gri, tuvalden ogrenilen
    esleme (_esleme_16k) ile metreye cevrilir, sonra doku pikselinin 16k ayak izinde kara piksellerinin ortalamasi alinir
    (13 Aralik, `ince-16k`). Once tuvalin ara degeri + 16k'nin tuval olcegini asan ayrintisi (tek dogrusal egimle) idi; tuval ile
    16k'nin yerel uyusmazliklari (v33 volkani: tuval pikselinde 2.297 m, 16k'nin ayni ayak izi ortalamasi 2.938 m) ince katmana
    tasiniyordu. Denizde ve kiyida (16k kara payi < 0,5) eski yol: tuval + ayrinti (batimetri ve kiyi tuvalden). 16k ya da kayit
    yoksa yalniz tuval."""
    import json
    kok = _Y.KOK
    m_hi = ndimage.map_coordinates(metre, [cy, cx], order=1, mode="nearest")
    yol, ky = os.path.join(kok, ANA_16K), os.path.join(kok, KAYIT_16K)
    if not (os.path.exists(yol) and os.path.exists(ky)):
        return m_hi, False
    k = json.load(open(ky, encoding="utf-8"))
    esik = float(k.get("kara_esigi_16k", 15000))
    Image.MAX_IMAGE_PIXELS = None
    with Image.open(yol) as im:
        s = np.asarray(im).astype(np.float32)
    hm = w.heightmap
    egim = 1.0702 * (float(hm["max_elev_m"]) / (65535.0 - float(hm["sea_level_value"])))
    piks = 1.0 / ((abs(k["sx"]) + abs(k["sy"])) / 2)            # bir tuval pikseli kac 16k pikseli
    Y = (cy - k["oy"]) / k["sy"]; X = (cx - k["ox"]) / k["sx"]
    ic = (Y >= 0) & (X >= 0) & (Y <= s.shape[0] - 1) & (X <= s.shape[1] - 1)
    # deniz ve kiyi icin eski ayrinti
    ayr = (s - ndimage.gaussian_filter(s, 0.5 * piks)) * egim
    d = ndimage.map_coordinates(ayr, [Y, X], order=1, cval=0.0)
    del ayr
    eski = np.where(ic, m_hi + d, m_hi)
    # karada 16k'nin kendisi
    f = _egri_16k(k["egri_16k"]) if "egri_16k" in k else _esleme_16k(s, metre, k, esik)
    kara16 = (s >= esik)
    fm = np.where(kara16, f(s), 0.0).astype(np.float32)
    adim = np.asarray(cx, float)
    n = 1
    if adim.ndim >= 1 and adim.shape[-1] > 1:
        n = max(1, int(round(float(np.median(np.abs(np.diff(adim, axis=-1)))) / abs(k["sx"]))))
    kf = kara16.astype(np.float32)
    del s
    if n > 1:
        fm = ndimage.uniform_filter(fm, n); kf = ndimage.uniform_filter(kf, n)
    pay = ndimage.map_coordinates(kf, [Y, X], order=1, cval=0.0)
    z16 = ndimage.map_coordinates(fm, [Y, X], order=1, cval=0.0) / np.maximum(pay, 1e-3)
    kullan = ic & (pay >= 0.5) & (m_hi > 0)
    return np.where(kullan, np.maximum(z16, 0.5), eski), True


# Ince yagis (7 Aralik, sahibi: "yagmur haritasi cok detaysiz"): motorun yagisi ~0,26 derecelik hucrede; hucre
# icinde iki gezegen capinda kuralla yeniden dagitilir, hucre ortalamasi korunur.
#  1) Ruzgar yonune gore yamac etkisi (CHELSA, Karger vd. 2017; teknik belgede ruzgarustu/ruzgaralti carpani
#     ~0,7..1,3): noktanin 11-90 km ruzgarustundeki araziden ne kadar yukarida oldugu (uzaklikla agirlikli
#     egim acisi), o ayin yuzey ruzgariyla; sakin havada etki zayiflar.
#  2) Yukseklik etkisi (PRISM'in yagis-yukseklik bagintisi, Daly vd. 1994): hucre ortalamasindan her 100 m
#     yukarisi YAGIS_YUKSEKLIK kadar fazla (ustel), 0,5..2 kat.
# Iki carpanin hucre boyu (2 hucre genisliginde kutu) ortalamasina bolunur: hucrenin toplam yagisi degismez,
# yalniz ici yeniden dagilir. Uretilmis ayrintidir, motorun hesabi degil.
YAGIS_YUKSEKLIK = 0.0006         # 1/m: ~%6 / 100 m (daglik bolgelerde siklikla verilen %5-10 araliginin alti)
YAGIS_RUZGAR_KM = (11, 22, 33, 44, 55, 66, 77, 88)


def _yagis_carpan(z, u, v, olcek, pxkm):
    """z: ince yukseklik (m, deniz 0), u, v: ince ruzgar (m/s, dogu+, kuzey+). Doner: hucre ortalamasi 1 carpan."""
    zs = np.maximum(z, 0).astype(np.float32)
    H, W = zs.shape
    sp = np.hypot(u, v) + 1e-6
    ux, vy = u / sp, v / sp
    satir = np.arange(H, dtype=np.float32)[:, None]; sutun = np.arange(W, dtype=np.float32)[None, :]
    acc = np.zeros_like(zs); ws = 0.0
    for k, km in enumerate(YAGIS_RUZGAR_KM, 1):
        d = km / pxkm
        # ruzgarustu: ruzgarin geldigi yon; satir guneye artar (kuzey ruzgari = v > 0 -> ruzgarustu guneyde)
        zu = ndimage.map_coordinates(zs, [satir + vy * d, sutun - ux * d], order=1, mode="nearest")
        acc += np.arctan((zs - zu) / (km * 1000.0) * 10.0) / k; ws += 1.0 / k
    yamac = np.clip(1 + 1.5 * np.tanh(acc / ws * 3) * np.clip(sp / 6.0, 0, 1), 0.7, 1.3)
    kutu = 2 * olcek + 1
    zbar = ndimage.uniform_filter(zs, kutu, mode="nearest")
    f = yamac * np.clip(np.exp(YAGIS_YUKSEKLIK * (zs - zbar)), 0.5, 2.0)
    return f / ndimage.uniform_filter(f, kutu, mode="nearest")


def _ince_iklim(iklim, z, olcek, H, W, pxkm=None):
    """Hucre iklimini doku pikseline: sicaklik deniz seviyesinde ara degerlenir ve
    ince yukseklikle yeniden kaldirilir (motorun lapse'i). Yagis ara degerlenir; iklim
    ruzgari da tasiyorsa (T0, P, lapse, U, V) hucre icinde _yagis_carpan ile dagitilir."""
    T0, P, lapse = iklim[:3]
    UV = iklim[3:5] if len(iklim) >= 5 and pxkm else None
    yy = (np.arange(H) + 0.5) / olcek - 0.5
    xx = (np.arange(W) + 0.5) / olcek - 0.5
    YY, XX = np.meshgrid(yy.astype(np.float32), xx.astype(np.float32), indexing="ij")
    Tf = np.empty((12, H, W), np.float32); Pf = np.empty((12, H, W), np.float32)
    ara = lambda a: ndimage.map_coordinates(np.asarray(a, np.float32), [YY, XX], order=1, mode="nearest")
    for m in range(12):
        Tf[m] = ara(T0[m]) - lapse * np.maximum(z, 0) / 1000.0
        Pf[m] = np.maximum(ara(P[m]), 0.0)
        if UV is not None:
            Pf[m] *= _yagis_carpan(z, ara(UV[0][m]), ara(UV[1][m]), olcek, pxkm)
    return Tf, Pf


def _yagis_yaz(Pf, kara_hi, ay_hi, yil_lo, yil_hi, cikti_dir):
    """Ince yagis dokulari: atlas.json'daki aylik (aylik.P) ve yillik (fields.prec_yil) yagisla AYNI bayt
    kodlamasi (kok olcek, 1..255; deniz 0): uygulama hucre alani yerine bunlari baglar, renk tablosu ayni."""
    # yarim cozunurluk (~0,066 derece, ~7 km): tam cozunurlukte ay basina ~0,8 MB'ti (gurultulu doku iyi sikismiyor)
    yari = lambda a: a[: a.shape[0] // 2 * 2, : a.shape[1] // 2 * 2].reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2).mean((1, 3))
    kara = yari(kara_hi.astype(np.float32)) > 0.02
    Pf = np.stack([yari(Pf[m]) for m in range(12)])
    def kod(a, lo, hi):
        x = np.sqrt(np.clip((a - lo) / max(hi - lo, 1e-9), 0, 1))
        return np.where(kara, np.clip(np.round(x * 254) + 1, 1, 255), 0).astype(np.uint8)
    for m in range(12):
        Image.fromarray(kod(Pf[m], 0.0, ay_hi)).save(os.path.join(cikti_dir, "yagis_%02d.png" % (m + 1)), optimize=True)
    Image.fromarray(kod(Pf.sum(0), yil_lo, yil_hi)).save(os.path.join(cikti_dir, "yagis_yil.png"), optimize=True)


def _kar_yaz(Tf, Pf, kara_hi, cikti_dir):
    """app.js karHesapla ile ayni kar kovasi, piksel basina; L dokulari."""
    n = Tf.shape[1:]
    s = np.zeros(n, np.float32); swe = np.zeros(Tf.shape, np.float32)
    for tur in range(3):
        for m in range(12):
            k = Pf[m] * np.clip((KAR_UST - Tf[m]) / (KAR_UST - KAR_ALT), 0, 1)
            bas = s.copy(); M = ERIME * np.maximum(Tf[m], 0)
            s += k; s -= np.minimum(s, M)
            if tur == 2:
                swe[m] = np.maximum(0, bas + (k - M) / 2)
    # yil: ortu ay sayisi, esik yumusak (ORTU_ESIK'in yarisi ile 1.5 kati arasinda dogrusal) ve bir
    # piksel Gauss: tamsayi ay sayisi doku pikselinde basamakli, tirtikli sinirlar ciziyordu
    ortu = np.clip((swe - 0.5 * ORTU_ESIK) / ORTU_ESIK, 0, 1).sum(0)
    ortu = ndimage.gaussian_filter(ortu, 1.0)
    kara = kara_hi > 0.02
    Image.fromarray(np.where(kara, np.round(np.clip(ortu, 0, 12) / 12 * 255), 0).astype(np.uint8)).save(os.path.join(cikti_dir, "kar_yil.png"), optimize=True)
    for m in range(12):
        v = np.round(np.sqrt(np.minimum(1, ndimage.gaussian_filter(swe[m], 1.0) / KAR_UST_MM)) * 255)
        Image.fromarray(np.where(kara, v, 0).astype(np.uint8)).save(os.path.join(cikti_dir, "kar_%02d.png" % (m + 1)), optimize=True)


def _kabartma_gorselden(w, cy, cx, kara_hi):
    """Editor gorselinden golge: parlaklik / kara uzerinde yavas degisen taban.

    Taban (renk tonu) 18 gorsel pikselinde normalize bulaniklikla bulunur;
    oran 1 civarinda golgeyi verir. Dagdaki parlak benekler tanh ile
    bastirilir (denemede fazla serttiler).
    """
    kb = w.heightmap.get("kabartma")
    if not kb:
        return None, None
    yol = kb["file"]
    if not os.path.isabs(yol):
        yol = os.path.join(_Y.KOK, yol)          # dunyam.json'daki yol repo kökünden
    if not os.path.exists(yol):
        return None, None
    with Image.open(yol) as im:
        rgb = np.asarray(im.convert("RGB")).astype(np.float32)
    L = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    deniz = (rgb[..., 2] > rgb[..., 0] + 15) & (rgb[..., 2] > rgb[..., 1] - 5)
    ag = (~deniz).astype(np.float32)
    s = 18.0 * (rgb.shape[1] / 4428.0)
    taban = ndimage.gaussian_filter(np.where(deniz, 0, L), s) / np.maximum(ndimage.gaussian_filter(ag, s), 1e-3)
    oran = np.where(deniz, 1.0, L / np.maximum(taban, 1.0))
    oran = ndimage.gaussian_filter(oran, 0.8)
    gy = (cy - kb["oy"]) / kb["sy"]
    gx = (cx - kb["ox"]) / kb["sx"]
    k = ndimage.map_coordinates(oran, [gy, gx], order=1, cval=1.0)
    # ortusme denetimi: gorsel karasi ile doku karasi
    gk = ndimage.map_coordinates((~deniz).astype(np.float32), [gy, gx], order=1, cval=0.0) > 0.5
    tk = kara_hi > 0.5
    iou = float((gk & tk).sum() / max((gk | tk).sum(), 1))
    return k, iou


def _kabartma_ince(w, m_hi, kara_hi, LAT, B, hedef_std):
    """_kabartma_griden'in aynisi, ama ince yukseklikten ve doku pikselinde."""
    H, W = m_hi.shape
    Rm = w.radius_km * 1000.0
    dy = Rm * np.radians((B[3] - B[1]) / H)
    dx = Rm * np.radians((B[2] - B[0]) / W) * np.maximum(np.cos(np.radians(LAT[:, :1])), 0.05)
    z = ndimage.gaussian_filter(np.where(kara_hi > 0.5, m_hi, 0.0), 0.7)
    gy, gx = np.gradient(z)
    gx, gy = gx / dx * 6.0, -gy / dy * 6.0
    n = np.sqrt(gx * gx + gy * gy + 1.0)

    def isik(az, yuk):
        az, yuk = np.radians(az), np.radians(yuk)
        return (-gx * np.cos(yuk) * np.sin(az) - gy * np.cos(yuk) * np.cos(az) + np.sin(yuk)) / n

    h = 0.6 * isik(315, 45) + 0.2 * isik(270, 55) + 0.2 * isik(0, 55)
    k = h / (0.6 * np.sin(np.radians(45)) + 0.4 * np.sin(np.radians(55)))
    s = float(k[kara_hi > 0.5].std()) if (kara_hi > 0.5).any() else 0.0
    return 1.0 + (k - 1.0) * (hedef_std / s if s > 0 else 1.0)


def _kabartma_griden(w, kara, metre, cy, cx, hedef_std):
    """Gri tonlu yukseklik haritasindan tepe golgesi, TUVAL cozunurlugunde.

    Egim metre cinsinden, enleme gore daralan boylam adimiyla hesaplanir
    (equirectangular'da dogu-bati piksel boyu cos(enlem) ile kisalir).
    Isik agirlikla kuzeybatidan, bati ve kuzeyden iki zayif isik golgeleri
    yumusatir. Duz ovada golge yoktur (editor gorselindeki doku gurultusu
    burada olmaz). Genlik editor golgesinin kara ustundeki sapmasina
    esitlenir; iki secenek ayni sertlikte gorunsun diye.
    """
    CH, CW = kara.shape
    Rm = w.radius_km * 1000.0
    dy = Rm * np.radians(180.0 / CH)
    enlem = 90.0 - (np.arange(CH) + 0.5) * 180.0 / CH
    dx = Rm * np.radians(360.0 / CW) * np.maximum(np.cos(np.radians(enlem)), 0.05)[:, None]
    z = ndimage.gaussian_filter(np.where(kara, metre, 0.0), 0.7)   # 16 bit basamaklarini yumusat
    gy, gx = np.gradient(z)
    gx, gy = gx / dx * 6.0, -gy / dy * 6.0                          # 6x dusey abartma, kuzey yukari
    n = np.sqrt(gx * gx + gy * gy + 1.0)

    def isik(az, yuk):
        az, yuk = np.radians(az), np.radians(yuk)
        return (-gx * np.cos(yuk) * np.sin(az) - gy * np.cos(yuk) * np.cos(az) + np.sin(yuk)) / n

    h = 0.6 * isik(315, 45) + 0.2 * isik(270, 55) + 0.2 * isik(0, 55)
    k = h / (0.6 * np.sin(np.radians(45)) + 0.4 * np.sin(np.radians(55)))
    k = ndimage.map_coordinates(k, [cy, cx], order=1, cval=1.0)
    kara_hi = ndimage.map_coordinates(kara.astype(np.float32), [cy, cx], order=1, mode="nearest") > 0.5
    s = float(k[kara_hi].std()) if kara_hi.any() else 0.0
    return 1.0 + (k - 1.0) * (hedef_std / s if s > 0 else 1.0)


def _kabartma_birlesik(k_editor, k_gri, kara_hi, olcek):
    """Iki kaynagi olcege gore ayirip birlestirir.

    Buyuk bicim (dag sirasinin hangi yone baktigi, yamacin golgesi) gri
    yukseklik haritasindan gelir: isik tek ve tutarli yonden, arazinin
    gercek geometrisinden. Ince doku (yamac kirisikligi, puruz) editor
    gorselinin yuksek geciren bileseninden: gri golge o olcekte plastik
    kadar puruzsuz. Esik ~4 doku pikseli. Sonuc editor golgesiyle ayni
    genlige olceklenir. Sahibin KONTURSUZ gorseliyle kuruldu (Eylul 2026);
    konturlu gorselde tirtik ince dokuya tasinir.
    """
    s = 4.0 * olcek / 4
    ince = (k_editor - 1.0) - ndimage.gaussian_filter(k_editor - 1.0, s)
    k = (k_gri - 1.0) * 0.75 + ince * 0.8
    m = kara_hi > 0.5
    hedef, sd = float((k_editor - 1.0)[m].std()), float(k[m].std())
    return 1.0 + k * (hedef / sd if sd > 0 else 1.0)


def _kabartma_yaz(k, kara_hi, yol):
    k = 1.0 + 0.42 * np.tanh((k - 1.0) / 0.42)          # parlak benekleri bastir
    k = np.where(kara_hi > 0.02, k, 1.0)
    Image.fromarray(np.clip(np.round(128 + (k - 1.0) * 255), 0, 255).astype(np.uint8)).save(yol, quality=86)


def uret(w, bolge: dict, K: np.ndarray, pencere, cikti_dir: str, olcek: int = OLCEK, iklim=None) -> dict:
    """bolge: kirpilmis bolge (bounds, w, h). K: kirpilmis sinif dizisi (h, w).
    iklim: (T0, P, lapse) kirpilmis; verilirse Koppen ve kar piksel basina."""
    h, wd = bolge["h"], bolge["w"]
    B = bolge["bounds"]
    H, W = h * olcek, wd * olcek
    lat = B[3] - (np.arange(H) + 0.5) * (B[3] - B[1]) / H
    lon = B[0] + (np.arange(W) + 0.5) * (B[2] - B[0]) / W
    LON, LAT = np.meshgrid(lon, lat)

    can, kara, metre = _tuval(w)
    CH, CW = can.shape
    cy = (90.0 - LAT) / 180.0 * CH - 0.5
    cx = (LON + 180.0) / 360.0 * CW - 0.5

    kara_hi = ndimage.map_coordinates(kara.astype(np.float32), [cy, cx], order=1, mode="nearest")
    # cizilen kiyi 16k'dan (kiyi.py); kara_hi (tuval) oteki dokularin kenar payi olarak kalir. 16k yoksa tuvalden.
    sd = _K.uzaklik(B, H, W, CH, CW)
    if sd is None:
        k_ = kara_hi >= 0.5
        sd = np.clip(np.where(k_, ndimage.distance_transform_edt(k_) - 0.5, 0.5 - ndimage.distance_transform_edt(~k_)), -_K.KESIM, _K.KESIM)
    R, G_ = _K.kanallar(sd, olcek)

    m_hi, ince16 = _ince_metre(w, metre, cy, cx)
    Tf = Pf = None
    if iklim is not None:
        from motor import koppen
        Tf, Pf = _ince_iklim(iklim, m_hi, olcek, H, W, pxkm=(B[3] - B[1]) / H * 111.2)
        Ku = koppen.classify(Tf, Pf).astype(np.uint8)
        sig = 0.8                                  # ince sinif yalniz pikselden yumusatilir
    else:
        Ku = np.kron(K, np.ones((olcek, olcek), np.uint8))
        sig = olcek * 0.9
    en = np.zeros((H, W), np.float32)
    sinif = np.zeros((H, W), np.uint8)
    for kod in np.unique(Ku):
        if kod == 0:
            continue
        p = ndimage.gaussian_filter((Ku == kod).astype(np.float32), sig)
        m = p > en
        en[m] = p[m]
        sinif[m] = kod
    Bk = np.where(kara_hi > 0.02, sinif, 0).astype(np.uint8)
    Bk = _K.sinif_doldur(R, Bk)
    Image.fromarray(np.dstack([R, G_, Bk])).save(os.path.join(cikti_dir, "doku.png"), optimize=True)

    if Tf is not None:
        _kar_yaz(Tf, Pf, kara_hi, cikti_dir)
        if len(iklim) >= 5 and "aylik" in bolge:
            fy = bolge["fields"]["prec_yil"]
            _yagis_yaz(Pf, kara_hi, bolge["aylik"]["P"]["hi"], fy["lo"], fy["hi"], cikti_dir)
        del Tf, Pf
    # yukseklik (kara), karekok olcek
    ust = float(max(m_hi[kara_hi > 0.5].max(), 1.0))
    Y = np.clip(np.round(np.sqrt(np.clip(m_hi, 0, None) / ust) * 255), 0, 255).astype(np.uint8)
    Image.fromarray(Y).save(os.path.join(cikti_dir, "yukseklik.png"), optimize=True)

    # kabartma: editor gorseli ve gri tonlu yukseklik haritasi, iki ayri doku
    k, iou = _kabartma_gorselden(w, cy, cx, kara_hi)
    hedef = float((k - 1.0)[kara_hi > 0.5].std()) if k is not None else 0.094
    kg = _kabartma_ince(w, m_hi, kara_hi, LAT, B, hedef)
    # uygulamada "Veri" satirinda gorunur; Turkce harflerle (gece denetimi)
    kaynak = "editör görseli"
    if k is None:
        k, kaynak, iou = kg, "gri ton yükseklik haritası (editör görseli yok)", None
    _kabartma_yaz(k, kara_hi, os.path.join(cikti_dir, "kabartma.jpg"))
    _kabartma_yaz(kg, kara_hi, os.path.join(cikti_dir, "kabartma_gri.jpg"))
    _kabartma_yaz(_kabartma_birlesik(k, kg, kara_hi, olcek), kara_hi, os.path.join(cikti_dir, "kabartma_bir.jpg"))

    return {"olcek": olcek, "w": W, "h": H, "yukseklik_ust": round(ust, 1), "ince16": ince16, "kar": iklim is not None, "yagis": iklim is not None and len(iklim) >= 5,
            "kabartma": kaynak, "kabartma_ortusme": None if iou is None else round(iou, 4)}
