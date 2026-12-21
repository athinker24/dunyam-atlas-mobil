# -*- coding: utf-8 -*-
"""Zemin, kabartma gölgesi ve yükseklik döşemeleri: ETOPO 2022 (60 yay saniyesi,
yüzey yüksekliği; NOAA NCEI) ve Natural Earth 10m kara ve göl çokgenleri.

    python gercek/uret/zemin.py

  zemin/z/x_y.jpg    RGB: okyanus derinliğe göre (Dünyam uygulamasının deniz
                     renkleri: sığ, orta, derin; tropikte turkuaz, yüksek enlemde
                     gri; kıyı köpüğü), kara hipsometrik renk (uygulamanın
                     ARAZI_DURAK'ı), göller sığ deniz rengi. z0-z4.
  golge/z/x_y.jpg    L: kabartma gölgesi, 128 = nötr (uygulamada yumuşak ışık
                     karışımıyla). Kara tam, deniz tabanı zayıf. z0-z4.
  yuk/z/x_y.png      RGB: yükseklik, metre + 12000 = R*256 + G; B = 128 kara + 64 göl (kart için). z0-z2.
z4 ekvatorda ~2.4 km; kaynak 1.85 km.
"""
import json
import os
import sys
import zipfile

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O  # noqa: E402

UST = 4
YUK_UST = 2     # kart için yükseklik, z2 (~9.8 km); daha incesi depoyu şişiriyor (z3 tek başına ~40 MB)
ARAZI = [(0, "#3c6446"), (200, "#557a4a"), (500, "#7d8a52"), (900, "#9c9160"), (1500, "#a3815c"),
         (2500, "#8a6a55"), (3500, "#827a74"), (4500, "#aeb0b0"), (6000, "#e6e8e8")]
SIG, ORTA, DERIN = np.array([0.135, 0.300, 0.320]), np.array([0.060, 0.145, 0.185]), np.array([0.028, 0.058, 0.085])


def hex3(h):
    return np.array([int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)], float)


def cokgenler(zipad, kosul=None):
    """Natural Earth zip'inden halka listesi (dış halkalar ve delikler ayrı)."""
    import shapefile
    z = zipfile.ZipFile(os.path.join(O.HAM, zipad))
    ad = [n for n in z.namelist() if n.endswith(".shp")][0][:-4]
    import io
    r = shapefile.Reader(shp=io.BytesIO(z.read(ad + ".shp")), dbf=io.BytesIO(z.read(ad + ".dbf")),
                         shx=io.BytesIO(z.read(ad + ".shx")), encoding="latin1")
    alan = [f[0] for f in r.fields[1:]]
    for s in r.iterShapeRecords():
        if kosul and not kosul(dict(zip(alan, s.record))):
            continue
        pts = s.shape.points
        parts = list(s.shape.parts) + [len(pts)]
        for i in range(len(parts) - 1):
            yield pts[parts[i]:parts[i + 1]]


def maske(halkalar, H, W):
    """Çift-tek kuralıyla (delikler boşalır) çokgen maskesi."""
    m = np.zeros((H, W), bool)
    for h in halkalar:
        if len(h) < 3:
            continue
        im = Image.new("1", (W, H), 0)
        ImageDraw.Draw(im).polygon([((x + 180) / 360 * W, (90 - y) / 180 * H) for x, y in h], fill=1)
        m ^= np.asarray(im, bool)
    return m


def maske_hizli(halkalar, H, W):
    """Tek tuvalde XOR: her halka ayrı çizilip tuvalde tersine çevrilir."""
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    for h in halkalar:
        if len(h) < 3:
            continue
        tek = Image.new("L", (W, H), 0)
        ImageDraw.Draw(tek).polygon([((x + 180) / 360 * W, (90 - y) / 180 * H) for x, y in h], fill=255)
        im = Image.fromarray(np.bitwise_xor(np.asarray(im), np.asarray(tek)))
    return np.asarray(im) > 127


