"""Motoru gerçek Dünya'da doğrulamak için Dünya'nın dünya tanımı (6 Aralık).

Asıl projedeki Dünya doğrulaması (Proje 3) artık erişilemiyor; bu repo tek başına yetsin diye burada yeniden kuruldu.
Çıktılar DOGRULAMA_IS klasörüne (varsayılan /tmp/dogrulama), repoya girmez:
  dunya_heightmap.png  16 bit, 4096 x 2048, eşdikdörtgen; ETOPO 2022 60″'tan (GERCEK_HAM/etopo60s.nc)
  dunya.currents.json  başlıca okyanus akıntıları, KABA (elle, yaklaşık yollar; asıl projedeki dosya yok)
  dunya.json           gezegen ve params: dunya/dunyam.json'un params'ı AYNEN (motorun Dünyam'daki ayarı sınansın diye)

Akıntı yolları [boylam, enlem]; anomaliler literatürdeki tipik kış yüzey farklarının yuvarlağı.
"""
import os, json
import numpy as np
import h5py
from PIL import Image

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HAM = os.environ.get("GERCEK_HAM", "")
IS = os.environ.get("DOGRULAMA_IS", "/tmp/dogrulama")
DENIZ = 20000                      # deniz seviyesinin gri değeri
UST_M, DIP_M = 8000.0, 11000.0

T = [0.0, 0.5, 1.0, 1.0, 0.8, 0.0]
AKINTI = [
    ("Golf Akıntısı", [[-80, 25], [-79, 30], [-75, 35], [-65, 40], [-50, 43]], 4.0, 300),
    ("Kuzey Atlas Akıntısı", [[-50, 43], [-35, 48], [-20, 52], [-10, 58], [5, 63], [15, 70]], 3.5, 600),
    ("Labrador", [[-60, 62], [-55, 55], [-52, 48]], -3.0, 300),
    ("Kanarya", [[-12, 36], [-15, 28], [-18, 20]], -3.0, 400),
    ("Kuroşio", [[123, 22], [127, 28], [135, 33], [142, 36], [160, 38]], 4.0, 300),
    ("Kuzey Pasifik ve Alaska", [[160, 40], [-170, 45], [-145, 52], [-135, 57]], 2.0, 600),
    ("Oyaşio", [[162, 56], [150, 48], [145, 42]], -3.0, 300),
    ("Kaliforniya", [[-127, 48], [-124, 40], [-120, 33], [-115, 25]], -4.0, 400),
    ("Humboldt", [[-75, -40], [-75, -30], [-77, -20], [-80, -8]], -4.0, 400),
    ("Benguela", [[17, -34], [13, -25], [10, -17]], -4.0, 350),
    ("Brezilya", [[-35, -8], [-40, -20], [-48, -28], [-55, -38]], 2.5, 350),
    ("Agulhas", [[40, -15], [35, -25], [28, -33], [20, -37]], 3.0, 300),
    ("Doğu Avustralya", [[155, -15], [154, -25], [152, -33]], 2.5, 300),
    ("Batı Avustralya", [[112, -35], [113, -25], [113, -20]], -2.0, 300),
]


def main():
    os.makedirs(IS, exist_ok=True)
    f = h5py.File(os.path.join(HAM, "etopo60s.nc"), "r")
    z = f["z"][:].astype(np.float32)[::-1]                # kuzeyden güneye, 10800 x 21600
    from scipy import ndimage                              # 4096 x 2048'e çift doğrusal
    zz = ndimage.zoom(z, (2048 / z.shape[0], 4096 / z.shape[1]), order=1)
    g = np.where(zz >= 0, DENIZ + np.clip(zz / UST_M, 0, 1) * (65535 - DENIZ), DENIZ * (1 - np.clip(-zz / DIP_M, 0, 1)))
    g = np.clip(np.round(g), 0, 65535).astype(np.uint16)
    # deniz seviyesinin hemen üstündeki kara 1 gri: kara maskesi kaçmasın
    g[(zz >= 0) & (g <= DENIZ)] = DENIZ + 1
    Image.fromarray(g).save(os.path.join(IS, "dunya_heightmap.png"))
    ak = {"currents": [{"name": a, "path": p, "anomaly_c": an, "taper": T, "width_km": w} for a, p, an, w in AKINTI]}
    json.dump(ak, open(os.path.join(IS, "dunya.currents.json"), "w"), ensure_ascii=False, indent=1)
    w = json.load(open(os.path.join(KOK, "dunya", "dunyam.json"), encoding="utf-8"))
    w = {k: v for k, v in w.items() if not k.startswith("_")}
    w["name"] = "Dunya (dogrulama)"
    w["global_mean_sealevel_temp_c"] = 14.0
    w["heightmap"] = {"file": os.path.join(IS, "dunya_heightmap.png"), "sea_level_value": DENIZ, "max_elev_m": UST_M,
                      "max_depth_m": -DIP_M, "elev_gamma": 1.0, "bounds": [-180.0, -90.0, 180.0, 90.0],
                      "elev_curve": [[0.0, 0.0], [1.0, UST_M]]}
    w["currents_file"] = os.path.join(IS, "dunya.currents.json")
    w["params"] = {k: v for k, v in w["params"].items() if not k.startswith("_")}
    json.dump(w, open(os.path.join(IS, "dunya.json"), "w"), ensure_ascii=False, indent=1)
    print("yazıldı:", IS, "kara payı (piksel) %.3f" % (zz >= 0).mean())


if __name__ == "__main__":
    main()
