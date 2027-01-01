"""Seçilen yerin Gaea paketi: atlasın o karesi, kuzey yukarıda, 1024 x 1024. Yöntem ve kullanım: README.md.

    python3 uretim/arazi/paket.py kaynak_sirasi

Yükseklik 16k ana haritadan (piksel ~3,15 km), tek sivri pikseller 3x3 ortancayla temizlenir, arası kübik eğriyle doldurulur: yeni ayrıntı
UYDURULMAZ, onu Gaea ekler. Maskeler atlasın bitki, görünüm ve su verisinden; hepsi aynı kare.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BURASI, "..", "ortak"))
import yollar as _Y  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
N = 1024
KM_DERECE = 111.2


def main(kod):
    with open(os.path.join(BURASI, "yerler.json"), encoding="utf-8") as f:
        yer = json.load(f)[kod]
    hedef = os.path.join(BURASI, kod)
    os.makedirs(hedef, exist_ok=True)
    km, lo0, la0, cos = yer["km"], yer["lon"], yer["lat"], np.cos(np.radians(yer["lat"]))
    px = km / N
    u = (np.arange(N) + .5) * px - km / 2
    lon, lat = np.meshgrid(lo0 + u / KM_DERECE / cos, la0 - u / KM_DERECE)

    # --- yükseklik ---
    with open(os.path.join(_Y.GIRDI, "tektonik", "kayit.json"), encoding="utf-8") as f:
        k = json.load(f)
    e = k["egri_16k"]
    X = lambda lo: ((lo + 180) / 360 * 4096 - k["ox"]) / k["sx"] - .5
    Y = lambda la: ((90 - la) / 180 * 2048 - k["oy"]) / k["sy"] - .5
    x0, x1, y0, y1 = int(X(lon.min())) - 12, int(X(lon.max())) + 13, int(Y(lat.max())) - 12, int(Y(lat.min())) + 13
    g = np.asarray(Image.open(os.path.join(_Y.GIRDI, "dunyam_ana_16k.png")).crop((x0, y0, x1, y1))).astype(np.float64)
    m = e["ust_m"] * (np.clip(g - e["deniz"], 0, None) / (e["ust_gri"] - e["deniz"])) ** e["us"]
    # deniz tabanı: yer "alt_m" eksi ise o derinlikte kesilir (Gaea aşındırmayı kıyıda duvar görmeden denize sürdürebilsin), yoksa deniz 0 m
    if yer["alt_m"] < 0:
        m -= np.minimum(-yer["alt_m"], e["derin_m"] * np.clip(1 - g / e["deniz"], 0, None) ** (1 / e["derin_us"]))
    z = nd.map_coordinates(nd.median_filter(m, 3), [Y(lat) - y0, X(lon) - x0], order=3, mode="nearest")
    if yer["alt_m"] < 0:
        # kübik eğri kıyıda taşar: kara ile denizi ana haritanın pikselleri ayırır, yoksa alçak ovada uydurma gölcükler çıkar
        kara = nd.map_coordinates((g >= e["deniz"]).astype(np.float64), [Y(lat) - y0, X(lon) - x0], order=1, mode="nearest")
        kara = nd.gaussian_filter(kara, .8 / px) - .5
        z = np.where(kara > 0, np.maximum(z, 120 * kara), np.clip(z, yer["alt_m"], 120 * kara))
    if z.min() < yer["alt_m"] or z.max() > yer["ust_m"]:
        raise SystemExit("yükseklik aralığı dar: %.0f-%.0f m" % (z.min(), z.max()))
    gri = np.round((z - yer["alt_m"]) / (yer["ust_m"] - yer["alt_m"]) * 65535).astype(np.uint16)
    Image.fromarray(gri).save(os.path.join(hedef, "yukseklik.png"))

    # maskeler de 16 bit: 8 bit maske Gaea 3.0'da 2K önizlemede delikli açıldı (31 Aralık), 16 bit yükseklik düzgün
    maske = lambda ad, a: Image.fromarray(np.round(np.clip(a, 0, 1) * 65535).astype(np.uint16)).save(os.path.join(hedef, ad + ".png"))

    # --- bitki ve renk: sınıf haritasının hücresi ~3,7 km; kenarları 1 km yumuşatılır ---
    def ornek(resim, B, order):
        h, w = resim.shape[:2]
        c = [(B[3] - lat) / (B[3] - B[1]) * h - .5, (lon - B[0]) / (B[2] - B[0]) * w - .5]
        return nd.map_coordinates(resim.astype(np.float32), c, order=order, mode="nearest")

    def veri(ad):
        with open(os.path.join(_Y.DATA, ad + ".json"), encoding="utf-8") as f:
            return json.load(f)["kesit"]

    bitki, B = np.asarray(Image.open(os.path.join(_Y.DATA, "bitki.png"))), veri("bitki")
    pay = {}
    for ad, kodlar in (("orman", (1, 2, 4, 5, 6, 7, 8)), ("otlak", (11,)), ("tundra", (12,)), ("yari_col", (13, 14)), ("kar", (15,)), ("sicak_col", (13,)), ("cali", (3, 9, 10, 16))):
        a = nd.gaussian_filter(ornek(np.isin(bitki, kodlar), B, 1), 1 / px)
        if a.max() < .02:
            continue   # karede olmayan bitkinin maskesi yazılmaz
        pay[ad] = round(float(a.mean()), 3)
        maske(ad, a)
    renk = np.asarray(Image.open(os.path.join(_Y.DATA, "gorunum.png")).convert("RGB"))
    B = veri("gorunum")
    Image.fromarray(np.stack([ornek(renk[..., i], B, 1) for i in range(3)], -1).round().astype(np.uint8)).save(os.path.join(hedef, "renk.png"))

    # --- nehir: çizgi ve kaynağı (Gaea Rivers "Headwaters") ---
    with open(os.path.join(_Y.DATA, "su.json"), encoding="utf-8") as f:
        su = json.load(f)
    cizgi, bas = Image.new("L", (N, N)), Image.new("L", (N, N))
    dc, db, nehir = ImageDraw.Draw(cizgi), ImageDraw.Draw(bas), []
    for r in su["nehirler"]:
        p = np.array(r["p"], float).reshape(-1, 2).cumsum(0) / 100
        q = np.c_[(p[:, 0] - lo0) * KM_DERECE * cos / px + N / 2, (la0 - p[:, 1]) * KM_DERECE / px + N / 2]
        ic = ((q >= 0) & (q < N)).all(1)
        if not ic.any():
            continue
        dc.line([tuple(v) for v in q], fill=255, width=5, joint="curve")
        v = q[ic.argmax()]
        db.ellipse([v[0] - 14, v[1] - 14, v[0] + 14, v[1] + 14], fill=255)
        nehir.append({"kademe": r["k"], "debi_m3s": r["Q"], "boy_km": r["L"], "karede_giris_piksel": [int(v[0]), int(v[1])],
                      "yukseklik_m": [int(z[int(b), int(a)]) for a, b in q[ic]]})
    for q in su["goller"]:
        p = np.array(q["c"][0], float).reshape(-1, 2).cumsum(0) / 100
        if ((abs(p[:, 0] - lo0) * cos < km / 2 / KM_DERECE) & (abs(p[:, 1] - la0) < km / 2 / KM_DERECE)).any():
            print("DİKKAT: karede göl var, maskesi yazılmıyor")
    if nehir:
        maske("nehir", np.asarray(cizgi) / 255)
        maske("nehir_basi", np.asarray(bas) / 255)
    # deniz: kıyı çizgisinin iki yanında ~20 m yükseklik farkında yumuşak geçiş
    if z.min() <= 0:
        maske("deniz", .5 - z / 20)
        # dag: gürültünün maskesi; deniz seviyesine yakın ovada %2-3 gürültü sahte gölcükler açar
        w = np.clip((z - 60) / 340, 0, 1)
        maske("dag", w * w * (3 - 2 * w))
        pay["deniz"] = round(float((z <= 0).mean()), 3)

    # --- kenar: içeride 1, son 4 km'de 0'a iner. Gaea sonucu kenarda atlasın kendi arazisine döner, çevreyle dikiş yeri kalmaz ---
    d = np.minimum.reduce([u + km / 2, km / 2 - u])
    d = np.minimum.outer(d, d) / 4
    d = np.clip(d, 0, 1)
    d = d * d * (3 - 2 * d)
    if z.min() <= 0:   # denizde de: 20 m derinlikten sonra atlasın kendi tabanına dönülür, çökelti denizi doldurup kıyıyı ötelemez
        d = d * np.clip((z + 100) / 80, 0, 1)
    maske("kenar", d)

    bilgi = {"ad": yer["ad"], "merkez": [lo0, la0], "km": km, "piksel": N, "metre_piksel": round(km * 1000 / N, 2), "siyah_m": yer["alt_m"], "beyaz_m": yer["ust_m"],
             "arazi_m": [round(float(z.min())), round(float(z.max()))], "gaea": {"Scale_m": km * 1000, "Height_m": yer["ust_m"] - yer["alt_m"]},
             "yon": "kuzey yukarıda", "pay": pay, "nehirler": nehir}
    with open(os.path.join(hedef, "konum.json"), "w", encoding="utf-8") as f:
        json.dump(bilgi, f, ensure_ascii=False, indent=1)
    print(json.dumps(bilgi, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1])