def boya(zl, kara, gol, lat, H, z):
    """Bir seviyenin (ya da enlem şeridinin) zemin rengi ve kabartma gölgesi.
    zl metre, kara ve gol maske, lat satır enlemleri; H seviyenin tam yüksekliği."""
    # --- kabartma: yönlü ışık, birkaç yönün ortalaması (yamaçlar okunur)
    hucre_m = np.float32(180 / H * 111320.0)
    abart = np.float32(2.0 * (2.0 ** ((4 - z) * 0.6)))   # z4'te 2; incelikte eğim zaten dik
    nyv = (np.gradient(zl, axis=0) / hucre_m * abart).astype(np.float32)
    nxv = (-np.gradient(zl, axis=1) / (hucre_m * np.maximum(np.cos(np.radians(lat)), 0.05)[:, None]) * abart).astype(np.float32)
    nn = np.sqrt(nxv * nxv + nyv * nyv + 1, dtype=np.float32)
    sh = np.zeros_like(zl)
    alt = np.float32(np.radians(45))
    for az, w in ((315, 0.5), (270, 0.2), (0, 0.2), (225, 0.1)):
        a_ = np.radians(az)
        sh += np.float32(w) * (np.sin(alt) + np.cos(alt) * (nxv * np.float32(np.sin(a_)) + nyv * np.float32(np.cos(a_)))) / nn
    del nxv, nyv, nn
    g = (sh - np.float32(np.sin(np.radians(45)))) * np.float32(260)
    del sh
    g = np.where(kara, g, g * np.float32(0.35))
    golge = np.clip(128 + g, 0, 255).astype(np.uint8)
    del g
    okyanus = ~kara
    hkm = 180 / H * 111.32
    uzak = ndimage.distance_transform_edt(okyanus).astype(np.float32) * np.float32(hkm)
    kopuk_olcek = max(6.0, hkm * 1.5)
    durak_m = np.array([a for a, _ in ARAZI], np.float32)
    ust_kara = ARAZI[-1][0]
    durak_r = np.array([hex3(c) for _, c in ARAZI])
    h, w = zl.shape
    rgb = np.zeros((h, w, 3), np.uint8)
    for y0 in range(0, h, 512):              # renk şeritler hâlinde (bellek)
        y1 = min(h, y0 + 512)
        zz = zl[y0:y1]
        t = np.clip(np.log1p(np.maximum(-zz, 0) / 40.0) / np.log1p(6000 / 40.0), 0, 1)[..., None]
        s1 = np.clip(t / 0.45, 0, 1); s1 = s1 * s1 * (3 - 2 * s1)
        s2 = np.clip((t - 0.2) / 0.8, 0, 1); s2 = s2 * s2 * (3 - 2 * s2)
        c = SIG * (1 - s1) + ORTA * s1
        c = c * (1 - s2) + DERIN * s2
        e = np.clip(np.abs(lat[y0:y1]) / 60.0, 0, 1)[:, None, None]
        c = c * np.array([0.90, 1.07, 1.05]) * (1 - e) + c * np.array([1.03, 0.98, 0.95]) * e
        kopuk = np.clip(1 - uzak[y0:y1] / kopuk_olcek, 0, 1)[..., None]
        deniz_rgb = np.clip((c + np.array([0.07, 0.12, 0.13]) * kopuk) * 255, 0, 255)
        m = np.clip(zz, 0, ust_kara)
        kara_rgb = np.stack([np.interp(m, durak_m, durak_r[:, k]) for k in range(3)], -1)
        gol_rgb = SIG * 255 * 0.9
        kr, gl = kara[y0:y1, :, None], gol[y0:y1, :, None]
        rgb[y0:y1] = np.where(kr, np.where(gl, gol_rgb, kara_rgb), deniz_rgb).astype(np.uint8)
    del uzak
    return rgb, golge


