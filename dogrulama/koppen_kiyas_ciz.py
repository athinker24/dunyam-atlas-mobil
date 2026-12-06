"""Dünyam Köppen haritalarını yan yana çizer (dogrulama/dunyam_etki.py --buzul'un sakladığı bugünkü iklimlerden).

    python dogrulama/koppen_kiyas_ciz.py taban k8 k16
Çıktı: dogrulama/koppen_kiyas.png
"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)
from uret import LEG
from motor.koppen import BROAD

AD = {"taban": "Bugünkü motor", "k8": "Kış girdabı k=8", "k16": "Kış girdabı k=16", "ek8": "k=8, mevsimli, engelli", "ek16": "k=16, mevsimli, engelli", "mk16": "k=16, mevsimli, engelsiz"}


def main(adlar):
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    pts = json.load(open(os.path.join(KOK, "deney", "bozkir_hedef.json"), encoding="utf-8"))["poligon"]
    paf = []; taban = None
    for ad in adlar:
        d = np.load(os.path.join(KOK, "buzul", "_iklim_bugun_%s.npz" % ad))
        lat, lon, K, land = d["lat"], d["lon"], d["K"], d["land"]
        r = (lat <= 66) & (lat >= -4); c = (lon >= -48) & (lon <= 42)
        Kk, lk = K[r][:, c], land[r][:, c]; la = lat[r]; lo = lon[c]
        if taban is None:
            taban = Kk
        aw = np.cos(np.radians(la))[:, None] * np.ones(Kk.shape)
        img = np.zeros(Kk.shape + (3,), np.uint8); img[:] = (28, 40, 58)
        for k, (_, renk, _) in LEG.items():
            img[(Kk == k) & lk] = renk
        S = 6
        im = Image.fromarray(img).resize((Kk.shape[1] * S, Kk.shape[0] * S), Image.NEAREST)
        dr0 = ImageDraw.Draw(im)
        dlo, dla = lo[1] - lo[0], la[0] - la[1]
        xy = [(((x - lo[0]) / dlo + 0.5) * S, ((la[0] - y) / dla + 0.5) * S) for x, y in pts]
        dr0.line(xy + [xy[0]], fill=(0, 0, 0), width=3)
        bm = np.array([BROAD.get(int(x), "?") for x in Kk[lk]])
        pay = {g: 100 * np.average(bm == g, weights=aw[lk]) for g in "ABCDE"}
        degis = 100 * np.average((Kk != taban)[lk], weights=aw[lk])
        cv = Image.new("RGB", (im.width, im.height + 58), (20, 24, 32)); cv.paste(im, (0, 58))
        dr = ImageDraw.Draw(cv)
        dr.text((10, 6), AD.get(ad, ad) + ("" if ad == adlar[0] else "  (sınıfı değişen kara %%%.0f)" % degis), font=fb, fill=(240, 240, 240))
        dr.text((10, 32), "  ".join("%s %%%.0f" % (g, v) for g, v in pay.items()) + "   siyah çizgi: bozkır poligonu", font=f, fill=(190, 190, 190))
        paf.append(cv)
    W = paf[0].width; H = paf[0].height
    tv = Image.new("RGB", (W, H * len(paf) + 10 * (len(paf) - 1) + 150), (20, 24, 32))
    for i, p in enumerate(paf):
        tv.paste(p, (0, i * (H + 10)))
    # lejant
    dr = ImageDraw.Draw(tv); y0 = len(paf) * (H + 10) + 5; x = 10; y = y0
    for k, (kod, renk, _) in LEG.items():
        dr.rectangle([x, y + 2, x + 18, y + 18], fill=renk); dr.text((x + 24, y), kod, font=f, fill=(220, 220, 220))
        x += 85
        if x > W - 85:
            x = 10; y += 26
    tv.save(os.path.join(KOK, "dogrulama", "koppen_kiyas.png"), optimize=True)


if __name__ == "__main__":
    main(sys.argv[1:] or ["taban", "k8", "k16"])
