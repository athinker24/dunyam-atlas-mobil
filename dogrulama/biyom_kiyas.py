"""Motor değişkelerinin bozkır poligonundaki BİYOM etkisi (bitki/bitki.py'nin kaba ızgara kuralları ve yangın otlağı).

    python dogrulama/biyom_kiyas.py taban ek8 ek16 mk16
İklim: buzul/_iklim_bugun_<ad>.npz (dunyam_etki.py --buzul, 0,5°). Üretimdeki bitki katmanı 0,25° ve ince ızgarada;
burada yalnız değişkeler arası FARK okunmalı.
"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK); sys.path.insert(0, os.path.join(KOK, "bitki")); sys.path.insert(0, os.path.join(KOK, "su"))
import uret, akim
import bitki as BT
from motor import koppen


def main(adlar):
    w = uret.dunya_yukle()
    pts = json.load(open(os.path.join(KOK, "deney", "bozkir_hedef.json"), encoding="utf-8"))["poligon"]
    for ad in adlar:
        d = akim.hesapla(os.path.join(KOK, "buzul", "_iklim_bugun_%s.npz" % ad))
        Tc, Tw, gdd5, gdd0, alfa = BT.degiskenler(d, w)
        K = koppen.classify(d["Tay"], d["Pay"])
        k = BT.siniflandir(Tc, Tw, gdd5, gdd0, alfa, d["buzul"], K)
        yo = BT.yangin_otlagi(k, alfa, Tc, d)
        k0 = k.copy(); k[yo] = 11
        lat, lon = d["lat"], d["lon"]
        dlo, dla = lon[1] - lon[0], lat[0] - lat[1]
        xy = [((x - lon[0]) / dlo + 0.5, (lat[0] - y) / dla + 0.5) for x, y in pts]
        im = Image.new("1", (len(lon), len(lat)), 0); ImageDraw.Draw(im).polygon(xy, fill=1)
        m = np.array(im) & (d["z"] >= 0)
        aw = np.cos(np.radians(lat))[:, None] * np.ones((1, len(lon)))
        top = aw[m].sum()
        pay = {BT.BIYOM[c][0]: 100 * aw[m & (k == c)].sum() / top for c in BT.BIYOM}
        pay = {a: round(v) for a, v in sorted(pay.items(), key=lambda t: -t[1]) if v >= 2}
        yy = 100 * aw[m & yo].sum() / top
        print("%-6s poligon: %s | yangın otlağı %%%.0f | nem oranı medyanı %.2f" % (ad, pay, yy, np.median(alfa[m])), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
