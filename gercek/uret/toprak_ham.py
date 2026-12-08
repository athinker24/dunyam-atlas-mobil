# -*- coding: utf-8 -*-
"""SoilGrids 2.0 WRB toprak sınıfı (en olası sınıf, 250 m) → z4 ızgarası (~2,4 km), çoğunluk (mode) örneklemesiyle.

    python gercek/uret/toprak_ham.py     # HAM/soilgrids_wrb_z4.npy yazar (~15 dk, 4 işlem, ağ ister)

Kaynak: ISRIC SoilGrids 2.0 (Poggio vd. 2021, SOIL 7, CC BY 4.0), `wrb/MostProbable.vrt` (COG döşemeleri, uzaktan
okunur). Sınıf kodları 0-29 alfabetik WRB sırasıdır (aşağıda ADLAR); 255 = veri yok (okyanus, buz, kaya, kent).
Okuma 22,5° x 22,5° bloklar halinde, bloklar HAM/_toprak_blok/ altında önbelleğe alınır (kesilirse kaldığı yerden).
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O  # noqa: E402

URL = "/vsicurl/https://files.isric.org/soilgrids/latest/data/wrb/MostProbable.vrt"
ADLAR = ["Acrisols", "Albeluvisols", "Alisols", "Andosols", "Arenosols", "Calcisols", "Cambisols", "Chernozems",
         "Cryosols", "Durisols", "Ferralsols", "Fluvisols", "Gleysols", "Gypsisols", "Histosols", "Kastanozems",
         "Leptosols", "Lixisols", "Luvisols", "Nitisols", "Phaeozems", "Planosols", "Plinthosols", "Podzols",
         "Regosols", "Solonchaks", "Solonetz", "Stagnosols", "Umbrisols", "Vertisols"]
Z = 4
H, W = O.seviye_boyu(Z)            # 8192 x 16384
B = 1024                           # blok, piksel (22,5 derece)
ONB = os.path.join(O.HAM, "_toprak_blok")


def blok(a):
    import rasterio
    from rasterio.enums import Resampling
    y0, x0 = a
    yol = os.path.join(ONB, "%d_%d.npy" % (y0, x0))
    if os.path.exists(yol):
        return yol
    h, w = min(B, H - y0), min(B, W - x0)
    deg = 180 / H
    with rasterio.Env(GDAL_HTTP_MULTIPLEX="YES", GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
                      CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif,.vrt", GDAL_CACHEMAX=256, GDAL_HTTP_MAX_RETRY="5"):
        with rasterio.open(URL) as r:
            pen = rasterio.windows.from_bounds(-180 + x0 * deg, 90 - (y0 + h) * deg, -180 + (x0 + w) * deg, 90 - y0 * deg, r.transform)
            v = r.read(1, window=pen, out_shape=(h, w), resampling=Resampling.mode, boundless=True, fill_value=255)
    np.save(yol + ".tmp.npy", v.astype(np.uint8)); os.replace(yol + ".tmp.npy", yol)
    return yol


def main():
    os.makedirs(ONB, exist_ok=True)
    # SoilGrids 84°K..56°G arasını kaplar
    ust, alt = int((90 - 84) / (180 / H)), int((90 + 56) / (180 / H))
    gorevler = [(y, x) for y in range((ust // B) * B, alt, B) for x in range(0, W, B)]
    print(len(gorevler), "blok", flush=True)
    with ProcessPoolExecutor(4) as ex:
        for i, yol in enumerate(ex.map(blok, gorevler)):
            print(i + 1, "/", len(gorevler), os.path.basename(yol), flush=True)
    A = np.full((H, W), 255, np.uint8)
    for y, x in gorevler:
        v = np.load(os.path.join(ONB, "%d_%d.npy" % (y, x)))
        A[y:y + v.shape[0], x:x + v.shape[1]] = v
    np.save(os.path.join(O.HAM, "soilgrids_wrb_z4.npy"), A)
    print("tamam; veri payı %.3f" % float((A != 255).mean()))


if __name__ == "__main__":
    main()
