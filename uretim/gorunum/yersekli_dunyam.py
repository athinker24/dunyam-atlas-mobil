"""Dünyam'ın yer şekli haritası (taslak; uygulamaya girmez).

Girdi: harita dokularıyla aynı yoldan ondalıklı ince yükseklik (doku._ince_metre: tuval + sahibin 16k
ayrıntısı, ~0,033°); kara maskesi data/doku.png R. Eşikler gerçek Dünya'da ayarlandı (yersekli_ayar.py →
yersekli_ayar.json). Uygulamadaki "arazi ayrıntısı" süzgeci üretilmiş görüntüdür, girdi DEĞİL.

Çıktı: uretim/gorunum/yersekli.png (görsel), uretim/gorunum/yersekli_veri.png (L, sınıf kodu; harita dokusunun kutusu).
"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y  # noqa: E401,E402 (uretim/ortak/yollar.py)
BURASI = os.path.dirname(os.path.abspath(__file__))
KOK = _Y.KOK
sys.path.insert(0, BURASI); _Y.ekle("iklim")
import yersekli as Y


def ince_yukseklik():
    import uret, doku
    Image.MAX_IMAGE_PIXELS = None
    B = json.load(open(os.path.join(KOK, "data", "atlas.json"), encoding="utf-8"))["data"]["regions"]["global"]["bounds"]
    dk = np.asarray(Image.open(os.path.join(KOK, "data", "doku.png")))
    H, W = dk.shape[:2]
    lat = B[3] - (np.arange(H) + .5) * (B[3] - B[1]) / H
    lon = B[0] + (np.arange(W) + .5) * (B[2] - B[0]) / W
    LON, LAT = np.meshgrid(lon, lat)
    w = uret.dunya_yukle()
    can, kara_t, metre = doku._tuval(w)
    CH, CW = can.shape
    cy = (90.0 - LAT) / 180.0 * CH - 0.5; cx = (LON + 180.0) / 360.0 * CW - 0.5
    m, _ = doku._ince_metre(w, metre, cy, cx)
    kara = dk[..., 0] > 127
    return np.where(kara, np.maximum(m, 0), 0).astype(np.float32), kara, lat, lon, B


def main():
    ayar = json.load(open(os.path.join(BURASI, "yersekli_ayar.json"), encoding="utf-8"))
    z, kara, lat, lon, B = ince_yukseklik()
    H, W = z.shape
    dy = np.radians((B[3] - B[1]) / H) * 6371000.0
    dx = np.radians((B[2] - B[0]) / W) * 6371000.0 * np.cos(np.radians(lat))
    s = Y.siniflandir(z, kara, dy, dx, ayar["pencere"], ayar["esik"], ayar["fark_carpan"], ayar.get("cogunluk", 0))
    Image.fromarray(s).save(os.path.join(BURASI, "yersekli_veri.png"), optimize=True)
    aw = np.cos(np.radians(lat))[:, None] * np.ones((1, W))
    top = (aw * kara).sum()
    pay = {ad: float((aw * (s == k)).sum() / top) for k, ad, _, _ in Y.SINIF}
    d4 = Y.dortlu(s)
    pay4 = {ad: float((aw * (d4 == i)).sum() / top) for i, ad in ((1, "ova"), (2, "masa"), (3, "tepe"), (4, "dağ"))}
    print("sınıflar:", {k: round(100 * v, 1) for k, v in pay.items()})
    print("dörtlü:", {k: round(100 * v, 1) for k, v in pay4.items()})

    # görsel: kıta kutusu
    la0, la1, lo0, lo1 = 66.0, -4.0, -48.0, 42.0
    r0 = int((B[3] - la0) / (B[3] - B[1]) * H); r1 = int((B[3] - la1) / (B[3] - B[1]) * H)
    c0 = int((lo0 - B[0]) / (B[2] - B[0]) * W); c1 = int((lo1 - B[0]) / (B[2] - B[0]) * W)
    sk, kk, zk = s[r0:r1, c0:c1], kara[r0:r1, c0:c1], z[r0:r1, c0:c1]
    gy = np.gradient(zk, axis=0) / (dy * 0.5); gx = np.gradient(zk, axis=1) / (dx[r0:r1, None] * 0.5)
    golge = np.clip(0.85 + 1.4 * (-gx * 0.7 + gy * 0.7), 0.55, 1.2)
    img = np.zeros(sk.shape + (3,), np.float32); img[:] = (28, 40, 58)
    for k, ad, _, renk in Y.SINIF:
        img[sk == k] = renk
    img[kk] *= golge[kk, None]
    OL = 0.62
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    im = im.resize((int(im.width * OL), int(im.height * OL)), Image.LANCZOS)
    pan = 520
    tv = Image.new("RGB", (im.width + pan, im.height), (20, 24, 32)); tv.paste(im, (0, 0))
    d = ImageDraw.Draw(tv)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 17)
    fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    x0 = im.width + 20; y = 20
    d.text((x0, y), "Yer şekli (Hammond, taslak)", font=fb, fill=(240, 240, 240)); y += 32
    d.text((x0, y), "eşikler gerçek Dünya'da ayarlı", font=f, fill=(180, 180, 180)); y += 34
    for k, ad, dd, renk in Y.SINIF:
        if pay[ad] < 0.0005:
            continue
        d.rectangle([x0, y + 2, x0 + 26, y + 20], fill=renk, outline=(0, 0, 0))
        d.text((x0 + 36, y), "%s  %%%.1f" % (ad, 100 * pay[ad]), font=f, fill=(230, 230, 230))
        y += 28
    y += 14
    d.text((x0, y), "Dört yer şekli (WTE 2020):", font=f, fill=(200, 200, 200)); y += 26
    for ad, v in pay4.items():
        d.text((x0 + 10, y), "%s  %%%.1f" % (ad, 100 * v), font=f, fill=(200, 200, 200)); y += 24
    tv.save(os.path.join(BURASI, "gorsel", "yersekli.png"), optimize=True)
    json.dump({"siniflar": {k: round(v, 4) for k, v in pay.items()}, "dortlu": {k: round(v, 4) for k, v in pay4.items()}},
              open(os.path.join(BURASI, "yersekli_pay.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
