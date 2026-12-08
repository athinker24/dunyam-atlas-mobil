# -*- coding: utf-8 -*-
"""En ince yükseklik seviyesi: ETOPO 2022 30 yay saniyesi (~0.93 km) yüzey
yüksekliğinden z5 (ekvatorda ~1.2 km) zemin, kabartma ve yükseklik döşemeleri.

    python gercek/uret/ince.py          # zemin.py'den sonra, dizin.py'den önce

  zemin/5, golge/5   zemin.py ile aynı renk ve gölge (aynı boya() fonksiyonu);
                     yalnız kara ya da göl içeren döşemeler yazılır, açık denizde
                     uygulama z4'ü büyütür (ETOPO'nun 30″ okyanus tabanı da
                     çoğunlukla aradeğerleme, ayrıntı katmıyor)
  yuk/YZ             kart için yükseklik, RGB: metre + 12000 = R*256 + G;
                     B = 128 kara + 64 göl. Yalnız kara içeren döşemeler.

Bellek: 30″ ızgara float32 3.7 GB; seviye 2048 satırlık şeritlerle işlenir
(üst ve alt 32 satır pay: eğim ve kıyı köpüğü uzaklığı şerit kenarında kopmasın).
"""
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O  # noqa: E402
import zemin as ZM  # noqa: E402

Z_INCE = 5
YUK_Z = int(os.environ.get("YUK_Z", "4"))   # kart yüksekliğinin seviyesi
SERIT, PAY = 2048, 32


def satir_indeks(H, h):
    s = (np.arange(H) + 0.5) * h / H - 0.5
    i0 = np.clip(np.floor(s).astype(np.int64), 0, h - 1)
    return i0, np.clip(i0 + 1, 0, h - 1), (s - np.floor(s)).astype(np.float32)


def main():
    import netCDF4
    d = netCDF4.Dataset(os.path.join(O.HAM, "etopo30s.nc"))
    Z = np.asarray(d["z"][:], dtype=np.float32)[::-1]        # kuzey yukarı
    h, w = Z.shape
    print("ETOPO 30s", Z.shape, float(Z.min()), float(Z.max()), flush=True)
    kara_h = list(ZM.cokgenler("ne_10m_land.zip"))
    gol_h = list(ZM.cokgenler("ne_10m_lakes.zip"))
    H, W = O.seviye_boyu(Z_INCE)
    yi0, yi1, fy = satir_indeks(H, h)
    xs = (np.arange(W) + 0.5) * w / W - 0.5
    xi0 = np.floor(xs).astype(np.int64) % w
    xi1 = (xi0 + 1) % w
    fx = (xs - np.floor(xs)).astype(np.float32)
    f_ = YUK_Z < Z_INCE and 2 ** (Z_INCE - YUK_Z)
    yaz_say = {"zemin": 0, "yuk": 0}
    kara_px = 0

    def yaz_jpg(p, yol):
        Image.fromarray(p).save(yol + ".jpg", quality=85, optimize=True)

    def yaz_png(p, yol):
        Image.fromarray(p).save(yol + ".png", optimize=True)

    for ad in ("zemin", "golge"):
        os.makedirs(os.path.join(O.VERI, ad, str(Z_INCE)), exist_ok=True)
    os.makedirs(os.path.join(O.VERI, "yuk", str(YUK_Z)), exist_ok=True)
    for a in range(0, H, SERIT):
        b = min(H, a + SERIT)
        pa, pb = max(0, a - PAY), min(H, b + PAY)
        r = slice(pa, pb)
        ust = Z[yi0[r]]; alt = Z[yi1[r]]
        satir = ust + (alt - ust) * fy[r][:, None]
        del ust, alt
        zl = satir[:, xi0] + (satir[:, xi1] - satir[:, xi0]) * fx[None, :]
        del satir
        kara = ZM.maske_cizim(kara_h, H, W, pa, pb - pa)
        gol = ZM.maske_cizim(gol_h, H, W, pa, pb - pa)
        lat = (90 - (np.arange(pa, pb) + 0.5) * 180 / H).astype(np.float32)
        rgb, golge = ZM.boya(zl, kara, gol, lat, H, Z_INCE)
        k = slice(a - pa, a - pa + (b - a))
        rgb, golge, zk, kk, gk = rgb[k], golge[k], zl[k], kara[k], gol[k]
        kara_px += int(kk.sum())
        ty0 = a // O.DOSEME
        for ty in range((b - a) // O.DOSEME):
            for tx in range(W // O.DOSEME):
                sl = (slice(ty * O.DOSEME, (ty + 1) * O.DOSEME), slice(tx * O.DOSEME, (tx + 1) * O.DOSEME))
                if not kk[sl].any():
                    continue
                ad = "%d_%d" % (tx, ty0 + ty)
                yaz_jpg(rgb[sl], os.path.join(O.VERI, "zemin", str(Z_INCE), ad))
                yaz_jpg(golge[sl], os.path.join(O.VERI, "golge", str(Z_INCE), ad))
                yaz_say["zemin"] += 1
        # kart yüksekliği (YUK_Z seviyesinde, kara içeren döşemeler)
        if f_:
            n = zk.shape[0] // f_
            zy = zk.reshape(n, f_, W // f_, f_).mean(axis=(1, 3))
            ky = kk.reshape(n, f_, W // f_, f_).mean(axis=(1, 3)) >= 0.5
            gy = gk.reshape(n, f_, W // f_, f_).mean(axis=(1, 3)) >= 0.5
        else:
            zy, ky, gy = zk, kk, gk
        v = np.clip(np.round(zy + 12000), 0, 65535).astype(np.uint16)
        yk = np.dstack([(v >> 8).astype(np.uint8), (v & 255).astype(np.uint8),
                        ky.astype(np.uint8) * 128 + gy.astype(np.uint8) * 64])
        y0y = (a // f_ if f_ else a) // O.DOSEME
        for ty in range(yk.shape[0] // O.DOSEME):
            for tx in range(yk.shape[1] // O.DOSEME):
                p = yk[ty * O.DOSEME:(ty + 1) * O.DOSEME, tx * O.DOSEME:(tx + 1) * O.DOSEME]
                if not (p[..., 2] & 128).any():
                    continue
                yaz_png(p, os.path.join(O.VERI, "yuk", str(YUK_Z), "%d_%d" % (tx, y0y + ty)))
                yaz_say["yuk"] += 1
        print("şerit %d-%d / %d  döşeme %s" % (a, b, H, yaz_say), flush=True)
        del zl, kara, gol, rgb, golge
    yol = os.path.join(O.VERI, "zemin.json")
    with open(yol, encoding="utf-8") as f:
        bilgi = json.load(f)
    bilgi.update({"zemin_ust": Z_INCE, "yuk_ust": YUK_Z,
                  "kaynak": "ETOPO 2022 yüzey (NOAA NCEI): z0-z4 60″, z5 ve kart yüksekliği 30″; Natural Earth 10m kara ve göller"})
    bilgi["seviyeler"][str(Z_INCE)] = {"kara_payi": round(kara_px / (H * W), 4)}
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(bilgi, f, ensure_ascii=False)


if __name__ == "__main__":
    main()