def main():
    import netCDF4
    d = netCDF4.Dataset(os.path.join(O.HAM, "etopo60s.nc"))
    Z = np.asarray(d["z"][:], dtype=np.float32)[::-1]       # kuzey yukarı
    print("ETOPO", Z.shape, float(Z.min()), float(Z.max()))
    # kara ve göl halkaları bir kez okunur, her seviyede yeniden çizilir
    kara_h = list(cokgenler("ne_10m_land.zip"))
    gol_h = list(cokgenler("ne_10m_lakes.zip"))
    print("kara halka", len(kara_h), "göl halka", len(gol_h))
    ust_kara = ARAZI[-1][0]
    durak_r = np.array([hex3(c) for _, c in ARAZI])
    bilgi = {}
    for z in range(UST + 1):
        H, W = O.seviye_boyu(z)
        zl = O.yeniden_ornekle(Z, H, W, "ortalama").astype(np.float32)
        kara = maske_cizim(kara_h, H, W)
        gol = maske_cizim(gol_h, H, W)
        lat = (90 - (np.arange(H) + 0.5) * 180 / H).astype(np.float32)
        rgb, golge = boya(zl, kara, gol, lat, H, z)

        def yaz_jpg(p, yol):
            Image.fromarray(p).save(yol + ".jpg", quality=85, optimize=True)
        O.dosemele(rgb, z, "zemin", yaz_jpg)
        O.dosemele(golge, z, "golge", yaz_jpg)
        del rgb, golge
        if z <= YUK_UST:
            v = np.clip(np.round(zl + 12000), 0, 65535).astype(np.uint16)
            yk = np.dstack([(v >> 8).astype(np.uint8), (v & 255).astype(np.uint8),
                            (kara.astype(np.uint8) * 128 + gol.astype(np.uint8) * 64)])

            def yaz_png(p, yol):
                Image.fromarray(p).save(yol + ".png", optimize=True)
            O.dosemele(yk, z, "yuk", yaz_png)
        bilgi[z] = {"kara_payi": round(float(kara.mean()), 4)}
        print("z%d: %dx%d kara %.3f abartma %.1f" % (z, W, H, kara.mean(), 2.0 * (2.0 ** ((4 - z) * 0.6))))
    with open(os.path.join(O.VERI, "zemin.json"), "w", encoding="utf-8") as f:
        json.dump({"zemin_ust": UST, "yuk_ust": YUK_UST, "yuk_ofset": 12000, "seviyeler": bilgi,
                   "kaynak": "ETOPO 2022 60s yüzey (NOAA NCEI); Natural Earth 10m kara ve göller"}, f, ensure_ascii=False)


def maske_cizim(halkalar, H, W, y0=0, h=None):
    """Halkaları tek PIL tuvalinde çizer; dış halkalar 1, delikler (saat yönünün
    tersi değil, kapsananlar) çift-tek kuralıyla. Natural Earth karada delik
    (göl adacıkları) az olduğu için önce hepsini doldurup sonra deliği
    olan halkaları XOR ile çıkarmak yerine her halkayı XOR'lamak yeterince hızlı
    olmuyor; o yüzden dış halka ve delik ayrımı halka yönünden yapılır."""
    h = H if h is None else h                           # y0..y0+h satırlık şerit
    dis = Image.new("1", (W, h), 0)
    ic = Image.new("1", (W, h), 0)
    dd, di = ImageDraw.Draw(dis), ImageDraw.Draw(ic)
    for hk in halkalar:
        if len(hk) < 3:
            continue
        a = np.asarray(hk)
        ys = (90 - a[:, 1]) / 180 * H - y0
        if ys.max() < 0 or ys.min() > h:
            continue
        alan = 0.5 * np.sum(a[:-1, 0] * a[1:, 1] - a[1:, 0] * a[:-1, 1])
        xy = list(zip(((a[:, 0] + 180) / 360 * W).tolist(), ys.tolist()))
        (dd if alan < 0 else di).polygon(xy, fill=1)     # shapefile: dış halka saat yönünde (alan < 0)
    return np.asarray(dis, bool) & ~np.asarray(ic, bool)


if __name__ == "__main__":
    main()
