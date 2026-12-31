"""Blender'ın 360 derecelik görüntüsünü uygulama verisine çevirir: data/panorama/<yer>.webp (gök saydam) ve data/panorama.json.

    python3 uretim/arazi/panorama.py kaynak_sirasi <pano.png> [<ince şerit klasörü> <üst satır> <alt satır>]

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


PAY = 8  # parçanın iki yanında komşusundan alınan piksel (süzmede dikiş görünmesin)


def serit_yaz(kod, klasor, ust, alt):
    """calistir.py'nin ince ufuk şeridini (0.png, 1.png, ...) birleştirir, eşit parçalara böler; her parça komşusundan pay alır."""
    n = len([a for a in os.listdir(klasor) if a[:-4].isdigit()])
    pr = [np.asarray(Image.open(os.path.join(klasor, "%d.png" % i)).convert("RGBA")) for i in range(n)]
    en = pr[1].shape[1] - 48   # calistir.py 24 piksel payla çizer; baş ve sondaki parçanın dış payı yok
    b = np.concatenate([p[:, (0 if i == 0 else 24):][:, :en] for i, p in enumerate(pr)], 1)
    if b.shape != (alt - ust, en * n, 4):
        raise SystemExit("şerit ölçüsü tutmuyor: %s" % (b.shape,))
    top = 0
    for i in range(n):
        yol = os.path.join(_Y.DATA, "panorama", "%s_%d.webp" % (kod, i))
        Image.fromarray(np.take(b, np.arange(i * en - PAY, (i + 1) * en + PAY), 1, mode="wrap")).save(yol, quality=82, method=6, alpha_quality=90)
        top += os.path.getsize(yol)
    print("şerit %d parça, %.1f MB" % (n, top / 1e6))
    h = en * n / 2
    return {"n": n, "en": en, "pay": PAY, "aci": [round(90 - ust * 180 / h, 4), round(90 - alt * 180 / h, 4)]}


def main(kod, ad, serit=None, s_ust=0, s_alt=0):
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
    if serit:
        k["serit"] = serit_yaz(kod, serit, int(s_ust), int(s_alt))
    veri["yerler"] = [q for q in veri["yerler"] if q["kod"] != kod] + [k]
    with open(json_yol, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, separators=(",", ":"))
    print(k, "%.1f MB" % (os.path.getsize(yol) / 1e6))


if __name__ == "__main__":
    main(*sys.argv[1:6])
