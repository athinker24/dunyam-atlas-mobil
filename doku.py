# -*- coding: utf-8 -*-
"""Uygulamanin harita dokulari. uret.py cagirir; tek basina da kosar.

Veri 0.26 derecelik hucrelerde; telefonda o cozunurlukte cizmek kiyilari
basamakli, sinif sinirlarini kare kare gosterir. Bu modul atlas kirpiminin
OLCEK kati cozunurlukte uc doku yazar (varsayilan 4x, ~0.066 derece):

  data/doku.png       RGB, kayipsiz
                      R = kara orani (0..255, kiyi yumusak) — yukseklik
                          haritasi tuvalinden, modelin kara maskesiyle ayni
                          kural (land_mask: kapali havza kara)
                      G = okyanusta kiyiya uzaklik (sig/derin tonu icin)
                      B = yumusatilmis Koppen sinif kodu (0 = yok)
  data/yukseklik.png  L, kara yuksekligi, karekok olcekte 0..en yuksek
                      (Arazi katmani; hucre degil tuval cozunurlugunde)
  data/kabartma.jpg   L, kabartma golgesi, 128 = notr. Sahibin editor
                      gorselinden (dunya/kabartma_kaynak.jpg) renk tonu
                      ayrilarak cikarilir; gorsel yoksa yukseklikten
                      hesaplanan golgeye duser.
  data/kabartma_gri.jpg L, gri tonlu yukseklik haritasindan tepe golgesi.
  data/kabartma_bir.jpg L, birlesik (uygulamada varsayilan): buyuk bicim gri
                      golgeden, ince doku editor gorselinden. Uygulamada uc
                      kaynak arasinda secilir.

Yumusak Koppen: her sinifin tek-sicak maskesi yuksek cozunurlukte Gauss ile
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


def _ince_koppen(iklim, metre, cy, cx, olcek, H, W):
    """Iklimi doku cozunurlugune indirip Koppen'i piksel basina yeniden hesaplar.

    iklim = (T0, P, lapse): T0 (12,h,w) deniz seviyesine indirgenmis sicaklik
    (motorun kendi lapse'iyla), P (12,h,w) yagis, lapse K/km. Sicaklik hucre
    merkezleri arasinda dogrusal ara degerlenir ve tuvalin (~0.088 derece)
    yuksekligiyle yeniden kaldirilir: daglarda sinif yukseklige gore degisir
    (agac siniri, ET, Ds/Df). Yagis yalniz ara degerlenir; yagisin yer
    bilgisi modelin hucresinden (~0.26 derece) ince DEGILDIR.
    """
    from motor import koppen
    T0, P, lapse = iklim
    h, w = T0.shape[1:]
    yy = (np.arange(H) + 0.5) / olcek - 0.5
    xx = (np.arange(W) + 0.5) / olcek - 0.5
    YY, XX = np.meshgrid(yy, xx, indexing="ij")
    z = np.maximum(ndimage.map_coordinates(metre.astype(np.float32), [cy, cx], order=1, mode="nearest"), 0.0)
    Tf = np.empty((12, H, W), np.float32); Pf = np.empty((12, H, W), np.float32)
    for m in range(12):
        Tf[m] = ndimage.map_coordinates(T0[m].astype(np.float32), [YY, XX], order=1, mode="nearest") - lapse * z / 1000.0
        Pf[m] = np.maximum(ndimage.map_coordinates(P[m].astype(np.float32), [YY, XX], order=1, mode="nearest"), 0.0)
    return koppen.classify(Tf, Pf).astype(np.uint8)


def uret(w, bolge: dict, K: np.ndarray, pencere, cikti_dir: str, olcek: int = OLCEK, iklim=None) -> dict:
    """bolge: kirpilmis bolge (bounds, w, h). K: kirpilmis sinif dizisi (h, w).
    iklim: (T0, P, lapse) verilirse Koppen dokusu araziye indirilmis iklimden
    piksel basina hesaplanir (_ince_koppen); verilmezse hucre sinifinin
    yumusatilmis hali."""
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

    # yumusak Koppen: ince iklimden (varsa) ya da hucre sinifindan
    Ku = (_ince_koppen(iklim, metre, cy, cx, olcek, H, W) if iklim is not None
          else np.kron(K, np.ones((olcek, olcek), np.uint8)))
    sig = 0.8 if iklim is not None else olcek * 0.9   # ince sinif yalniz pikselden yumusatilir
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

    # yukseklik (kara), karekok olcek
    m_hi = ndimage.map_coordinates(metre, [cy, cx], order=1, mode="nearest")
    ust = float(max(m_hi[kara_hi > 0.5].max(), 1.0))
    Y = np.clip(np.round(np.sqrt(np.clip(m_hi, 0, None) / ust) * 255), 0, 255).astype(np.uint8)
    Image.fromarray(Y).save(os.path.join(cikti_dir, "yukseklik.png"), optimize=True)

    # kabartma: editor gorseli ve gri tonlu yukseklik haritasi, iki ayri doku
    k, iou = _kabartma_gorselden(w, cy, cx, kara_hi)
    hedef = float((k - 1.0)[kara_hi > 0.5].std()) if k is not None else 0.094
    kg = _kabartma_griden(w, kara, metre, cy, cx, hedef)
    # uygulamada "Veri" satirinda gorunur; Turkce harflerle (gece denetimi)
    kaynak = "editör görseli"
    if k is None:
        k, kaynak, iou = kg, "gri ton yükseklik haritası (editör görseli yok)", None
    _kabartma_yaz(k, kara_hi, os.path.join(cikti_dir, "kabartma.jpg"))
    _kabartma_yaz(kg, kara_hi, os.path.join(cikti_dir, "kabartma_gri.jpg"))
    _kabartma_yaz(_kabartma_birlesik(k, kg, kara_hi, olcek), kara_hi, os.path.join(cikti_dir, "kabartma_bir.jpg"))

    return {"olcek": olcek, "w": W, "h": H, "yukseklik_ust": round(ust, 1),
            "kabartma": kaynak, "kabartma_ortusme": None if iou is None else round(iou, 4)}
