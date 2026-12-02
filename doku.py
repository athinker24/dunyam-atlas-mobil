# -*- coding: utf-8 -*-
"""Uygulamanin harita dokulari. uret.py cagirir; tek basina da kosar.

Veri 0.26 derecelik hucrelerde; telefonda o cozunurlukte cizmek kiyilari
basamakli, sinif sinirlarini kare kare gosterir. Bu modul atlas kirpiminin
OLCEK kati cozunurlukte dokular yazar (uret.py ~0.033 derece ister; 2 Aralik'a
kadar 0.066'ydi, sahibi telefonda "goruntu blurlu" dedi):

  data/doku.png       RGB, kayipsiz
                      R = kara orani (0..255, kiyi yumusak) — yukseklik
                          haritasi tuvalinden, modelin kara maskesiyle ayni
                          kural (land_mask: kapali havza kara)
                      G = okyanusta kiyiya uzaklik (sig/derin tonu icin)
                      B = yumusatilmis Koppen sinif kodu (0 = yok)
  data/yukseklik.png  L, kara yuksekligi, karekok olcekte 0..en yuksek
                      (Arazi katmani). Tuvalin (0.088 derece) ara degerlenmis
                      yuksekligi + sahibin 16k Merak haritasinin (~0.028
                      derece, worldinfo/) tuval olceginden ince ayrintisi
                      (_ince_metre). Kiyi ve kara maskesi tuvalden: tuvaldeki
                      duzenlemeler (kanal, girintiler) korunur.
  data/kabartma.jpg   L, kabartma golgesi, 128 = notr. Sahibin editor
                      gorselinden (dunya/kabartma_kaynak.jpg) renk tonu
                      ayrilarak cikarilir; gorsel yoksa yukseklikten
                      hesaplanan golgeye duser.
  data/kabartma_gri.jpg L, ince yukseklikten (yukaridaki) tepe golgesi.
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

from motor import grid as G

OLCEK = 4
ANA_16K = "worldinfo/dunyam_ana_16k.png"
KAYIT_16K = "tektonik/kaynak/kayit.json"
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


def _ince_metre(w, metre, cy, cx):
    """Doku pikselinde yukseklik (m): tuvalin ara degerlenmis yuksekligi + 16k
    haritanin tuval olcegini asan ayrintisi. 16k gri -> metre egimi iki
    goruntunun kara ustundeki dogrusal iliskisinden (tuval = 1.07 * 16k - 11397,
    r 0.955; 2 Aralik), ayrinti = 16k - 16k'nin tuval pikseline (~3.1 16k
    pikseli) yumusatilmisi. 16k yoksa ya da kayit yoksa yalniz tuval."""
    import json
    kok = os.path.dirname(os.path.abspath(__file__))
    m_hi = ndimage.map_coordinates(metre, [cy, cx], order=1, mode="nearest")
    yol, ky = os.path.join(kok, ANA_16K), os.path.join(kok, KAYIT_16K)
    if not (os.path.exists(yol) and os.path.exists(ky)):
        return m_hi, False
    k = json.load(open(ky, encoding="utf-8"))
    Image.MAX_IMAGE_PIXELS = None
    with Image.open(yol) as im:
        s = np.asarray(im).astype(np.float32)
    hm = w.heightmap
    egim = 1.0702 * (float(hm["max_elev_m"]) / (65535.0 - float(hm["sea_level_value"])))
    piks = 1.0 / ((abs(k["sx"]) + abs(k["sy"])) / 2)            # bir tuval pikseli kac 16k pikseli
    ayr = (s - ndimage.gaussian_filter(s, 0.5 * piks)) * egim
    del s
    Y = (cy - k["oy"]) / k["sy"]; X = (cx - k["ox"]) / k["sx"]
    ic = (Y >= 0) & (X >= 0) & (Y <= ayr.shape[0] - 1) & (X <= ayr.shape[1] - 1)
    d = ndimage.map_coordinates(ayr, [Y, X], order=1, cval=0.0)
    return np.where(ic, m_hi + d, m_hi), True


def _ince_iklim(iklim, z, olcek, H, W):
    """Hucre iklimini doku pikseline: sicaklik deniz seviyesinde ara degerlenir ve
    ince yukseklikle yeniden kaldirilir (motorun lapse'i), yagis ara degerlenir.
    Yagisin yeri hucreden (~0.26 derece) ince DEGILDIR."""
    T0, P, lapse = iklim
    yy = (np.arange(H) + 0.5) / olcek - 0.5
    xx = (np.arange(W) + 0.5) / olcek - 0.5
    YY, XX = np.meshgrid(yy.astype(np.float32), xx.astype(np.float32), indexing="ij")
    Tf = np.empty((12, H, W), np.float32); Pf = np.empty((12, H, W), np.float32)
    for m in range(12):
        Tf[m] = ndimage.map_coordinates(T0[m].astype(np.float32), [YY, XX], order=1, mode="nearest") - lapse * np.maximum(z, 0) / 1000.0
        Pf[m] = np.maximum(ndimage.map_coordinates(P[m].astype(np.float32), [YY, XX], order=1, mode="nearest"), 0.0)
    return Tf, Pf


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
        yol = os.path.join(os.path.dirname(os.path.abspath(__file__)), yol)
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
    R = np.clip(np.round(kara_hi * 255), 0, 255).astype(np.uint8)

    okyanus = kara_hi < 0.5
    uzak = ndimage.distance_transform_edt(okyanus)
    G_ = np.clip(np.round(np.sqrt(np.clip(uzak / (60.0 * olcek / 4), 0, 1)) * 255), 0, 255).astype(np.uint8)

    m_hi, ince16 = _ince_metre(w, metre, cy, cx)
    Tf = Pf = None
    if iklim is not None:
        from motor import koppen
        Tf, Pf = _ince_iklim(iklim, m_hi, olcek, H, W)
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
    Image.fromarray(np.dstack([R, G_, Bk])).save(os.path.join(cikti_dir, "doku.png"), optimize=True)

    if Tf is not None:
        _kar_yaz(Tf, Pf, kara_hi, cikti_dir)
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

    return {"olcek": olcek, "w": W, "h": H, "yukseklik_ust": round(ust, 1), "ince16": ince16, "kar": iklim is not None,
            "kabartma": kaynak, "kabartma_ortusme": None if iou is None else round(iou, 4)}
