"""Blender'ın 360 derecelik görüntüsünü uygulama verisine çevirir: data/panorama/<yer>.webp (gök saydam) ve data/panorama.json.

    python3 uretim/arazi/panorama.py kaynak_sirasi <pano.png>

Girdi eş dikdörtgen (genişlik = 2 x yükseklik), ortası kuzey, saydam gök. Boş üst bölüm ve ayak altının son 15 derecesi atılır.
Bakış yeri, güneş ve ad yerler.json'daki "manzara"dan; Blender'daki kamera (blender/10_arazi.py) aynı yerdedir.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BURASI, "..", "ortak"))
import yollar as _Y  # noqa: E402


def main(kod, ad):
    with open(os.path.join(BURASI, "yerler.json"), encoding="utf-8") as f:
        yer = json.load(f)[kod]
    m = yer["manzara"]
    im = Image.open(ad).convert("RGBA")
    w, h = im.size
    if w != 2 * h:
        raise SystemExit("görüntü 2:1 değil")
    a = np.asarray(im)[..., 3]
    dolu = np.where((a > 127).any(1))[0]
    ust = max(0, int(dolu[0]) - 4)
    alt = round(h * 165 / 180)
    aci = 90 - (np.arange(h) + .5) * 180 / h
    # ufuk: 5 derecelik dilimde görüntünün en yüksek dolu pikseli (ay, arazinin ardında mı)
    ufuk = []
    for i in range(72):
        s = np.arange(round((i * 5 - 2.5) / 360 * w), round((i * 5 + 2.5) / 360 * w)) + w // 2
        ilk = (a[:, s % w] > 127).argmax(0)
        ufuk.append(round(float(np.median(aci[ilk])), 1))
    os.makedirs(os.path.join(_Y.DATA, "panorama"), exist_ok=True)
    yol = os.path.join(_Y.DATA, "panorama", kod + ".webp")
    im.crop((0, ust, w, alt)).save(yol, quality=84, method=6, alpha_quality=90)
    json_yol = os.path.join(_Y.DATA, "panorama.json")
    veri = {"yerler": []}
    if os.path.exists(json_yol):
        with open(json_yol, encoding="utf-8") as f:
            veri = json.load(f)
    cos = np.cos(np.radians(yer["lat"]))
    k = {"kod": kod, "ad": m["ad"], "lat": round(yer["lat"] - (m["y_km"] - yer["km"] / 2) / 111.2, 4), "lon": round(yer["lon"] + (m["x_km"] - yer["km"] / 2) / 111.2 / cos, 4),
         "rakim": m["rakim_m"], "bakis": m["bakis"], "gunes": m["gunes"], "ay": m["ay"], "aci": [round(90 - ust * 180 / h, 3), round(90 - alt * 180 / h, 3)], "ufuk": ufuk}
    veri["yerler"] = [q for q in veri["yerler"] if q["kod"] != kod] + [k]
    with open(json_yol, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, separators=(",", ":"))
    print(k, "%.1f MB" % (os.path.getsize(yol) / 1e6))


if __name__ == "__main__":
    main(*sys.argv[1:3])
