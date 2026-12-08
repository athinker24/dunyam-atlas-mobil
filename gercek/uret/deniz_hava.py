# -*- coding: utf-8 -*-
"""Rüzgâr, okyanus akıntıları, deniz yüzeyi sıcaklığı ve deniz buzu (aylık
iklimsel ortalamalar). Her biri 12 ayın alt alta dizildiği tek bir PNG.

    python gercek/uret/deniz_hava.py

  ruzgar.png   1 derece (360 x 180 x 12 ay): R, G = 10 m rüzgârı u, v;
               değer = (m/s + 32) * 4. NCEP/NCAR Reanalysis 1, 1991-2020
               uzun dönem ortalaması (NOAA PSL), Gauss ızgarasından (~1.9°)
               doğrusal ara değerleme.
  akinti.png   0.5 derece (720 x 316 x 12; 72.75°G - 85.25°K): R, G = yüzey
               akıntısı u, v; değer = (m/s + 2.5) * 50; B = 255 veri var.
               NOAA Küresel Sürüklenen Şamandıra Programı aylık iklimsel
               ortalaması (Laurindo, Mariano ve Lumpkin 2017), 0.25°'den
               ortalamayla.
  deniz.png    0.5 derece (720 x 360 x 12): R = deniz yüzeyi sıcaklığı,
               değer = (°C + 3) * 7; G = deniz buzu yoğunluğu %, değer
               = 2.5 * %; B = 255 veri var. NOAA OISST v2.1, 1991-2020.
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy.interpolate import RegularGridInterpolator

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O  # noqa: E402


def nc(ad, deg):
    import netCDF4
    d = netCDF4.Dataset(os.path.join(O.HAM, ad))
    a = d[deg][:]
    return np.ma.filled(a.astype(np.float64), np.nan), np.asarray(d["lat"][:]), np.asarray(d["lon"][:])


def ruzgar():
    u, lat, lon = nc("uwnd.10m.mon.ltm.1991-2020.nc", "uwnd")
    v, _, _ = nc("vwnd.10m.mon.ltm.1991-2020.nc", "vwnd")
    # sarmal: 0..360 boylam, artan enlem
    o = np.argsort(lat)
    lon2 = np.concatenate([lon - 360, lon, lon + 360])
    hl = 90 - (np.arange(180) + 0.5); hlo = -180 + (np.arange(360) + 0.5)
    P = np.stack(np.meshgrid(hl, hlo, indexing="ij"), -1).reshape(-1, 2)
    out = np.zeros((12 * 180, 360, 3), np.uint8)
    for m in range(12):
        for k, a in enumerate((u, v)):
            b = np.concatenate([a[m], a[m], a[m]], axis=1)[o]
            f = RegularGridInterpolator((lat[o], lon2), b, bounds_error=False, fill_value=None)
            val = f(P).reshape(180, 360)
            out[m * 180:(m + 1) * 180, :, k] = np.clip(np.round((val + 32) * 4), 0, 255)
        out[m * 180:(m + 1) * 180, :, 2] = 255
    Image.fromarray(out).save(os.path.join(O.VERI, "ruzgar.png"), optimize=True)
    return {"cozunurluk": 1.0, "w": 360, "h": 180, "ofset": 32, "olcek": 4,
            "kaynak": "NCEP/NCAR Reanalysis 1, 10 m rüzgâr, 1991-2020 aylık uzun dönem ortalaması (NOAA PSL)"}


def akinti():
    import netCDF4
    d = netCDF4.Dataset(os.path.join(O.HAM, "drifter.nc"))
    U = np.ma.filled(d["U"][:].astype(np.float64), np.nan)        # (ay, boylam, enlem)
    V = np.ma.filled(d["V"][:].astype(np.float64), np.nan)
    lat = np.asarray(d["latitude"][:])
    U = U.transpose(0, 2, 1)[:, ::-1]; V = V.transpose(0, 2, 1)[:, ::-1]    # (ay, enlem kuzeyden, boylam)
    ny, nx = U.shape[1] // 2, U.shape[2] // 2

    def ort(a):
        b = a[:, :ny * 2, :nx * 2].reshape(12, ny, 2, nx, 2)
        return np.nanmean(b, axis=(2, 4))
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        u2, v2 = ort(U), ort(V)
    var = np.isfinite(u2) & np.isfinite(v2)
    out = np.zeros((12 * ny, nx, 3), np.uint8)
    for m in range(12):
        s = slice(m * ny, (m + 1) * ny)
        out[s, :, 0] = np.where(var[m], np.clip(np.round((np.nan_to_num(u2[m]) + 2.5) * 50), 0, 255), 0)
        out[s, :, 1] = np.where(var[m], np.clip(np.round((np.nan_to_num(v2[m]) + 2.5) * 50), 0, 255), 0)
        out[s, :, 2] = np.where(var[m], 255, 0)
    Image.fromarray(out).save(os.path.join(O.VERI, "akinti.png"), optimize=True)
    kuzey = float(lat.max() + 0.125 - 0.0)
    return {"cozunurluk": 0.5, "w": int(nx), "h": int(ny), "kuzey": round(float(lat.max()) + 0.125, 3),
            "guney": round(float(lat.min()) - 0.125, 3), "ofset": 2.5, "olcek": 50,
            "kaynak": "NOAA Global Drifter Program, aylık iklimsel ortalama (Laurindo vd. 2017), veri Şubat 2023'e kadar"}


def deniz():
    sst, lat, lon = nc("sst.nc", "sst")
    ice, _, _ = nc("icec.nc", "icec")
    # artan enlem, 0..360 boylam -> kuzey yukarı, -180..180
    sst = sst[:, ::-1]; ice = ice[:, ::-1]
    k = np.searchsorted(lon, 180)
    sst = np.concatenate([sst[:, :, k:], sst[:, :, :k]], axis=2)
    ice = np.concatenate([ice[:, :, k:], ice[:, :, :k]], axis=2)
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        s2 = np.nanmean(sst.reshape(12, 360, 2, 720, 2), axis=(2, 4))
        i2 = np.nanmean(ice.reshape(12, 360, 2, 720, 2), axis=(2, 4))
    var = np.isfinite(s2)
    i2 = np.nan_to_num(i2)
    if i2.max() <= 1.5:
        i2 = i2 * 100
    out = np.zeros((12 * 360, 720, 3), np.uint8)
    for m in range(12):
        s = slice(m * 360, (m + 1) * 360)
        out[s, :, 0] = np.where(var[m], np.clip(np.round((np.nan_to_num(s2[m]) + 3) * 7), 0, 255), 0)
        out[s, :, 1] = np.clip(np.round(i2[m] * 2.5), 0, 250)
        out[s, :, 2] = np.where(var[m], 255, 0)
    Image.fromarray(out).save(os.path.join(O.VERI, "deniz.png"), optimize=True)
    return {"cozunurluk": 0.5, "w": 720, "h": 360, "sst": {"ofset": 3, "olcek": 7}, "buz_olcek": 2.5,
            "kaynak": "NOAA OISST v2.1 yüksek çözünürlük, 1991-2020 aylık uzun dönem ortalaması (NOAA PSL)"}


def main():
    bilgi = {"ruzgar": ruzgar(), "akinti": akinti(), "deniz": deniz()}
    with open(os.path.join(O.VERI, "deniz_hava.json"), "w", encoding="utf-8") as f:
        json.dump(bilgi, f, ensure_ascii=False, indent=1)
    for k in ("ruzgar.png", "akinti.png", "deniz.png"):
        print(k, os.path.getsize(os.path.join(O.VERI, k)) // 1024, "KB")


if __name__ == "__main__":
    main()
